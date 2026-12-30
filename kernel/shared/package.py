"""Add the shared-start experiment to the archived offline reader."""
from pathlib import Path
import base64,gzip,json,sys
source,out,raw,full,light=map(Path,sys.argv[1:6])
s=source.read_text()
def sub(a,b):
    global s
    assert s.count(a)==1,a[:90]
    s=s.replace(a,b)
def compressed(obj):
    b=json.dumps(obj,ensure_ascii=False,separators=(',',':')).encode()
    return base64.b64encode(gzip.compress(b,mtime=0)).decode()
olddata=s.split("async function loadEditions(){\n const bytes=Uint8Array.from(atob('",1)[1].split("'),",1)[0]
z=json.loads(gzip.decompress(base64.b64decode(olddata)))
oldcover=s.split("async function cvInit(){\n const data='",1)[1].split("';",1)[0]
cv=json.loads(gzip.decompress(base64.b64decode(oldcover)))
run=json.loads((out/'summary.json').read_text())
new=json.loads((out/'reader.json').read_text())
coverage=json.loads((out/'coverage.json').read_text())
assert coverage['refined']==cv['refined']
cv['shared']=coverage['shared']
z['report']['shared']=run['selected']
# Surface the concrete reason when a trial was held for semantic review.
root=Path(__file__).resolve().parent
hold=dict(row.split('\t',1) for row in (root/'exclude.tsv').read_text().splitlines())
decisions={r[0]:r[1:] for r in (ln.split('\t') for ln in (root/'adjudication.tsv').read_text().splitlines())}
inspected={}
for path in sorted((root/'drafts').glob('*.tsv')):
    for no,ln in enumerate(path.read_text().splitlines(),1):
        l,cand,refs,why,status=ln.split('\t')
        key=path.stem+'/'+str(no)
        if key in decisions:why=decisions[key][2];status='ready'
        if key in hold:why=hold[key];status='excluded'
        inspected.setdefault(l,[]).append([status,cand,why])
new['reviews']={}
import csv
for row in csv.DictReader((out/'audit.tsv').open(),delimiter='\t',quoting=csv.QUOTE_NONE):
    l=row['sense']
    if l not in inspected:continue
    if row['result'] in ('held for review','still circular') or len(inspected[l])>1:
        new['reviews'][l]=inspected[l]
new['baseCost']=run['old_pool_count']
new['added']=run['new_starts']
new['expanded']=run['expanded']
new['longer']=[r['sense'] for r in csv.DictReader((out/'audit.tsv').open(),delimiter='\t',quoting=csv.QUOTE_NONE) if r['result']=='derived' and len(r['reading'].split())>len(r['before'].split())]
new['showcase']=['organism_s1']+[r['new_start'] for r in csv.DictReader((out/'payments.tsv').open(),delimiter='\t',quoting=csv.QUOTE_NONE)]
for label in ['farm_s1','ankle_s1','anger_s1','wood_s1']:
    if len(new['showcase'])<4 and label in new['longer']:new['showcase'].append(label)
z['variants']['shared']=dict(**new,impacts=[],priority=[])
sub(olddata,compressed(z))
sub("function zInit(key='refined')","function zInit(key='shared')")
sub("if(variant&&key!=='refined'){","if(variant&&key!=='refined'&&key!=='shared'){")
sub("const refined=key==='refined';","const shared=key==='shared',refined=shared||key==='refined';")
sub("z.prior=new Map(ZDATA.edits.map(row=>[row[0],row]));","""z.prior=new Map(ZDATA.edits.map(row=>[row[0],row]));
 if(shared)for(const row of ZDATA.variants.refined.edits)z.prior.set(row[0],row);""")
