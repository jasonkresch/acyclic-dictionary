
const A={rows:[],by:new Map(),topic:'space',query:'',filter:'',domain:'',scope:'',limit:15,z:8,enabled:new Set(),px:45,py:75,theta:0,unit:1};
const aLevels={derived:'Derived',primitive:'Direct',model:'Within a model',key:'Element key',partial:'Partial',hold:'Review',off:'Disabled',none:'Open'};
const aRank=Object.keys(aLevels);
const aRefs={
 frame:['Frame','Origin, orientation and a choice of axes such as local up.'],
 region:['Regions','Relevant occupied points, surfaces and boundaries.'],
 motion:['Motion','A trajectory or change of position.'],
 scale:['Scale','Chosen distance, tolerance, threshold or reference level.'],
 context:['Context','Which observer, region, object or comparison matters here.'],
 time:['Time','Ordered instants, durations or an interval of observation.'],
 particle:['Particles','Atoms, nuclei and how to identify and count their protons. See each entry for any other required particle facts.'],
 constants:['Constants','Physical interpretation and values of the indicated constants.'],
 si:['SI','The SI reference quantities and defining conventions.'],
 matter:['Matter','Material, state or substance and its relevant properties.'],
 law:['Physical laws','The specified idealized laws and regime of applicability.'],
 convention:['Conventions','Specified standards, calendars and other shared choices.']
};
const aSources={first:'Kernel I',spatial:'Space',structure:'Mathematics',quantity:'Quantities',supplement:'Prepositions',elements:'Elements',molecules:'Molecules',particles:'Particles'};
async function aInit(){
 const el=$('atlasData'),block=new Blob([Uint8Array.from(atob(el.textContent),c=>c.charCodeAt(0))]);
 el.remove();Object.assign(A,await new Response(block.stream().pipeThrough(new DecompressionStream('gzip'))).json());
 A.names=Object.fromEntries([...K.modules.map(m=>[m.id,[m.name,m.description]]),...Object.entries(aRefs)]);
 A.enabled=new Set(Object.keys(A.names));
 for(const r of A.rows){
  r.i=byLabel.get(r.label);r.domain=r.Z?'elements':r.source;r.requires=[...r.modules,...r.anchors];
  if(r.i===undefined&&r.source!=='supplement')throw Error('Unknown sense');
  if(r.i!==undefined){r.english=def(r.i)[0];r.word=D[r.i].n}
  r.seed=!!D[r.i]?.s;r.find=norm([r.word,r.label,r.english,r.formula,r.family,r.note,r.audit,...r.requires,r.Z?A.elements[r.Z-1].name:''].join(' '));
  onList(A.by,r.label,r)
 }
 A.open=seeds.filter(i=>!A.by.has(D[i].l)).map(i=>({i,label:D[i].l,seed:true,domain:'none',level:'none',word:D[i].n,english:def(i)[0],requires:[],find:norm([D[i].l,def(i)[0],D[i].n].join(' '))}));
 aOrderInit();A.base=A.rows.filter(r=>r.seed);
 if(aScore(A.enabled).model!==A.stats.combined.starts.with_models)throw Error('Different starting sense counts');
}
function aOn(r,enabled=A.enabled){return r.requires.every(t=>enabled.has(t))}
function aScore(enabled){
 const keep=new Map();
 for(const r of A.base){
  const n=aRank.indexOf(r.level);
  if(aOn(r,enabled)&&n<(keep.get(r.label)??9))keep.set(r.label,n)
 }
 const upto=n=>[...keep.values()].filter(x=>x<=n).length;
 return {derived:upto(0),math:upto(1),model:upto(2),key:upto(3),seen:keep.size,keep}
}
function aPage(){
 if(mode===2){$('page').innerHTML='<section class="panel"><h2>Physical and mathematical readings</h2><p>These examples give away English meanings. They are hidden in anonymous mode.</p><button class="btn" onclick="setMode(0)">Show English and notation</button></section>';return}
 document.title='Physics and mathematics · Acyclic Dictionary';
 const tabs={space:'Spatial relations',elements:'Periodic table',units:'Natural units',molecules:'Molecules',particles:'Particles',route:'Reading order',coverage:'Kernel coverage'};
 $('page').innerHTML=`<section class="atlas">
 <div class="kFlex aHead"><div><div class="kCap">Mathematical kernel &nbsp; / &nbsp; Study II</div><h1>From words to equations</h1></div>
 <div class="kTools"><button class="btn outline" onclick="aNotes()">${icon('info')} Method</button><button class="btn" onclick="aJump()">${icon('list')} Browse formulas</button></div></div>
 <div class="aTabs">${Object.entries(tabs).map(([k,t])=>`<button aria-pressed="${A.topic===k}" onclick="A.topic='${k}';aPage()">${t}</button>`).join('')}</div>
 <div id="aDemo"></div><div id="aStatus"></div>
 <section id="aBrowse">
 <div class="kFlex"><h2>English &amp; notation</h2><div class="kTools"><button class="kText" onclick="aClear()">Clear filters</button><button class="kText" onclick="aCSV()">Save CSV ↓</button></div></div>
 <div class="aSearch"><input type="search" id="aFind" aria-label="Search mathematical annotations" placeholder="Sense, phrase, symbol or assumption…" value="${esc(A.query)}">
 ${[['domain','All subjects',aSources],['scope','All proposals',{starts:'Starting senses',other:'Other WordNet senses',supp:'Supplement',new:'New proposals',remain:'Remaining starts'}],['filter','All statuses',{...aLevels,keyOnly:'Added by keys',math:'Math only',modelOnly:'Added by models',live:'Enabled formulas'}]].map(([id,label,items])=>`<select id="a${id}" aria-label="${label}" onchange="A.${id}=this.value;A.limit=15;aResults()"><option value="">${label}</option>${Object.entries(items).map(([k,t])=>`<option value="${k}" ${A[id]===k?'selected':''}>${t}</option>`).join('')}</select>`).join('')}</div>
 <div id="aCount" class="kHelp" aria-live="polite"></div><div id="aCards"></div><div id="aMore"></div>
 </section></section>`;
 $('aFind').oninput=e=>{A.query=e.target.value;A.limit=15;aResults()};
 if(A.topic==='space')aSpace();else if(A.topic==='elements')aElements();else if(A.topic==='units')aUnits();else if(A.topic==='molecules')aMolecules();else if(A.topic==='particles')aParticles();else if(A.topic==='route')aRoute();else aCoverage();
 aRefresh()
}
function aRefresh(){
 const c=A.count=aScore(A.enabled);
 const tile=(n,t,fn)=>`<button onclick="${fn}"><strong>${fmt(n)}</strong> ${t}</button>`;
 $('aStatus').innerHTML=`<div class="aMetrics">
 ${tile(c.math,'Math alone',"aJump('','','starts','math')")}
 ${tile(c.model-c.math,'Plus physical or other models',"aJump('','','starts','modelOnly')")}
 ${tile(c.key-c.model,'Plus element keys',"aJump('','','starts','keyOnly')")}
 ${tile(3403-c.key,'Remaining starts',"aJump('','','remain')")}
 </div><p class="kHelp">Of 3,403 starting senses with this selection, ${c.derived} are derived and ${c.math-c.derived} are direct mappings. Counts include Kernel I candidates once. Element keys identify a species. Descriptive facts remain. <button class="kText" onclick="A.topic='coverage';aPage();window.scrollTo(0,0)">Change assumptions ↗</button></p>`;
 aResults()
}
function aJump(query='',domain='',scope='',filter=''){
 Object.assign(A,{query,domain,scope,filter,limit:15});
 if(page!=='atlas')switchPage('atlas');
 $('aFind').value=query;for(const k of ['domain','scope','filter'])$('a'+k).value=A[k];
 aResults();$('aBrowse').scrollIntoView({block:'start'})
}
function aClear(){aJump()}
function aChip(r){
 const b=aOn(r)?r.level:'off';
 return `<span class="kPill a-${b}">${esc(aLevels[b])}</span>`
}
function aCard(r,entry=false){
 const i=r.i,missing=r.requires.filter(k=>!A.enabled.has(k)),supp=i===undefined;
 const title=entry?`<button class="kText" onclick="aJump(D[${i}].l)">Study II ↗</button>`:supp?`<strong>${esc(r.word)}</strong> <small>${esc(r.label)}</small>`:`<button class="kWord" onclick="go(${i})">${esc(r.label)} ${icon('right')}</button>`;
 const note=r.level==='none'?`<p class="kHelp">No scored proposal here. <button class="kText" onclick="kOpen(${i})">Inspect Kernel I</button> for earlier screening or conditional readings.</p>`:`<div class="aNote">${esc(r.note)}${r.audit?` <b>Review.</b> ${esc(r.audit)}`:''}</div>
 <div class="aTags">${r.requires.map(k=>`<span class="${A.enabled.has(k)?'':'aOff'}" title="${esc(A.names[k][1])}">${esc(A.names[k][0])}</span>`).join('')}${missing.length?`<button class="kText" onclick="aEnable('${missing.join(' ')}')">Enable missing</button>`:''}</div>`;
 return `<article class="kCard"><div class="kFlex kTop">${title}${aChip(r)}<small class="aFamily">${esc(r.family||'Outside this selection')} ${r.source==='first'?'· Kernel I':''}</small></div>
 <div class="kPair"><div><div class="kCap">${supp?'Added preposition':`English · ${pos(i)} · ${r.seed?'start':'other sense'}`}</div><div class="kGloss">${esc(r.english)}</div></div>
 <div class="kSymbol"><div class="kCap">${esc(r.formula?aLevels[r.level]:'No formula here')}</div><div class="kMath">${esc(r.formula||'—')}</div></div></div>
 ${note}${aRefsFor(r)}</article>`
}
function aAside(i){if(mode===2)return '';
 const audit=aRevised.before.has(i)?'<p class="aLinkNote">Link review · '+(D[i].l==='do_s5'?'“Carry out” uses the starting synonym perform_s1.':'“Done” now links to do_s5, the action sense. The first study inferred do_s4.')+'</p>':'';
 return audit+(A.by.get(D[i].l)||[]).filter(r=>r.source!=='first').map(r=>aCard(r,true)).join('')}
