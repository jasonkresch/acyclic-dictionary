"""Verify the certificate and replay the published topological order from labels."""
import gzip,json,sys,csv
from pathlib import Path
directory=Path(sys.argv[2])
def rows(name):
    with (directory/name).open() as f:
        yield from csv.DictReader(f,delimiter='\t',quoting=csv.QUOTE_NONE)
status=[];labels=[];concept=[];old=[];original=[]
for line in open(sys.argv[1]):
    label,_,_,group,_,kind,d,s,*_=json.loads(line)
    labels.append(label);concept.append(group);old.append(d);original.append(s);status.append(kind)
ix={k:i for i,k in enumerate(labels)}
summary=json.loads((directory/'summary.json').read_text())
used=set();loops=0
for r in rows('cycles.tsv'):
    cycle=[ix[l] for l in r['closed_path'].split()]
    assert cycle[0]==cycle[-1] and len(cycle)==int(r['length'])+1
    for i,j in zip(cycle,cycle[1:]):
        assert i not in used and j in original[i]
        used.add(i)
    loops+=1
assert loops==summary['fixed_lower']
amend={ix[r['sense']]:[ix[l] for l in r['after'].split()] for r in rows('changes.tsv')}
assert len(amend)==summary['changed']
levels={};walk={};edges=0
with gzip.open(directory/'order.tsv.gz','rt') as f:
    assert next(f).strip()=='sense\tdepth\tinputs'
    for line in f:
        label,h,ds=line.rstrip('\n').split('\t')
        i=ix[label]; refs=[ix[l] for l in ds.split()]
        assert i not in levels and refs==amend.get(i,old[i])
        assert len(refs)==len(set(refs))
        if i in amend:
            assert refs and status[i] in ('base','word')
            assert all(concept[i]!=concept[j] for j in refs)
        assert int(h)==1+max((levels[x] for x in refs),default=-1)
        levels[i]=int(h)
        walk[i]=1+sum(walk[x] for x in refs)/len(refs) if refs else 0
        edges+=len(refs)
a=summary['compact']
assert len(levels)==len(labels)==summary['senses']
assert edges==a['edges'] and max(levels.values())==a['maximum']
assert sum(levels.values())/len(labels)==a['mean']
assert abs(sum(walk.values())/len(labels)-a['walk'])<1e-9
assert not levels[ix['sensation_s1']]
assert sum(h==0 for h in levels.values())==a['terminals']==a['english']+84
seen=set()
for r in rows('starts.tsv'):
    i=ix[r['sense']]
    assert i not in seen and status[i]=='base' and levels[i]==int(r['depth'])
    seen.add(i)
    path=[ix[l] for l in r['original_loop'].split()]
    assert path[0]==path[-1]==i and path[1] in original[i]
    assert all(y in old[x] for x,y in zip(path[1:],path[2:]))
assert len(seen)==2920
print('Verified',loops,'disjoint cycles,',len(levels),'senses,',edges,'edges,',len(amend),'changes.')
