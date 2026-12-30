"""Add a fourth graph and a sixth coverage curve to the archived offline reader."""
from pathlib import Path
import base64,gzip,json,sys
source,out,raw,full,light=map(Path,sys.argv[1:6])
s=source.read_text()
notice3=Path(__file__).with_name('WORDNET-3.1.txt').read_text()
prior=json.JSONDecoder().raw_decode(s.split('const notices=',1)[1])[0]
start=s.index('const notices=')+len('const notices=')
assert s[start]=='{'
s=s[:start+1]+'"WordNet 3.1 · Class comparisons":'+json.dumps(notice3)+','+s[start+1:]
def sub(a,b):
    global s
    assert s.count(a)==1,a[:90]
    s=s.replace(a,b)
def compressed(obj):
    b=json.dumps(obj,ensure_ascii=False,separators=(',',':')).encode()
    return base64.b64encode(gzip.compress(b,mtime=0)).decode()
original=s.split('const ZDATA=',1)[1].split(';\nfunction zChoose',1)[0]
z=json.loads(original)
oldcover=s.split("async function cvInit(){\n const data='",1)[1].split("';",1)[0]
cv=json.loads(gzip.decompress(base64.b64decode(oldcover)))
run=json.loads((out/'summary.json').read_text())
new=json.loads((out/'reader.json').read_text())
coverage=json.loads((out/'coverage.json').read_text())
assert coverage['compact']==cv['compact']
cv['refined']=coverage['refined']
z['report']['refined']=run['refined']
# Surface the concrete reason when a trial was held for semantic review.
root=Path(__file__).resolve().parent
hold=dict(row.split('\t',1) for row in (root/'exclude.tsv').read_text().splitlines())
inspected={}
for path in sorted((root/'drafts').glob('*.tsv')):
    for no,ln in enumerate(path.read_text().splitlines(),1):
        l,cand,refs,why,status=ln.split('\t')
        key=path.stem+'/'+str(no)
        if key in hold:why=hold[key];status='excluded'
        inspected.setdefault(l,[]).append([status,cand,why])
new['reviews']={}
import csv
for row in csv.DictReader((out/'audit.tsv').open(),delimiter='\t',quoting=csv.QUOTE_NONE):
    l=row['sense']
    if l not in inspected:continue
    if row['result'] in ('held for review','still circular') or len(inspected[l])>1:
        new['reviews'][l]=inspected[l]
z['variants']['refined']=dict(**new,impacts=[],priority=[])
sub('const ZDATA='+original+';',"""let ZDATA;
async function loadEditions(){
 const bytes=Uint8Array.from(atob('"""+compressed(z)+"""'),c=>c.charCodeAt(0));
 ZDATA=await new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))).json()
}""")
sub('pInit();zInit();await cvInit();','pInit();await loadEditions();zInit();await cvInit();')
sub("function zInit(key='compact')","function zInit(key='refined')")
sub('if(variant){\n  z.starts=',"if(variant&&key!=='refined'){\n  z.starts=")
sub(' const n=D.length,H=new Uint16Array(n),H0=',""" const refined=key==='refined';
 z.prior=new Map(ZDATA.edits.map(row=>[row[0],row]));
 z.changed=new Set(z.edits.map(row=>row[0]));
 if(refined)z.edits=[...ZDATA.edits.filter(r=>!z.changed.has(r[0])),...z.edits];
 const n=D.length,H=new Uint16Array(n),H0=""")
sub('for(const j of rDeps(i))H0[i]', 'if(!refined)for(const j of rDeps(i))H0[i]')
sub(' Object.assign(z,{H,H0,rev,order});',""" if(refined){
  const earlierRev=Array.from({length:n},()=>[]),ready=[];
  for(let i=0;i<n;i++){
   const ds=z.prior.get(i)?.[1]??rDeps(i);
   degree[i]=ds.length;
   for(const j of ds)earlierRev[j].push(i);
   if(!ds.length)ready.push(i)
  }
  for(const i of ready)for(const j of earlierRev[i]){
   H0[j]=Math.max(H0[j],H0[i]+1);
   if(!--degree[j])ready.push(j)
  }
  if(ready.length!==n)throw Error('Earlier order did not close')
 }
 Object.assign(z,{H,H0,rev,order});""")
