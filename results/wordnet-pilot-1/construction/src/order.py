"""Remove indivisible lexical readings from the definition relation to break cycles."""
from collections import Counter,defaultdict
import heapq,math
import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components

def closure(L,links):
    pool=set(L.targets)
    queue=list(L.targets)
    for k in queue:
        for j in links[L.sid[k]]:
            if j not in pool:pool.add(j);queue.append(j)
    return {k:tuple(links[L.sid[k]]) for k in sorted(pool)}

def cyclic(g,keys):
    keys=sorted(keys)
    index={k:i for i,k in enumerate(keys)}
    rows=[];cols=[]
    for k,i in index.items():
        for j in g[k]:
            if j in index:
                rows.append(i);cols.append(index[j])
    if not cols:return []
    a=csr_matrix((np.ones(len(rows),dtype='i1'),(rows,cols)),shape=(len(keys),len(keys)))
    _,labels=connected_components(a,directed=True,connection='strong')
    c=defaultdict(list)
    for k,p in zip(keys,labels):c[p].append(k)
    return [ks for ks in c.values() if len(ks)>1 or ks[0] in g[ks[0]]]

def witness(g,k,cut):
    """Is there a return path when k's definition is restored?"""
    parent={k:None}
    stack=[k]
    while stack:
        u=stack.pop()
        for v in g[u]:
            if v==k:
                w=[k]
                while u is not None:w.append(u);u=parent[u]
                return w[::-1]
            if v not in cut and v not in parent:parent[v]=u;stack.append(v)

def break_cycles(g,open_keys):
    active=set(g)
    rounds=[]; choices=[]; chosen={}
    while active:
        cycles=cyclic(g,active)
        active=set()
        picked=[]
        for comp in cycles:
            s=set(comp)
            outdeg={k:sum(v in s for v in g[k]) for k in comp}
            indeg=Counter(v for k in comp for v in g[k] if v in s)
            score=lambda k:(k in open_keys,k not in g[k],-indeg[k]*outdeg[k],-indeg[k],k)
            batch=sorted(comp,key=score)[:max(1,len(comp)//100)]
            active.update(s.difference(batch))
            for k in batch:
                picked.append(k)
                chosen[k]=dict(round=len(rounds)+1,size=len(comp),indegree=indeg[k],outdegree=outdeg[k],self_loop=k in g[k])
        if not picked:break
        rounds.append([len(cycles),sum(map(len,cycles)),len(picked)])
        choices.extend(picked)
    cut=set(choices)
    for k in reversed(choices):
        if not witness(g,k,cut):cut.remove(k)
    for k in choices:
        chosen[k]['retained']=k in cut
        if k in cut:
            chosen[k]['witness']=witness(g,k,cut)
            assert chosen[k]['witness']
    return cut,rounds,chosen
def linearize(g,cut,open_keys):
    parents=defaultdict(list);pending={};complete={};depth={};path={}
    for k,cs in g.items():
        if k in cut:cs=()
        pending[k]=len(cs)
        for j in cs:parents[j].append(k)
    queue=[(k not in cut,k) for k,n in pending.items() if n==0]
    heapq.heapify(queue)
    order=[]
    while queue:
        _,k=heapq.heappop(queue)
        order.append(k)
        deps=() if k in cut else g[k]
        complete[k]=k not in open_keys and all(complete[j] for j in deps)
        depth[k]=1+max((depth[j] for j in deps),default=-1)
        if not complete[k]:
            path[k]=None if k in open_keys else next(j for j in deps if not complete[j])
        for j in parents[k]:
            pending[j]-=1
            if pending[j]==0:heapq.heappush(queue,(True,j))
    assert len(order)==len(g)
    return order,complete,depth,path
