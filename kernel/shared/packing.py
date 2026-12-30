"""Analyze Refined links and alternative readings."""
from collections import Counter,defaultdict,deque
import sys,json,gzip,statistics,csv
from pathlib import Path
HERE=Path(__file__).resolve().parent
out=Path(sys.argv[2]);out.mkdir(exist_ok=True,parents=True)
labels=[]; gloss=[]; kind=[]; group=[]; orig=[]; src=[]; ranks=[]; gaps=[];pos=[]
with open(sys.argv[1]) as f:
    for line in f:
        l,p,g,k,s,d,v,h,_,_,_,u=json.loads(line)
        labels.append(l); gloss.append(s); kind.append(k); group.append(g);pos.append(p)
        orig.append(d); src.append(v); ranks.append(h); gaps.append(u)
n=len(labels); ids=range(n); ix={l:i for i,l in enumerate(labels)}
assert n==len(ix)==206941
roots=[i for i in ids if kind[i]=='base']
anchors=set(roots)
pinned={ix['sensation_s1']}
order=sorted(ids,key=ranks.__getitem__)
bits={i:1<<k for k,i in enumerate(roots)}
def join(ds):
    return ' '.join(labels[j] for j in ds)
def row(f,*items):
    print(*items,file=f,sep='\t')
def write(name,s):
    (out/name).write_text(json.dumps(s,ensure_ascii=False,indent=2)+'\n')
def union(mask,ds):
    v=0
    for j in ds: v|=mask[j]
    return v
def reach(deps,order):
    mask=[0]*n
    for i in order:
        mask[i]=bits.get(i,0) if not deps[i] else union(mask,deps[i])
    return mask
def reverse(deps):
    uses=[[] for _ in ids]
    for i,ds in enumerate(deps):
        for j in ds: uses[j].append(i)
    return uses
users=reverse(orig)
B=reach(orig,order)
def shortest(i,forbidden):
    # The inactive gloss of i is enabled alone. Stop at any other old start.
    seen=set()
    q=deque([(i,)])
    while q:
        path=q.popleft()
        for j in (src[i] if len(path)==1 else orig[path[-1]]):
            if j==i: return path
            if j not in forbidden and j not in seen and B[j]&bits[i]:
                seen.add(j)
                q.append(path+(j,))
    return ()
loops={i:shortest(i,set()) for i in roots}
from heapq import heappop,heappush
import random
rng=random.Random(73)
paths=loops.copy()
cnt=Counter(j for path in paths.values() for j in path)
past=Counter()
best={}
def reroute(i):
    todo=[(0,i,())]
    seen=set()
    while todo:
        cost,j,path=heappop(todo)
        if j in seen:continue
        seen.add(j)
        seq=path+(j,)
        for k in (src[i] if i==j else orig[j]):
            if k==i:return seq
            if k not in seen and B[k]&bits[i]:heappush(todo,(cost+1+past[k]+cnt[k]*40,k,seq))
    raise AssertionError(labels[i])
for rnd in range(1600):
    conflict={v for v,count in cnt.items() if count>1}
    if not conflict:best=dict(paths);break
    for v in conflict:past[v]+=7
    affected=[i for i,path in paths.items() if not conflict.isdisjoint(path)]
    rng.shuffle(affected)
    for i in affected:
        cnt.subtract(paths[i])
        paths[i]=reroute(i)
        cnt.update(paths[i])
    found={};used=set()
    for i in sorted(roots,key=lambda i:len(paths[i])):
        if used.isdisjoint(paths[i]):used.update(paths[i]);found[i]=paths[i]
    if len(found)>len(best):
        best=found
        print('Reroute',rnd,len(best),flush=True)
with (out/'fixed-cycles.tsv').open('w') as f:
    row(f,'sense','length','closed_path')
    used=set()
    for i in sorted(best):
        v=best[i];assert used.isdisjoint(v) and v[0]==i and len(v)==len(set(v))
        assert all(y in src[x] for x,y in zip(v,v[1:]+(i,)))
        used.update(v)
        row(f,labels[i],len(v),join(v+(i,)))
print(len(best),join(sorted(anchors-set(best))))
