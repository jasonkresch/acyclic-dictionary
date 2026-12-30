"""Validate joins, source crosswalks, formula text and semantic witnesses."""
import csv
import hashlib
import json
import re
import sys
from collections import Counter, defaultdict
from fractions import Fraction

import build

def validate(path):
    rows = build.records(path)
    entries = {r['label']:r for r in rows}
    rules = build.rules()
    assert len(rows)==len(entries)
    assert list(entries)==sorted(entries)
    starts = 0
    atoms = defaultdict(set)
    observed = set()
    seen_atomic = set()
    concept_count=Counter()
    with open(path,encoding='utf-8') as stream:
        for r in map(json.loads,stream):
            c=r['concept']
            if re.fullmatch(r'atomic number [0-9]+',r['spelling']):
                seen_atomic.add(c)
            if c not in rules:
                assert r['label'] not in entries
                continue
            row=entries[r['label']]
            observed.add(r['label'])
            assert row==dict(label=r['label'],**rules[c])
            starts+=int(r['start'])
            concept_count[c]+=1
            if 'Z' in row:
                atoms[c].add(r['spelling'])
    assert seen_atomic==atoms.keys()
    assert observed==entries.keys()
    for r in rows:
        assert r['formula'] and r['note'] and r['family']
        assert r['level'] in build.LEVELS.values()
        assert set(r['modules']) and set(r['modules'])<=set(build.MODULES.values())
        assert set(r['anchors'])<={'particle'}
        if r['level']=='model':
            assert r['anchors']==['particle']
        if r['level'] in {'derived','primitive'}:
            assert not r['anchors']
        assert ';' not in r['note'] and ':' not in r['note']
    with (build.HERE/'elements.tsv').open(encoding='utf-8') as f:
        table=list(csv.DictReader(f,delimiter='\t'))
    assert [int(r['Z']) for r in table]==list(range(1,119))
    assert len(set(r['symbol'] for r in table))==len(set(r['name'] for r in table))==118
    triples=''.join('\t'.join((r['Z'],r['symbol'],r['name']))+'\n' for r in table)
    assert hashlib.sha256(triples.encode()).hexdigest()=='33d024da02d68ad798a2cdce7b0880e43ae8762f466e8c6a505b152f5081bc8a'
    for i,r in enumerate(table,1):
        c=r['concept']
        if i>116:
            assert c=='' and r['match']=='none'
            continue
        assert rules[c]['Z']==i and type(rules[c]['Z']) is int
        assert rules[c]['formula']=='{a ∈ A ∣ |P(a)| = '+str(i)+'}'
        assert 'atomic number '+str(i) in atoms[c]
        if i<=111:
            assert {r['name'],r['symbol']}<=atoms[c]
        else:
            old=['ununbium','ununtrium','ununquadium','ununpentium','ununhexium'][i-112]
            short=['Uub','Uut','Uuq','Uup','Uuh'][i-112]
            assert {old,short}<=atoms[c]
    assert rules['n13752172']['formula']=='10^12'
    assert rules['n13751829']['formula']=='10^9'
    assert ' = 3' in rules['n13847124']['formula']
    assert '3/4' in rules['n13737700']['formula']
    assert ' = r}' in rules['n13898899']['formula']
    assert ' ≤ r}' in rules['n13899200']['formula']
    assert '0 < h < 1' in rules['n13917457']['formula']
    print(len(rows),'labels,',len(concept_count),'concepts,',starts,'starts')
    print('Levels',dict(Counter(r['level'] for r in rows)))
    print(len(atoms),'element concepts,',sum(map(len,atoms.values())),'element labels')

def witnesses():
    def function(graph,A,B):
        return all(x in A and y in B for x,y in graph) and all(
            len({y for z,y in graph if z==x})==1 for x in A)
    assert function(set(),set(),{1})
    assert function({(0,1)},{0},{1,2})
    assert not function({(0,1),(0,2)},{0},{1,2})
    assert not function({(0,1)},{0,2},{1})
    def classify(truth_pairs):
        return (all(p!=q for p,q in truth_pairs),
                (1,1) not in truth_pairs and (0,0) in truth_pairs)
    assert classify({(0,1),(1,0)})==(True,False)
    assert classify({(0,1),(1,0),(0,0)})==(False,True)
    assert classify({(1,1),(0,0)})==(False,False)
    assert sum([1,1,0])%2 == sum([0,0,0])%2
    assert (-3-7)%2==0 and (-3-6)%2!=0
    assert {y for y in range(-9,10) if y*y==9}=={-3,3}
    assert Fraction(-6,5)-(-2)==Fraction(4,5)
    def inside(base,h,t):
        return 0<=t<=h and 0<h<1 and abs(base)<=(1-t)
    assert inside(0.5,0.5,0.5) and not inside(0.51,0.5,0.5)
    assert not inside(0,0.5,1)
    def unit_sphere(point,solid):
        squared=sum(x*x for x in point)
        return squared<=1 if solid else squared==1
    assert not unit_sphere((0,0,0),False)
    assert unit_sphere((0,0,0),True)
    assert unit_sphere((0,1,0),False)
    assert not unit_sphere((1,1,1),True)
    def isotope(z,n):
        return frozenset(range(z)),frozenset(range(n))
    assert len(isotope(6,6)[0])==len(isotope(6,8)[0])!=len(isotope(7,7)[0])

if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Run without optimized mode so checks remain enabled')
    validate(sys.argv[1])
    witnesses()
    print('Checks passed')
