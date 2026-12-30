"""Diagnostic only. Never alter the reader, the set of starts or the coverage table.

Count paths that use exactly one optional word link at an English start
and return by one or more active word edges. Test the beer example separately.
"""
from pathlib import Path
import csv,json,sys

work,out=map(Path,sys.argv[1:])
out.mkdir(exist_ok=True,parents=True)
plan=json.loads((work/'plan.json').read_text())
labels=[];deps=[];lookups={}
for i,row in enumerate((work/'live.jsonl').open()):
    label,_,_,_,text,inputs,start,_,spans,*_=json.loads(row)
    text,inputs,spans=plan.get(str(i),(text,inputs,spans))
    labels.append(label)
    deps.append(inputs)
    if start:
        assert not inputs
        lookups[i]=list(dict.fromkeys(j for a,b,refs,k,m in spans for j in refs))
idx={l:i for i,l in enumerate(labels)}
assert len(lookups)==598 and len(idx)==206941
def sort_graph(d):
    users=[[] for _ in labels]
    left=list(map(len,d))
    order=[i for i,n in enumerate(left) if not n]
    for i,row in enumerate(d):
        for j in row:users[j].append(i)
    for i in order:
        for j in users[i]:
            left[j]-=1
            if not left[j]:order.append(j)
    return order

order=sort_graph(deps)
assert len(order)==len(labels)
bit={i:1<<k for k,i in enumerate(lookups)}
mask=[0]*len(labels)
for i in order:
    mask[i]=bit.get(i,0)
    for j in deps[i]:mask[i]|=mask[j]

def write(name,header,rows):
    with (out/name).open('w') as f:
        w=csv.writer(f,delimiter='\t',lineterminator='\n')
        w.writerow(header.split())
        w.writerows(rows)
pairs=[];counts=[]
for i,refs in lookups.items():
    back=[j for j in refs if mask[j]&bit[i]]
    direct=[j for j in back if i in deps[j]]
    pairs.extend((labels[i],labels[j]) for j in direct)
    counts.append([labels[i],len(refs),len(direct),len(back)])
write('returns.tsv','start distinct_lookups immediate_returns all_returning_targets',sorted(counts,key=lambda r:(-r[3],r[0])))
write('two-way.tsv','start optional_target_requiring_start',sorted(pairs))

beer=idx['beer_s1'];hops=idx['hops_s1']
assert [j for j in lookups[beer] if mask[j]&bit[beer]]==[hops]
assert beer in deps[hops]
test=deps.copy()
test[beer]=lookups[beer]
blocked=len(labels)-len(sort_graph(test))
assert blocked>0
# Treat the reference to beer as an example outside the plant definition.
# Preserve every other input to hops and every distinct word lookup in beer.
test[hops]=[j for j in deps[hops] if j!=beer]
assert len(test[hops])==len(deps[hops])-1 and test[hops]
order=sort_graph(test)
assert len(order)==len(labels)
depth=[0]*len(labels)
for i in order:
    if test[i]:depth[i]=max(depth[j] for j in test[i])+1
summary=dict(english_starts=len(counts),immediate_pairs=len(pairs),
    starts_with_immediate_return=sum(bool(r[2]) for r in counts),
    starts_with_any_return=sum(bool(r[3]) for r in counts),
    starts_without_return=sum(r[1]>0 and not r[3] for r in counts),
    starts_without_links=sum(not r[1] for r in counts),
    beer=dict(lookup_targets=[labels[j] for j in lookups[beer]],
        blocked_if_all_promoted=blocked,sole_returning_target=labels[hops],
        trial_without_beer_in_hops=dict(ordered=len(order),remaining_english_starts=len(lookups)-1,
            beer_depth=depth[beer],hops_depth=depth[hops])))
# A start can be individually safe but participate in a longer loop when
# several starts are expanded together. Test the joint proposal explicitly.
pool=[idx[l] for l,n,_,k in counts if n and not k]
# In the graph with beer derived, contract fixed paths to reachability
# among the remaining candidates. A selected subset is feasible exactly
# when its induced graph is acyclic.
from itertools import combinations
beer_trial=test.copy()
for j in order:
    mask[j]=bit.get(j,0) if j!=beer else 0
    for k in test[j]:mask[j]|=mask[k]
pool.sort(key=lambda j:labels[j])
paths={}
for i in pool:
    paths[i]={j for j in pool if any(mask[x]&bit[j] for x in lookups[i])}
write('connections.tsv','candidate reachable_candidate',[(labels[i],labels[j]) for i in pool for j in sorted(paths[i])])
def feasible(skip):
    todo=set(pool)-set(skip)
    while todo:
        ready={i for i in todo if not todo.intersection(paths[i])}
        if not ready:return False
        todo-=ready
    return True
for j in pool:test[j]=lookups[j]
joint=sort_graph(test)
summary['joint_trial_including_beer']=dict(proposed=len(pool)+1,ordered=len(joint),
    unordered_starts=sorted(labels[j] for j in set(pool+[beer])-set(joint)))
if len(joint)==len(labels):
    summary['joint_trial_including_beer']['remaining_english_starts']=len(lookups)-1-len(pool)
# Test small exclusions in increasing order, including the empty set.
# Check the resulting selection against the original, uncontracted graph.
for count in range(4):
    kept=next((subset for subset in combinations(pool,count) if feasible(subset)),None)
    if kept is None:continue
    for i in pool:
        if i not in kept:beer_trial[i]=lookups[i]
    assert len(sort_graph(beer_trial))==len(labels)
    summary['subset_trial']=dict(kept_as_starts=[labels[i] for i in kept],
        remaining_english_starts=len(lookups)-1-len(pool)+len(kept),ordered=len(labels))
    break
(out/'loops.json').write_text(json.dumps(summary,indent=2)+'\n')
print(summary)
