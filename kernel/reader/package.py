"""Attach a reversible, read-only annotation layer to the English GitHub reader."""
import base64,gzip,hashlib,json,re,sys
from pathlib import Path
HERE=Path(__file__).parent
BASE='045e17c7f7de5161c7f417f628b524c2c94368b5d93dfb547e008114ae0e3c70'
def embed(src,display,out):
    raw=src.read_bytes()
    assert hashlib.sha256(raw).hexdigest()==BASE
    data=display.read_bytes()
    assert len(json.loads(data)['rows'])==3403
    compressed=base64.b64encode(gzip.compress(data,compresslevel=9,mtime=0)).decode()
    body=raw.decode()
    def add(old,new):
        nonlocal body
        assert body.count(old)==1,old
        body=body.replace(old,new)
    add('</style>',(HERE/'kernel.css').read_text()+'\n</style>')
    add('<title>Acyclic Dictionary</title>','<title>Mathematical kernel · Acyclic Dictionary</title>')
    add('<nav id="tabs">',"""<nav id="tabs"><button data-page="kernel" onclick="switchPage('kernel')"><span class="kSigma" aria-hidden="true">∑</span>Kernel</button>""")
    add('id="dataset">','id="kernelData">'+compressed+'</script><script type="application/octet-stream" id="dataset">')
    add("async function boot(){","""async function kData(){
 const el=$('kernelData'), bytes=Uint8Array.from(atob(el.textContent.trim()),c=>c.charCodeAt(0));
 el.remove();const decoded=new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'));
 Object.assign(K,await new Response(decoded).json());kInit()
}
async function boot(){""")
    add("ready=true;searchInit('mainFind',-1);go(cur,true);","""await kData();
 ready=true;searchInit('mainFind',-1);
 if(doi!==undefined)go(cur,true);else{page='kernel';render()}""")
    add("if(page==='explore')entry();else","if(page==='kernel')kernelPage();else if(page==='explore')entry();else")
    add("page=p;render()}","""page=p;
 if(mode!==2)try{history.replaceState({},'',p==='kernel'?'#kernel':'#'+encodeURIComponent(D[cur].l))}catch{}
 render()}""")
    add("if(i!==undefined)go(i,true)","if(i!==undefined)go(i,true);else if(!label||label==='kernel'){page='kernel';render()}")
    add("mode===2?location.pathname+location.search:'#'+encodeURIComponent(D[cur].l)","mode===2?location.pathname+location.search:page==='kernel'?'#kernel':'#'+encodeURIComponent(D[cur].l)")
    add("revisionLink(i)+body+metrics","revisionLink(i)+body+kAside(i)+metrics")
    add("No match in this pilot.","No match in this edition.")
    add("modal('About this edition','<p>This trial", """modal('About this edition','<p><b>Mathematical kernel.</b> The Kernel tab adds provisional expressions to the unchanged English foundations. Check <button class="link" onclick="kMethod()">how we count</button> for assumptions.</p><p>This trial""")
    add("boot();\n</script>", (HERE/'kernel.js').read_text().replace('__KERNEL__','{}')+'\nboot();\n</script>')
    assert body.count("acdFull1_")==2
    body=body.replace("acdFull1_","acdMath1_")
    out.write_bytes(body.encode())
    verify(src,display,out)
def verify(src,display,out):
    def extract(s,key):return re.search('id="'+key+'">([^<]+)</script>',s)[1]
    base=src.read_text()
    new=out.read_text()
    assert extract(base,'dataset')==extract(new,'dataset')
    assert new.split('const edition=')[1].split(';\n')[0]==base.split('const edition=')[1].split(';\n')[0]
    assert gzip.decompress(base64.b64decode(extract(new,'kernelData'),validate=True))==display.read_bytes()
    print('PASS. English data and kernel overlay both match.',out.stat().st_size,hashlib.sha256(out.read_bytes()).hexdigest())
if __name__=='__main__':embed(*map(Path,sys.argv[1:4]))
