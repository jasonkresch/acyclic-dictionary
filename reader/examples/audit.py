"""Verify the split against the original occurrences and measure the coverage changes."""
import json, csv, gzip, struct, sys
from pathlib import Path
work,out=map(Path,sys.argv[1:])
here=Path(__file__).parent
plan={int(i):v for i,v in json.loads((work/'plan.json').read_text()).items()}
samples=json.loads((work/'illustrations.json').read_text())
stats=json.loads((work/'summary.json').read_text())
cuts={e['label']:e for e in json.loads((work/'splits.json').read_text())}
revised={e['label'] for e in json.loads((here/'edits.json').read_text())}
prior=json.loads((work/'info.json').read_text())['coverage']
with gzip.open(work/'data.gz','rb') as stream:
    after=json.loads(stream.read(struct.unpack('<I',stream.read(4))[0]))['coverage']
labels=[]; deps=[]; started=[]; old=[]; touched=0; shared=0
for i,line in enumerate((work/'input.jsonl').open()):
    label,name,pos,group,old_text,inputs,start,formula,spans,*_=json.loads(line)
    labels.append(label)
    old.append(inputs)
    started.append(start)
    if i not in plan:
        deps.append(inputs)
        continue
    text,active,kept=plan[i]
    deps.append(active)
    assert not formula and active
    if label in revised:
        assert active==list(dict.fromkeys(j for a,b,js,role,m in kept for j in js))
        continue
    cut=cuts[label]
    a,b=cut['start'],cut['end']
    assert text==(old_text[:a]+old_text[b:]).strip() and str(i) in samples
    for j in inputs:
        tokens=[(x,y) for x,y,refs,*_ in spans if j in refs]
        inside=[a<=x and y<=b for x,y in tokens]
        if any(inside) and not all(inside):
            shared+=1
        assert (j in active)==(not tokens or not all(inside)),(label,j)
    assert set(active)<=set(inputs)
    touched+=1
assert shared==stats['retained_shared_targets']
assert touched==sum(stats['by_rule'].values())
idx={l:i for i,l in enumerate(labels)}
def closure(label,graph):
    todo=[idx[label]]
    result=set()
    for i in todo:
        for j in graph[i]:
            if j not in result:
                result.add(j)
                todo.append(j)
    return result
for label in ['hops_s1','hop_s2']:
    assert idx['beer_s1'] in closure(label,old)
    assert idx['beer_s1'] not in closure(label,deps)
assert idx['hops_s1'] in deps[idx['beer_s1']]
assert all(not started[i] for i,_,_,kind in after['terms'] if kind)
assert {i for i,_,_,kind in after['terms'] if kind}=={i for i,_,_,kind in prior['terms'] if kind}
metrics={}
for key,record in [('before',prior),('after',after)]:
    c=record['lexical']
    metrics[key]=dict(supplied_model_and_grammar=len(record['all'])-len(c),rank_zero=c[0],rank_300=c[300],
                     thresholds={str(t):next(k for k,v in enumerate(c) if v*100>=t*len(labels)) for t in (50,90,95,99,100)})
assert stats['combined']['edges']==sum(map(len,deps))
stats['coverage']=metrics
stats['split_labels']=touched
stats['originally_supplied_with_illustration']=sum(started[int(i)] for i in samples)
stats['originally_supplied_without_illustration']=sum(started[i] and str(i) not in samples for i in plan)
stats['examples_with_lookup']=sum(bool(links) for t,links,kind in samples.values())
stats['example_lookups']=sum(len(links) for t,links,kind in samples.values())
stats['remaining_original_starts']=sum(started[i] and not ds for i,ds in enumerate(deps))
assert stats['remaining_original_starts']==stats['combined']['starts']
(out/'summary.json').write_text(json.dumps(stats,indent=2,ensure_ascii=False)+'\n')
print('Verified isolated example edges, shared words, both plant paths, coverage and unchanged model/grammar inputs.')
print(json.dumps(metrics))
