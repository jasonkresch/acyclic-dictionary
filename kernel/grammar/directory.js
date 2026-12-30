// Both the tag directory and the contextual examples use the original gloss offsets.
const gChips=keys=>keys.map(k=>GR.by.get(k)?pLink(gId(GR.by.get(k)),k):'').join(' ');
function gPage(){
 const x=P.id,t=pExtra(x),f=t.form,en=P.english,active=gUsers(x);
 document.title=t.title+' · Grammar · Acyclic Dictionary';
 const switcher=`<div class="seg">${[false,true].map(v=>`<button class="${v===en?'on':''}" aria-pressed="${v===en}" onclick="pOpen('${f?gId(f,v):v?'grammar-en':'grammar'}')">${v?'English':'Model'}</button>`).join('')}</div>`;
 const tryWords=f?gChips(['every','without','worth']):gChips(['and','every','without','worth','charge','607']);
 const panel=f?gExamples(f):gDirectory();
 $('page').innerHTML=`<article class="panel pPage">${pBar()}<div class="pHeading">
 <div><div class="caption">${f?'Grammar · tagged form':'Reading rules'}</div><h1>${esc(t.title)}</h1>
 <div class="gLine">${switcher} ${f?pLink(gHub(),'All forms ↗'):'<button class="kText" onclick="gSave()">Save audit TSV ↓</button>'}</div></div>
 <div><p class="pLead">${esc(t.description)}</p>
 ${t.notation?`<div class="kMath">${esc(t.notation)}</div><small>Candidate for this reading only. No substitution has been scored.</small>`:''}
 <div class="pShortcuts">${tryWords}</div></div></div>
 <section class="gSection">
 ${f?`<p><b>${fmt(f.raw)}</b> tagged spans in ${fmt(f.records)} stored glosses · ${fmt(f.all.length)} sense labels · ${fmt(active.length)} active here</p>
 <p class="meta">Original forms include ${esc([...f.variants].join(' / '))}. A spelling can play other roles. The examples highlight only the source’s grammar tags.</p>`:
 `<div class="gCounts"><div><b>${fmt(GR.rows.length)}</b>forms</div><div><b>${fmt(GR.raw)}</b>tagged spans</div><div><b>${fmt(GR.records)}</b>stored glosses</div><div><b>${fmt(active.length)}</b>active senses</div></div>
 <div class="gLine gReview"><button class="kText" onclick="gProbe()">Inspect the 31 glosses with only grammar tags ↗</button> <button class="kText" onclick="document.getElementById('gLogic').scrollIntoView({behavior:'smooth',block:'center'})">Try the quantifier test ↓</button></div>
 <p class="meta">Rows use the original Grammar tag, including questionable uses. Case variants share a row. Tags count once per stored gloss. Several distinct senses can share a gloss. The selected view controls which senses have an active grammar connection.</p>`}
 ${panel}</section>${mapShell()}<section class="pEssays">${gDiscussion(f)}</section></article>`;
 if(f)gShowCases(0);else gFilter(0);
 initGraph()
}
function gDirectory(){
 return `<div class="gControls"><input type="search" aria-label="Find a grammar form" id="gFind" placeholder="Find a form, e.g. without" oninput="gFilter(0)">
 <select aria-label="Filter by possible role" id="gKind" onchange="gFilter(0)"><option value="">All possible roles</option>${Object.entries(gKinds).map(([k,v])=>`<option value="${k}">${esc(v[0])}</option>`).join('')}</select>
 <select aria-label="Filter by notation" id="gRule" onchange="gFilter(0)"><option value="">All forms</option><option value="candidate">Has notation</option><option value="unmapped">Needs interpretation</option><option value="13">From the 13 English cases</option></select>
 <select aria-label="Order grammar forms" id="gSort" onchange="gFilter(0)"><option value="">Most spans</option><option value="active">Most active senses</option><option value="alpha">A to Z</option><option value="rare">Fewest spans</option></select></div>
 <div id="gRows"></div>`
}
function gPager(start,total,size,call){
 return `<div class="pPager"><button class="tool" ${!start?'disabled':''} onclick="${call}(${start-size})">Previous</button><small aria-live="polite">${total?fmt(start+1)+'–'+fmt(Math.min(start+size,total))+' of '+fmt(total):'No matches'}</small>
 <button class="tool" ${start+size>=total?'disabled':''} onclick="${call}(${start+size})">Next</button></div>`
}
function gFilter(n){
 const needle=$('gFind').value.trim().toLowerCase(),kind=$('gKind').value,s=$('gSort').value,rule=$('gRule').value,field=P.english?'english':'model';
 const flagged=new Set(GR.affected.flatMap(i=>gForms(i).map(pair=>pair[0])));
 const rows=GR.rows.filter(f=>(!kind||kind===f.kind)&&f.key.includes(needle)&&(!rule||(rule==='13'?flagged.has(f):!!gRule(f)[0]===(rule==='candidate'))));
 if(s==='alpha')rows.sort((a,b)=>a.key.localeCompare(b.key,'en'));
 if(s==='rare')rows.sort((a,b)=>a.raw-b.raw);
 if(s==='active')rows.sort((a,b)=>b[field]-a[field]);
 if(needle)rows.sort((a,b)=>Number(b.key===needle)-Number(a.key===needle));
 const size=10;
 $('gRows').innerHTML=`<div class="gRow gHead"><span>Form</span><span>Possible role</span><span>Candidate</span><span>Spans</span><span>Active senses</span></div>`+
 rows.slice(n,n+size).map(f=>`<button class="gRow" onclick="pOpen('${gId(f)}')"><b>${esc(f.label)} ↗</b><span>${esc(gKinds[f.kind][0])}</span><span>${esc(gRule(f)[0]||'—')}</span><span>${fmt(f.raw)}</span><span>${fmt(f[field])}</span></button>`).join('')+gPager(n,rows.length,size,'gFilter')
}
function gExamples(f){
 const local=byName.get(norm(f.key))||[];
 return `<div class="gControls"><input type="search" id="gSearch" aria-label="Find an example sense" placeholder="Filter by word or sense ID" oninput="gShowCases(0)">
 <select id="gScope" aria-label="Example status" onchange="gShowCases(0)"><option value="">All glosses</option><option value="live">Active only</option><option value="refs">Reference only</option></select>
 ${local.length?`<button class="tool" onclick="showList('Same spelling',byName.get(norm(pExtra(P.id).form.key)),'These entries share a spelling. A grammar tag on one occurrence does not apply to every sense.')">Same spelling · ${local.length}</button>`:''}</div><div id="gCases"></div>`
}
function gHighlight(i,f){
 const [gloss,,ts]=def(i);let out='',at=0;
 for(const [a,b,,k] of ts)if(k===3&&gloss.slice(a,b).toLowerCase()===f.key&&a>=at){
    out+=esc(gloss.slice(at,a))+'<mark>'+esc(gloss.slice(a,b))+'</mark>';at=b
 }
 return out+esc(gloss.slice(at))
}
function gShowCases(n){
 const f=pExtra(P.id).form,needle=norm($('gSearch').value),scope=$('gScope').value,size=6;
 if(!n){
   const flagged=new Set(GR.affected);
   const list=f.all.filter(i=>(!needle||norm(D[i].l).includes(needle))&&(!scope||gLive(i)===(scope==='live')));
   GR.cases=[...list.filter(i=>flagged.has(i)),...list.filter(i=>!flagged.has(i))]
 }
 $('gCases').innerHTML=GR.cases.slice(n,n+size).map(i=>`<button class="gCase" onclick="go(${i})"><span><b>${esc(D[i].l)} ↗</b><small>${gLive(i)?'Active':P.english||!P.direct.has(i)?'Reference · start':'Reference · formula'}</small></span><span>${gHighlight(i,f)}</span></button>`).join('')+gPager(n,GR.cases.length,size,'gShowCases')
}
function gDiscussion(f){
 return `<h2>What does grammar supply?</h2>
 <p>“The dog chased the cat” and “The cat chased the dog” have the same words. English word order tells us which animal chased the other. A language might use a case ending instead. Both can encode the argument order in <i>chase(x, y)</i>.</p>
 <p>Words such as “every” can do another job. They say how widely a property applies. Try changing the set below. Each disc is one member of A. A filled disc also belongs to B.</p>
 <div id="gLogic">${gLogic()}</div>
 <p>Each row is one possible reading. A formula needs a domain and a choice of scope. The force of a word inside an idiom may belong to the entire phrase.</p>
 <h2>What happened to the 54 cases?</h2>
 <p>In the archived model, ${P.catalog.get('only').length} senses have paths that end in mathematics alone. If active grammar tags also count as inputs, ${GR.remaining.length} remain. All ${GR.affected.length} affected entries use English. The remaining entries still depend on their declared mathematical assumptions.</p>
 <div class="pShortcuts">${GR.affected.map(i=>pLink(i,D[i].l)).join('')}</div>
 <p class="meta">This comparison uses the archived model regardless of the selected view. The Grammar tree follows the active glosses in the selected view. The index also retains reference glosses for inspection.</p>`
}
GR.discs=[true,false,true,false];
function gTruth(bits){
 const n=bits.filter(Boolean).length;
 return [['every','A ⊆ B',n===bits.length],['some','A ∩ B ≠ ∅',n>0],['no','A ∩ B = ∅',n===0],['most','|A ∩ B| > |A ∖ B|',n*2>bits.length]]
}
function gLogic(){
 return `<div class="gLogic"><div class="gDiscs">${GR.discs.map((on,i)=>`<button aria-label="Toggle member ${i+1}" aria-pressed="${on}" onclick="gToggle(${i})">${i+1}</button>`).join('')}</div>
 <div aria-live="polite">${gTruth(GR.discs).map(([k,op,v])=>`<div>${pLink(gId(GR.by.get(k)),k)} <span>${esc(op)}</span> <b>${v?'True':'False'}</b></div>`).join('')}</div></div>`
}
function gToggle(i){
 GR.discs[i]=!GR.discs[i];$('gLogic').innerHTML=gLogic();$('gLogic').querySelectorAll('.gDiscs button')[i].focus({preventScroll:true})
}

