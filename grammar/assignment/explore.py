"""Build a self-contained concordance of every tagged use."""
from pathlib import Path
from assign import read,HERE,G
import base64, gzip, json, sys

def main(src,out):
    grammar=list(read(G/'senses.tsv'))
    ids={r['id']:i+1 for i,r in enumerate(grammar)}
    senses=[[r[k] for k in ('id','form','reading','definition','example')] for r in grammar]
    forms=list(read(out/'forms.tsv'))
    rec={}
    for line in (src/'reader.jsonl').open():
        name,_,i,t,*_=json.loads(line)
        if i not in rec:rec[i]=[[],t,[]]
        rec[i][0].append(name)
    reasons={}
    tiers=['review','cue','tentative','outside','open','mention','symbol','phrase','missing','other']
    for r in read(out/'assignments.tsv.gz'):
        i,a,b=int(r['record']),int(r['start']),int(r['end'])
        assert rec[i][1][a:b].lower()==r['form']
        code=reasons.setdefault(r['reason'],len(reasons))
        reading=ids.get(r['reading'],0)
        assert (reading>0)==(tiers.index(r['tier'])<3)
        rec[i][2].extend([a,b,reading,tiers.index(r['tier']),code])
    data=dict(senses=[None]+senses,records=[v for v in rec.values() if v[2]],reasons=list(reasons),tiers=tiers,
              notices=json.load((src/'notices.json').open()),forms=[[r['form'],int(r['occurrences'])] for r in forms])
    raw=json.dumps(data,ensure_ascii=False,separators=(',',':')).encode('utf8')
    buf=gzip.compress(raw,compresslevel=6,mtime=0)
    assert gzip.decompress(buf)==raw
    page=(HERE/'usage.html').read_text(encoding='utf8')
    assert page.count('@@DATA@@')==1
    (out/'Usage.html').write_text(page.replace('@@DATA@@',base64.b64encode(buf).decode()),encoding='utf8')
    print(len(rec),len(data['records']),len(buf),'bytes compressed')
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
