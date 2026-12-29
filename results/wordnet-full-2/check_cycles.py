"""Check producer-supplied cycle witnesses and count a disjoint subfamily, for a *fixed* graph.
No definition, ordering or starting set is chosen here. This lower bound does not apply
after the use of other readings or free explanatory conventions.
"""
from pathlib import Path
import json,sys
p=Path(sys.argv[1]);out=Path(sys.argv[2]);out.mkdir(exist_ok=True,parents=True)
def rows(f):
    with (p/f).open(encoding='utf8') as stream:
        for line in stream:yield json.loads(line)
keys={};prev={};starts=set();links={};labels={}
for r in rows('entries.jsonl'):
    i=r['id'];keys[r['key']]=i;links[i]=set(r['links']);labels[i]=r['label']
    if r['start'] or r['role']=='blocked':starts.add(i)
    assert all(j in prev for j in r['deps'])
    prev[i]=r['order']
witness={}
for rec in rows('decisions.jsonl'):
    if not rec.get('retained'):continue
    i=rec['id'];seq=[keys[v] for v in rec['witness']]
    assert seq[0]==i==seq[-1] and len(seq)>=2 and i in starts
    assert set(seq[1:-1]).isdisjoint(starts)
    assert all(v in links[u] for u,v in zip(seq,seq[1:]))
    witness[i]=seq
assert witness.keys()==starts
taken=set();paths=[]
for k,v in sorted(witness.items(),key=lambda kv:(len(kv[1]),kv[0])):
    if taken.isdisjoint(v):
        taken.update(v);paths.append(v)
self_refs=sum(1 for i,row in links.items() if i in row)
assert self_refs<=len(paths)<=len(starts)
evidence={'stage':p.name,'frozen_graph_only':True,'verified_cycles':len(witness),'self_loops':self_refs,
          'disjoint_cycles_lower_bound':len(paths),'recorded_order_cuts_including_blocked':len(starts)}
(out/(p.name+'-cycle-bounds.json')).write_text(json.dumps(evidence,indent=2)+'\n')
with (out/(p.name+'-disjoint.tsv')).open('w') as stream:
    stream.write('edge_count\twitness_path\n')
    for v in paths:stream.write(str(len(v)-1)+'\t'+' '.join(labels[i] for i in v)+'\n')
print(evidence)
