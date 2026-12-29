"""Stage the approved sources and normalize the XML into a local stream."""
import sys, tarfile, pathlib, zipfile, gzip, msgpack, collections, xml.etree.ElementTree as X
from pathlib import Path
import hashlib
def prepare(inputs, cache, out):
    terms=out/'terms'
    terms.mkdir(exist_ok=True)
    cache.mkdir(exist_ok=True)
    files=['WordNet-3.0.tar.gz','WordNet-3.0-glosstag.tar.bz2','Readme.txt','wordfreq-3.1.1-py3-none-any.whl']
    with (out/'inputs.sha256').open('w') as f:
        for name in files:
            print(hashlib.sha256((inputs/name).read_bytes()).hexdigest(), ' '+name,file=f)
    with tarfile.open(inputs/files[0]) as archive:
        for name in ['LICENSE','COPYING','dict/index.sense']+['dict/data.'+k for k in ['noun','verb','adj','adv']]:
            b=archive.extractfile('WordNet-3.0/'+name).read()
            if '/' in name: (cache/Path(name).name).write_bytes(b)
            else: (terms/('WordNet-'+name+'.txt')).write_bytes(b)
    with tarfile.open(inputs/files[1],'r|bz2') as archive:
        for file in archive:
            if '/merged/' in file.name and file.name.endswith('.xml'):
                (cache/Path(file.name).name).write_bytes(archive.extractfile(file).read())
    with zipfile.ZipFile(inputs/files[-1]) as z:
        for name in ('LICENSE.txt','METADATA'):
            (terms/('wordfreq-'+name)).write_bytes(z.read('wordfreq-3.1.1.dist-info/'+name))
        (cache/'freq').write_bytes(gzip.decompress(z.read('wordfreq/data/large_en.msgpack.gz')))
    (terms/'glosstag-notice.txt').write_text((inputs/files[2]).read_text().rstrip().splitlines()[-2]+'\n'+(inputs/files[2]).read_text().rstrip().splitlines()[-1]+'\n')

def items(e):
    return [s.get('sk') for s in e.findall('id')]

def readxml(cache):
    for pos in ('noun','verb','adj','adv'):
        for _,s in X.iterparse(cache/(pos+'.xml')):
            if s.tag!='synset': continue
            row=s.get('id')
            body=s.find('gloss[@desc="wsd"]')
            if body is None:
                yield row,[],{}
                s.clear()
                continue
            raw=[]; groups={}
            for j,part in enumerate(body):
                block=part.tag
                for w in part.iter():
                    if w.tag not in ('wf','cf'):continue
                    txt=(w[-1].tail if len(w) else w.text) or ''
                    groups.update({g.get('coll'):[g.get('tag'),g.get('lemma'),items(g)] for g in w.findall('glob')})
                    raw.append([j,block,txt.strip(),w.get('pos',''),w.get('type',''),w.get('tag'),w.get('lemma',''),items(w),w.get('coll',''),w.get('id').split('_')[-1]])
            yield row,raw,groups
            s.clear()
def convert(cache):
    with (cache/'parsed.bin').open('wb') as dest:
        for r in readxml(cache):
            dest.write(msgpack.packb(r,use_bin_type=True))
def read(cache):
    with (cache/'parsed.bin').open('rb') as source: yield from msgpack.Unpacker(source,raw=False)
if __name__=='__main__':
    inputs,cache,out=map(Path,sys.argv[1:])
    prepare(inputs,cache,out)
    convert(cache)
