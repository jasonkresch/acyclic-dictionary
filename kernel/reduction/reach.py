"""Propagate distinct ancestors and count the columns of a bit matrix, without a path multiplicity bias."""
from collections import deque
def footprints(order,edge,base):
    values=[0]*len(order)
    ranks=[-1]*len(order)
    for k,i in enumerate(order):
        assert ranks[i]==-1
        b=base.get(i,0)
        for j in edge[i]:
            assert 0<=ranks[j]<k
            b|=values[j]
        values[i]=b
        ranks[i]=k
    return values

def totals(values,width):
    # Binary counters for all columns at once.
    counters=[0]*(len(values).bit_length()+1)
    for v in values:
        k=0
        while v:
            counters[k],v=counters[k]^v,counters[k]&v
            k+=1
    return [sum((v>>i&1)<<k for k,v in enumerate(counters)) for i in range(width)]

def include(refs,masks):
    v=0
    for j in refs:v|=masks[j]
    return v

def path_to(i,adj,masks,bit,start):
    # Breadth first, confined to the reverse cone of the returning label.
    prior={}
    q=deque()
    for j in start:
        if j==i:return [i,i]
        if masks[j]&bit:prior[j]=i;q.append(j)
    while q:
        u=q.popleft()
        for v in adj[u]:
            if v==i:
                seen=[i,u]
                while seen[-1]!=i:seen.append(prior[seen[-1]])
                return seen[::-1]
            if masks[v]&bit and v not in prior:prior[v]=u;q.append(v)
    return []
