"""Isolate one illustration link. The selected edition remains unchanged."""
from pathlib import Path
import sys,csv,gzip
folder=Path(sys.argv[1])
d={}
with gzip.open(folder/'order.tsv.gz','rt') as f:
    for r in csv.DictReader(f,delimiter='\t',quoting=csv.QUOTE_NONE):
        d[r['sense']]=r['inputs'].split()
def descendants(target,skip):
    paths={target:None}
    for i,refs in d.items():
        for j in refs:
            if (i,j)!=skip and j in paths:
                paths[i]=j
                break
    return paths
def trace(v,label):
    parts=[]
    while label:
        parts.append(label);label=v[label]
    return ' '.join(parts)
edge=('unpaired_s1','sock_s1')
assert edge[1] in d[edge[0]] and len(d[edge[0]])>1
with (folder/'example.tsv').open('w') as f:
    print('start','downstream_before','downstream_after','difference','sole_edge_ignored','test_label','prior_path','still_reaches',sep='\t',file=f)
    for label in ('hosiery_s1','sock_s1'):
        first=descendants(label,None)
        second=descendants(label,edge)
        assert second.keys()<=first.keys()
        for probe in ['gamete_s1','flower_s2','herb_s1']:
            print(label,len(first)-1,len(second)-1,len(first)-len(second),' '.join(edge),probe,trace(first,probe),int(probe in second),sep='\t',file=f)
