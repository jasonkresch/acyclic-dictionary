"""Materialize the two headerless TSVs used for the editorial handoff."""
from pathlib import Path
import sys,json
out=Path(sys.argv[2])
out.mkdir(exist_ok=True,parents=True)
with open(sys.argv[1]) as f, (out/'words.tsv').open('w') as w:
    labels=[]; edges=[]
    for line in f:
        l,_,p,g,s,k,d,v,_,m,*rest=json.loads(line)
        labels.append(l)
        edges.append((d,v))
        print(l,p,g,k,s,m,sep='\t',file=w)
with (out/'links.tsv').open('w') as f:
    for l,(d,v) in zip(labels,edges):
        print(l,*(' '.join(labels[i] for i in ds) for ds in (d,v)),sep='\t',file=f)
