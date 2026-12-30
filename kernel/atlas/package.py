"""Render the existing dictionary and immutable annotation sets together."""
from pathlib import Path
import sys,re,json,gzip,base64,hashlib
here=Path(__file__).parent
src,payload,out=map(Path,sys.argv[1:])
raw=src.read_bytes()
assert hashlib.sha256(raw).hexdigest()=='b1a62156eed47f3eb4eaaed5ca2f167e0bcd90808d5011a137ea0a8e62b7ff12'
text=raw.decode()
def sub(old,new):
    global text
    assert text.count(old)==1,old
    text=text.replace(old,new)
sub('</style>',(here/'atlas.css').read_text()+'\n</style>')
sub('<title>Mathematical kernel','<title>Physical dictionary')
sub('<nav id="tabs">',"""<nav id="tabs"><button data-page="atlas" onclick="switchPage('atlas')"><i data-i="fit"></i>Atlas</button>""")
sub('∑</span>Kernel</button>','∑</span>Kernel I</button>')
sub('id="kernelData">','id="atlasData">'+base64.b64encode(gzip.compress(payload.read_bytes(),compresslevel=9,mtime=0)).decode()+'</script><script type="application/octet-stream" id="kernelData">')
sub('await kData();','await kData();await aInit();')
sub("if(doi!==undefined)go(cur,true);else{page='kernel';render()}","if(doi!==undefined)go(cur,true);else{page=location.hash==='#kernel'?'kernel':'atlas';render()}")
sub("if(page==='kernel')kernelPage();else","if(page==='atlas')aPage();else if(page==='kernel')kernelPage();else")
sub("p==='kernel'?'#kernel':","p==='atlas'?'#atlas':p==='kernel'?'#kernel':")
sub("page==='kernel'?'#kernel':","page==='atlas'?'#atlas':page==='kernel'?'#kernel':")
sub("else if(!label||label==='kernel'){page='kernel';render()}","else if(!label||label==='atlas'||label==='kernel'){page=label==='kernel'?'kernel':'atlas';render()}")
# Preserve the inflected surface even in Labeled mode. Render sense IDs separately.
sub("(mode?code(bind):literal)","(mode===2?code(bind):literal)")
sub("if(mode===0&&refs.length>1)", "if(mode!==2&&refs.length>1)")
sub("""title="Multiple annotations. Inspect source" onclick="drawer(\\'details\\')""", """title="Multiple annotations. Inspect source" onclick="details('+i+')""")
sub("(mode===0?literal:code(j))","(mode!==2?literal:code(j))")
sub("Show permanent sense labels","Show original wording with a separate sense key")
assert text.count("+(mode?'labelled':'')+")==3
text=text.replace("+(mode?'labelled':'')+", "+(mode===2?'labelled':'')+")
assert text.count("+prose(i)+'</div>")==3
text=text.replace("+prose(i)+'</div>", "+prose(i)+'</div>'+aSenseKey(i)+'")
sub('revisionLink(i)+body+kAside(i)+metrics' ,'revisionLink(i)+body+aAside(i)+kAside(i)+metrics')
sub('Experimental edition · WordNet 3.0','First study · Frozen baseline')
sub('Mathematical kernel ↗','Kernel I ↗')
sub("C=pack.glosses;G=pack.concepts;", "const revised=atlasLinks(pack,atlasDecision);Object.assign(aRevised,revised);C=pack.glosses;G=pack.concepts;")
sub("pack.entries=null; for(let i=0;i<D.length;i++){let r=D[i];","pack.entries=null; for(let i of aRevised.order){let r=D[i];")
sub("if(j>=i||j<0)", "if(aRevised.rank[j]>=aRevised.rank[i]||j<0)")
sub("Array.from(known).sort((a,b)=>a-b)", "Array.from(known).sort((a,b)=>aRevised.rank[a]-aRevised.rank[b])")
sub("b=path[j+1],d=def(a),hit=", "b=path[j+1],d=aRevised.before.get(a)||def(a),hit=")
sub("Restoring this one definition would ", "In the original English study, restoring this definition would ")
sub("Mathematical kernel.</b> The Kernel tab", "Physical atlas.</b> Use Reading order for the chemical hierarchy. Labeled mode keeps inflections with a separate sense key. The entries for manner and its source synonyms use a revised link through do_s5. Historical cycle witnesses and study statistics refer to the reference graph. The Kernel I tab")
helper=(here/'links.js').read_text()+'\nconst aRevised={},atlasDecision='+json.dumps(json.loads((here/'manner.json').read_text()),ensure_ascii=False)+';\n'
sub('boot();\n</script>',helper+(here/'atlas.js').read_text()+'\nboot();\n</script>')
text=text.replace('acdMath1_','acdAtlas2_')
def block(doc,k):return re.search('id="'+k+'">([^<]+)</script>',doc)[1]
for k in ['dataset','kernelData']:assert block(raw.decode(),k)==block(text,k)
assert gzip.decompress(base64.b64decode(block(text,'atlasData')))==payload.read_bytes()
out.write_text(text)
print('Original English data and reference study identical. Overlay verified.',out.stat().st_size,hashlib.sha256(out.read_bytes()).hexdigest())
