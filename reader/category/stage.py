"""Append the new labels after the frozen inventory. Keep its original indices."""
import json, shutil, sys
from pathlib import Path
w=Path(sys.argv[1])
def get(n):return json.loads((w/n).read_text())
log=get('log.json')
assert not log['summary']['unknown']
extra=get('supplement.json')
last=max(json.loads(s)[6] for s in (w/'source.jsonl').open())
shutil.copyfile(w/'readings.jsonl',w/'input.jsonl')
with (w/'input.jsonl').open('a') as f:
    for g,(label,name,text,ds,spans) in enumerate(extra,last+1):
        assert ds and all(0<=i<206941 for i in ds)
        print(json.dumps([label,name,'noun',g,text,ds,False,None,spans,'',0,0],ensure_ascii=False),file=f)
(w/'summary.json').write_text(json.dumps(dict(combined=True,category=True,**log['summary'])))
annotations=get('info.json')['illustrations']
for label,example in json.loads((Path(__file__).parent/'examples.json').read_text()).items():
    assert label not in annotations
    annotations[label]=example
(w/'illustrations.json').write_text(json.dumps(annotations,ensure_ascii=False))