sub('z.home=z.impact.keys()',"""z.home=refined?byLabel.get('irritation_s1'):z.impact.keys()""")
sub('[...z.map.keys()].sort','[...z.changed].sort')
sub("if(!z.impact.size)z.filter='edits';","""if(refined){
  delete z.lists.tests;delete z.lists.levers;
  z.lists.wider=['Broader replacements',z.starts.filter(a=>a[1]==='broader').map(r=>r[0]),'Depth before → after'];
  z.lists.choices=['Direction of the break',z.starts.filter(r=>z.notes[r[0]]?.[1].length).map(r=>r[0]),'Depth before → after'];
  z.lists.alias=['Check synonym paths',z.starts.filter(r=>z.notes[r[0]]?.[3]).map(r=>r[0]),'Depth before → after'];
  z.filter='rescued'
 }else if(!z.impact.size)z.filter='edits';""")
sub("cut<0?'compact':raw.slice","cut<0?'refined':raw.slice")
sub("['fast','window','compact'].includes(key)","['fast','window','compact','refined'].includes(key)")
sub('after?zDeps(i):rDeps(i)',"after?zDeps(i):ZC.key==='refined'?(ZC.prior.get(i)?.[1]??rDeps(i)):rDeps(i)")
sub('function zFocus(i){',"""function zAudit(i){
 const z=ZC;
 if(z.key!=='refined')return '';
 const note=z.notes[i],entry=z.map.get(i),fresh=z.changed.has(i);
 const before=z.prior.get(i)?.[3]??def(i)[0];
 const derivations=z.replaces.get(i)||[];
 let txt='';
 if(fresh&&entry&&entry[2]!=='broader')txt+=`<p class="zcCall">${esc(entry[4])}</p>`;
 if(fresh&&entry&&before!==entry[3]&&before!==def(i)[0])txt+=`<p class="zcOld"><b>Study VI</b> · ${esc(before)}</p>`;
 if(derivations.length)txt+=`<p class="zcCall"><b>Earlier starts now defined</b><br>${derivations.map(j=>zLink(j)).join(' · ')}</p>`;
 if(!note)return txt;
 const [choices,preferred,loop,alias]=note;
 const reviews=z.reviews?.[D[i].l]||[];
 if(reviews.length)txt+=`<details class="zcInfo"><summary>${reviews.length>1?'Compare the proposed readings':'Editorial review'}</summary>${reviews.map(([k,s,w])=>`<p><b>${esc(({review:'Needs review',held:'Held',excluded:'Withheld',ready:'Candidate'})[k])}</b> ${esc(s)}</p><p>${esc(w)}</p>`).join('')}</details>`;
 if(alias)txt+='<p class="zcCall"><b>Review needed</b> · Another label for this concept occurs further down a definition path.</p>';
 if(preferred.length)txt+=`<p class="zcCall"><b>More general or prior</b><br>${preferred.map(j=>zLink(j)).join(' · ')}<br>${preferred.some(j=>!z.H[j])?'A broader concept is supplied.':z.H[i]?'Both sides can be defined.':'The exchange would block this reading order.'}</p>`;
 if(choices)txt+=`<details class="zcInfo"><summary>Single replacements in Study VI (${choices.split(' ').length})</summary><p>Each could break all earlier loops for this sense. These are structural choices. Some are more specific or unrelated.</p><p>${choices.split(' ').map(l=>zLink(byLabel.get(l))).join(' · ')}</p></details>`;
 if(loop.length&&z.roots.get(i)?.[1]!=='broader')txt+=`<details class="zcInfo"><summary>Why this start remains</summary><p>Reopening the first eligible rewrite or the stored reading, with all other choices fixed, gives this return.</p><p>${[...loop,i].map(j=>zLink(j)).join(' → ')}</p></details>`;
 return txt
}
function zFocus(i){""")
sub('z.filter=\'rescued\'\n }else',"""z.replaces=new Map();
  for(const [i] of z.starts)if(z.H[i])for(const j of z.notes[i][1])if(!z.H[j]){
   if(!z.replaces.has(j))z.replaces.set(j,[]);
   z.replaces.get(j).push(i)
  }
  z.filter='rescued'
 }else""")
sub(' const why={held:',""" if(z.key==='refined'){
  if(root?.[1]==='broader')badge='Broader start';
  else if(edit&&!z.changed.has(i))badge='Earlier revision'
 }
 const why={broader:'This concept was chosen as a more general or conceptually prior starting point.',held:""")
