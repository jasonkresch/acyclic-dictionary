"""Conservative sensitivity check, not a replacement for the registered resolution requirement.
Read-only on the evaluation side. Run next to evaluate_pilot.py against the same entries.jsonl.
"""
import sys,json,collections
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components
import numpy as np
a=[];heads=0
for line in open(sys.argv[1]):
    r=json.loads(line);a.append((r['id'],r['links']));heads+=r['unresolved']
idx={k:i for i,(k,_) in enumerate(a)}
g=[{idx[k] for k in e} for _,e in a]
u,v=zip(*[(i,j) for i,row in enumerate(g) for j in row])
_,comp=connected_components(csr_matrix((np.ones(len(u),dtype=bool),(u,v)),shape=(len(g),len(g))),directed=True,connection='strong')
sizes=collections.Counter(comp)
cyc={i for i,x in enumerate(comp) if sizes[x]>1 or i in g[i]}
def reach(seed,skip):
    res=set(seed);todo=list(seed)
    for i in todo:
        for j in g[i]:
            if j not in skip and j not in res:res.add(j);todo.append(j)
    return res
union=reach(cyc,set())
rest=set(range(len(g)))-union
sources=rest-set(j for i in rest for j in g[i])
counts=sorted((len(reach([i],union)) for i in sources),reverse=True)
lim=min(len(g),len(union)+sum(counts[:heads]))
merged=json.load(open(sys.argv[2]))['S3']['observed_links']['all']['cyclic_merged']
print(json.dumps({'known_cyclic':len(cyc),'forward_of_any_cycle_including_cycles':len(union),'missing_tokens':heads,'largest_remaining_cones':counts[:heads],'max_cyclic':lim,'min_merged':merged,'min_delta_pp':100*(merged-lim)/len(g)},indent=2))
