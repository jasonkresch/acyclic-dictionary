"""Reuse the pinned tree, lookup, kernel and coverage widgets in a single-edition reader."""
import base64, gzip, hashlib, json, struct, sys
from pathlib import Path

source, work, output = map(Path, sys.argv[1:])
root = Path(__file__).resolve().parent
assert hashlib.sha256(source.read_bytes()).hexdigest() == "71e2aa0b25f9599331a492519a766475dfea6f6f1680aba8e171b2e9199012b7"
lines = source.read_text().split('\n')

def part(a,b):
    return '\n'.join(lines[a-1:b])+'\n'

def assemble(blocks):
    return ''.join(block if isinstance(block,str) else part(*block) for block in blocks)

nav = """<nav id="tabs" aria-label="Dictionary tools">
<button data-page="explore" onclick="go(cur)"><i data-i="book"></i>Dictionary</button>
<button data-page="math" onclick="pOpen('math')"><span class="kSigma">∑</span>Kernel</button>
<button data-page="grammar" onclick="pOpen('grammar')">Grammar</button>
<button data-page="fields" onclick="pOpen('fields')">Particles</button>
<button data-page="coverage" onclick="coverage()"><i data-i="steps"></i>Coverage</button></nav>
"""
header=assemble([(1,388),(433,482),(root/'reader.css').read_text(),'</style></head>\n',(484,491),nav,(493,499)])
header=header.replace('Compact · Acyclic Dictionary','Acyclic Dictionary').replace('Show original wording with a separate sense key','Show sense labels alongside the wording')
# The line spans refer to the immutable input verified above. Keep the original
# offline typography and tree controls. Do not ship the source datasets.
js=assemble([
 (502,523),(528,530),(595,595),(605,660),(718,718),(747,764),
 (1680,1706),(1708,1719),(1721,1721),'     if(t.contextual)flags|=2;\n',
 (1723,1725),'     flags|=P.flags[j];\n',(1727,1801),(1806,1810),(1814,1819),(1831,1835),
 (1837,1899)," `\n}\n",(1905,1963),
 """ if(x==='math')return `${pOverview()}<h2>Notation by module</h2>
 <p>Choose a module to see its symbols and the words that use them. Some formulas use a general mathematics tag.</p>
 ${pModuleGrid()}<p>Explore ${pLink('nand','the NAND construction')} or ${pLink('experience','the evidence example')}.</p>`;
 """,
 (1966,1997),(2046,2142),
 (2146,2260),(2262,2263),' for(const en of [false]){\n',(2265,2321),
 " const switcher='';\n",(2323,2391),' `\n',(2396,2569),
 (2804,2822),
 """ const flag=c.den==='all'?'All terminal senses are ranked.':'Rank zero supplies the model and grammar-only entries.';
 """,
 (2825,2890),
 (root/'app.js').read_text()
])
js=js[:js.index('function pRanked(x)')]+(root/'ranking.js').read_text()+js[js.index('function pReach(x)'):]
for a,b in [
 ("return [...seen].sort(pSort)", "return [...seen].sort(compareUse)"),
 ("const all=kind==='reach',ends=kind==='ends',out=kind==='out';","const all=kind==='reach',ends=kind==='ends',out=kind==='out'; P.sorted=all||out; P.lastListing=kind; P.lastRoot=x;"),
 ("Ordered by the number of direct inputs, then by sense ID. A category badge adds no word to this count.","Every entry listed here directly uses the selected sense."),
 ('<p class="meta">${msg}</p>', '''<p class="meta">${msg}</p>${P.sorted?rankMenu('listRank')+'<p class="meta">'+rankings[priority][1]+(priority==='typical'?' Direct uses count distinct groups of synonyms.':'')+'</p>':''}'''),
 ('<span>${esc(pSummary(x))}</span>', '<span>${pSnippet(x)}</span>'),
 ('<strong>${pCount(x)}<small> inputs</small></strong>', '<strong class="pMetric">${pMetric(x)}</strong>'),
 ('<div class="seg" id="levels">', '''${rankMenu('treeRank')}<div class="seg" id="levels">'''),
 ('const children=links.slice(0,4).map','const children=(side<0?links.slice(0,4):pPreview(x)).map'),
 ('links.slice(0,4).forEach((x,j)=>branch','(side<0?links.slice(0,4):pPreview(root.x)).forEach((x,j)=>branch'),
 ('<small>${esc(tag)}${extra', '<small>${esc(n.side>0&&pWord(x)?rankBadge(x,tag):tag)}${extra'),
 ('Highest input counts first on the right','Up to four per side'),
 ("'Up to four per side · most inputs first on the right'","'Up to four per side · '+rankings[priority][0]"),
 ("being been have has had do","being been have has had having do"),
 ('<button class="gTagged" title=', '<button type="button" class="gTagged" title='),
 ("function gInit(){",'''gRules.to=['','In “walk to town” this marks a destination. In “give it to Lee” it marks a recipient. In “to think” it introduces an infinitive.'];
gRules.of=['R(x,y)','Compare a part of a machine, a cup of tea and a portrait of a person. The relation may be part to whole, container to contents, or image to subject.'];
for(const w of ['have','has','had','having'])gRules[w]=['','Before a past participle this form can mark the perfect, as in “has been” or “having written”. In “has a book” it expresses possession. Other readings are possible.'];
function gInit(){'''),
 ("only the source’s grammar tags","only the recorded grammar tags"),
 ("Rows use the original Grammar tag, including questionable uses.","Rows include source tags, reviewed auxiliaries and inferred grammatical forms. Some tags remain uncertain."),

 ("page==='compact'?zGo(i):go(i)", "go(i)"),
 ("pEnglish(id==='grammar-en'||id.startsWith('form-en-'));",""),
 ("P.english?D[x].d:rDeps(x)","rDeps(x)"),
 ("P.english?D[x].in:P.reverse[x]","P.reverse[x]"),
 ("P.english?D[x].d.length:P.degree[x]","P.degree[x]"),
 ("Shown in Study III order.","Shown in prerequisite order."),
 ("P.english?'English definitions':'Model dependencies'","'Definition tree'"),
 ("return extra.length?[...extra,...ds]:ds","return extra.length?(P.direct.has(x)?[...extra,...ds]:[...ds,...extra]):ds"),
 ("'No earlier senses · kernel and further assumptions'","'Kernel and further assumptions'"),
 ("The selected view controls which senses have an active grammar connection.","Examples and dotted lookup links do not count as word prerequisites."),
 ("From the 13 English cases","Review grammar on kernel paths"),
 ("The order is fixed within each edition.",""),
 ('<div class="cvEditions">${choices}</div>',""),
 ("gRules[f.key])return","Object.hasOwn(gRules,f.key))return"),
 ("'Starting sense · source gloss'","'Starting sense'"),
 ("'Depth '+D[i].h","(D[i].h?'Depth '+D[i].h:pMark(i)[1])"),
 ("the studies.","the dictionary."),
 ("the recorded study.","the word links."),
 ("if(!f)return en?GR.english:GR.model;","if(!f)return GR.model;"),
 ("<b>◆</b> Start &nbsp; ◇ Unlinked","<b>◆</b> Start &nbsp; ¶ Grammar"),
 ("if(!P.english&&P.direct.has(x))extra.push('math');","if(P.direct.has(x))extra.push('math');"),
 ("<button class=\"kText\" onclick=\"details(cur)\">Inspect annotations","<button class=\"kText\" onclick=\"details(cur)\">Inspect inputs")
]:
    assert a in js, a
    js=js.replace(a,b)
