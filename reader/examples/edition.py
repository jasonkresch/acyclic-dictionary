"""Evaluate frozen editorial records against the published, audited word graph."""
from collections import Counter
from pathlib import Path
import csv, json, re, sys

def locate(text, links, ids):
    # Literal spans in reading order. Never guess a target from a spelling.
    pos = 0
    out = []
    for surface, label in links:
        hit = re.compile(r'(?<!\w)' + re.escape(surface) + r'(?!\w)').search(text, pos)
        assert hit, (surface, label, text, pos)
        pos = hit.end()
        out.append([hit.start(), pos, [ids[label]], 0, 12])
    return out

def partition(r, start, end):
    """Project occurrences onto the two fields before deduplicating targets."""
    text, deps, spans = r[4], r[5], r[8]
    assert 0 <= start < end <= len(text) and not r[6] and not r[7]
    raw = text[:start]+text[end:]
    core = raw.strip()
    trim = len(raw)-len(raw.lstrip())
    snippet = text[start:end]
    # Keep relational cues like "as in" and "as when". For an embedded
    # example show a short excerpt with its context, e.g. "fixed (e.g.
    # annual) salaries". This material is display-only, including any
    # surrounding words. Only the example's own links become lookups.
    lead = re.match(r'^[\s,;:(\[–—-]*(?:(?:e\.\s*g|for example|for instance|such as)\b\.?[\s,:]*)?', snippet, re.I).end()
    part = snippet[lead:].strip()
    if '(' in snippet[:lead] and part.endswith(')'):
        part = part[:-1].rstrip()
    origin = start+lead
    if text[end:].strip(' .'):
        before = list(re.finditer(r'\S+',text[:start]))
        after = list(re.finditer(r'\S+',text[end:]))
        origin = before[-4].start() if len(before)>4 else 0
        stop = end+after[3].end() if len(after)>4 else len(text)
        prefix = '… ' if origin else ''
        part = prefix + text[origin:stop] + (' …' if stop<len(text) else '')
        origin -= len(prefix)
    assert core and part and core != text
    keep, optional = [], []
    removed, present = set(), set()
    for a,b,refs,k,m in spans:
        if start <= a and b <= end:
            removed.update(refs)
            if len(refs)==1 and a>=origin and b<=origin+len(part):
                if not re.fullmatch(r'e\. ?g\.?|for example|such as',text[a:b],re.I):
                    assert part[a-origin:b-origin]==text[a:b]
                    optional.append([a-origin,b-origin,refs[0],m])
            continue
        assert b<=start or a>=end, (r[0],a,b,start,end)
        offset = (end-start if a>=end else 0)+trim
        assert core[a-offset:b-offset] == text[a:b]
        keep.append([a-offset,b-offset,refs,k,m])
        present.update(refs)
    # Preserve unaligned inputs. Drop a target only if every occurrence moved.
    out = [j for j in deps if j not in removed-present]
    assert out and any(j in present for j in out), r[0]
    assert not (set(deps)-set(out)) & present
    return [core,out,keep], [part,optional,"Example"], len(present & removed & set(deps))

def evaluate(rows,plan):
    deps=[plan[i][1] if i in plan else row[5] for i,row in enumerate(rows)]
    users=[[] for _ in rows]
    for i,ds in enumerate(deps):
        assert len(set(ds))==len(ds)
        for j in ds:
            users[j].append(i)
    left=list(map(len,deps))
    order=[i for i,x in enumerate(left) if not x]
    depth=[0]*len(rows)
    for i in order:
        for j in users[i]:
            left[j]-=1
            depth[j]=max(depth[j],depth[i]+1)
            if not left[j]:
                order.append(j)
    assert len(order)==len(rows), ('Unordered',len(rows)-len(order),[rows[i][0] for i in plan if left[i]])
    return dict(ordered=len(order),edges=sum(map(len,deps)),
                starts=sum(r[6] and not d for r,d in zip(rows,deps)),
                max_depth=max(depth),mean_depth=sum(depth)/len(rows))

