from collections import defaultdict,Counter
w={}
l={}
r=defaultdict(list)
d={}
index=defaultdict(list)
for row in open('../words.tsv'):
 t,p,c,s,g,n=row.rstrip('\n').split('\t')
 w[t]=p,c,s,g
 index[t.rsplit('_',1)[0]].append(t)
for row in open('../links.tsv'):
 t,inputs,orig=row.rstrip('\n').split('\t')
 l[t]=inputs.split()
 for i in l[t]:r[i].append(t)
def depth(t):
 if t not in d: d[t]=max([depth(i)+1 for i in l[t]],default=0)
 return d[t]
for t in l:depth(t)
def show(*names):
 for name in names:
  for t in (index[name] if name not in w else [name]):
   print(t,d[t],w[t][2],w[t][3])
def path(t):
 while l[t]:
  print(t,d[t],len(r[t]),w[t][2],w[t][3],sorted([(d[i],i) for i in l[t]],reverse=True)[:4])
  t=max(l[t],key=depth)
def ranks():
 R={t:1 for t in w}
 for t in sorted(d,key=d.get,reverse=True):
  sel=[q for q in l[t] if d[q]==d[t]-1]
  for i in sel:R[i]+=R[t]/len(sel)
 return R
if __name__=='__main__':
 print(Counter(i[2] for i in w.values()), max(d.values()),Counter(d.values()).most_common(10))
 path(max(d,key=d.get))
