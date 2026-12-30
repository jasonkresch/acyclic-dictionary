"""Preserve the frozen reader and inject the study as a separate overlay."""
from pathlib import Path
import sys,json,hashlib
here=Path(__file__).resolve().parent
source,patch,dest=map(Path,sys.argv[1:4])
assert hashlib.sha256(source.read_bytes()).hexdigest()=='54ef6432947dba857c15171a7dd06357c967f19dc077d45961fe402fc3356cf9'
s=source.read_text()
def change(a,b):
    global s
    assert s.count(a)==1,(a,s.count(a))
    s=s.replace(a,b)
nav='<nav id="tabs">'
change(nav,nav+"""<button data-page="compact" onclick="switchPage('compact')"><i data-i="link"></i>Compact</button>""")
change('Grammar and physics · Acyclic Dictionary','Compact · Acyclic Dictionary')
change('</head>','<style>\n'+(here/'reader.css').read_text()+'</style></head>')
change('await rInit();pInit();','await rInit();pInit();zInit();')
change("if(page==='reduction')rPage();","if(page==='compact')zPage();else if(page==='reduction')rPage();")
change("if(where===-1){go(i)}","if(where===-1){page==='compact'?zGo(i):go(i)}")
change("function switchPage(p){if(!ready)return;","function switchPage(p){if(!ready)return;if(p==='compact')return zGo(cur);")
change("if(['reduction','atlas','kernel'].includes(k))","if(!k||k==='compact'||k.startsWith('compact-'))return zRoute(k);\n if(['reduction','atlas','kernel'].includes(k))")
change('${intro}${revisionLink(i)}','${intro}${revisionLink(i)}${mode===2?"":`<button class="kText" onclick="zGo(${i})">Compact reading ↗</button>`}')
delta=json.loads(patch.read_text())
js=(here/'reader.js').read_text().replace('__EDITION_JSON__',json.dumps(delta,separators=(',',':'),ensure_ascii=False).replace('<','\\u003c'))
change('\nboot();','\n'+js+'\nboot();')
dest.write_text(s)
print(hashlib.sha256(dest.read_bytes()).hexdigest(),dest)
