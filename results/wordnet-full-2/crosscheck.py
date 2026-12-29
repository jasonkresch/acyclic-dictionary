"""Standalone graph check from an exported reader. Requires Python 3.12, no packages."""
import re,base64,gzip,json,pathlib,collections,sys
p=pathlib.Path(sys.argv[1])
raw=re.search(rb'id="dataset">([^<]+)</script>',p.read_bytes())[1]
obj=json.loads(gzip.decompress(base64.b64decode(raw)))
E,C=obj['entries'],obj['glosses']
labels=[e[0] for e in E];L=[s.rsplit('_s',1)[0] for s in labels]
G={k:set() for k in labels};H={k:set() for k in L}
for i,(label,n,pos,c,*_) in enumerate(E):
 for a,b,refs,*_ in C[c][2]:
  for j in refs:
   G[label].add(labels[j]);H[L[i]].add(L[j])
def cyclic(g):
 seen=set();order=[];rev={i:[] for i in g};res=set()
 for i in g:
  for j in g[i]:rev[j].append(i)
  if i in seen:continue
  todo=[(i,False)]
  while todo:
   u,end=todo.pop()
   if end:order.append(u);continue
   if u in seen:continue
   seen.add(u);todo.append((u,True));todo.extend((j,False) for j in g[u] if j not in seen)
 unseen=set(g)
 for i in reversed(order):
  if i not in unseen:continue
  component=[i];unseen.remove(i)
  for j in component:
   for u in rev[j]:
    if u in unseen:unseen.remove(u);component.append(u)
  if len(component)>1 or i in g[i]:res.update(component)
 return res
cg=cyclic(G);ch=cyclic(H)
print('Graph',len(G),sum(map(len,G.values())),len(cg),'merged',len(H),sum(map(len,H.values())),sum(x in ch for x in L))
q=set();n=0
for row in pathlib.Path(sys.argv[2]).read_text().splitlines()[1:]:
 k,j=row.split('\t');v=j.split()
 assert v[0]==v[-1] and len(v)-1==int(k)
 assert not set(v)&q
 assert all(b in G[a] for a,b in zip(v,v[1:]));q.update(v);n+=1
print('Verified disjoint cycles from HTML',n)