def main(work,dest):
    here=Path(__file__).parent
    rows=[json.loads(s) for s in (work/'input.jsonl').open()]
    ids={r[0]:i for i,r in enumerate(rows)}
    assert len(ids)==len(rows)==206941
    dest.mkdir(exist_ok=True,parents=True)
    changes={}; illustrations={}; notes={}; rules=Counter(); shared=0
    initial=evaluate(rows,{})
    edits=json.loads((here/'edits.json').read_text())
    assigned={e['label'] for e in edits}
    assert len(assigned)==len(edits)
    holds={e['label'] for e in json.loads((here/'holds.json').read_text())}
    candidates=json.loads((work/'splits.json').read_text())
    assert holds<={item['label'] for item in candidates}
    groups=set()
    for item in candidates:
        label=item['label']
        if label in assigned or label in holds: continue
        i=ids[label]
        assert i not in changes
        a,b=item['start'],item['end']
        changes[i],illustrations[i],retained=partition(rows[i],a,b)
        shared+=retained
        groups.add(rows[i][3])
        rules[item['rule']]+=1
        notes[i]=[item['rule'],rows[i][4][a:b]]
    after_split=evaluate(rows,changes)
    for e in edits:
        i=ids[e['label']]
        r=rows[i]
        assert i not in changes and not r[7]
        core=e['core']
        links=locate(core,e['links'],ids)
        ds=list(dict.fromkeys(s[2][0] for s in links))
        assert ds and not any(rows[j][3]==r[3] for j in ds),r[0]
        changes[i]=[core,ds,links]
        if e.get('example'):
            example=e['example']
            opt=locate(example,e.get('exampleLinks',[]),ids)
            illustrations[i]=[example,[[a,b,refs[0],m] for a,b,refs,k,m in opt],e.get('kind','Example')]
        notes[i]=['review',e['reason']]
    final=evaluate(rows,changes)
    beer=ids['beer_s1']
    for label in ('hops_s1','hop_s2'):
        i=ids[label]
        assert beer not in changes[i][1] and 'beer' not in changes[i][0].lower()
        assert 'beer' in illustrations[i][0].lower()
    assert ids['hops_s1'] in changes[beer][1]
    removed=added=0
    with (dest/'changes.tsv').open('w') as f:
        w=csv.writer(f,delimiter='\t',lineterminator='\n')
        w.writerow('sense supplied_before method prior_gloss definition illustration removed_inputs added_inputs evidence'.split())
        for i in sorted(changes,key=lambda i:rows[i][0]):
            r=rows[i];core,ds,spans=changes[i]
            lost=[j for j in r[5] if j not in ds]
            new=[j for j in ds if j not in r[5]]
            removed+=len(lost);added+=len(new)
            method,note=notes[i]
            names=lambda arr:' '.join(rows[j][0] for j in arr)
            w.writerow([r[0],int(r[6]),method,r[4],core,illustrations.get(i,[''])[0],names(lost),names(new),note])
    assert initial['edges']-removed+added==final['edges']
    stats=dict(context_notes=sum(v[2]=="Context" for v in illustrations.values()),rule_candidates=len(candidates),held=len(holds),split_groups=len(groups),before=initial,automatic_only=after_split,combined=final,by_rule=rules,
               retained_shared_targets=shared,edited_labels=len(changes),reviewed_edits=len(edits),
               illustrations=len(illustrations),edges_removed=removed,edges_added=added,
               newly_defined=sorted(rows[i][0] for i in changes if rows[i][6]))
    for name,obj in [('plan',changes),('illustrations',illustrations),('summary',stats)]:
        (work/(name+'.json')).write_text(json.dumps(obj,ensure_ascii=False,indent=2 if name=='summary' else None)+'\n')
    print(json.dumps(stats,indent=2))

if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
