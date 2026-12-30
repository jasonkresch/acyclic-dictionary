"""Isolate two adjacent edits from the wider choice of starting senses."""
from pathlib import Path
import sys, json,collections
source,out=map(Path,sys.argv[1:3])
out.mkdir(exist_ok=True,parents=True)
labels=[];syn=[];initial=[];H=[]
for line in source.open():
    l,p,g,k,s,d,v,h,*_=json.loads(line)
    labels.append(l);syn.append(g);initial.append(d);H.append(h)
ix={l:i for i,l in enumerate(labels)}
o=ix['organism_s1'];a=ix['alive_s1']
def test(title,ds):
    n=len(labels)
    rev=[[] for _ in labels]
    for j,dep in enumerate(ds):
        for i in dep:rev[i].append(j)
    cnt=list(map(len,ds))
    q=[i for i in range(n) if not cnt[i]]
    stops=len(q)
    h=[0]*n
    masks=[0]*n
    for i in q:
        if syn[i]==syn[o]:masks[i]|=1
        if syn[i]==syn[a]:masks[i]|=2
        for j in rev[i]:
            masks[j]|=masks[i]
            h[j]=max(h[j],h[i]+1);cnt[j]-=1
            if not cnt[j]:q.append(j)
    assert n==len(q) and not any(masks[j]&1 for j in ds[o]) and not any(masks[j]&2 for j in ds[a])
    assert stops==1317-int(bool(ds[o]))
    return (title,stops,h[a],h[o],round(sum(h)/n,6),max(h),sum(y<x for x,y in zip(H,h)),sum(y>x for x,y in zip(H,h)))
mapping={}
for line in Path(__file__).with_name('organism.tsv').read_text().splitlines():
    l,s,refs,note,status=line.split('\t')
    if status=='ready':mapping[ix[l]]=[ix[j] for j in refs.split()]
with (out/'isolated.tsv').open('w') as f:
    print('variant','all_stops','alive_depth','organism_depth','mean_depth','maximum_depth','shorter','longer',sep='\t',file=f)
    ds=initial.copy()
    print(*test('Study VII',ds),sep='\t',file=f)
    ds[a]=mapping[a]
    print(*test('alive only',ds),sep='\t',file=f)
    ds[o]=[a,ix['entity_s1']]
    print(*test('alive and short gloss',ds),sep='\t',file=f)
    ds[o]=mapping[o]
    print(*test('alive and full gloss',ds),sep='\t',file=f)
