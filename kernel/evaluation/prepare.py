"""Reproduce the neutral handoff file and compute reach separately for reporting."""
from pathlib import Path
from hashlib import sha256
import json,sys
def prepare(out, reach=True):
    doc=json.loads((out/'projection.json').read_text(encoding='utf8'))
    source=sorted(doc['starts'],key=lambda x:x['id'])
    payload=''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in source).encode()
    assert sha256(payload).hexdigest()=='dbec5f724ff010b3f3c548e3ee0be8416117454c9b75a6e98dfa1378317724ca'
    (out/'starts.jsonl').write_bytes(payload)
    if not reach:return
    # One bit per target. A union counts shared paths exactly once.
    links=doc['deps']
    masks=[0]*len(links)
    direct=[0]*len(links)
    ranks={}
    for i in reversed(range(len(links))):
        k,neighbors=links[i]
        m=masks[i]
        masks[i]=0
        if k:
            assert not neighbors
            ranks[k]=[m.bit_count(),direct[i]]
        if neighbors:
            m|=1<<i
            for j in neighbors:
                assert j<i
                masks[j]|=m
                direct[j]+=1
    assert set(ranks)=={r['id'] for r in source}
    assert max(n for n,d in ranks.values())==199289
    (out/'reach.json').write_text(json.dumps(ranks,sort_keys=True)+'\n')
if __name__=='__main__':prepare(Path(sys.argv[1]),'--input-only' not in sys.argv)
