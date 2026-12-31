"""Replay the pinned export, adding presentation-only data in a sidecar."""
import gzip
import hashlib
from pathlib import Path
import shutil
import subprocess
import sys

G = Path(__file__).resolve().parents[1]
scratch = Path(sys.argv[1]).resolve()
scratch.mkdir(exist_ok=True, parents=True)
src = (G/'extract.cjs').read_text(encoding='utf8')
marker = " const file=fs.openSync(path.join(work,'reader.jsonl'),'w');"
assert src.count(marker)==1
src = src.replace(marker, """ const titles=D.map(d=>d.n), illustrationsByRecord={}, notation={};
 for(let i=0;i<D.length;i++){
    const [,e]=def(i), f=rRead(i);
    if(e)illustrationsByRecord[D[i].c]=e;
    if(f)notation[D[i].l]=[f.formula,f.note];
 }
 fs.writeFileSync(path.join(work,'display.json'), JSON.stringify({titles,illustrationsByRecord,notation}));
""" + marker)
script = scratch/'display.cjs'
script.write_text(src, encoding='utf8')
subprocess.run(['node','--max-old-space-size=4096',str(script),
                str(G.parent/'dictionary/Acyclic-Dictionary-Shared.html'),str(scratch)],check=True)
with gzip.open(G/'results/occurrences.tsv.gz','rb') as source, (scratch/'occurrences.tsv').open('wb') as dest:
    shutil.copyfileobj(source,dest)
for name,sha in [('reader.jsonl','808a61b543b8acb8cc63eae949181592f643dfdc44febdaf249936eacd239601'),
                 ('occurrences.tsv','c7c4b7e684b737762d085da90d62efc0904afa29ef626126da07a4203603369f')]:
    assert hashlib.sha256((scratch/name).read_bytes()).hexdigest()==sha
