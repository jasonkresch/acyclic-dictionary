"""Export the displayed entries and their original reach order."""
import json,sys
from pathlib import Path
w=Path(sys.argv[1])
info=json.loads((w/'info.json').read_text())
labels=[]
with (w/'source.jsonl').open('w') as out:
    for line in (w/'live.jsonl').open():
        l,name,pos,g,t,d,s,f,p,ex,h,r=json.loads(line)
        labels.append(l)
        print(json.dumps([l,t,d,h,s,r,g,p],ensure_ascii=False,separators=(',',':')),file=out)
starts=[labels[i] for i,_,_,k in info['coverage']['terms'] if not k]
assert len(starts)==500 and len(labels)==206941
(w/'subjects.txt').write_text(''.join(l+'\n' for l in starts))
