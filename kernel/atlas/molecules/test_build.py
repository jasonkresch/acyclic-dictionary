"""Independent structural invariants, crosswalk checks and lexical counterexamples."""
import csv
import json
import sys
from collections import Counter,defaultdict

import build

def inspect_graph(row):
    g=row['graph']
    z,q=g['Z'],g['q']
    assert Counter(map(str,z))==Counter(row['counts'])
    assert len(z)==len(q) and sum(q)==0
    valence={(1,0):1,(6,0):4,(7,0):3,(8,0):2,(16,0):4,(8,-1):1,(8,1):3,(6,-1):3}
    neighbors=defaultdict(dict)
    for i,j,k in g['bonds']:
        assert 1<=i<=len(z) and 1<=j<=len(z) and i!=j and k in (1,2,3)
        assert j not in neighbors[i]
        neighbors[i][j]=neighbors[j][i]=k
    for i,(atom,charge) in enumerate(zip(z,q),1):
        assert sum(neighbors[i].values())==valence[(atom,charge)]
    reached=set()
    pending=[1]
    while pending:
        i=pending.pop()
        if i not in reached:
            reached.add(i)
            pending.extend(neighbors[i])
    assert reached==set(range(1,len(z)+1))
    return neighbors

def carbonyl_signature(row):
    # A graph isomorphism must preserve these neighboring element multisets.
    links=inspect_graph(row)
    z=row['graph']['Z']
    found=[]
    for i,edges in links.items():
        if z[i-1]==6 and any(z[j-1]==8 and k==2 for j,k in edges.items()):
            found.append(sorted(z[j-1] for j in edges))
    return found

def run(path):
    data=build.records(path)
    by_label={r['label']:r for r in data}
    assert len(by_label)==len(data)
    with (build.HERE/'catalog.tsv').open(encoding='utf-8') as f:
        catalog={r['concept']:r for r in csv.DictReader(f,delimiter='\t')}
    starts=0
    with open(path,encoding='utf-8') as f:
        for raw in map(json.loads,f):
            assert (raw['label'] in by_label)==(raw['concept'] in catalog)
            if raw['label'] in by_label:
                starts+=raw['start']
                c=catalog[raw['concept']]
                assert c['url'].startswith('https://')
                assert build.counts(c['composition'])==by_label[raw['label']]['counts']
    for r in data:
        assert r['level'] in ('model','partial')
        assert r['anchors']==['particle','matter']
        assert list(map(int,r['counts']))==sorted(map(int,r['counts']))
        assert all(isinstance(k,str) and 1<=int(k)<=118 and type(n)==int and n>0 for k,n in r['counts'].items())
        assert 'Z = ' in r['formula'] and 'n = ' in r['formula']
        assert ';' not in r['note'] and ':' not in r['note']
        if 'graph' in r:
            inspect_graph(r)
            assert 'G ≅ '+r['condensed'] in r['formula']
        else:
            assert r['level']=='partial'
    a,b=by_label['propanal_s1'],by_label['propanone_s1']
    assert a['level']==b['level']=='model'
    assert a['counts']==b['counts']=={'1':6,'6':3,'8':1}
    assert carbonyl_signature(a)==[[1,6,8]] and carbonyl_signature(b)==[[6,6,8]]
    assert by_label['acetone_s1']['graph']==b['graph']
    assert a['condensed']=='CH₃–CH₂–CH=O' and b['condensed']=='CH₃–C(=O)–CH₃'
    w=by_label['water_s1']
    assert w['counts']=={'1':2,'8':1} and w['condensed']=='H–O–H'
    assert w['level']=='model' and by_label['heavy_water_s1']['level']=='partial'
    for x,y in [('lactose_s1','maltose_s1'),('calcite_s1','aragonite_s1')]:
        assert by_label[x]['counts']==by_label[y]['counts']
        assert by_label[x].get('graph')==by_label[y].get('graph')
        assert by_label[x]['level']==by_label[y]['level']=='partial'
    assert by_label['gypsum_s1']['counts']=={'1':4,'8':6,'16':1,'20':1}
    for malformed in ('C1CC','C(=O','C=','C(C)(C)(C)(C)C','C1C1','[O-]'):
        try:
            build.expand(malformed)
        except ValueError:
            continue
        raise AssertionError(malformed)
    print(len(catalog),'concepts,',len(data),'labels,',starts,'starts,',sum('graph' in r for r in data),'graphs')
    print(dict(Counter(r['level'] for r in data)))

if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Run without optimization to enable assertions')
    run(sys.argv[1])
