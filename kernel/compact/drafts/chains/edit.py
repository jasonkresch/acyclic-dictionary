from graph import *
import re,sys
def convert(x):return re.sub('([a-z_-])([0-9]+)$',r'\1_s\2',x)
def q(names):
 for name in names.split():
  name=convert(name)
  for t in (index[name] if name not in w else [name]):
   print(t.replace('_s','.') if False else t,d[t],w[t][3][:120])
def add(batch):
 for line in batch.strip().splitlines():
  t,g,inputs,why,*fl=line.split('|')
  t=convert(t);inputs=[convert(i) for i in inputs.split()]
  assert w[t][2]=='word' and all(w[i][1]!=w[t][1] and w[i][2]!='other' for i in inputs),line
  yield t,g,' '.join(inputs),why,fl[0] if fl else 'ready'
def run():
 records=list(add(open('draft').read()))
 assert len(set(row[0] for row in records))==len(records)
 for t,g,inputs,why,fl in records:l[t]=inputs.split()
 d.clear()
 for t in l:depth(t)
 print(len(records),max(d.values()),round(sum(d.values())/len(d),2))
 with open('proposals.tsv','w') as f:
  for row in records:print(*row,sep='\t',file=f)
def big(top=80,low=0):
 R=ranks()
 for t in sorted((i for i in w if d[i]>low and w[i][2]=='word'),key=lambda i:-R[i])[:top]:
  print(t,d[t],round(R[t]),w[t][3][:90], ' '.join(sorted(l[t],key=depth,reverse=True)[:4]))
def loop():
 t=max(d,key=d.get)
 terms=[]
 while l[t]:
  terms.append(t)
  t=max(l[t],key=depth)
 print(' '.join(terms))
