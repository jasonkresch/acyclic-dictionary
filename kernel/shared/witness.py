"""Trace the minimum replacement sets and the organism reading in the selected graph."""
import collections,sys,csv,gzip,json
from pathlib import Path
source,folder=map(Path,sys.argv[1:3])
text={};kind={}
for line in source.open():
    l,_,_,k,s,*_=json.loads(line)
    text[l]=s;kind[l]=k
def records(file):
    return csv.DictReader((folder/file).open(),delimiter='\t',quoting=csv.QUOTE_NONE)
for r in records('changes.tsv'):text[r['sense']]=r['reading']
with gzip.open(folder/'order.tsv.gz','rt') as f:
    d={r['sense']:r['inputs'].split() for r in csv.DictReader(f,delimiter='\t',quoting=csv.QUOTE_NONE)}
def path(a,b):
    q=collections.deque([(a,)])
    seen={a}
    while q:
        p=q.popleft()
        if p[-1]==b:return p
        for j in d[p[-1]]:
            if j not in seen:q.append(p+(j,));seen.add(j)
    return ()
with (folder/'shared-paths.tsv').open('w') as f:
    print('new_start','old_start','distance','selected_path','active_gloss',file=f,sep='\t')
    for r in records('payments.tsv'):
        for i in r['old_starts_restored'].split():
            p=path(i,r['new_start'])
            # In a joint solution a substitute can sometimes enable a different
            # reading of the target without itself using the withdrawn input.
            print(r['new_start'],i,len(p)-1 if p else '-', ' '.join(p),text[i],file=f,sep='\t')
            print(i,' '.join(p))
with (folder/'organism-paths.tsv').open('w') as f:
    print('input','depth','reading','direct_prerequisites',file=f,sep='\t')
    h={}
    for i in d:
        h[i]=max((h[j]+1 for j in d[i]),default=0)
    for i in ['organism_s1',*d['organism_s1'],*d['alive_s1']]:
        print(i,h[i],text[i],' '.join(d[i]),file=f,sep='\t')
        print(i,h[i],text[i][:75])

