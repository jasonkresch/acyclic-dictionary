"""Independent replay, including every edge, each prior cycle and every coverage milestone."""
from pathlib import Path
import csv,gzip,json,sys,collections
source=Path(sys.argv[1])
out=Path(sys.argv[2])
def read(name):return csv.DictReader((out/name).open(),delimiter='\t',quoting=csv.QUOTE_NONE)
summary=json.loads((out/'summary.json').read_text())
names=[];kinds=[];old=[];gloss=[];groups=[]
for line in source.open():
    l,_,g,k,s,d,v,*_=json.loads(line)
    names.append(l);kinds.append(k);old.append(v);gloss.append(s);groups.append(g)
base={names[i] for i,k in enumerate(kinds) if k=='base'}
idx={l:i for i,l in enumerate(names)}
assert len(base)==2434 and len(idx)==len(names)==206941
changes={r['sense']:r for r in read('changes.tsv')}
counts=collections.Counter()
h={};inputs={};users=collections.defaultdict(list);active=set()
with gzip.open(out/'order.tsv.gz','rt') as f:
    for r in csv.DictReader(f,delimiter='\t',quoting=csv.QUOTE_NONE):
        l=r['sense'];i=idx[l];ds=r['inputs'].split()
        assert l not in h and len(ds)==len(set(ds)) and all(u in h for u in ds), l
        d=max((h[u]+1 for u in ds),default=0)
        assert d==int(r['depth'])
        h[l]=d;inputs[l]=ds
        if not d:counts[kinds[i]]+=1
        for u in ds:users[u].append(l)
        if l in changes:
            assert kinds[i] in ('base','word') and ds==changes[l]['after'].split()
            assert all(groups[idx[u]]!=groups[i] for u in ds)
            assert changes[l]['original']==gloss[i]
        else:assert ds==([] if l in base else [names[j] for j in old[i]])
        if not ds and kinds[i] in ('base','word'):active.add(l)
assert len(h)==206941 and counts['other']==31 and counts['model']==53
assert len(active)==summary['refined']['english']
assert sum(map(len,inputs.values()))==summary['refined']['edges']
assert max(h.values())==summary['refined']['maximum']
assert 'sensation_s1' in active and h['irritation_s1']>0
audited=set()
for r in read('audit.tsv'):
    l=r['sense']
    assert l not in audited
    audited.add(l)
    if l in base:
        path=r['old_loop'].split()
        assert path[0]==l==path[-1]
        assert all(idx[b] in old[idx[a]] for a,b in zip(path,path[1:]))
    assert inputs[l]==r['active_inputs'].split()
    assert (l in active)==(r['result']!='derived')
assert audited==base|active and summary['screened']==2434
for r in read('directions.tsv'):
    if r['specific'] in active and r['preferred'] not in active:
        assert r['decision'] in ('swap cannot close','would restore a prohibited specific start')
# A separate, simple fixed-point check for ranked prefixes.
plan=list(read('coverage-refined.tsv'))
assert {r['sense'] for r in plan[1:]}==active
assert [(int(r['downstream'])*-1,r['sense']) for r in plan[1:]]==sorted((int(r['downstream'])*-1,r['sense']) for r in plan[1:])
q=[l for l in h if not h[l] and l not in active]
unknown={l:len(d) for l,d in inputs.items()}
cursor=0
for k,r in enumerate(plan):
    if k:q.append(r['sense'])
    while cursor<len(q):
        v=q[cursor];cursor+=1
        for u in users[v]:
            unknown[u]-=1
            if unknown[u]==0:q.append(u)
    assert len(q)==int(r['covered']) and len(q)-84-k==int(r['derived'])
assert len(set(q))==len(h)
print(len(h),'ordered,',len(base),'old starts checked,',len(active),'current starts, all prefixes verified')

# In this reading, no specific endpoint of a preferred earlier exchange is supplied.
if summary.get('direction_first'):
    byclass=collections.defaultdict(list)
    for i,g in enumerate(groups):byclass[g].append(names[i])
    chosen=[r for r in read('exchanges.tsv') if r['direction']=='prefer alternative']
    assert len(chosen)==91 and len({r['start'] for r in chosen})==89
    assert not active.intersection(r['start'] for r in chosen)
    assert all(r['instead'] in active or r['outcome']=='both derived' for r in chosen)
    assert not any(r['direction']=='prefer original' and r['instead'] in active for r in read('exchanges.tsv'))
    # Propagate flags from the derived starts toward their prerequisites in reverse rank order.
    # At each descendant, check every derived start of that descendant's concept.
    bits={l:1<<b for b,l in enumerate(sorted(base-active))}
    masks=dict.fromkeys(h,0)
    for l in reversed(h):
        for u in byclass[groups[idx[l]]]:
            if u!=l:assert not masks[l]&bits.get(u,0),(u,l)
        m=masks[l]|bits.get(l,0)
        for j in inputs[l]:masks[j]|=m
    print('Preferred directions and synonym check passed')