sub("...ZDATA.edits.filter(r=>!z.changed.has(r[0]))","...[...z.prior.values()].filter(r=>!z.changed.has(r[0]))")
sub("z.home=refined?", "z.home=shared?byLabel.get('organism_s1'):refined?")
sub("z.lists.wider=['Broader replacements',z.starts.filter(a=>a[1]==='broader')","z.lists.wider=[shared?'Shared starting senses':'Broader replacements',z.starts.filter(a=>a[1]===(shared?'shared':'broader'))")
sub("z.lists.choices=['Direction of the break',","z.lists.choices=[shared?'Senses freed together':'Direction of the break',")
sub("z.replaces=new Map();","""if(shared){
   z.lists.longer=['Expanded definitions',z.longer.map(l=>byLabel.get(l)),'Depth before → after'];
   z.lists.recheck=['Still circular',z.starts.filter(a=>a[1]==='still circular').map(a=>a[0]),'Depth before → after'];
   z.lists.review=['Editorial review',z.starts.filter(a=>a[1]==='held for review').map(a=>a[0]),'Depth before → after']
  }
  z.replaces=new Map();""")
sub("cut<0?'refined':raw.slice","cut<0?'shared':raw.slice")
sub("['fast','window','compact','refined'].includes", "['fast','window','compact','refined','shared'].includes")
sub("ZC.key==='refined'?(", "['shared','refined'].includes(ZC.key)?(")
sub("if(z.key!=='refined')return '';","""const shared=z.key==='shared';
 if(!shared&&z.key!=='refined')return '';""")
sub("if(fresh&&entry&&entry[2]!=='broader')","if(fresh&&entry&&!['broader','shared'].includes(entry[2]))")
sub('<b>Study VI</b>',"<b>Study ${shared?'VII':'VI'}</b>")
sub('if(derivations.length)txt+=',"""if(shared&&D[i].l==='organism_s1')txt+=`<section class="svBox"><strong>How the loop was broken</strong><p>The old reading of ${zLink(byLabel.get('alive_s1'),'alive')} led through <i>possess → attribute → individual</i> back to organism. Now it means “having life.” Follow ${zLink(byLabel.get('have_s2'),'have')} and ${zLink(byLabel.get('life_s4'),'life')} to see where it ends.</p><p>The formula above is retained for comparison. This edition uses the English prerequisites, so organism is no longer a model stop.</p></section>`;
 if(shared&&derivations.length)txt+=`<section class="svBox"><strong>One start in place of ${fmt(derivations.length)}</strong><p>${esc(entry[4])}</p><p>Remove this sense and hold the other starts fixed. The smallest replacement set from Study VII needs ${fmt(derivations.length)} senses.</p><div>${derivations.map(j=>zLink(j)).join(' · ')}</div><p><b>${fmt(derivations.length-1)} fewer ${derivations.length===2?'start':'starts'}</b> in this comparison. Different comparisons may overlap.</p></section>`;
 else if(derivations.length)txt+=""")
sub('if(preferred.length)txt+=',"""if(shared&&preferred.length)txt+=`<p class="zcCall"><b>Shares a starting sense</b><br>${preferred.map(j=>zLink(j)).join(' · ')}<br>This entry is part of a minimum replacement set if the shared start is taken away.</p>`;
 else if(preferred.length)txt+=""")
sub("Single replacements in Study VI (","Single replacements in Study ${shared?'VII':'VI'} (")
sub("loop.length&&z.roots.get(i)?.[1]!=='broader'", "loop.length&&!['broader','shared'].includes(z.roots.get(i)?.[1])")
sub("if(z.key==='refined'){","if(['refined','shared'].includes(z.key)){")
sub("if(root?.[1]==='broader')badge='Broader start';","""if(root?.[1]==='shared')badge='Shared start';
  else if(root?.[1]==='broader')badge='Broader start';
  else if(root&&z.H[i]===0)badge='English start';
  else if(z.key==='shared'&&d.l==='organism_s1')badge='English derivation';""")
