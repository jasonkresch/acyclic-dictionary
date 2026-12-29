"""Verify ID preservation and record individual additions and removals."""
import sys,hashlib,json
from pathlib import Path
root=Path(sys.argv[1]);ex=root/'experiments'
def load(p):return json.loads(p.read_text())
b=root/'baseline';r=root/'revised'
assert (b/'registry.tsv').read_bytes()==(r/'registry.tsv').read_bytes()
fields=''.join('\t'.join(row.split('\t')[:6])+'\n' for row in (b/'registry.tsv').read_text().splitlines())
identity=hashlib.sha256(fields.encode()).hexdigest()
assert identity=='191851024c72f072719686a5c97d911b9689f443b4b65fbdd5ba7f77551b79e1'
def starts(d):return {line.split('\t')[1]:line.split('\t')[2] for line in (d/'starts.tsv').read_text().splitlines()[1:]}
old=starts(b);new=starts(r)
assert len(new)==load(r/'stats.json')['starts']
with (ex/'start_changes.tsv').open('w') as f:
    print('id\tlabel\tstatus',file=f)
    for i in sorted(old.keys()|new.keys()):
        print(i,old.get(i,new.get(i)),'kept' if i in old and i in new else 'removed' if i in old else 'added',sep='\t',file=f)
result=dict(identical_registry=True,identity_columns_sha256=identity,old_starts=len(old),new_starts=len(new),
    kept=len(old.keys()&new.keys()),added=len(new.keys()-old.keys()),removed=len(old.keys()-new.keys()),net_reduction=len(old)-len(new))
(ex/'comparison.json').write_text(json.dumps(result,indent=2)+'\n')
print(result)
