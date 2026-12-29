"""Evaluation-only audit of the frozen full-inventory orders.
Usage: python compare_full.py PATH_TO_FULL OUTPUT_DIRECTORY [PILOT_REGISTRY.TSV]
Does not choose any order, designate starts or alter any reading.
"""
from pathlib import Path
from collections import Counter,defaultdict
import json,sys,hashlib,statistics,re
P,O=Path(sys.argv[1]),Path(sys.argv[2])
O.mkdir(exist_ok=True,parents=True)
def sha(path):
    with open(path,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(src):
    with open(src,encoding='utf8') as f:
        for row in f:yield json.loads(row)
reg={}
if len(sys.argv)>3:
    with open(sys.argv[3]) as f:
        next(f)
        for line in f:
            i,l,k,s=line.split('\t',4)[:4];reg[i]=(l,k,s)
prev={};refs={};stages={};comp={};changed=Counter();contrib=Counter();examples=[];changed_keys=[]
for stage in ('baseline','revised'):
    d=P/stage; src=d/'entries.jsonl';rows={}; spell=set(); positions=set()
    roots=set();rootsp=set();bases=set();basesp=set();gap=set()
    ndepth=Counter();methods=Counter();synsets=set();counts=Counter();lengths=[]
    for i,r in enumerate(read(src)):
        k=r['id'];l=r['label']
        assert i+1==r['order'] and k not in rows and l not in positions
        positions.add(l);spell.add(r['lemma']);synsets.add(r['synset'])
        if reg:assert reg[k]==(l,r['key'],r['synset'])
        deps=set(r['deps']);tokens=r['tokens'];links=set(r['links'])
        assert links=={v for t in tokens for v in t['refs']}
        assert deps==(set() if r['start'] or r['role']=='blocked' else links)
        assert all(j in rows for j in deps)
        assert r['depth']==max([rows[j][0]+1 for j in deps],default=0)
        for t in tokens:
            assert t['text']==r['definition'][t['a']:t['b']]
            if t['method']=='local':
                a,b=t['binding_span']
                assert reg.get(t['binding_id']) or not reg
                assert 0<=a<b<=len(r['definition']) and not t['refs']
                counts['local_spans']+=1
                if t['binding_id']==k:counts['own_sense_locally_explained']+=1
        methods.update(t['method'] for t in tokens)
        counts['local_definitions']+=any(t['method']=='local' for t in tokens)
        counts['direct_gap']+=bool(r['unresolved'])
        if not r['complete']:gap.add(k)
        ndepth[r['depth']]+=1
        if r['start']:bases.add(k);basesp.add(r['lemma'])
        if not deps:roots.add(k);rootsp.add(r['lemma'])
        size=sum(t['method']!='punctuation' for t in tokens)
        counts['source_edges']+=len(links);counts['active_edges']+=len(deps)
        counts['self_loops']+=k in links
        counts['definition_tokens_incl_starts']+=size
        counts['definition_tokens_excl_starts']+=size*(not r['start'])
        lengths.append(size)
        rows[k]=(r['depth'],r['gloss'],r['definition'],frozenset(links),size)
        if stage=='revised':
            old=prev[k]
            assert old[1]==r['gloss']
            kind=r.get('change','unchanged')
            if kind=='unchanged':
                assert old[2]==r['definition'] and old[3]==links
            else:
                if 'source_definition' in r:assert old[2]==r['source_definition'],l
                if 'source_links' in r:assert old[3]==set(r['source_links']),l
                changed[kind]+=1
                changed_keys.append((l,kind,k,int(k in refs['baseline']),int(r['start']),old[4],size,old[2],r['definition']))
                counts['actual_text_changes']+=old[2]!=r['definition']
                counts['changed_link_sets']+=old[3]!=links
                counts['new_words_in_changed_rows']+=size-old[4]
            if k in refs['baseline'] and not r['start']:contrib[kind]+=1
    assert (len(rows),len(spell),len(synsets))==(206941,147306,117659)
    assert not reg or reg.keys()==rows.keys()
    stages[stage]=dict(senses=len(rows),spellings=len(spell),synsets=len(synsets),starts=len(bases),start_spellings=len(basesp),zero_deps=len(roots),zero_spellings=len(rootsp),incomplete=len(gap),longest_chain=max(ndepth),max_tokens=max(lengths),median_tokens=statistics.median(lengths),methods=methods,entries_digest=sha(src),**counts)
    refs[stage]=bases
    if stage=='baseline':prev=rows
a,b=refs.values()
comp={'unchanged_starts':len(a&b),'former_starts':len(a-b),'new_starts':len(b-a),'net_reduction':len(a)-len(b),'percent_reduction':round(100*(1-len(b)/len(a)),4),'revisions':changed,'former_start_breakdown':contrib}
result={'stages':stages,'comparison':comp,'registry_checked':bool(reg)}
(O/'independent-check.json').write_text(json.dumps(result,indent=2)+'\n')
with (O/'edits.tsv').open('w',encoding='utf8') as f:
    print('label','change','id','original_start','revised_start','old_tokens','new_tokens','old_definition','new_definition',sep='\t',file=f)
    for line in sorted(changed_keys):print(*line,sep='\t',file=f)
print(json.dumps(result,indent=2))

