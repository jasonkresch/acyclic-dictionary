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
assert len(base)==1233 and len(idx)==len(names)==206941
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
            assert (kinds[i] in ('base','word') or l=='organism_s1') and ds==changes[l]['after'].split()
            assert all(groups[idx[u]]!=groups[i] for u in ds)
            assert changes[l]['original']==gloss[i]
        else:assert ds==([] if l in base else [names[j] for j in old[i]])
        if not ds and kinds[i] in ('base','word'):active.add(l)
assert len(h)==206941 and counts['other']==31 and counts['model']==52
assert len(active)==summary['selected']['english']
assert sum(map(len,inputs.values()))==summary['selected']['edges']
assert max(h.values())==summary['selected']['maximum']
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
assert audited==base|active and summary['screened']==1233
# A separate, simple fixed-point check for ranked prefixes.
plan=list(read('coverage-shared.tsv'))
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
    assert len(q)==int(r['covered']) and len(q)-83-k==int(r['derived'])
assert len(set(q))==len(h)
print(len(h),'ordered,',len(base),'old starts checked,',len(active),'current starts, all prefixes verified')


def old_rows(file):
    return csv.DictReader((Path(sys.argv[3])/file).open(),delimiter='\t',quoting=csv.QUOTE_NONE)
prev={r['sense'] for r in old_rows('audit.tsv') if r['result']=='derived'}
assert not active.intersection(r['start'] for r in old_rows('exchanges.tsv') if r['direction']=='prefer alternative')
byclass=collections.defaultdict(list)
for i,g in enumerate(groups):byclass[g].append(names[i])
watch=(base|prev|set(changes))-active
bits={l:1<<b for b,l in enumerate(sorted(watch))}
masks=dict.fromkeys(h,0)
conflicts=[]
for l in reversed(h):
    for u in byclass[groups[idx[l]]]:
        if u!=l and masks[l]&bits.get(u,0):conflicts.append((u,l))
    m=masks[l]|bits.get(l,0)
    for j in inputs[l]:masks[j]|=m
assert not conflicts,conflicts[:20]
assert 'alive_s1' in inputs['organism_s1'] and set(inputs['alive_s1'])=={'have_s2','life_s4'}
fixed=list(read('fixed-exchanges.tsv'))
assert len(fixed)==len({r['replacement'] for r in fixed})==752
assert {r['new_start'] for r in read('payments.tsv')}==active-base
assert all(int(r['net_saving_in_isolation'])>0 for r in read('payments.tsv'))
assert summary['old_pool_count']>=len(active)
assert sum(1 for l in changes if l in base and changes[l]['original']!=changes[l]['reading'])==summary['direct_rewrites']
print('Earlier preferences and',len(watch),'synonym checks passed')
occupied=set()
cycles=list(read('fixed-cycles.tsv'))
for r in cycles:
    path=r['closed_path'].split()
    assert path[0]==r['sense']==path[-1] and path[0] in base
    assert len(path)-1==int(r['length'])==len(set(path))
    assert all(idx[v] in old[idx[u]] for u,v in zip(path,path[1:]))
    assert occupied.isdisjoint(path)
    occupied.update(path)
assert len(cycles)>=1228
print(len(cycles),'vertex-disjoint cycles verified in frozen graph')
contrast=list(read('baseline-selection.tsv'))
assert {r['sense'] for r in contrast if int(r['supplied_before'])}==base
assert {r['sense'] for r in contrast if int(r['supplied_selected'])}==active
control={r['sense'] for r in contrast if int(r['supplied_control'])}
assert control<=base and len(control)==summary['old_pool_count']
assert len(active-base)==summary['new_starts'] and len(base-active)==summary['removed']
for r in read('payments.tsv'):
    rest=set(r['old_starts_restored'].split())
    assert rest<=base-active
    assert int(r['without_it'])==len(active)-1+len(rest)
    assert int(r['net_saving_in_isolation'])==len(rest)-1

