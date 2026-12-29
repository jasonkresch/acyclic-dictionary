"""Serialize both renderings, the whole-source registry and the decision log."""
import sys,csv,json,platform,importlib.metadata
from pathlib import Path
from collections import Counter
from readings import *
from order import *
from cache import Corpus

def compact(x):
    return json.dumps(x,ensure_ascii=False,separators=(',',':'))
def write_json(path,x):
    path.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
def tsv(handle,*fields):
    assert all('\t' not in str(f) and '\n' not in str(f) for f in fields)
    handle.write('\t'.join(str(f) for f in fields)+'\n')
def rendering(r,labels):
    status='Supplied' if r['start'] else 'Definition' if r['complete'] else 'Incomplete'
    if r.get('change','unchanged')!='unchanged':status+=' · provisional '+r['change']
    desc=r['definition']
    parts=[];cur=0
    for t in r['tokens']:
        parts.append(desc[cur:t['b']]);cur=t['b']
        if t['method']=='punctuation':continue
        m={'local':'inline','manual':'m','auto':'a','inferred':'i','mixed':'x','grammar':'g','unresolved':'?'}[t['method']]
        ref=' '.join(labels[v] for v in t['refs']) or t.get('grammar','?')
        if t['method']=='local':ref=labels[t['binding_id']]
        group=','.join(t.get('groups',[]))
        parts.append('⟨'+m+' '+ref+(' @'+group if group else '')+'⟩')
    parts.append(desc[cur:])
    refs=' '.join(labels[v] for v in r['deps']) or '—'
    return (f"{r['order']}   {r['spelling']}  ·  {r['pos']}  ·  {r['label']}  ·  {status}\n"
            f"    {r['gloss']}\n"
            f"    {'Source reading only' if r['start'] else 'Reading'}    {''.join(parts)}\n"
            f"    Prerequisites    {refs}\n\n")
def registry(L,g,out):
    with (out/'registry.tsv').open('w') as f:
        tsv(f,'id','label','key','synset','pos','sense_number','status','target_rank','spelling_variants_json')
        for word in sorted(L.bylemma):
            for k in L.bylemma[word]:
                sid=L.sid[k]
                status='target' if word in L.ranks else 'support' if k in g else 'excluded'
                if word not in L.ranks:
                    status+='.'+('form' if not re.fullmatch('[a-z]+',word) else 'unranked' if word not in L.cb else 'cutoff')
                tsv(f,L.id[k],L.label[k],k,sid,full[sid[0]],L.snum[k],status,L.ranks.get(word,''),compact(L.forms[sid,word]))
    with (out/'targets.tsv').open('w') as f:
        tsv(f,'rank','lemma','senses')
        for w,v in L.ranks.items():tsv(f,v,w.replace('_',' '),len(L.bylemma[w]))