sub("${test?`<p class=\"zcCall\">","${zAudit(i)}${test?`<p class=\"zcCall\">")
sub('<b>Original loop · ', "<b>${root[1]==='broader'?'Return if reopened':'Original loop'} · ")
sub('const z=ZC,{before:a,fixed_lower}=z.report,b=z.report[z.key];',"""const z=ZC,refined=z.key==='refined',a=refined?z.report.compact:z.report.before,b=z.report[z.key],fixed_lower=z.report.fixed_lower;""")
sub("D[cur].n+' · Compact dictionary'", "D[cur].n+' · Acyclic Dictionary'")
sub('Study VI &nbsp; / &nbsp; Experimental readings</div><h2>Shorter paths through the dictionary',"""${refined?'Study VII · Compared with Study VI':'Study VI'} &nbsp; / &nbsp; Experimental readings</div><h2>${refined?'From general to specific':'Shorter paths through the dictionary'}""")
sub("Object.entries({compact:'Fewer starts'", "Object.entries({refined:'Refined',compact:'Fewer starts'")
sub('<summary>How to read the counts</summary>',"""<summary>How to read the counts</summary><p>Refined rechecks all 2,434 starts in Fewer starts. The figures compare those two editions. A broader sense wins a verified one-for-one choice. A term can also be defined when a rewrite eliminates the entire loop. New readings are proposals. The test covers the linked senses and assumes grammar.</p>""")
sub('With all prior gloss links restored,','In the earlier Study VI analysis, with all prior gloss links restored,')
sub('<div class="zcBody">',"""${refined?`<div class="rfGuide"><span><b>${fmt(z.lists.rescued[1].length)}</b> earlier starts defined &nbsp;·&nbsp; <b>${fmt(z.lists.wider[1].length)}</b> broader starts added</span><span>Trace a choice &nbsp;${['irritation_s1','wheat_s1','cake_s3','gorilla_s1'].map(l=>zLink(byLabel.get(l),l.split('_s')[0])).join(' · ')}</span></div>`:''}
 <div class="zcBody">""")
sub('</head>',"""<style>.rfGuide{display:flex;justify-content:space-between;align-items:center;gap:.6rem;flex-wrap:wrap;background:#eef4ec;border-radius:10px;padding:10px 15px;color:#385849;font-size:14px;margin:8px 0 14px}.rfGuide .zcRef{font-size:14px}.zcSwitch.seg{flex-wrap:wrap;max-width:100%}.zc .zcInfo{overflow-wrap:anywhere}.zc .zcCall{overflow-wrap:anywhere}.zc .zcWord>section{min-width:0}@media(max-width:600px){.zcIntro .seg.zcSwitch{display:grid;grid-template-columns:1fr 1fr;width:100%}.zcIntro .seg.zcSwitch button{padding:8px 1px}}</style></head>""")
sub("const CV={key:'compact'","const CV={key:'refined'")
sub("const cvNames={compact:", "const cvNames={refined:'Refined',compact:")
css=s.split('<style>\nbody:has(#tabs [data-page=coverage]',1)
assert len(css)==2
css='body:has(#tabs [data-page=coverage]'+css[1].split('</style>',1)[0]
js=s[s.index('const CV={key:'):s.index('\nboot();')]
def code(data):return js.replace(oldcover,compressed(data))
sub(js,code(cv))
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
"""+css+"""</style></head><body><header>Acyclic Dictionary<span>Study VII · Coverage</span></header><main id="page">Opening table…</main>
<footer>Jason K. Resch · <a href="https://github.com/jasonkresch/acyclic-dictionary/tree/mathematical-kernel/results/kernel-7">Methods and data</a> · <a href="https://wordnet.princeton.edu/">Princeton WordNet 3.0</a> · <a href="https://wordnet.princeton.edu/downloads#glosstag">Princeton WordNet Gloss Corpus</a>
<details><summary>Source and license</summary><pre id="notice"></pre></details></footer><script>
const $=id=>document.getElementById(id),fmt=n=>n.toLocaleString('en-US'),esc=x=>String(x).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;').replaceAll("'","&#39;");
"""
edition=json.JSONDecoder().raw_decode(s.split('const notices=',1)[1])[0]
notice='\n\n'.join(k+'\n'+str(v) for k,v in edition.items())
assert 'Princeton' in notice,(list(edition),notice[:100])
prefix+='$("notice").textContent='+json.dumps(notice).replace('<','\\u003c')+';\n'
light.write_text(prefix+code(cv)+'\ncvInit().then(cvPage).catch(e=>{$("page").textContent=e.message})\n</script></body></html>')
print(full.stat().st_size,light.stat().st_size)
