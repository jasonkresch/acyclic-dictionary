from pathlib import Path
from words import d,links,ends
from collections import Counter
from graphlib import TopologicalSorter
rows=[]
targets=set()
for i,raw in enumerate(Path('draft.txt').read_text().splitlines(),1):
    fields=raw.split('|')
    if len(fields)==4:
        fields.append('ready')
    name,gloss,inputs,why,status=fields
    assert all(fields) and '\t' not in raw and name not in targets and d[name][2]=='base',(i,raw)
    targets.add(name)
    assert status in ('ready','review')
    ins=inputs.split()
    assert len(ins)>=2 and len(set(ins))==len(ins)
    for x in ins:
        assert d[x][2]!='other' and d[x][1]!=d[name][1] and d[name][1] not in ends(x),(name,x)
    rows.append(fields)
chosen={}
for name,_,labels,why,status in rows:
    if status=='ready':
        deps={k for x in labels.split() for k in ends(x)}
        key=d[name][1]
        assert key not in chosen or chosen[key]==deps
        chosen[key]=deps
tuple(TopologicalSorter(chosen).static_order())
print(len(rows),'rows',len({d[name][1] for name in targets}),'concepts',Counter(r[-1] for r in rows),len(chosen),'ready concepts')
Path('proposals.tsv').write_text(''.join('\t'.join(r)+'\n' for r in rows))