// Probe the information carried by whole glosses made entirely of grammar spans.
// These are illustrative parses for review. They create no lexical definitions.
const gParses=new Map([
 ['ten 10s',['Arithmetic','10 × 10 = 100','Read the plural as a count of equal groups.']],
 ['twelve dozen',['Arithmetic','12 × 12 = 144','One dozen supplies the group size 12.']],
 ['a billion',['Arithmetic','10⁹','Use the short-scale convention. The sense label and the convention matter.']],
 ['before anything else',['Order','∀y ∈ S ∖ {x}, x ≺ y','Supply the comparison set S and a strict order. This version assumes a unique first item.']],
 ['one behind the other',['Space','(p₁ − p₂) · u < 0','Take u to point forward. This tests depth only. Tandem alignment would need a lateral tolerance.']],
 ['one from the other',['Relation','R(x,y), x ≠ y','The participants are distinct. Which separation or distinction applies is still open.']],
 ['without anybody else or anything else',['Absence','¬∃y ∈ S (y ≠ x ∧ accompanies(y,x))','Requires an interpretation of accompaniment and a domain S.']],
 ['in accordance with',['Relation','Conforms(x, r)','This only names a relation. The standard r and the test of conformity are still missing.']],
 ['except that',['Scope','P subject to exception Q','The host claim and scope of the exception have to be supplied. No single truth function is assumed.']],
 ['as yourself',['Reference','role(x) = self(addressee)','A schematic reading requires a conversational role, an addressee and a criterion for identity.']],
 ['of or concerning this',['Reference','About(x, d₁)','Resolve the demonstrative d₁ and the topic relation.']],
 ['of or concerning this or that',['Reference','About(x, d₁) ∨ About(x, d₂)','Supply the intended referents and the relevant topic relation.']],
 ['on that',['Reference','On(x, d)','Resolve d. The preposition may be spatial or abstract.']],
 ['to that',['Reference','To(x, d)','Resolve d and whether the relation indicates a target, destination or another role.']],
 ['with that or this or it',['Reference','∃d ∈ D, With(x, d)','The context supplies the possible referents D and the sense of “with.”']]
]);
function gProbeRows(){
 const grouped=new Map;
 for(const i of GR.zero)onList(grouped,def(i)[0],i);
 return [...grouped].map(([s,ids])=>[s,ids,...gParses.get(s)])
}
function gProbeTSV(){
 const head=['gloss','sense_ids','role','illustration','assumptions'];
 return [head,...gProbeRows().map(([s,ids,...rest])=>[s,ids.map(j=>D[j].l).join(' '),...rest])].map(r=>r.join('\t')).join('\n')+'\n'
}
function gProbe(){
 modal('When every word was tagged as grammar',`<p>${GR.zero.length} entries had zero lexical inputs despite being ordinary glosses. These ${gProbeRows().length} distinct phrases show the range of the tag. The interpretations below are examples for review. None changes the recorded study.</p>
 ${gProbeRows().map(([s,ids,k,expr,note])=>`<section class="gProbe"><small>${k}</small><h3>${esc(s)}</h3><div class="kMath">${esc(expr)}</div><p>${esc(note)}</p>
 <div class="pShortcuts">${ids.map(i=>pLink(i,D[i].l)).join('')}</div></section>`).join('')}`)
}
function gSmallProbe(i){
 if(!GR.zero.includes(i))return '';
 const [k,expr,note]=gParses.get(def(i)[0]);
 return `<div class="gSample"><small>${k} · illustrative reading</small><div class="kMath">${esc(expr)}</div>${esc(note)} <button class="kText" onclick="gProbe()">See all 31 cases ↗</button></div>`
}
