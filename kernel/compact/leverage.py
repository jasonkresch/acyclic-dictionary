"""Count the senses shortened by a one-level improvement at any chosen sense.
A sense is affected iff *all* its longest paths pass through the edited node.
Use the dominator tree of the reversed critical-edge DAG with a common source.
"""
def scores(ds,q,h):
    n=len(ds)
    parent=[n]*(n+1);level=[0]*(n+1)
    counts=[1]*(n+1)
    for i in q:
        a=None
        for j in ds[i]:
            if h[j]!=h[i]-1: continue
            if a is None: a=j; continue
            while level[a]>level[j]: a=parent[a]
            while level[j]>level[a]: j=parent[j]
            while a!=j: a,j=parent[a],parent[j]
        if a is not None: parent[i]=a
        level[i]=level[parent[i]]+1
    for i in reversed(q): counts[parent[i]]+=counts[i]
    return [c if h[i] else 0 for i,c in enumerate(counts[:-1])]
if __name__=='__main__':
    # Compare with literal one-step perturbations in DAGs with ties and joins.
    from random import Random
    gen=Random(13)
    for n in range(1,90):
        q=range(n)
        ds=[gen.sample(range(i),gen.randint(0,min(i,6))) for i in q]
        h=[]
        for d in ds: h.append(1+max((h[j] for j in d),default=-1))
        for i,v in enumerate(scores(ds,q,h)):
            z=[]
            for j,d in enumerate(ds):
                z.append(max(0,h[j]-1) if j==i else 1+max((z[k] for k in d),default=-1))
            assert v==sum(t-u for t,u in zip(h,z))
    print('Verified 4,005 one-level perturbations.')
