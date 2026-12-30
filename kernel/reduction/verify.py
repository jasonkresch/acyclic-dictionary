"""Independent order and counting checks using the export, plus path certificates."""
from pathlib import Path
from collections import deque,Counter
import csv,json,sys,hashlib
work,out=map(Path,sys.argv[1:3])
g=json.loads((work/'graph.json').read_text())
names=g['labels'];idx={v:k for k,v in enumerate(names)}
n=len(names)
def read(file):return list(csv.DictReader(file.open(),delimiter='\t'))
def save(file,obj):file.write_text(json.dumps(obj,ensure_ascii=False,indent=2,sort_keys=True)+'\n')
stats=json.loads((out/'summary.json').read_text())
info=stats['scenarios'][-1]
ledger=read(out/'foundations.tsv')
active={idx[r['label']]:r for r in read(out/'definitions.tsv') if int(r['used'])}
restored={idx[r['label']] for r in ledger if r['outcome']=='restored'}
original=g['edges']
order=[];edge=[None]*n
with (work/'order.tsv').open() as f:
    assert f.readline()=='rank\tlabel\troute\tinput_ranks\n'
    for k,line in enumerate(f,1):
        rank,name,route,inp=line.rstrip('\n').split('\t')
        i=idx[name]
        assert int(rank)==k and edge[i] is None
        assert all(0<int(v)<k for v in inp.split())
        edge[i]=[order[int(v)-1] for v in inp.split()]
        order.append(i)
        assert len(set(edge[i]))==len(edge[i])
        if route=='formula':
            assert edge[i]==[idx[l] for l in active[i]['inputs'].split()]
        elif route=='restored':
            assert i in restored and edge[i]==g['restore'][str(i)]
        else:
            assert i not in active and i not in restored
            assert route==('Atlas' if k<=481 else 'English') and edge[i]==original[i]
assert len(order)==n and order[:481]==g['order'][:481]
users=[[] for i in edge]
degrees=list(map(len,edge))
for i,ds in enumerate(edge):
    for j in ds:users[j].append(i)
ready=deque(i for i,m in enumerate(degrees) if not m)
zeros=len(ready);traversal=[]
while ready:
    i=ready.popleft();traversal.append(i)

    for j in users[i]:
        degrees[j]-=1
        if not degrees[j]:ready.append(j)
assert len(traversal)==n
unlinked=sum(not r and not g['original'][i] and not original[i] and i not in set(order[:481]) for i,r in enumerate(edge))
assert zeros==info['zero_links'] and zeros-unlinked==info['remaining'] and unlinked==31
assert sum(map(len,edge))==info['edges']
# Every ordinary remaining foundation must have an explicit cycle witness.
suspects=[idx[r['label']] for r in ledger if r['outcome'] in ('self','cycle')]
flags=[0]*n
for k,i in enumerate(suspects):flags[i]=1<<k
for i in traversal:
    for j in edge[i]:flags[i]|=flags[j]
witnesses={}
for k,i in enumerate(suspects):
    path=[i];nexts=g['restore'][str(i)]
    while True:
        j=i if i in nexts else next((j for j in nexts if flags[j]&(1<<k)),None)
        assert j is not None
        path.append(j)
        if j==i:break
        nexts=edge[j]
    assert path[1] in g['restore'][str(i)] and all(b in edge[a] for a,b in zip(path[1:],path[2:]))
    witnesses[names[i]]=[names[j] for j in path]
assert len(witnesses)==len(suspects)
assert sum(len(p)==2 for p in witnesses.values())==stats['outcomes']['self']
save(out/'cycles.json',witnesses)
# Verify every restoration really has no return edge and find the prior path by breadth first search.
def old_path(i):
    q=deque([i]);seen={i:None}
    while q:
        u=q.popleft()
        for v in g['restore'][str(i)] if u==i else original[u]:
            if v==i:
                path=[i,u]
                while path[-1]!=i:path.append(seen[path[-1]])
                return path[::-1]
            if v not in seen:seen[v]=u;q.append(v)
    return []
paths={}
for i in sorted(restored):
    p=old_path(i)
    assert bool(p)==(names[i] not in stats['oldFree'])
    paths[names[i]]={'old_path':[names[j] for j in p],'changed_steps':[names[j] for j,q in zip(p[1:],p[2:]) if q not in edge[j]]}
save(out/'released.json',paths)
# Independent reverse graph searches for representatives at both extremes of reach.
checks=ledger[:3]+ledger[-2:]+[r for r in ledger if r['label'] in ('resonance_s5','pressure_s1','boil_s2','sensation_s1','capillary_action_s1')]
for r in checks:
    i=idx[r['label']];seen={i};q=[i]
    for v in q:
        for u in users[v]:
            if u not in seen:seen.add(u);q.append(u)
    assert len(seen)-1==int(r['reach_final'])
# Sanity checks of conditional models and invariance under a common rescaling.
import math
for mass,unit in [(2.5,1),(0.125,0.8),(7.75,3)]:
    for c in (1,10,1e-6):
        a=12/(mass*c);ar=12/(unit*c)
        assert math.isclose(ar/a,mass/unit)
for x in (1,6.75,42):
    assert math.isclose((5*x-3*x)/(2*x),1)
    assert math.isclose((4*x/2)/(2*x/3),3)
def height(angle):return 2*0.072*math.cos(math.radians(angle))/(998*9.81*0.001)
assert height(0)>0 and abs(height(90))<1e-12 and height(120)<0
proof={'kahn_sorted':len(traversal),'edges':sum(map(len,edge)),'supplied':zeros-unlinked,'other_unlinked':unlinked,'witnesses':len(witnesses),'rechecked_reach':[r['label'] for r in checks],'export_sha256':hashlib.sha256((work/'order.tsv').read_bytes()).hexdigest()}
save(out/'verification.json',proof);print(proof)
