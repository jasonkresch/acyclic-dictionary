"""Lossless column encoding of the reader dataset for the single-file GitHub edition.
Usage: python compact.py STANDARD_OFFLINE_HTML PUBLIC_HTML. No dictionary choices.
"""
import json,base64,re,gzip,sys,struct
from pathlib import Path
def pack(data):
    E=data['entries'];D=data['glosses']
    meta={k:data[k] for k in ('changes','prior','witnesses')}
    columns=[]
    def add(x):columns.append(bytes(x))
    def obj(x):add(json.dumps(x,separators=(',',':'),ensure_ascii=False).encode())
    def packed(it):
        b=bytearray()
        for v in it:
            assert v>=0
            while v>=128:b.append((v&127)|128);v>>=7
            b.append(v)
        add(b)
    def first(col):
        m=0
        for r in E:
            x=r[col]
            if x==m:m+=1;yield 0
            else:assert x<m;yield x+1
    obj(meta)
    obj([r[1] for r in E])
    for r in E:
        assert r[0].rsplit('_s',1)[0]==r[1].lower().replace(' ','_')
        assert r[8]==1 and r[2]<8
    packed(int(r[0].rsplit('_s',1)[1]) for r in E)
    packed(first(3));packed(first(9))
    add(r[2]+8*r[4]+16*r[6] for r in E)
    packed(r[5] for r in E)
    add(b''.join(bytes.fromhex(r[7]) for r in E))
    obj(data['concepts'])
    obj([r[:2] for r in D])
    packed(len(d[2]) for d in D)
    def tokens():
        for d in D:yield from d[2]
    def gaps():
        for d in D:
            p=0
            for t in d[2]:
                gap=t[0]-p
                yield 2*gap if gap>=0 else -2*gap-1
                p=t[1]
    packed(gaps())
    packed(t[1]-t[0] for t in tokens())
    packed(t[3]+16*(len(t)>4)+32*len(t[2]) for t in tokens())
    packed(j for t in tokens() for j in t[2])
    obj([t[4:] for t in tokens() if len(t)>4])
    return b''.join(struct.pack('<I',len(c))+c for c in columns)
if __name__=='__main__':
    p,out=map(Path,sys.argv[1:3]);s=p.read_text()
    src=re.search(r'id="dataset">([^<]+)</script>',s)[1]
    gz=gzip.compress(pack(json.loads(gzip.decompress(base64.b64decode(src)))),compresslevel=8,mtime=0)
    decode=(Path(__file__).with_name('unpack.js')).read_text()
    body=s.replace(src,base64.b64encode(gz).decode()).replace('async function boot(){',decode+'\nasync function boot(){').replace('const pack=await new Response(bytes).json();','const pack=unpack(new Uint8Array(await new Response(bytes).arrayBuffer()));')
    out.write_text(body)
    print(len(gz),out.stat().st_size)
