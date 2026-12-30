"""Optional cross-check against the WordNet 3.1 taxonomy. Exact gloss + lemma match only."""
import re,sys
from pathlib import Path
from collections import defaultdict
from functools import lru_cache
folder=Path(sys.argv[1]); neutral=Path(sys.argv[2]); target=Path(sys.argv[3])
def normalize(s):return " ".join(s.lower().split())
bykey=defaultdict(set)
parent=defaultdict(set)
for part in ['noun','verb']:
    for line in (folder/('db.'+part)).read_text().splitlines():
        if not line[:1].isdigit():continue
        a,gl=line.split(' | ',1)
        t=a.split(); v=part[0]+t[0]
        w=int(t[3],16); k=4+2*w
        for lemma in t[4:k:2]:
            bykey[part,lemma.lower(),normalize(gl.split('; "')[0])].add(v)
        for j in range(k+1,k+1+4*int(t[k]),4):
            if t[j]=='@':parent[v].add(t[j+2]+t[j+1])
@lru_cache(None)
def ancestors(v):
    return frozenset(parent[v]).union(*(ancestors(u) for u in parent[v]))
desc=defaultdict(int)
for v in list(parent):
    for u in ancestors(v):desc[u]+=1
matches={}
for line in (neutral/'words.tsv').read_text().splitlines():
    label,part,c,kind,s,*_=line.split('\t')
    keys=bykey.get((part,label.rsplit('_s',1)[0],normalize(s)),set())
    if len(keys)==1:matches[label]=next(iter(keys))
print('Unambiguous crosswalk',len(matches))
# This file is sufficient for reproducing the direction test without fetching a second WordNet.
with target.open('w') as f:
    for label,v in matches.items():
        print(label,v,desc[v],' '.join(sorted(ancestors(v))),sep='\t',file=f)