function aResults(){
 const s=A.scope,f=A.filter,q=norm(A.query),n=A.count.keep;
 let list=(s==='remain'||f==='none'?[...A.rows,...A.open]:A.rows).filter(r=>{
   if(A.domain&&r.domain!==A.domain)return false;
   if(q&&!r.find.includes(q))return false;
   if(s==='supp'&&['above','below','in','under','around'].includes(q)&&norm(r.word)!==q)return false;
   if(s==='starts'&&!r.seed||s==='other'&&(r.seed||r.i===undefined)||s==='new'&&(r.source==='first'||r.i===undefined)||s==='supp'&&r.i!==undefined||s==='remain'&&(!r.seed||(n.get(r.label)??10)<4))return false;
   if(f==='math')return aOn(r)&&aRank.indexOf(r.level)<2;
   if(f==='keyOnly')return aOn(r)&&r.level==='key'&&n.get(r.label)===3;
   if(f==='modelOnly')return aOn(r)&&r.level==='model'&&n.get(r.label)===2;
   if(f==='live')return aOn(r)&&r.level!=='none';
   return !f||(aOn(r)?r.level:'off')===f
 });
 const priority=r=>q?(q===norm(r.label)?0:q===norm(r.word)?1:norm(r.word).startsWith(q)?2:3):0;
 if(q)list.sort((x,y)=>priority(x)-priority(y));
 A.list=list;
 const labels=new Set(list.map(r=>r.label)),starts=new Set(list.filter(r=>r.seed).map(r=>r.label)),supp=new Set(list.filter(r=>r.i===undefined).map(r=>r.label));
 $('aCount').textContent=`${fmt(labels.size)} ${labels.size===1?'label':'labels'} · ${fmt(starts.size)} ${starts.size===1?'start':'starts'} · ${fmt(supp.size)} supplemental · ${fmt(list.length)} records including alternatives`;
 $('aCards').innerHTML=list.slice(0,A.limit).map(r=>aCard(r)).join('')||`<p class="aBlank">No matches. Try clearing filters or searching the full English dictionary above.</p>`;
 $('aMore').innerHTML=A.limit<list.length?`<button class="btn outline" onclick="A.limit+=25;aResults()">Show more · ${fmt(list.length-A.limit)} left</button>`:''
}
function aCSV(){
 const fields=['label','source','family','english','formula','level','modules','anchors','note','audit','Z','counts','spin','charge','mass'];
 const protect=x=>'"'+String(x??'').replace(/^[=+@-]/,"'$&").replaceAll('"','""')+'"';
 const data=[[...fields,'starting','available'],...A.list.map(r=>[...fields.map(k=>k==='counts'?JSON.stringify(r[k]):r[k]),r.seed,aOn(r)&&r.level!=='none'])].map(r=>r.map(protect).join(',')).join('\r\n');
 const link=document.createElement('a');link.download='Dictionary-atlas.csv';link.href=URL.createObjectURL(new Blob(['\uFEFF'+data],{type:'text/csv;charset=utf-8'}));link.click();setTimeout(()=>URL.revokeObjectURL(link.href),2500)
}


