"""Check the archived claims using threshold propagation, separately from the bitset calculation."""
import csv
import json
from itertools import accumulate, permutations
from pathlib import Path
from sys import argv
from literals import literal

work,out=map(Path,argv[1:])
graph=json.loads((work/'graph.json').read_text())
inventory=json.loads((work/'inventory.json').read_text())
rank={r[0]:i+1 for i,r in enumerate(inventory['starts'])}
priority=sorted((r[0] for r in inventory['zero']),
                key=lambda l:(-next(r[3] for r in inventory['zero'] if r[0]==l),l))
with (out/'sensitivity.tsv').open() as stream:
    columns=list(zip(*csv.reader(stream,delimiter='\t')))
assert len(columns)==39 and list(map(int,columns[0][1:]))==list(range(501))
for name,*values in columns[1:]:
    if name=='published':
        allowed=set(priority)
    elif name=='no_grammar_terminals':
        allowed=set()
    elif name.startswith('top_'):
        allowed=set(priority[:int(name.split('_')[1])])
    else:
        allowed=set(priority)-{name.removeprefix('without_')}
        assert len(allowed)==30
    first=[-1]*len(graph)
    hist=[0]*502
    for i,l,parents,k,*_ in graph:
        if k==0: need=rank[l]
        elif k==1: need=0
        elif k==2: need=0 if l in allowed else 501
        else:
            need=max(first[j] for j in parents)
            assert need>=0
        first[i]=need
        hist[need]+=1
    assert list(accumulate(hist[:-1]))==list(map(int,values)),name
print('Matched 38 scenarios at 501 English prefix sizes')
for s,f in [('007','notation'),('9/11','notation'),('140/90','conditional'),('4th','conditional'),('1/60th','literal')]:
    assert literal(s)[0]==f
assert literal('0.3%')[2].endswith('3/1000')
assert literal('10^-3')[2].endswith('1/1000')
assert literal('1,000,000')[2].endswith('10⁶')
assert literal('750,00') is None
# Finite examples of the relations suggested for the five distinct glosses.
# They check logical behavior under the given reading, not the semantic judgment.
for n in range(7):
    for order in permutations(range(n)):
        index={x:j for j,x in enumerate(order)}
        least=[x for x in order if all(index[x]<index[y] for y in order if x!=y)]
        previous={(x,y) for x in order for y in order if index[x]<index[y] and
                  not any(index[x]<index[z]<index[y] for z in order)}
        assert previous==set(zip(order,order[1:]))
        assert least==list(order[:1])
for m in range(256):
    assert len({i for i in range(8) if (m>>i)&1})==m.bit_count()
for n,expected in [(10,100),(12,144)]:
    assert len({(i,j) for i in range(n) for j in range(n)})==expected
print('Cardinality, products, order, and syntax examples passed')