def main(cache,out,revised=False):
    L=Lexicon(cache)
    with (cache/'edge.bin').open('rb') as f:links,gaps=msgpack.unpack(f)
    changed={};ev={};class_counts=Counter()
    if revised:
        with (cache/'final-changed.bin').open('rb') as f:changed,ev=msgpack.unpack(f)
        rev={i:k for k,i in L.id.items()}
        for sid,record in changed.items():
            links[sid]=[rev[i] for i in record['links']]
            gaps[sid]=record['unresolved']
    g=closure(L,links)
    unresolved={k for k in g if gaps[L.sid[k]]}
    if revised:
        with (cache/'final-opt.bin').open('rb') as f:
            raw,decisions,meta=msgpack.unpack(f)
        cut=set(raw);rounds=[[meta['start_components'],meta['cyclic_senses'],len(decisions)]]
    else:cut,rounds,decisions=break_cycles(g,unresolved)
    blocked=cut&unresolved;starts=cut-blocked
    order,complete,depth,path=linearize(g,cut,unresolved)
    labels={i:L.label[k] for k,i in L.id.items()}
    print('Graph ordered',len(g),len(starts),len(unresolved),len(path),len(blocked),flush=True)
    registry(L,g,out)
    write_json(out/'rounds.json',rounds)
    with (out/'decisions.jsonl').open('w') as f:
        for k,o in decisions.items():
            print(compact(dict(key=k,id=L.id[k],label=L.label[k],decision='blocked' if k in blocked else 'start' if k in starts else 'restored',**o)),file=f)
    need={L.sid[k] for k in g}
    data=Corpus(cache)
    assert len(data)==len(need)
    method_counts=Counter();rule_counts=Counter();gram=Counter();pos_counts=Counter()
    seen=set();n_tokens=0; repaired=0; examples=0; mixed=0; unaligned=0; groups=0; alternates=0
    with (out/'entries.jsonl').open('w') as jf,(out/'readings.txt').open('w') as tf,(out/'starts.tsv').open('w') as sf,(out/'gaps.tsv').open('w') as uf,(out/'read_order.tsv').open('w') as of:
        tsv(sf,'order','id','label','pos','source_definition_only')
        tsv(uf,'id','label','synset','reason','span_start','span_end','surface','next_incomplete_dependency')
        tsv(of,'order','label','id','depth','role','complete','prerequisites')
        for i,k in enumerate(order,1):
            sid=L.sid[k];word=unpack_key(k)[0];rank=L.ranks.get(word);entry=data[sid]
            base=entry
            if sid in changed:entry=changed[sid]
            d=entry['definition']
            role='start' if k in starts else 'blocked' if k in blocked else 'defined' if complete[k] else 'partial'
            deps=[] if k in cut else entry['links']
            r=dict(id=L.id[k],label=L.label[k],lemma=word.replace('_',' '),spelling=L.forms[sid,word][0],language='en',
                   pos=full[sid[0]],key=k,synset=sid,number=L.snum[k],location='dict/data.'+names[sid[0]]+'@'+sid[1:],
                   target=bool(rank),rank=rank,order=i,depth=depth[k],start=k in starts,role=role,complete=complete[k],
                   gloss=L.text[sid],deps=deps,revision=1,change='unchanged',**entry)
            if sid in changed:
                r.update(change=ev[sid][-1]['stage'],source_definition=base['definition'],source_links=base['links'],evidence=ev[sid],revision=1+len(ev[sid]),provisional=True)
            class_counts[r['change']]+=1
            if k in path and path[k]:r['gap_via']=L.id[path[k]]
            assert all(v in seen for v in deps)
            seen.add(r['id'])
            print(compact(r),file=jf)
            tf.write(rendering(r,labels))
            if r['start']:tsv(sf,i,r['id'],r['label'],r['pos'],d)
            tsv(of,i,r['label'],r['id'],r['depth'],role,int(complete[k]),' '.join(labels[v] for v in deps))
            pos_counts[r['pos']]+=1
            if r.get('gap_via'):tsv(uf,r['id'],r['label'],sid,'inherited','','','',r['gap_via'])
            examples+=len(r['examples'])
            unaligned+=int(bool(r.get('unaligned_source_ids')))
            groups+=len(set(n for t in r['tokens'] for n in t.get('groups',[])))
            for t in r['tokens']:
                method_counts[t['method']]+=1;rule_counts[t['rule']]+=1
                if t.get('grammar'):gram[t['grammar'],t['text'],t['pos'],t['rule']]+=1
                if t.get('open') or t['method']=='unresolved':tsv(uf,r['id'],r['label'],sid,t['rule'],t['a'],t['b'],t['text'],'')
                repaired+=int('before_repair' in t);alternates+=int('options' in t)
    with (out/'grammar.tsv').open('w') as f:
        tsv(f,'code','surface','source_pos','rule','tokens')
        for key,n in sorted(gram.items()):tsv(f,*key,n)
    stats=dict(source_senses=len(L.sid),source_synsets=len(L.text),source_lemmas=len(L.bylemma),ranked_eligible=len(L.eligible),
               target_headwords=len(L.ranks),target_senses=len(L.targets),support_senses=len(g)-len(L.targets),excluded_senses=len(L.sid)-len(g),
               senses=len(g),synsets=len(need),lemmas=len({unpack_key(k)[0] for k in g}),pos=pos_counts,
               starts=len(starts),starts_target=sum(k in starts for k in L.targets),source_links=sum(map(len,g.values())),
               operative_links=sum(len(v) for k,v in g.items() if k not in cut),blocked=len(blocked),max_depth=max(depth.values()),
               complete=len(order)-len(path),complete_targets=sum(complete[k] for k in L.targets),
               all_senses_complete_headwords=sum(all(complete[k] for k in L.bylemma[l]) for l in L.ranks),
               direct_incomplete=len(unresolved),inherited_incomplete=len(path)-len(unresolved),
               references_by_method=method_counts,by_rule=rule_counts,occurrences=sum(method_counts.values()),grouped_units=groups,
               tokens_with_alternatives=alternates,editorial_repairs=repaired,examples=examples,entries_with_unaligned_xml_words=unaligned,
               rounds=len(rounds),initial_cyclic_components=rounds[0][0],initial_cyclic_senses=rounds[0][1],
               self_loops=sum(k in v for k,v in g.items()),proposed_cuts=len(decisions),restored=len(decisions)-len(cut))
    if revised:
        stats['entry_changes']=class_counts
        stats['local_expansion_synsets']=sum(any(t['method']=='local' for t in rr['tokens']) for rr in changed.values())
        stats['verbatim_glosses']=len(g)
        stats['source_links_note']='Links of the selected candidate, before supplying starting meanings. Original links are stored in source_links on changed rows.'
    write_json(out/'stats.json',stats)
    write_json(out/'environment.json',dict(python=sys.version,system=platform.platform(),packages={m:importlib.metadata.version(m) for m in ('msgpack','numpy','scipy')}))
    print('Wrote both renderings',flush=True)
if __name__=='__main__':main(Path(sys.argv[1]),Path(sys.argv[2]),'--revised' in sys.argv)