function aSpace(){
 $('aDemo').innerHTML=`<div class="aScene">
 <div class="aPlot">
 <div class="aHint">Drag the point, tap the grid or use arrow keys</div>
 <svg id="aGraph" viewBox="0 0 480 270" tabindex="0" role="application" aria-label="Movable point A and disk B. Arrow keys move A.">
 <defs><pattern id="aGrid" patternUnits="userSpaceOnUse" width="24" height="24" x="0" y="15"><path d="M24 0 H0 V24" fill="none" stroke="#c7dcd0" stroke-width="1"/></pattern></defs>
 <rect width="480" height="270" rx="10" fill="url(#aGrid)"/>
 <g transform="translate(240 135)">
 <g id="aAxis">
 <rect x="-60" y="60" width="120" height="250" fill="#dba75c" opacity=".20"/>
 <path d="M-60 60V300M60 60V300M-300 0H300" stroke="#798f80" stroke-dasharray="5 5" fill="none"/>
 </g>
 <circle r="99" stroke="#588579" stroke-width="1.1" stroke-dasharray="3 5" fill="none"/>
 <circle r="60" stroke="#166653" stroke-width="2" fill="#76b094" fill-opacity=".28"/>
 <circle r="3.5" fill="#134c3d"/><text x="-22" y="20" fill="#134c3d" font-family="Georgia" font-size="22">B</text>
 <g id="aVector"><path d="M0 0V-98L-5 -89M0 -98L5 -89" stroke="#115340" fill="none" stroke-width="2"/></g>
 <text id="aUp" fill="#115340" font-size="14" font-weight="700" text-anchor="middle">up</text>
 <path id="aDistance" fill="none" stroke="#9f5b26" stroke-width="1.7" stroke-dasharray="4 3"/>
 <g id="aPoint"><circle r="16" fill="#ad5322" opacity=".13"/><circle r="8.7" stroke="#fff" stroke-width="3" fill="#ba5526"/><text fill="#89411a" x="12" y="-8" font-family="Georgia" font-size="21">A</text></g>
 </g></svg>
 <div class="aAxisControl"><label for="aAngle">Rotate up</label><input type="range" id="aAngle" min="-180" max="180" step="15" value="${A.theta}"><output id="aDegrees"></output><button class="kText" onclick="A.theta=0;A.px=45;A.py=75;$('aAngle').value=0;aDraw()">Reset</button></div></div>
 <div class="aStory"><div class="kCap">01 &nbsp; / &nbsp; A point and a region</div><h2>Can “below” become “above”?</h2>
 <p>Rotate the vertical axis without moving A. Its height changes relative to B’s center. Membership in the disk stays fixed.</p>
 <div class="aTruth" id="aTruth" aria-live="polite"></div>
 <p class="kHelp">Here h is signed height, d is distance from the center and w is sideways distance. The unit disk casts the shaded strip. The dotted ring sets a local meaning of “around”. Select a row for its readings.</p>
 <div class="kTools"><button class="kText" onclick="aJump('','','supp')">Preposition supplement ↗</button><button class="kText" onclick="aJump('','spatial')">All spatial readings ↗</button></div>
 </div></div>`;
 const svg=$('aGraph');
 function move(e){
  const p=new DOMPoint(e.clientX,e.clientY).matrixTransform(svg.getScreenCTM().inverse());
  A.px=Math.round(Math.max(-211,Math.min(211,p.x-240)));A.py=Math.round(Math.max(-110,Math.min(110,135-p.y)));aDraw()
 }
 svg.onpointerdown=e=>{svg.setPointerCapture(e.pointerId);move(e)};
 svg.onpointermove=e=>{if(svg.hasPointerCapture(e.pointerId))move(e)};
 svg.onkeydown=e=>{
  const d={ArrowLeft:[-5,0],ArrowRight:[5,0],ArrowUp:[0,5],ArrowDown:[0,-5]}[e.key];if(!d)return;
  e.preventDefault();A.px=Math.max(-211,Math.min(211,A.px+d[0]));A.py=Math.max(-110,Math.min(110,A.py+d[1]));aDraw()
 };
 $('aAngle').oninput=e=>{A.theta=+e.target.value;aDraw()};aDraw()
}
function aDraw(){
 const t=A.theta*Math.PI/180,x=A.px,y=A.py,u=Math.sin(t),v=Math.cos(t),d=Math.hypot(x,y)/60,h=(x*u+y*v)/60,w=Math.abs(x*v-y*u)/60;
 for(const k of ['aAxis','aVector'])$(k).setAttribute('transform',`rotate(${A.theta})`);
 $('aUp').setAttribute('x',u*114);$('aUp').setAttribute('y',-v*114+4);
 $('aDegrees').textContent=A.theta+'°';
 $('aPoint').setAttribute('transform',`translate(${x} ${-y})`);$('aDistance').setAttribute('d',`M0 0L${x} ${-y}`);
 const tests=[['in','d < 1',d<1],['above','h > 0',h>1e-12],['below','h < 0',h< -1e-12],['under','h < −1 ∧ w ≤ 1',h< -1-1e-12&&w<=1+1e-12],['around','d ≤ 1.65',d<=1.65]];
 $('aTruth').innerHTML=tests.map(([word,expr,yes])=>`<button onclick="aJump('${word}','','supp')"><b>${word}</b><span>${expr}</span><em class="${yes?'true':''}">${yes?'True':'False'}</em></button>`).join('')+`<small>h = ${h.toFixed(3)} &nbsp; d = ${d.toFixed(3)} &nbsp; w = ${w.toFixed(3)}</small>`
}
function aCell(z){
 if(z<3)return [z===1?1:18,1];
 if(z<19){const n=(z-3)%8;return [n<2?n+1:n+11,2+Math.floor((z-3)/8)]}
 if(z<=54)return [(z-19)%18+1,4+Math.floor((z-19)/18)];
 const n=(z-55)%32,k=+(z>=87);return n>=2&&n<17?[n+1,9+k]:[n<2?n+1:n-13,6+k]
}
function aElements(){
 const e=A.stats.elements;
 $('aDemo').innerHTML=`<div class="aChem"><div><div class="kFlex"><h2>One count, ${e.inventory.concepts} element concepts</h2><button class="kText" onclick="aJump('','elements','starts')">${e.starts.labels} starting labels ↗</button></div>
 <div class="aTableWrap"><div id="aTable">${A.elements.map(({Z,symbol,name,concept})=>{
 const [x,y]=aCell(+Z);const seed=A.base.some(r=>r.Z===+Z);
 return `<button style="grid-row:${y};grid-column:${x}" data-z="${Z}" class="${!concept?'aAbsent':seed?'aRoot':''}" title="${esc(name)} · ${Z}" aria-label="${esc(name)} ${Z}" onclick="aSelect(${Z})"><small>${Z}</small><b>${esc(symbol)}</b></button>`
 }).join('')}<span class="aLn" style="grid-column:3;grid-row:6">57–71</span><span class="aLn" style="grid-column:3;grid-row:7">89–103</span></div></div>
 <div class="aLegend"><span>Starting sense</span><span>Other sense</span><span>No match</span></div>
 </div><div id="aElement" class="aStory"></div></div>`;aSelect(A.z)
}
function aSelect(z){
 A.z=z;for(let b of qa('#aTable button'))b.setAttribute('aria-pressed',+b.dataset.z===z);
 const e=A.elements[z-1],rows=A.rows.filter(r=>r.Z===z).sort((x,y)=>+(norm(y.word)===e.name)-+(norm(x.word)===e.name)||+y.seed-+x.seed||y.word.length-x.word.length);
 $('aElement').innerHTML=`<div class="kCap">02 &nbsp; / &nbsp; Atomic number ${z}</div><h2>${esc(e.name[0].toUpperCase()+e.name.slice(1))} · ${esc(e.symbol)}</h2>
 <div class="aEquation">|P(a)| = ${z}</div><p>An atom of this element has ${z} ${z===1?'proton':'protons'} in its nucleus. Isotopes differ in neutron count.</p>
 ${rows.length?`<p class="kHelp">${esc(rows[0].english)}</p><div class="aTags">${rows.map(r=>`<button class="kText" onclick="go(${r.i})">${esc(r.label)} ↗</button>`).join('')}</div>`:'<p>This modern element has no matching WordNet 3.0 entry. It is excluded from the results.</p>'}
 <p class="kHelp">${e.match.startsWith('temporary')?'WordNet uses an older temporary designation. ':''}The proton count identifies the species. Recovering properties and uses takes further information.</p>
 <button class="kText" onclick="aCycles()">Check the dependency paths ↗</button>`
}
function aCycles(){
 const v=A.bridges.atomic_number_s1,d=A.bridges.counting_route;
 modal('Can the number reintroduce a cycle?',`<div class="kDialog"><p>In the English graph, <b>atomic_number_s1</b> already reaches ${v.element_starts} starting element labels. A link back from any of these labels would make a loop.</p>
 ${v.cycles.map(p=>`<details class="kDetail"><summary>${esc(p.at(-1))} · ${p.length-1} steps</summary><p>${p.map(l=>`<button class="kText" onclick="go(${byLabel.get(l)})">${esc(l)}</button>`).join(' → ')}</p></details>`).join('')}
 <p>The path records word sense annotations. Some are questionable, particularly long chains. This is a property of the recorded graph.</p>
 <p>Use the three English senses for atom, nucleus and proton instead. They reach ${d.reachable_starts} starting labels between them, including ${d.hits.length} of the ${d.element_starts_tested} element labels. The graph with all three links from every such label admits a complete reading order.</p>
 <p>This simulation assumes a way to identify the nuclear protons of a given atom and count them. The reference English graph remains unchanged.</p></div>`)
}


