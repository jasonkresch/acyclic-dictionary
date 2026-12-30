"""Add coverage to the reader and produce a smaller, standalone table."""
from pathlib import Path
import base64,gzip,json,sys
here=Path(__file__).resolve().parent
source,path,raw,full,light=map(Path,sys.argv[1:6])
css=(here/'coverage.css').read_text()
js=(here/'coverage.js').read_text()
cv=json.loads(path.read_text())
def code(data):
    b=json.dumps(data,ensure_ascii=False,separators=(',',':')).encode()
    return js.replace('__COVERAGE__',base64.b64encode(gzip.compress(b,mtime=0)).decode())
s=source.read_text()
def sub(a,b):
    global s
    assert s.count(a)==1,a
    s=s.replace(a,b)
sub('</head>','<style>\n'+css+'</style></head>')
sub('<nav id="tabs">',"""<nav id="tabs"><button data-page="coverage" onclick="switchPage('coverage')"><i data-i="steps"></i>Coverage</button>""")
sub('pInit();zInit();','pInit();zInit();await cvInit();')
sub("if(page==='compact')zPage();","if(page==='coverage')cvPage();else if(page==='compact')zPage();")
sub("if(p==='compact')return zGo(cur);","if(p==='compact')return zGo(cur);if(p==='coverage'){P.id=null;if(mode===2){mode=0;searchInit('mainFind',-1)}try{history.pushState({},'','#coverage')}catch{}page=p;render();return}")
sub("if(!k||k==='compact'", "if(k==='coverage'){P.id=null;page='coverage';render();return}\n if(!k||k==='compact'")
sub('\nboot();','\n'+code(cv)+'\nboot();')
full.write_text(s)
terms={r[0] for d in cv.values() for r in d['terms']}
cv['labels']={}
with raw.open() as f:
    for i,line in enumerate(f):
        if i in terms:
            d=json.loads(line)
            cv['labels'][i]=[d[0],d[4]]
# Retain the source font faces, dictionary notices and attribution. No network requests.
fonts=s.split('<style>')[1].split('*{box-sizing')[0]
prefix="""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Coverage · Acyclic Dictionary</title><style>"""+fonts+"""
*{box-sizing:border-box} :root{--paper:#f7f8f3;--ink:#182f2a;--teal:#166653;--soft:#546b62;--line:#dce2da;--amber:#955922;--serif:"Fraunces",Georgia,serif;--mono:"DMMono",monospace}
body{margin:0;background:var(--paper);color:var(--ink);font:16px/1.5 DMSans,system-ui,sans-serif}
main,header,footer{width:min(95%,1400px);margin:auto} header{display:flex;justify-content:space-between;align-items:center;padding:17px 2px;font:22px var(--serif);color:#164f40} header span{font:12px var(--mono);color:var(--soft)}
.panel{border:1px solid var(--line)}button{background:none;padding:0;border:0;color:inherit;font:inherit;cursor:pointer}button:disabled{opacity:.55;cursor:default}a{color:var(--teal)}
.tool{padding:6px 12px;border:1px solid #cbd7cc;border-radius:8px}footer{font-size:13px;padding:12px 7px 30px;color:var(--soft)}pre{white-space:pre-wrap;overflow-wrap:anywhere}
@media(max-width:600px){header{padding:12px 3px;font-size:18px}header span{font-size:10px}}
"""+css+"""</style></head><body><header>Acyclic Dictionary<span>Study VI · Coverage</span></header><main id="page">Opening table…</main>
<footer>Jason K. Resch · <a href="https://github.com/jasonkresch/acyclic-dictionary/tree/mathematical-kernel/results/kernel-6">Methods and data</a> · <a href="https://wordnet.princeton.edu/">Princeton WordNet 3.0</a> · <a href="https://wordnet.princeton.edu/downloads#glosstag">Princeton WordNet Gloss Corpus</a>
<details><summary>Source and license</summary><pre id="notice"></pre></details></footer><script>
const $=id=>document.getElementById(id),fmt=n=>n.toLocaleString('en-US'),esc=x=>String(x).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;').replaceAll("'","&#39;");
"""
edition=json.JSONDecoder().raw_decode(s.split('const notices=',1)[1])[0]
notice='\n\n'.join(k+'\n'+str(v) for k,v in edition.items())
assert 'Princeton' in notice,(list(edition),notice[:100])
prefix+='$("notice").textContent='+json.dumps(notice).replace('<','\\u003c')+';\n'
light.write_text(prefix+code(cv)+'\ncvInit().then(cvPage).catch(e=>{$("page").textContent=e.message})\n</script></body></html>')
print(full.stat().st_size,light.stat().st_size)
