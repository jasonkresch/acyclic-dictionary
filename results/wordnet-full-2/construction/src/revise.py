"""Split five slash forms into their attested components. Repair one alignment."""
import msgpack,sys
from pathlib import Path
from lexicon import oid
split={
  'bits/second':('bit%1:23:00::','second%1:28:00::'),
  'joules/second':('joule%1:23:00::','second%1:28:00::'),
  'transmitter/receiver':('transmitter%1:06:00::','receiver%1:06:00::'),
  'playback/recorder':('playback%1:06:00::','recorder%1:06:01::'),
  'radio/tv':('radio%1:10:00::','tv%1:10:00::')}
correct={'chiefly':('RB','chiefly%4:02:00::'),'southern':('JJ','southern%3:00:02::')}
def revise(sid,r):
    tokens=[]
    for t in r['tokens']:
        raw=t['text'];lower=raw.lower()
        if t['method']=='unresolved' and lower in split:
            x,y=split[lower];a=t['a'];b=t['b'];c=a+raw.index('/')
            tokens.extend([dict(a=a,b=c,text=raw[:c-a],pos='NNS' if lower in ('bits/second','joules/second') else 'NN',refs=[oid(x)],method='inferred',rule='slash',before_repair=t),
                dict(a=c,b=c+1,text='/',pos='SYM',refs=[],method='grammar',rule='slash',grammar='g.slash.'+('per' if y.startswith('second%') else 'coordination')),
                dict(a=c+1,b=b,text=raw[c-a+1:],pos='NN',refs=[oid(y)],method='inferred',rule='slash',source=t.get('source'))])
        elif sid=='n07688757' and lower in correct and t['method']=='unresolved':
            pos,k=correct[lower]
            tokens.append(dict(a=t['a'],b=t['b'],text=raw,pos=pos,refs=[oid(k)],method='inferred',rule='region',before_repair=t))
        else:tokens.append(t)
    r['tokens']=tokens
    r['unresolved']=sum(t['method']=='unresolved' or bool(t.get('open')) for t in tokens)
    r['links']=list(dict.fromkeys(k for t in tokens for k in t['refs']))
def main(cache):
    ids={oid(row.split()[0]):row.split()[0] for row in (cache/'index.sense').read_text().splitlines()}
    with (cache/'edge.bin').open('rb') as f:links,gaps=msgpack.unpack(f)
    with (cache/'records.bin').open('rb') as f,(cache/'new.bin').open('wb') as dest:
        for sid,r in msgpack.Unpacker(f,raw=False):
            if r['unresolved']:
                revise(sid,r);links[sid]=[ids[v] for v in r['links']];gaps[sid]=r['unresolved']
            dest.write(msgpack.packb((sid,r),use_bin_type=True))
    (cache/'new.bin').replace(cache/'records.bin')
    with (cache/'edge.bin').open('wb') as f:msgpack.pack((links,gaps),f)
if __name__=='__main__':main(Path(sys.argv[1]))