function aUnits(){
 $('aDemo').innerHTML=`<div class="aScene aUnits">
 <div class="aPlot">
 <div class="kCap">03 &nbsp; / &nbsp; Convert a distance</div>
 <div class="aQuantity"><input aria-label="Length in metres" id="aInput" type="number" min="0" step="any" value="${A.unit}"><span>m</span></div>
 <div class="aChoices">${[[1e-10,'Ångström'],[.001,'Millimetre'],[1,'Metre'],[1000,'Kilometre'],[299792458,'Light-second']].map(([n,l])=>`<button onclick="$('aInput').value=${n};aCompute()">${l}</button>`).join('')}</div>
 <div id="aScale" aria-live="polite"></div>
 <p class="kHelp">The same distance expressed on two scales. The uncertainty below is from G alone, with the input held exact.</p>
 </div><div class="aStory"><h2>Two routes to a metre</h2>
 <div class="kCap">SI definition · exact</div>
 <div class="aEquation">1 m = <span class="aFrac"><span>9 192 631 770</span><span>299 792 458</span></span> · <span class="aFrac"><span>c</span><span>Δν<sub>Cs</sub></span></span></div>
 <p>Use the vacuum speed of light and the unperturbed ground-state hyperfine transition frequency of caesium-133.</p>
 <div class="kCap">Planck scale · measured conversion</div>
 <div class="aEquation">ℓ<sub>P</sub> = √(ℏG / c³) &nbsp; <small>ℏ = h / 2π</small></div>
 <p>The definition of the Planck length is symbolic. Its conversion to metres inherits uncertainty from the gravitational constant G. A unit convention is still needed to specify the human metre.</p>
 <div class="kTools"><button class="kText" onclick="aJump('metre_s1')">Metre ↗</button><button class="kText" onclick="aJump('second_s1')">Second ↗</button><button class="kText" onclick="aJump('','quantity')">All quantities ↗</button><button class="kText" onclick="aConstants()">Constants ↗</button></div>
 </div></div>`;
 $('aInput').oninput=aCompute;aCompute()
}
function aCompute(){
 const m=$('aInput').valueAsNumber, c=299792458,h=6.62607015e-34,g=6.67430e-11,lp=Math.sqrt(h*g/(2*Math.PI*c**3));
 const b=m/lp,d=m/c,s=b*(.00015/6.67430)/2;
 if(!Number.isFinite(m)||m<0||!Number.isFinite(b)||(m>0&&(!d||!s))){$('aScale').textContent='Choose a nonnegative distance in the supported numerical range.';return}
 A.unit=m;
 const f=(n,k=5)=>{if(!n)return '0';const [x,p]=n.toExponential(k).split('e');return x+' × 10<sup>'+Number(p).toString().replace('-','−')+'</sup>'};
 $('aScale').innerHTML=`<small>Distance in Planck lengths</small><div class="aBig">≈ ${f(b)} ℓ<sub>P</sub></div><p>Standard uncertainty &nbsp; ${f(s,1)} ℓ<sub>P</sub></p>
 <hr><small>Vacuum light travel time</small><div class="aBig">${d===1?'1':d===0?'0':'≈ '+f(d,6)} s</div>`
}
function aConstants(){
 modal('What the scales assume',`<div class="kDialog"><h3>Exact SI values</h3><div class="kMath">c = 299 792 458 m/s<br>Δν<sub>Cs</sub> = 9 192 631 770 Hz<br>h = 6.626 070 15 × 10⁻³⁴ J·s</div><p>Use 1 s = 9 192 631 770 / Δν<sub>Cs</sub> and 1 m = c · (1 s) / 299 792 458. These equations presuppose physical ways to identify the constants.</p><h3>2022 CODATA estimate</h3><div class="kMath">G = 6.674 30(15) × 10⁻¹¹ m³ kg⁻¹ s⁻²</div><p>At fixed SI length the number of Planck lengths scales as G<sup>−1/2</sup>. Its relative standard uncertainty is about half that of G. The display rounds after conversion. Planck length is a reference here and has no WordNet 3.0 entry.</p><p><a href="https://www.bipm.org/en/measurement-units/si-defining-constants" target="_blank" rel="noopener">BIPM</a> · <a href="https://physics.nist.gov/cuu/pdf/JPCRD2022CODATA.pdf" target="_blank" rel="noopener">NIST / CODATA</a></p></div>`)
}
function aEnable(keys){keys.split(' ').forEach(k=>A.enabled.add(k));if(page==='atlas'){if(A.topic==='coverage')aCoverage();aRefresh()}else render()}
function aPreset(choice){
 A.enabled=new Set(choice==='all'?Object.keys(A.names):choice==='none'?[]:K.modules.map(m=>m.id).concat(choice==='atom'?['particle']:[]));aCoverage();aRefresh()
}
function aCoverage(){
 const c=aScore(A.enabled);
 const groups=(items,title)=>`<div><h3>${title}</h3><div class="aGridSwitch">${items.map(k=>{
 const now=A.enabled.has(k),next=new Set(A.enabled);
 if(now)next.delete(k);else next.add(k);
 const impact=aScore(next).key-c.key;
 return `<label title="${esc(A.names[k][1])}"><input id="aCheck-${k}" type="checkbox" ${now?'checked':''} onchange="aToggle('${k}')"><span>${esc(A.names[k][0])}</span><b>${kDelta(impact)}</b></label>`
 }).join('')}</div></div>`;
 $('aDemo').innerHTML=`<div class="aCoverage"><div class="kFlex"><h2>What does each assumption buy?</h2><div class="aChoices">${Object.entries({none:'None',math:'Math only',atom:'Math + particles',all:'All'}).map(([k,t])=>`<button onclick="aPreset('${k}')">${t}</button>`).join('')}</div></div>
 <p>Each number shows the change in starting labels covered if you flip that switch, including element identification. These effects can overlap.</p>
 <div class="aGroups">${groups(K.modules.map(m=>m.id),'Mathematical tools')}${groups(Object.keys(aRefs),'Physical and contextual assumptions')}</div>
 <div class="kFlex"><small>${A.enabled.size} of 21 groups active · The figures below use these choices. The illustrations always show their full models.</small><button class="kText" onclick="aNotes()">What is included? ↗</button></div></div>`
}
function aToggle(k){
 if(A.enabled.has(k))A.enabled.delete(k);else A.enabled.add(k);aCoverage();aRefresh();$('aCheck-'+k).focus({preventScroll:true})
}
function aNotes(){
 const s=A.stats;
 modal('How the atlas works',`<div class="kDialog"><p>Study II adds formulas for ${fmt(s.new.inventory.labels)} WordNet labels, of which ${s.new.starts.labels} are starting senses, and ${s.supplement.labels} independent prepositional readings. The original English inventory stays fixed.</p>
 <h3>What receives credit?</h3>
 <p>Each starting label counts once. We first look for a derived formula, then a direct mathematical operation, then a reading within a specified model, then an element key. Partial or disputed readings stay open. Keys identify atom species and leave further claims in the English description. Direct mappings assume a mathematical operation. No semantic equivalence has been certified.</p>
 <p>We include the 21 provisional self-contained readings from Kernel I. Earlier conditional and partial proposals remain in that tab. Its switches are independent. “Open” here means outside the scored proposals. Browse the remaining starts to look for overlooked readings.</p>
 <p>The switches operate on the recorded requirements of each proposal, including its input types. Some are conservative. These groups vary in cost. A disabled expression might have another formulation. Scope includes finite sums, integrals, trigonometry and geometric objects when called for. Coverage changes reflect each builder’s assigned requirements, without claiming logical minimality.</p>
 <h3>Notation used in the formulas</h3><p>U is the local up vector. Height is h(x) = U·x. F is forward, P projects onto the horizontal plane, and W(B,u) measures width as the difference of the largest and smallest projections along u. A and B denote regions. The interior of B is int(B). The path p runs from p₀ to p₁. Its length is L(p). Angles along a winding path are followed continuously.</p><p>In unit conversions u is the amount represented by one unit. Elsewhere a vector u may denote a direction. For atoms, P(a) is the set of nuclear protons and |P(a)| its size. In mathematical formulas, ↦ maps an input to its result, ∃! means there is exactly one, and ∣ denotes either divisibility or a condition in a set definition. See the linked report for the full keys.</p><p>In each chemical formula, n lists counts in the order of the atomic numbers Z. N(z) gives the count for a single z. A molecular graph adds bonds between specific vertices and, when needed, charge and stereochemistry. In the particle entries j denotes spin, Q denotes electric charge in elementary units, R the color representation, g the mass rank within a sector, and m the mass. ℱ is the field spectrum, ℋ₀ the ground hadron sector and V its valence content. The physical comparison assumes the indicated fields and laws.</p><h3>Shared interpretations</h3>${Object.values(A.names).map(([n,t])=>`<p><b>${esc(n)}</b> · ${esc(t)}</p>`).join('')}
 <p>The space panel uses a two-dimensional disk of radius one with B at its center. Above and below are center comparisons. The stricter “under” test places A below the bottom and within the vertical projection. These teaching examples do not add scored senses.</p>
 <p><a href="https://ciaaw.org/atomic-weights.htm" target="_blank" rel="noopener">IUPAC element list</a> · <a href="https://www.bipm.org/en/si-base-units/metre" target="_blank" rel="noopener">SI metre</a> · <a href="https://physics.nist.gov/cuu/pdf/JPCRD2022CODATA.pdf" target="_blank" rel="noopener">CODATA 2022</a> · <a href="https://github.com/jasonkresch/acyclic-dictionary/tree/mathematical-kernel/results/kernel-2" target="_blank" rel="noopener">Report and audit</a></p></div>`)
}


