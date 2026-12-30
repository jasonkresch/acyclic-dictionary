"""Rebuild the previous graph and export neutral editing batches."""
import json,csv,sys,collections
from pathlib import Path
inp,old,out,work,editor=map(Path,sys.argv[1:6])
out.mkdir(parents=True,exist_ok=True)
def rows(name):
    with name.open() as f:yield from csv.DictReader(f,delimiter='\t',quoting=csv.QUOTE_NONE)
L=[];G=[];K=[];S=[];D=[];V=[];M=[];P=[];U=[]
for line in inp.open():
    l,p,g,k,s,d,v,h,u,m,t,y=json.loads(line)
    L.append(l);P.append(p);G.append(g);K.append(k);S.append(s);D.append(d);V.append(v);M.append(m);U.append(y)
ix={l:i for i,l in enumerate(L)};ids=range(len(L))
def join(ds):return ' '.join(L[j] for j in ds)
for r in rows(old/'changes.tsv'):
    i=ix[r['sense']];assert S[i]==r['original'] and join(D[i])==r['before']
    S[i]=r['reading'];D[i]=[ix[x] for x in r['after'].split()]
    if D[i]:V[i]=D[i]
    K[i]='word' if D[i] else 'base'
base=[i for i in ids if K[i]=='base']
assert len(base)==1233
rev=[[] for _ in ids];b={i:1<<k for k,i in enumerate(base)};B=[b.get(i,0) for i in ids]
for i in ids:
    for j in D[i]:rev[j].append(i)
H=[0]*len(L);deg=list(map(len,D));q=[i for i in ids if not D[i]]
for j in q:
    for i in rev[j]:
        B[i]|=B[j];H[i]=max(H[i],H[j]+1);deg[i]-=1
        if not deg[i]:q.append(i)
assert len(q)==206941 and max(H)==445 and sum(map(len,D))==1135934
with (out/'words.tsv').open('w') as w,(out/'links.tsv').open('w') as f,work.open('w') as h:
    for i in ids:
        print(L[i],P[i],G[i],K[i],S[i],H[i],len(rev[i]),M[i],sep='\t',file=w)
        print(L[i],join(D[i]),join(V[i]),sep='\t',file=f)
        print(json.dumps([L[i],P[i],G[i],K[i],S[i],D[i],V[i],H[i],len(rev[i]),M[i],[],U[i]],ensure_ascii=False,separators=(',',':')),file=h)
draft={}
for path in sorted((editor/'drafts').glob('*.tsv')):
    for no,line in enumerate(path.read_text().splitlines(),1):
        l,t,v,r,k=line.split('\t');draft[path.stem+'/'+str(no)]=(t,v,r)
skip=dict(l.split('\t',1) for l in (editor/'exclude.tsv').read_text().splitlines())
batches={'forms':[],'common':[],'terms':[]}
for r in rows(old/'audit.tsv'):
    if r['result']=='derived':continue
    i=ix[r['sense']];assert i in b
    tag=r['proposal_status'].split(':')[0]
    t,v,why=draft.get(tag,('','','Earlier substitution'))
    batch={'verbs':'forms','nouns':'common','mods':'terms'}.get(tag.split('/')[0])
    if not batch:batch='forms' if P[i]!='noun' else 'terms'
    batches[batch].append((L[i],P[i],len(rev[i]),S[i],join(V[i]),join(j for j in V[i] if B[j]&b[i]),t,v,skip.get(tag,why),r['return_if_restored_or_retried']))
for name,ll in batches.items():
    dr=out/name;dr.mkdir(exist_ok=True)
    with (dr/'assigned.tsv').open('w') as f:
        for k,r in enumerate(sorted(ll,key=lambda a:(-a[2],a[0])),1):print(k,*r,sep='\t',file=f)
    print(name,len(ll))