sub('const why={broader:',"const why={shared:'This is an additional supplied sense in the shared reading.',broader:")
sub("root[1]==='broader'?'Return if reopened'","['shared','broader'].includes(root[1])?'Return if reopened'")
sub("const z=ZC,refined=z.key==='refined',a=refined?z.report.compact", "const z=ZC,shared=z.key==='shared',refined=z.key==='refined',a=shared?z.report.refined:refined?z.report.compact")
sub("${refined?'Study VII · Compared", "${shared?'Study VIII · Compared with Study VII':refined?'Study VII · Compared")
sub("${refined?'From general to specific'", "${shared?'Shared foundations':refined?'From general to specific'")
sub("Object.entries({refined:'Refined'", "Object.entries({shared:'Shared',refined:'Refined'")
sub('${refined?`<div class="rfGuide">',"""${shared?`<div class="rfGuide"><span><b>${fmt(z.lists.rescued[1].length)}</b> earlier starts defined &nbsp;·&nbsp; <b>${fmt(z.added)}</b> starts added</span><span>Try &nbsp;${z.showcase.slice(0,4).map(l=>zLink(byLabel.get(l),D[byLabel.get(l)].n)).join(' · ')}</span></div>
 <div class="svCost"><span>Earlier <b>1,233</b></span><span>Rewrites alone <b>${fmt(z.baseCost)}</b></span><span>With shared starts <b>${fmt(b.english)}</b></span><button class="tool" onclick="switchPage('coverage')">Coverage ↗</button></div>`:refined?`<div class="rfGuide">""")
sub('<summary>How to read the counts</summary>',"""<summary>How to read the counts</summary><p>Shared compares Study VIII with Refined. Every additional English start costs one. The 52 model and 31 other stops in Shared are counted separately. Removing a shared start can require several earlier starts to be supplied again. Those comparisons can overlap.</p>""")
sub('</head>',"""<style>.svCost{display:flex;align-items:center;flex-wrap:wrap;gap:6px 22px;margin:-4px 0 12px;padding:4px 12px;color:var(--soft);font-size:14px}.svCost b{font-family:var(--mono);color:var(--ink)}.svCost button{margin-left:auto}.svBox{background:#eef5ec;border:1px solid #cadfca;border-radius:14px;padding:16px 20px;margin:12px 0;font-size:15px}.svBox strong{font:21px var(--serif);color:#0c5c4c}.svBox p{margin:8px 0}.svBox p:last-child{margin-bottom:0}.zc .zcMark{overflow-wrap:anywhere}.zcSwitch.seg{flex-wrap:wrap}@media(max-width:750px){.svCost{display:grid;grid-template-columns:1fr auto;align-items:center}.svCost span{display:flex;gap:6px;justify-content:space-between}.svCost button{grid-column:2;grid-row:1/4}}</style></head>""")
sub("const CV={key:'refined'","const CV={key:'shared'")
sub("const cvNames={refined:", "const cvNames={shared:'Shared',refined:")

sub("'Rank zero grants 53 formula terminals","c.key==='shared'?'Rank zero grants 52 model stops and 31 unlinked entries. Organism now has English prerequisites.':'Rank zero grants 53 formula terminals")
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
"""+css+"""</style></head><body><header>Acyclic Dictionary<span>Study VIII · Coverage</span></header><main id="page">Opening table…</main>
<footer>Jason K. Resch · <a href="https://github.com/jasonkresch/acyclic-dictionary/tree/mathematical-kernel/results/kernel-8">Methods and data</a> · <a href="https://wordnet.princeton.edu/">Princeton WordNet 3.0</a> · <a href="https://wordnet.princeton.edu/downloads#glosstag">Princeton WordNet Gloss Corpus</a>
<details><summary>Source and license</summary><pre id="notice"></pre></details></footer><script>
const $=id=>document.getElementById(id),fmt=n=>n.toLocaleString('en-US'),esc=x=>String(x).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;').replaceAll("'","&#39;");
"""
edition=json.JSONDecoder().raw_decode(s.split('const notices=',1)[1])[0]
notice='\n\n'.join(k+'\n'+str(v) for k,v in edition.items())
assert 'Princeton' in notice,(list(edition),notice[:100])
prefix+='$("notice").textContent='+json.dumps(notice).replace('<','\\u003c')+';\n'
light.write_text(prefix+code(cv)+'\ncvInit().then(cvPage).catch(e=>{$("page").textContent=e.message})\n</script></body></html>')
print(full.stat().st_size,light.stat().st_size)
