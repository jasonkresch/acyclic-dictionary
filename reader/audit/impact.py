"""Evaluate the frozen reader. No word inputs or senses are changed."""
import json
from collections import Counter, defaultdict
from pathlib import Path
from sys import argv

work = Path(argv[1])
data = json.loads((work/'inventory.json').read_text())
graph = json.loads((work/'graph.json').read_text())
names = {i:l for i,l,*_ in graph}
reached = {l:n for i,l,ds,k,n,g in graph}
groups = {l:g for i,l,ds,k,n,g in graph}
reverse = defaultdict(list)
needs = {}
terminals = [l for l,p,t,*_ in data['starts'] + data['zero']]
# At each node propagate the union of terminal sets. A path can visit any
# number of aliases, so neither summing reach nor summing parents is valid.
bits = {l:1<<i for i,l in enumerate(terminals)}
for i,l,ds,k,reach,group in graph:
    assert (k==-1)==bool(ds)
    assert (k in (0,2))==(l in bits)
    mask = bits.get(l,0)
    for j in ds:
        mask |= needs[j]
        reverse[names[j]].append(l)
    needs[i] = mask
assert len(needs)==len(graph)==len(names)==206941
assert len(set(terminals))==531
assert [sum(1 for i,l,ds,k,n,g in graph if k==key) for key in (0,1,2)]==[500,52,31]
dist = Counter(needs.values())
english = (1<<500)-1
grammar = ((1<<531)-1)^english
# The highest required English rank is a sufficient statistic for all prefixes.
def curve(withheld):
    bins = [0]*501
    for mask,count in dist.items():
        if not (mask & withheld):
            bins[(mask & english).bit_length()] += count
    for i in range(1,501):
        bins[i]+=bins[i-1]
    return bins

baseline = curve(0)
assert baseline==data['coverage']
experiments = {'published':baseline,'no_grammar_terminals':curve(grammar)}
top = sorted(terminals[500:],key=lambda l:(-reached[l],l))
for count in (1,2,3,4,5):
    remaining = grammar ^ sum(bits[l] for l in top[:count])
    experiments[f'top_{count}_only']=curve(remaining)
for l in terminals[500:]:
    experiments['without_'+l]=curve(bits[l])
    assert baseline[-1]-experiments['without_'+l][-1]==1+reached[l]
# Count unique downstream labels for every English start in one pass over
# Python bitsets transposed by membership. Compare to the release counts.
for l in terminals[:500]:
    bit=bits[l]
    assert sum(n for m,n in dist.items() if m&bit)==reached[l]+1
term_info = {l:dict(direct=len(reverse[l]),group=groups[l],
                   top=sorted(reverse[l],key=lambda x:(-reached[x],x))[:3],
                   reach=reached[l]) for l in terminals}
summary = {k:[v[n] for n in (0,100,200,300,400,500)] for k,v in experiments.items()}
(work/'impact.json').write_text(json.dumps(dict(terms=term_info,summary=summary,curves=experiments)))
for name in list(summary)[:7]+['without_'+l for l in ('personally_s1','alone_s6','first_s13')]:
    print(name, summary[name])
print('Unique groups',len(set(groups[l] for l in terminals[:500])),len(set(groups[l] for l in terminals[500:])))
print('Unique masks',len(dist))
