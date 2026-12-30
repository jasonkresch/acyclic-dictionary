"""Add the new reader to a byte-verified original, retaining all embedded dictionaries."""
from pathlib import Path
import sys,hashlib,gzip,base64,json
source,payload,dest=map(Path,sys.argv[1:])
here=Path(__file__).parent
assert hashlib.sha256(source.read_bytes()).hexdigest()=='1e21b11f387e6672ca392fe70a0a2cc685d49e7c5c39e358a8c2b717ee6b02ba'
original=text=source.read_text()
def sub(s,r):
    global text
    assert text.count(s)==1,s
    text=text.replace(s,r)
sub('</style>',(here/'reader.css').read_text()+'\n</style>')
sub('<title>Physical dictionary','<title>Physical reduction')
sub('<nav id="tabs">',"""<nav id="tabs"><button data-page="reduction" onclick="switchPage('reduction')"><i data-i="layers"></i>Reduction</button>""")
encoded=base64.b64encode(gzip.compress(payload.read_bytes(),mtime=0,compresslevel=9)).decode()
sub('id="atlasData">','id="reductionData">'+encoded+'</script><script type="application/octet-stream" id="atlasData">')
sub('await kData();await aInit();','await kData();await aInit();await rInit();')
sub("page=location.hash==='#kernel'?'kernel':'atlas';render()", "page=location.hash==='#kernel'?'kernel':location.hash==='#atlas'?'atlas':'reduction';render()")
sub("if(page==='atlas')aPage();else","if(page==='reduction')rPage();else if(page==='atlas')aPage();else")
sub("p==='atlas'?'#atlas':","p==='reduction'?'#reduction':p==='atlas'?'#atlas':")
sub("page==='atlas'?'#atlas':","page==='reduction'?'#reduction':page==='atlas'?'#atlas':")
sub("else if(!label||label==='atlas'||label==='kernel'){page=label==='kernel'?'kernel':'atlas';render()}","else if(!label||label==='reduction'||label==='atlas'||label==='kernel'){page=label||'reduction';render()}")
sub("body+aAside(i)+kAside(i)+metrics","body+rAside(i)+aAside(i)+kAside(i)+metrics")
sub("The chain stops here. ","The English chain stops here. ")
sub("<b>Physical atlas.</b>","<b>Physical reduction.</b> The Reduction tab follows the model in the third study. Its order and graph statistics are separate from the English reader and earlier studies.<br><br><b>Physical atlas.</b>")
sub('boot();\n</script>',(here/'reader.js').read_text()+'\nboot();\n</script>')
text=text.replace('acdAtlas2_', 'acdPhysical3_')
def dataset(s,k):return s.split('id="'+k+'">')[1].split('</script>')[0]
for key in ('dataset','atlasData','kernelData'):assert dataset(original,key)==dataset(text,key)
assert gzip.decompress(base64.b64decode(dataset(text,'reductionData')))==payload.read_bytes()
dest.write_text(text)
print(hashlib.sha256(dest.read_bytes()).hexdigest(),dest.stat().st_size)
