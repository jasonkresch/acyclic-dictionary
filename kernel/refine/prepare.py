"""Export neutral label files for an isolated editorial handoff."""
from pathlib import Path
import json,sys,collections
out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
L=[];g=[];R=[];pos=[];S=[];E=[];M=[];H=[];users=[];kind=[];T=[];U=[]
with open(sys.argv[1]) as f:
    for line in f:
        l,p,c,k,s,d,v,h,n,m,t,u=json.loads(line)
        L.append(l);g.append(c);R.append(d);pos.append(p);S.append(s);E.append(v);M.append(m);H.append(h);users.append(n);kind.append(k);T.append(t);U.append(u)
B=[0]*len(L);ids=range(len(L));base=[i for i in ids if kind[i]=='base']
assert len(base)==2434
for k,i in enumerate(base): B[i]=1<<k
for i in sorted(ids,key=H.__getitem__):
    for j in R[i]:
        assert H[i]>H[j]
        B[i]|=B[j]
def join(ds):return ' '.join(L[j] for j in ds)
with (out/'words.tsv').open('w') as w,(out/'links.tsv').open('w') as f:
    for i in ids:
        print(L[i],pos[i],g[i],kind[i],S[i],H[i],users[i],M[i],file=w,sep='\t')
        print(L[i],join(R[i]),join(E[i]),file=f,sep='\t')
roots=sorted(base,key=lambda i:(-users[i],L[i]))
with (out/'starts.tsv').open('w') as w:
    for k,i in enumerate(roots):
        print(k+1,L[i],pos[i],users[i],S[i],join(E[i]),join([j for j in E[i] if B[i]&B[j]]),file=w,sep='\t')
print(collections.Counter(pos[i] for i in base))

lines=(out/'starts.tsv').read_text().splitlines()
nouns=[r for r in lines if r.split('\t')[2]=='noun']
other=[r for r in lines if r.split('\t')[2]!='noun']
for batch,items in [('verbs',other+nouns[:155]),('nouns',nouns[155:970]),('mods',nouns[970:])]:
    (out/batch).mkdir(exist_ok=True)
    (out/batch/'assigned.tsv').write_text('\n'.join(items)+'\n')
    print(batch,len(items))
