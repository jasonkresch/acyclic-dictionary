"""Check all earlier zero-input model and other entries, including synonym returns."""
import json,sys,csv
from pathlib import Path
from collections import deque, Counter
raw,stops,out=map(Path,sys.argv[1:4])
out.mkdir(exist_ok=True,parents=True)
labels=[];groups=[];before=[];types=[];text=[]
for line in raw.open():
    l,_,g,k,s,d,*_=json.loads(line)
    labels.append(l);groups.append(g);before.append(d);types.append(k);text.append(s)
idx={l:i for i,l in enumerate(labels)}
def names(p):return ' '.join(labels[j] for j in p)
def witness(i,refs,ds):
    seen=set(refs)
    todo=deque([(i,j) for j in refs])
    while todo:
        p=todo.popleft()
        if groups[p[-1]]==groups[i]:return p
        for j in ds[p[-1]]:
            if j not in seen:
                todo.append(p+(j,));seen.add(j)
    return ()
def rows():return [json.loads(l) for l in stops.open()]
assert len(rows())==84
def check(ds,key):
    counts=Counter()
    with (out/('stops-'+key+'.tsv')).open('w') as f:
        print('sense','category','source_link_test','source_inputs','witness','selected_inputs','source_gloss',file=f,sep='\t')
        for label,k,s,terms,unlinked in rows():
            i=idx[label];refs=[idx[j] for j in terms]
            assert types[i]==k and not before[i]
            path=witness(i,refs,ds)
            status='incomplete' if not refs or unlinked else 'direct return' if len(path)==2 else 'indirect return' if path else 'no return'
            counts[k,status]+=1
            print(label,k,status,names(refs),names(path),names(ds[i]),s,file=f,sep='\t')
    print(key,counts)
check(before,'before')
a=idx['alive_s1'];o=idx['organism_s1']
with (out/'living.tsv').open('w') as f:
    print('test','proposed_inputs','return_path','meaning',sep='\t',file=f)
    def record(test,ds,refs,note):
        print(test,names(refs),names(witness(o,refs,ds)),note,file=f,sep='\t')
    record('stored compound',before,[idx['living_thing_s1']],'Includes formerly living entities. The inherited adjective is specific to persons.')
    terms=[a,idx['entity_s1']]
    record('living thing',before,terms,'Includes living parts of larger organisms.')
    mod=before.copy()
    mod[a]=[idx['have_s2'],idx['life_s4']]
    record('living thing after relinking alive',mod,terms,'Short reading, without the independent whole qualification.')
    record('individual as noun',mod,[idx['individual_s2'],a],'The noun already presupposes the target.')
    record('individual as adjective',mod,[idx['individual_s3'],*terms],'A single entity. No requirement about functioning as a whole.')
    if (out/'changes.tsv').exists():
        final=before.copy()
        for r in csv.DictReader((out/'changes.tsv').open(),delimiter='\t',quoting=csv.QUOTE_NONE):
            final[idx[r['sense']]]=[idx[l] for l in r['after'].split()]
        record('selected',final,final[o],'Active English reading. Original model note retained for comparison.')
        assert final[o] and not witness(o,final[o],final)
        check(final,'after')
