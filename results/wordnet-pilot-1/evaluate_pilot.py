"""Read-only diagnostics on the frozen 20k pilot. Run only on the evaluation side.
Usage: python evaluate_pilot.py path/to/entries.jsonl new_output_folder
Python 3.12 with scipy and numpy. No optimization or dictionary construction.
"""
import hashlib, json, sys, collections
from pathlib import Path
import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components
src,out=Path(sys.argv[1]),Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
def emit(n,s):
    (out/n).write_text(s,encoding='utf8')
def records():
    for line in src.open(encoding='utf8'):
        r=json.loads(line)
        yield {k:r[k] for k in ('id','label','lemma','definition','pos','start','links','deps','target','complete','unresolved','depth')}
R=list(records());idx={r['id']:i for i,r in enumerate(R)}
allids=set(range(len(R)));gaps={i for i,r in enumerate(R) if r['unresolved']}
T={i for i,r in enumerate(R) if r['target']}
starts=[i for i,r in enumerate(R) if r['start']]
edges=[{idx[k] for k in r['links']} for r in R]
def depends(nodes):
    pred=collections.defaultdict(list)
    for i,lst in enumerate(edges):
        for j in lst:pred[j].append(i)
    marked=set(nodes); todo=list(nodes)
    for j in todo:
        for k in pred[j]:
            if k not in marked:marked.add(k);todo.append(k)
    return marked
def analyze(ids,merge):
    table={}
    keys={i:table.setdefault(R[i]['lemma'] if merge else i,len(table)) for i in sorted(ids)}
    pairs={(keys[i],keys[j]) for i in ids for j in edges[i] if j in ids}
    a,b=zip(*pairs)
    g=csr_matrix((np.ones(len(a),dtype='i1'),(a,b)),shape=(len(table),len(table)))
    count,labels=connected_components(g,directed=True,connection='strong')
    sizes=np.bincount(labels)
    cyc={i for i,k in keys.items() if sizes[labels[k]]>1 or (k,k) in pairs}
    return cyc
def compare(ids):
    x,y=analyze(ids,False),analyze(ids,True)
    assert x<=y
    def score(inventory):
        return dict(n=len(inventory),cyclic_senses=len(x&inventory),cyclic_merged=len(y&inventory),
                    difference_pp=100*len((y-x)&inventory)/len(inventory))
    return {'all':score(ids),'targets':score(ids&T)}
def reach():
    # One bit per target. Accumulate downstream users exactly once in reverse topological order.
    used=[0]*len(R); sizes={}
    rank={i:k for k,i in enumerate(sorted(T))}
    for i in reversed(range(len(R))):
        users=used[i];used[i]=0
        if R[i]['start']: sizes[i]=users.bit_count()
        if i in T:users|=1<<rank[i]
        for key in R[i]['deps']:
            j=idx[key];assert j<i;used[j]|=users
    ordered=sorted(starts,key=lambda j:(-sizes[j],R[j]['id']))
    head='rank\tlabel\tpos\tid\ttargets_reached\tdefinition\n'
    rows=['\t'.join(map(str,[n,R[j]['label'],R[j]['pos'],R[j]['id'],sizes[j],R[j]['definition']]))+'\n' for n,j in enumerate(ordered,1)]
    emit('top-50.tsv',head+''.join(rows[:50]))
    emit('reach.tsv',head+''.join(rows))
    words='not same different if or one many more less part near far inside outside before after now change move cause object interact know feel experience want exist thing property relation'.split()
    emit('shortlist.tsv','spelling\tincluded_senses\tstarting_labels\ttop50_labels\n'+''.join(w+'\t'+str(sum(1 for r in R if r['lemma']==w))+'\t'+' '.join(R[j]['label'] for j in ordered if R[j]['lemma']==w)+'\t'+' '.join(R[j]['label'] for j in ordered[:50] if R[j]['lemma']==w)+'\n' for w in words))
    return dict(starting_spellings=len(set(words)&{R[j]['lemma'] for j in ordered}),top50_spellings=len(set(words)&{R[j]['lemma'] for j in ordered[:50]}),shortlist=len(words))
missing=depends(gaps)
tests={'observed_links':allids,'resolved_rows_only':allids-gaps,'closed_original_subset':allids-missing,'complete_in_order':{i for i,r in enumerate(R) if r['complete']}}
s3={k:compare(v) for k,v in tests.items() if v}
result={'entries_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'direct_gaps':len(gaps),'incomplete_original_closure':len(missing),'S3':s3,'S1_shortlist':reach(),'self_loops':sum(i in e for i,e in enumerate(edges)),'base':len(starts)}
print(json.dumps(result,indent=2))
emit('diagnostics.json',json.dumps(result,indent=2)+'\n')
