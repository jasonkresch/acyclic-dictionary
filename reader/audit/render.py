"""Attach the read-only audit to the pinned offline reader. No graph changes."""
import base64
import gzip
import hashlib
from pathlib import Path
import sys

work,dest=map(Path,sys.argv[1:])
here=Path(__file__).resolve().parent
original=(work/'source.html').read_bytes()
assert hashlib.sha256(original).hexdigest()=='2a19caca308f3e1aebd335dda6ae7da270130dfb654b2fee947fab13bf8b690a'
html=original.decode()
packed=base64.b64encode(gzip.compress((work/'payload.json').read_bytes(),compresslevel=9,mtime=0)).decode()
js='const encodedAudit=[\n'+',\n'.join("'"+packed[k:k+64000]+"'" for k in range(0,len(packed),64000))+"\n].join('');\n"+(here/'view.js').read_text()

def swap(a,b):
    global html
    assert html.count(a)==1,a
    html=html.replace(a,b)

swap('</style></head>',(here/'view.css').read_text()+'</style></head>')
swap('// One graph serves',js+'\n// One graph serves')
swap('indexNotation();pInit();ready=true;', 'indexNotation();pInit();await loadAudit();ready=true;')
swap("if(gIs(P.id))return gPage();", "if(Object.hasOwn(MA.pages,P.id))return auditPage();\n if(gIs(P.id))return gPage();")
swap("!P.id?'explore':gIs(P.id)?'grammar'", "!P.id?'explore':(gIs(P.id)||P.id==='audit-grammar')?'grammar'")
swap('${formula(i)}', '${formula(i)}'+'${auditFinding(MA.words.get(i))}')
swap("${f?grammarReadings(f.key):''}", """${f?grammarReadings(f.key)+auditFinding(MA.forms.get(f.key)):
 '<div class="pShortcuts">'+pLink('audit-grammar','Audit all 2,495 forms ↗')+pLink('audit-inputs','Test the 31 supplied senses ↗')+'</div>'}""")
swap("${hub||module?notationIndex(x):''}", """${hub||module?notationIndex(x):''}
 ${hub?'<div class="pShortcuts">'+pLink('audit','Audit all 500 starts ↗')+pLink('audit-grammar','Grammar forms ↗')+pLink('audit-inputs','Coverage test ↗')+'</div>':''}""")
assert html.split('id="dataset">',1)[1].split('</script>',1)[0]==original.decode().split('id="dataset">',1)[1].split('</script>',1)[0]
dest.parent.mkdir(parents=True,exist_ok=True)
dest.write_text(html)
print('Compressed audit',len(packed),'bytes. Total',dest.stat().st_size)