function aMoleculeDrawing(propanone,numeric){
 // A heavy-atom graph with each local hydrogen count displayed explicitly.
 const c=propanone?1:2;
 const pts=[[64,130],[186,130],[308,130],[64+c*122,44]],zs=[6,6,6,8];
 const bonds=[[0,1,1],[1,2,1],[c,3,2]];
 const hs=zs.map((z,i)=>(z===6?4:2)-bonds.reduce((a,[l,r,b])=>a+(l===i||r===i?b:0),0));
 const edges=bonds.map(([l,r,b])=>{const [x,y]=pts[l],[u,v]=pts[r];return (b===1?[0]:[-4,4]).map(k=>`<line x1="${x+k}" y1="${y}" x2="${u+k}" y2="${v}" stroke="#446a60" stroke-width="3"/>`).join('')}).join('');
 const nodes=pts.map(([x,y],i)=>`<g transform="translate(${x} ${y})">
 <circle r="22" fill="${zs[i]===8?'#ac502b':'#185541'}"/><text y="7" fill="white" text-anchor="middle" font-size="21">${numeric?zs[i]:zs[i]===6?'C':'O'}</text>
 ${hs[i]?`<text y="47" fill="#1e4e40" text-anchor="middle" font-size="16">+ ${hs[i]} ${numeric?'× 1':'H'}</text>`:''}</g>`).join('');
 return `<svg role="img" aria-label="${propanone?'Propanone, oxygen double bonded to middle carbon':'Propanal, oxygen double bonded to terminal carbon'}" viewBox="0 0 372 190">${edges}${nodes}</svg>`
}
function aMolecules(){
 A.numeric??=false;A.iso??=0;
 const s=A.stats.compositions;
 $('aDemo').innerHTML=`<div class="aScene"><div class="aPlot">
 <div class="kFlex"><div class="aChoices">${['Propanal','Propanone'].map((name,i)=>`<button aria-pressed="${i===A.iso}" onclick="A.iso=${i};aMolecules()">${name}</button>`).join('')}</div><label class="aSmall"><input type="checkbox" ${A.numeric?'checked':''} onchange="A.numeric=this.checked;aMolecules()"> Atomic numbers</label></div>
 ${aMoleculeDrawing(A.iso,A.numeric)}
 <div class="aEqLine">${A.iso?'CH₃–C(=O)–CH₃':'CH₃–CH₂–CH=O'} <span> C₃H₆O</span></div>
 <p class="kHelp">The small labels below each carbon show its attached hydrogens. Two lines indicate a double bond. This diagram shows connectivity only.</p></div>
 <div class="aStory"><div class="kCap">04 &nbsp; / &nbsp; Molecular structure</div>
 <h2>Same atoms, different bonds</h2>
 <p>Both molecules have exactly the same counts. Switch between them and watch the oxygen change which carbon it connects to.</p>
 <div class="aEquation">N(1) = 6 &nbsp; N(6) = 3 &nbsp; N(8) = 1</div>
 <p>The carbon bonded to oxygen has <b>${A.iso?'two carbon neighbors':'one carbon neighbor'}</b>. That difference survives any renumbering of the atoms.</p>
 <p class="kHelp">Here ${s.concepts} WordNet concepts give ${s.vectors} distinct count vectors. ${s.shared_vectors} of those vectors occur under multiple concepts. A unique count in this sample can still have isomers elsewhere. Stereochemistry, charge and material state can matter too.</p>
 <div class="kTools"><button class="kText" onclick="aJump(A.iso?'propanone_s1':'propanal_s1','molecules')">Selected sense ↗</button><button class="kText" onclick="aJump('water_s1','molecules')">Water ↗</button><button class="kText" onclick="aWater()">The water loop ↗</button><button class="kText" onclick="aJump('','molecules')">All molecules ↗</button></div>
 </div></div>`
}
function aParticles(){
 A.law??=true;
 $('aDemo').innerHTML=`<div class="aScene"><div class="aPlot"><div class="kFlex"><div class="kCap">05 &nbsp; / &nbsp; Particle identity</div>
 <label class="aSmall"><input type="checkbox" ${A.law?'checked':''} onchange="A.law=this.checked;aParticles()"> Include interactions</label></div>
 <div class="aPairTest"><div></div><b>Photon γ</b><b>Gluon g</b>
 <span>Spin J</span><span>1</span><span>1</span>
 <span>Charge Q/e</span><span>0</span><span>0</span>
 <span>Mass m</span><span>0</span><span>0</span>
 ${A.law?`<span>Field</span><strong>U(1)<sub>EM</sub></strong><strong>SU(3)<sub>C</sub></strong>
 <span>Color</span><strong>Singlet</strong><strong>Octet</strong>`:''}</div>
 <div class="aNotice">${A.law?'The gauge interactions distinguish this pair.':'The three displayed properties agree exactly in this model.'}</div>
 <p class="kHelp">This is a comparison within the Standard Model. A gluon is confined. Zero here refers to its mass parameter in the theory.</p></div>
 <div class="aStory"><h2>Which equations matter?</h2>
 <p>With just spin, electric charge and mass, a photon and a gluon share the same description. The interaction terms tell us more.</p>
 ${A.law?`<div class="aTheory"><div>F<sub>μν</sub> = ∂<sub>μ</sub>A<sub>ν</sub> − ∂<sub>ν</sub>A<sub>μ</sub></div>
 <div>G<sup>a</sup><sub>μν</sub> = ∂<sub>μ</sub>B<sup>a</sup><sub>ν</sub> − ∂<sub>ν</sub>B<sup>a</sup><sub>μ</sub> <b>+ g<sub>s</sub> f<sup>abc</sup> B<sup>b</sup><sub>μ</sub>B<sup>c</sup><sub>ν</sub></b></div></div>
 <p class="kHelp">These field strengths use one common sign convention. A is the electromagnetic potential and B denotes the gluon potentials. The strong coupling g<sub>s</sub> and SU(3) structure constants f give the nonlinear term. Repeated color indices are summed. The resulting theory has direct gluon self-interactions.</p>`:'<p>Turn on interactions to compare the two field strengths. The panel changes only this example. The coverage tab controls which models count in the dictionary.</p>'}
 <div class="kTools"><button class="kText" onclick="aJump('photon_s1','particles')">Photon ↗</button><button class="kText" onclick="aJump('gluon_s1','particles')">Gluon ↗</button><button class="kText" onclick="aJump('proton_s1','particles')">Proton ↗</button><button class="kText" onclick="aJump('','particles')">All particles ↗</button></div></div></div>`
}
function aRefsFor(r){
 if(r.source==='particles'){
   const fields=[[r.spin,'Spin'],[r.charge,'Charge in e'],[r.mass,'Mass']].filter(([v])=>v!==''&&v!=null);
   return '<div class="aProperty">'+fields.map(([v,k])=>'<b>'+esc(k)+'</b> '+esc(v)).join(' · ')+'</div>'
 }
 if(r.source!=='molecules')return '';
 const more=r.graph?.Z?`<details class="aProperty"><summary>Numbered atoms and bonds</summary>Atoms in vertex order, starting at 1<br>Z = (${r.graph.Z.join(', ')})<br>Formal charges = (${r.graph.q.join(', ')})<br>Bond triples (first vertex, second vertex, order)<br>${r.graph.bonds.map(v=>'('+v.join(', ')+')').join(' · ')}</details>`:'';
 return `<div class="aTags"><small>Element counts</small>${Object.entries(r.counts).map(([z,n])=>`<button class="kText" onclick="aAtom(${+z})">${n} × ${esc(A.elements[z-1].symbol)} (Z = ${+z}) ↗</button>`).join('')}</div>${more}`
}
function aAtom(z){A.topic='elements';A.z=z;switchPage('atlas');window.scrollTo(0,0)}


