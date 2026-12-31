"""Replace the offline payload, preserving the reader, notation and tagged tokens."""
import re,base64,gzip,json,sys,struct,hashlib
from pathlib import Path
from presentation import public_notes,reader_display,coverage_display
w,dest=map(Path,sys.argv[1:])
here=Path(__file__).resolve().parent
html=(w/'source.html').read_text()
assert hashlib.sha256(html.encode()).hexdigest()=='3e120d0e6cd55cb0ecd1da57df88d33bdd7e76e3a35198a8f76dfac68f0dd84c'
table=(w/'table.html').read_text()
def swap(a,b):
    global html
    assert html.count(a)==1,a
    html=html.replace(a,b)
def js(x):return json.dumps(x,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
def array(s):return [s[k:k+64000] for k in range(0,len(s),64000)]
def b64(b):return base64.b64encode(b).decode()
def load(p):return json.loads((w/p).read_text())
data=load('eval.json')
terms=data['terms']
forms=set(data['forms'])
n=len(terms)-83
base=html.index('id="dataset">')+len('id="dataset">')
html=html[:base]+'\n'+'\n'.join(array(b64((w/'data.gz').read_bytes())))+'\n'+html[html.index('</script>',base):]
a=html.index('const readerNotes=')
b=html.index('const encodedAudit=')
c=html.index('// The audit uses separate records.')
notes=json.loads(html[a+len('const readerNotes='):b].strip().rstrip(';'))
audit=json.loads(gzip.decompress(base64.b64decode(''.join(re.findall("'([A-Za-z0-9=+/]+)'",html[b:c])))))
# Apply the rule to every year, including those that do not end in 00.
notes['notes']['gregorian_calendar_s1'].update(
    formula='Leap(y) ⇔ (4 ∣ y) ∧ ((100 ∤ y) ∨ (400 ∣ y))',
    note='Here y is the year number. The symbol ∣ means “divides evenly” and ∤ means “does not divide evenly”. Every fourth year is a leap year, except that a century year must also be divisible by 400.')
plan=load('plan.json')
rev={};labelids={}
for i,line in enumerate((w/'source.jsonl').open()):
    label=line.split('"',2)[1];labelids[label]=i
    if str(i) in plan:rev[label]=plan[str(i)]
for l in set(rev)&set(notes['links']):
    text,ds,spans=rev[l]
    # Only keep supplementary links with valid offsets. Active links take priority.
    links=[(x,y,word,k) for x,y,word,k in notes['links'][l] if text[x:y]==word and labelids.get(k) not in ds and not any(p<y and x<q and refs for p,q,refs,_,_ in spans)]
    if links:notes['links'][l]=links
    else:del notes['links'][l]
print('Review notation overlap',sorted(set(rev)&set(notes['notes'])))
live={l for l,t in terms.values()}
audit['senses']=[r for r in audit['senses'] if r[0] in live]
assert len(audit['senses'])==n+31
for row in audit['senses']:
    if row[0]=='human_s1':
        row[-1]='The symbol ∈ can express membership. Deciding which organisms belong to the genus Homo requires biological evidence.'
audit['forms']=[r for r in audit['forms'] if r[1] in forms]
new=sorted(forms-{r[1] for r in audit['forms']})
print('New forms',new)
for k,key in enumerate(new,2495):
    if key.isdecimal():desc=['literal','quantity',key,'The numeral denotes this integer. A date also requires a calendar.']
    else:desc=['uncertain','language','','Its use in this construction needs review.']
    audit['forms'].append([k,key,*desc])
audit['summary']=data['summary']
audit['places']=data.get('places',[])
audit['extras']=data['extras']
public_notes(audit)
encoded=b64(gzip.compress(js(audit).encode(),compresslevel=9,mtime=0))
html=html[:a]+'const readerNotes='+js(notes)+';\nconst encodedAudit=[\n'+',\n'.join("'"+s+"'" for s in array(encoded))+"\n].join('');\n"+(here/'view.js').read_text()+'\n'+html[c:]
swap('const {senses,forms,summary,scope}=await new Response(stream).json();','const {senses,forms,summary,scope,places,extras}=await new Response(stream).json(); Object.assign(CR,{places,extras});categoryInit();')
swap('const f=GR.rows[n];','const f=GR.by.get(key);')
swap('MA.words.size!==531','MA.words.size!=='+str(n+31))
swap("let priority='typical';", "let priority='reach';")
swap('if(byLabel.has(v))ids.add(byLabel.get(v));for(const i of byName.get(k)||[])',
     'if(byLabel.has(v))ids.add(byLabel.get(v));else if(ordinaryReadings.has(k))ids.add(byLabel.get(ordinaryReadings.get(k)));for(const i of byName.get(k)||[])')
swap('all 500 starts','all '+str(n)+' starts')
swap('all 2,495 forms',f'all {len(forms):,} forms')
swap('the 500 English starts','the '+str(n)+' English starts')
swap('The 500 supplied','The '+str(n)+' supplied')
swap('The 100 most frequent forms','A sample of 100 common forms')
swap('The published graph is unchanged.','These assessments add no prerequisites.')
swap('[0,100,200,300,400,500].map',js(data['ranks'])+'.map')
swap('const k=MA.rank/100,','const k='+js(data['ranks'])+'.indexOf(MA.rank),')
swap('rank:300};','rank:'+str(min(300,n))+'};')
swap("16:'Supplementary lookup'","16:'Supplementary lookup',17:'Editorial reading'")
swap("if(Object.hasOwn(MA.pages,P.id))","if(P.id==='countries')return categoryPage();\n if(Object.hasOwn(MA.pages,P.id))")
swap("page==='coverage'?'coverage':","(page==='coverage'||P.id==='countries')?'coverage':")
swap('<div class="definition">${html}</div>','<div class="definition">${html}</div>${categoryFlag(i)}')
swap('<h1>How much can you define?</h1>',"""<h1>How much can you define?</h1>${pLink('countries','Countries and continents ↗')}""")
swap("fmt(D.length)+' senses'","fmt(D.length)+' senses · "+str(len(data['extras']))+" editorial additions'")
swap('${fmt(c.n)} WordNet senses','${fmt(c.n)} senses')
swap("P.direct.has(i)?'Formula inputs':'Other inputs'","P.direct.has(i)?'Formula inputs':missing.every(j=>CR.cats.has(j))?'Category':'Other inputs'")
swap('All dictionary data, code and fonts', 'The geographic index uses <a href="https://github.com/mledoze/countries">mledoze/countries</a> under the <a href="https://opendatacommons.org/licenses/odbl/1-0/">Open Database License</a>. The <a href="https://github.com/jasonkresch/acyclic-dictionary/blob/mathematical-kernel/reader/category/countries.tsv">adapted country index</a> is available under the same license. The dictionary also includes additional entries for places, military service and the philosophical sense of person.</p><p>All dictionary data, code and fonts')
swap('const get=(k,d)=>{try{', "const checking=new URLSearchParams(location.search).get('checks')==='1';\nconst get=(k,d)=>{if(checking)return d;try{")
swap('put=(k,v)=>{try{', 'put=(k,v)=>{if(checking)return true;try{')
swap('Research archive and code ↗','Method and code ↗')
swap('tree/mathematical-kernel/reader">Method','tree/mathematical-kernel/reader/category">Method')
swap('The tree and coverage use the original inputs for those entries.','Only required inputs count toward coverage.')
swap("const note=reference?'Dotted underlines", "const note=d.s?'Starting senses have no prerequisites. Dotted underlines let you look up related meanings.':reference?'Dotted underlines")
dest.mkdir(parents=True,exist_ok=True)
(dest/'Acyclic-Dictionary-Shared.html').write_text(reader_display(html,n,len(forms),data['word_forms'],data['contextual']))
with gzip.open(w/'data.gz','rb') as f:
    coverage=json.loads(f.read(struct.unpack('<I',f.read(4))[0]))['coverage']
    names=json.loads(f.read(struct.unpack('<I',f.read(4))[0]))
table=table[:table.index('CV.all={current:')]+'CV.all={current:'+js(coverage)+'};CV.n='+str(coverage['all'][-1])+';\nconst labels='+js(terms)+';\n'+table[table.index('const cvLabel='):]
table=coverage_display(table,data['contextual'],len(forms),data['word_forms'],names)
(dest/'Acyclic-Dictionary-Shared-Coverage.html').write_text(table.replace('${fmt(c.n)} WordNet senses','${fmt(c.n)} senses'))

# The public test page runs without loading a second copy of the word graph.
checks = dest/'Reader-Checks.html'
if checks.exists():
    sample=min(100,n//2)
    expectations = dict(starts=n, total=f"{len(names):,}", sample=sample, covered=f"{coverage['lexical'][sample]:,}",
                        forms=f"{len(forms):,}", words=f"{data['word_forms']:,}",
                        thresholds=[next(k for k,v in enumerate(coverage['lexical'])
                                         if 100*v>=pct*len(names)) for pct in (50,90,95,99)])
    text, count = re.subn(r'^const release=.*?;$','const release='+js(expectations)+';',
                          checks.read_text(), flags=re.M)
    assert count == 1
    # Ensure the two test frames load the same edition as their expected counts.
    revision = hashlib.sha256((dest/'Acyclic-Dictionary-Shared.html').read_bytes()).hexdigest()[:12]
    text, count = re.subn(r'html\?checks=1(?:&v=[0-9a-f]+)?#organism_s1',
                          f'html?checks=1&v={revision}#organism_s1', text)
    assert count == 1
    checks.write_text(text)