payload=base64.b64encode((work/'data.gz').read_bytes()).decode('ascii')
output.parent.mkdir(exist_ok=True,parents=True)
output.write_text(header+'<script type="application/octet-stream" id="dataset">\n'+
                  '\n'.join(payload[k:k+64000] for k in range(0,len(payload),64000))+
                  '\n</script>\n<script>\n'+js+'\nboot();\n</script></body></html>\n')
print(output,output.stat().st_size)

# Keep the existing small-table URL useful. Its rows are taken from the very
# same data block as the full reader, including the current glosses.
with gzip.open(work/'data.gz','rb') as f:
    data=json.loads(f.read(struct.unpack('<I',f.read(4))[0]))
rows=data['coverage']['terms']
ids={x[0] for x in rows}
labels={}
edits={l:e['text'] for p in ['pairs.json','self.json','resolve.json','clarify.json']
       for e in json.loads((root/p).read_text()) for l in e['labels']}
with (work/'input.jsonl').open() as f:
    for i,line in enumerate(f):
        if i in ids:
            item=json.loads(line)
            labels[i]=[item[0],edits.get(item[0],item[4])]
def literal(obj):
    return json.dumps(obj,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
table=part(1,33).replace('Compact · Acyclic Dictionary','Starting senses · Acyclic Dictionary')
table+=part(433,482)+"""
header,footer{padding:18px 0}footer{color:var(--soft)}pre{white-space:pre-wrap;overflow-wrap:anywhere}
</style></head><body><header><div class="wrap brand">Acyclic Dictionary</div></header>
<main class="wrap" id="page"></main><footer class="wrap">Jason K. Resch · Princeton WordNet 3.0 · Princeton WordNet Gloss Corpus
<details><summary>Credits and licenses</summary><pre id="credits"></pre></details></footer><script>
"""+part(502,503)
table+=js[js.index('const CV={'):js.index('const cvLabel=')]
table+='CV.all={current:'+literal(data['coverage'])+'};CV.n='+str(data['coverage']['all'][-1])+';\n'
table+='const labels='+literal(labels)+';\n'
table+="""const cvLabel=i=>labels[i][0],cvGloss=i=>labels[i][1],cvExisting=()=>false;
function cvLink(i){cvMove(CV.rows.findIndex(r=>r[0]===i)+1,true)}
"""
table+="$('credits').textContent="+literal('\n\n'.join(k+'\n'+str(v) for k,v in data['notices'].items()))+';\n'
table+=js[js.index('function cvRate('):js.index('// One graph serves')].replace('read its original gloss','read its gloss')
table+='cvPage();\n</script></body></html>\n'
output.with_name('Acyclic-Dictionary-Shared-Coverage.html').write_text(table)