function aSenseKey(i){
 if(mode!==1||D[i].s)return '';
 const terms=[],text=def(i)[0];
 for(const [a,b,refs,k,g,bind,begin,end] of displayTokens(i)){
  const local=k===8&&bind!==undefined;
  for(const j of local?[bind]:refs){
   const call=local?`localReading(${i},${j},${begin},${end})`:`go(${j})`;
   const word=text.slice(a,b);
   terms.push(`<button data-tip="${j}" onclick="${call}"><b>${esc(word)}</b><span>${code(j)}${local?' · local':''}</span></button>`)
  }
 }
 return terms.length?`<div class="aSenseKey" aria-label="Linked forms and their sense IDs">${[...new Set(terms)].join('')}</div>`:''
}
function aOrderInit(){
 const t=A.route;A.ranks=new Int32Array(D.length);
 t.order.forEach((i,k)=>{A.ranks[i]=k+1});
 if(t.order.length!==D.length||A.ranks.some(v=>!v))throw Error('Missing reading rank');
 A.connections=new Map(Object.entries(t.linked).map(([name,refs])=>[byLabel.get(name),refs.map(l=>byLabel.get(l))]));
 for(const i of t.order)for(const j of aDependencies(i))if(!(A.ranks[j]<A.ranks[i]))throw Error('Reordered dependency cycle');
 A.rank=A.ranks[byLabel.get('water_s1')];
}
function aDependencies(i){return A.connections.get(i)??D[i].d}
function aRoute(){
 const route=A.route,graph=A.graph;
 $('aDemo').innerHTML=`<div class="aRoute">
 <div class="kFlex"><div class="kCap">06 &nbsp; / &nbsp; Experimental reading order</div><div class="kTools"><button class="kText" onclick="aWater()">Why water made a loop ↗</button><button class="kText" onclick="aExportRoute()">Save full order ↓</button></div></div>
 <div class="aChoices">${[['First formula',1],['Fields',route.pure+1],['Proton','proton_s1'],['Nucleus','nucleus_s2'],['Atom','atom_s1'],['Hydrogen','hydrogen_s1'],['Oxygen','oxygen_s1'],['Water','water_s1'],['First later entry',route.first+1]].map(([label,v])=>`<button onclick="aStep(${typeof v==='number'?v:A.ranks[byLabel.get(v)]})">${label}</button>`).join('')}</div>
 <div class="aControls"><button id="aPrev" class="btn outline" aria-label="Previous step" onclick="aStep(A.rank-1)">←</button>
 <label>Step <input aria-label="Step number" type="number" min="1" max="${D.length}" id="aStepBox" onchange="aStep(+this.value)"></label>
 <span>of ${fmt(D.length)}</span><button id="aNext" class="btn outline" aria-label="Next step" onclick="aStep(A.rank+1)">→</button>
 <label class="aLookup"><input id="aLabel" placeholder="Jump to a label, e.g. manner_s1" aria-label="Find a label in this order" onkeydown="if(event.key==='Enter')aRankSearch()"></label><button class="btn outline" onclick="aRankSearch()">Find</button></div>
 <div id="aCurrent" aria-live="polite"></div>
 <p class="kHelp">The first ${route.first} entries start with ${route.pure} mathematical candidates, followed by four physical fields, four composite systems, ${A.stats.elements.inventory.labels} element labels and ${graph.molecularLabels} molecular identities. Later entries follow the English links with the noted sense repair for “done”. The order assumes the full model and stays fixed when switches change. Explore and Learn use the English links with that repair.</p></div>`;
 aStep(A.rank)
}
function aRankSearch(){
 const raw=$('aLabel').value.trim().toLowerCase(),i=byLabel.get(raw.replaceAll(' ','_'))??byName.get(norm(raw))?.[0];
 if(i===undefined){tell('No match. Enter a word or a sense ID.');return}
 aStep(A.ranks[i])
}
function aStep(k){
 A.rank=Math.min(D.length,Math.max(1,Math.trunc(k)||1));
 const i=A.route.order[A.rank-1],l=D[i].l,ds=aDependencies(i);
 $('aStepBox').value=A.rank;$('aPrev').disabled=A.rank===1;$('aNext').disabled=A.rank===D.length;
 const candidates=A.by.get(l)||[],r=A.rank<=A.route.first?candidates.find(r=>r.source!=='first'&&['model','key','derived','primitive'].includes(r.level))||candidates[0]:undefined;
 const label=A.rank<=A.route.pure?'Math candidate':A.rank<=A.route.pure+4?'Physical input':A.rank<=A.route.first?'Physical model':D[i].s?'English starting sense':'English reading';
 $('aCurrent').innerHTML=`<div class="aCurrent"><div><div class="kCap">${label}</div><h2><button onclick="go(${i})">${esc(l)} ↗</button></h2><p>${esc(def(i)[0])}</p></div>
 <div>${r?`<div class="kMath">${esc(r.formula)}</div><p class="kHelp">${esc(r.note)}</p>`:''}<div class="kCap">${ds.length?'Earlier inputs · choose a step':'No earlier lexical inputs'}</div><div class="aTags">${ds.map(j=>`<button class="kText" onclick="aStep(${A.ranks[j]})">${fmt(A.ranks[j])} · ${esc(D[j].l)}</button>`).join('')}</div></div></div>`
}
function aExportRoute(){
 const rows=['rank\tlabel\tinput_rank_list'];
 for(const [k,i] of A.route.order.entries())rows.push([k+1,D[i].l,aDependencies(i).map(j=>A.ranks[j]).join(' ')].join('\t'));
 const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([rows.join('\n')+'\n'],{type:'text/tab-separated-values;charset=utf-8'}));a.download='reading-order.tsv';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),4000)
}
function aWater(){
 const chain=A.bridges.counting_route.molecular_cycles.find(a=>a[0]==='water_s1');
 const g=A.graph,projection=g.projections.find(p=>p.key==='with_molecules_fields');
 modal('The water loop',`<div class="kDialog"><p>Follow the proposed chemical links from water and then the old English definition of nucleus. Each step needs the next.</p>
 <p>${chain.map(l=>`<button class="kText" onclick="go(${byLabel.get(l)})">${esc(l)}</button>`).join(' → ')}</p>
 <p>“Dense” is doing unexpected work. The English entry for specific gravity uses water as a comparison. A definition of a nucleus using nucleon counts and binding avoids that detour.</p>
 <h3>Two ways to restore an order</h3>
 <p>In the simpler graph, supplying an interpretation for the nucleus alone suffices among atom, nucleus and proton. In the more detailed version here, we trace atoms to nuclei and electrons, and trace nucleons to up quarks, down quarks and gluons. We tested all 16 subsets of these four field inputs. ${g.fieldTests.tests.filter(t=>t.acyclic).length} gave an acyclic graph.</p>
 <p>The detailed graph orders all ${fmt(projection.sorted)} labels. It reroutes 31 starting element labels and ${g.molStarts.length} starting molecular labels and introduces four field inputs. It has ${fmt(projection.zero_dependencies)} entries with no lexical prerequisites. Physical laws, binding conditions and other conventions remain supplied.</p>
 <p>This is a test of which species a name denotes. The original wordings also describe history, uses and sensory qualities.</p></div>`)
}

