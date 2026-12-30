// Presentation only. Each expression was frozen before scoring.
const K=__KERNEL__,km=new Map,ki=new Map,kn=new Map;
let Kall=0;const Klabels={derived:'Derived',primitive:'Direct mappings',anchored:'Needs anchors',partial:'Partial',hold:'Held for review',none:'No formula yet',disabled:'Switched off'};
const Kexplain={
 all:'All starting senses, grouped by the status of the recorded formula.',
 derived:'The formula combines mathematical operations without extra concepts. These are candidates for a full definition, subject to review.',
 primitive:'The kernel supplies the essential operation directly. This moves the assumption into the kernel.',
 anchored:'The proposal needs an extra meaning or standard. See the listed assumptions on each card.',
 partial:'These expressions capture only part of the meaning. The notes describe the gaps.',
 hold:'These proposals raised a specific concern during the second reading. They are excluded from the candidate count.',
 none:'No formula was proposed. Many of these entries have had only an automatic screen. This leaves their expressibility open.',
 disabled:'These recorded expressions need a module that is off. The wording is kept visible so you can see which one.',
 residual:'All starting senses except the active, self-contained candidates. Filter by category to examine what remains.',
 candidates:'Self-contained proposals, subject to semantic review. Direct mappings use a supplied operation as the definition.',
};
const ks={bits:Kall,filter:'all',query:'',category:'',sort:'status',limit:20};
function kInit(){
 Kall=(1<<K.modules.length)-1;ks.bits=Kall;
 K.modules.forEach((m,j)=>{km.set(m.id,1<<j);kn.set(m.id,m.name)});
 const index=new Map(seeds.map(i=>[D[i].id,i]));
 if(index.size!==K.rows.length)throw Error('Foundation mismatch');
 for(const r of K.rows){
  r.i=index.get(r.id);
  if(r.i===undefined||ki.has(r.i)||r.mask!==r.requires.reduce((a,x)=>a|km.get(x),0))throw Error('Inconsistent annotation');
  ki.set(r.i,r);
  r.find=norm([D[r.i].l,def(r.i)[0],r.formula,...r.anchors,r.category,r.reason,r.note,r.id].join(' '));
 }
 K.cats=Array.from(new Set(K.rows.map(r=>r.category))).sort();
}
const kBucket=(r,b=ks.bits)=>(r.mask&~b)?'disabled':r.bucket;
const kCount=(b=ks.bits)=>Object.fromEntries(K.types.map((x,j)=>[x,K.counts[b][j]]));
const kTotal=c=>c.derived+c.primitive;
const kNames=r=>r.requires.map(m=>kn.get(m));
const kMissing=r=>r.requires.filter(m=>!(ks.bits&km.get(m))).map(m=>kn.get(m));
const kPill=b=>`<span class="kPill kb-${b}">${esc(Klabels[b])}</span>`;
const kFormula=r=>r.formula?`<div class="kMath" dir="ltr">${esc(r.formula)}</div>`:'<div class="kDim">No notation proposed</div>';
function kNotes(r){
 const missing=kMissing(r);
 return `${missing.length?'<p class="kWarn">Requires '+esc(missing.join(', '))+'. <button class="kText" onclick="kRestore('+r.i+')">Enable missing modules</button></p>':''}
 ${r.anchors.length?'<p class="kNeeds"><b>Assumptions</b> '+esc(r.anchors.join(' · '))+'</p>':''}
 <p>${esc(r.reason)}</p>
 ${r.note?'<p class="kAudit"><b>Review</b> '+esc(r.note)+'</p>':''}`
}
function kRestore(i){const r=ki.get(i);ks.bits|=r.mask;if(page==='kernel'){ks.filter='all';ks.query=D[i].l;ks.category='';kernelPage()}else render()}
function kDetails(r){
 const src=changes[r.i]?.[1],isOriginal=src&&src!==def(r.i)[0];
 return `<details class="kDetail"><summary>${r.formula?'Notation and evidence':'Screening details'}</summary>
 ${isOriginal?'<p><b>Original WordNet wording</b> '+esc(src)+'</p>':''}
 ${r.formula?'<p><b>Required modules</b> '+esc(kNames(r).join(', '))+'</p><code>'+esc(r.syntax)+'</code>':''}
 <p>${esc(r.category)} · ${esc(kReview(r))} · ${fmt(r.direct)} direct uses · ${fmt(r.reach)} senses reached</p>
 <p>${esc(r.id)} · ${esc(G[D[r.i].g])}</p></details>`
}
function kReview(r){return ({screen:'Automatic screen',triage:'Individual triage',formula:'Individual formula'})[r.review]||r.review}
function kAside(i){
 if(mode===2||!ki.has(i))return '';const r=ki.get(i);
 return `<div class="kAside"><div class="kFlex"><button class="kText" onclick="kOpen(${i})">Mathematical kernel ↗</button>${kPill(kBucket(r))}</div>${kFormula(r)}${kNotes(r)}${kDetails(r)}</div>`;
}
function kOpen(i){ks.filter='all';ks.query=D[i].l;ks.category='';ks.limit=20;switchPage('kernel');window.scrollTo(0,0)}
function kCard(r){
 const b=kBucket(r),i=r.i;
 return `<article class="kCard">
 <div class="kFlex kTop"><button class="kWord" onclick="go(${i})" title="Explore the English entry">${esc(D[i].l)} ${icon('right')}</button>
 ${kPill(b)}<span class="kReach">${fmt(r.reach)} reached</span></div>
 <div class="kPair"><div><div class="kCap">English · ${esc(pos(i))}</div><div class="kGloss">${esc(def(i)[0])}</div></div>
 <div class="kSymbol"><div class="kCap">${b==='disabled'?esc(Klabels[r.bucket])+' · inactive':r.formula?'Notation':'Open question'}</div>${kFormula(r)}</div></div>
 <div class="kComment">${kNotes(r)}</div>
 <div class="kBottom"><div>${esc(r.category)} · ${esc(kReview(r))}</div>
 <button class="kText" onclick="go(${i})">Explore sense ${icon('right')}</button></div>${kDetails(r)}</article>`;
}
function kPresets(){return {empty:0,logic:K.modules.reduce((b,m)=>['identity','logic','predicates','sets','relations'].includes(m.id)?b|km.get(m.id):b,0),all:Kall}}
function kernelPage(){
 if(mode===2){$('page').innerHTML='<section class="panel"><h2>Mathematical kernel</h2><p style="margin:15px 0">The formulas and comments identify English meanings. They are hidden in anonymous mode.</p><button class="btn" onclick="setMode(0)">Show English and notation</button></section>';return}
 document.title='Mathematical kernel · Acyclic Dictionary';
 $('page').innerHTML=`<div class="kernel">
 <div class="kFlex kHead"><div><div class="kCap">Experimental edition · WordNet 3.0</div><h1>Mathematical kernel</h1>
 <p>Which of the 3,403 starting senses can we express using these symbols?</p></div>
 <div class="kTools"><button class="btn outline" onclick="kGuide()">${icon('book')} Symbol key</button><button class="btn outline" onclick="kEffect()">${icon('layers')} Compare sets</button></div></div>
 <div id="kTotals" aria-live="polite"></div>
 <div class="kGrid"><aside><div class="kPanel">
 <div class="kFlex"><h2>Modules</h2><span id="kNumber"></span></div>
 <div id="kPresets"></div><div id="kSwitches"></div>
 <p class="kHelp">Each change shows the gain or loss in self-contained candidates if you flip that switch now. Effects can overlap.</p>
 <button class="kText" onclick="kGuide()">View symbols and assumptions ${icon('right')}</button>
 </div></aside>
 <div class="kRight">
 <div id="kFilters"></div>
 <div class="kInputs">
 <input type="search" id="kFind" aria-label="Search the starting senses" placeholder="Find a label, phrase or symbol…" value="${esc(ks.query)}">
 <select id="kCategory" aria-label="Filter by category"><option value="">All categories</option></select>
 <select id="kSort" aria-label="Sort results">${Object.entries({status:'By status',reach:'By reach',label:'A to Z',modules:'Fewest modules'}).map(([v,t])=>'<option value="'+v+'" '+(v===ks.sort?'selected':'')+'>'+t+'</option>').join('')}</select></div>
 <div id="kHint"></div>
 <div class="kFlex kRowTitle"><strong id="kMatch" aria-live="polite"></strong>
 <div class="kTools"><button onclick="kReset()" class="kText">Clear filters</button><button onclick="kDownload()" class="kText" id="kCsv">Save CSV ↓</button></div></div>
 <div id="kCards"></div><div id="kEnd"></div></div></div></div>`;
 $('kFind').oninput=e=>{ks.query=e.target.value;ks.limit=20;kDraw()};
 $('kCategory').onchange=e=>{ks.category=e.target.value;ks.limit=20;kDraw()};
 $('kSort').onchange=e=>{ks.sort=e.target.value;ks.limit=20;kDraw()};
 kRefresh();
}
function kSet(bits,focus){
 ks.bits=bits;ks.limit=20;kRefresh();if(focus)$(focus)?.focus({preventScroll:true})
}
function kRefresh(){
 const b=ks.bits,c=kCount(),t=kTotal(c),rem=K.rows.length-t,disabled=K.rows.filter(r=>kBucket(r)==='disabled'&&['derived','primitive'].includes(r.bucket)).length;
 const concepts=new Set(K.rows.filter(r=>['derived','primitive'].includes(kBucket(r))).map(r=>D[r.i].g));
 const stat=(n,name,f,small)=>`<button onclick="kChoose('${f}')" aria-pressed="${ks.filter===f}"><span>${name}</span><strong>${fmt(n)}</strong><small>${small}</small></button>`;
 $('kTotals').innerHTML=`<div class="kStats">${stat(t,'Self-contained','candidates',fmt(concepts.size)+' distinct concepts')}${stat(c.derived,'Derived','derived','Combine operations')}${stat(c.primitive,'Direct mappings','primitive','Supplied by the kernel')}${stat(c.anchored,'Needs anchors','anchored','Additional assumptions')}${stat(rem,'Remaining','residual','If all candidates hold')}</div>
 <div class="kHelp kClarify">Self-contained = derived + direct mappings. ${fmt(K.rows.length-c.derived)} would remain if we credited only derived definitions. ${disabled?fmt(disabled)+' candidates are off. ':''}All semantic judgments are provisional. <button class="kText" onclick="kMethod()">How we count</button></div>`;
 $('kNumber').textContent=K.modules.filter(m=>km.get(m.id)&b).length+' / '+K.modules.length;
 $('kPresets').innerHTML=Object.entries(kPresets()).map(([n,v])=>`<button id="kp${n}" aria-pressed="${b===v}" onclick="kSet(${v},this.id)">${({empty:'None',logic:'Logic & sets',all:'All'})[n]}</button>`).join('');
 $('kSwitches').innerHTML=K.modules.map((m,j)=>{
 const flag=1<<j,delta=kTotal(kCount(b^flag))-t;
 return `<label class="kSwitch"><input type="checkbox" id="kMod${j}" ${flag&b?'checked':''} aria-label="${esc(m.name)}" onchange="kSet(ks.bits^${flag},this.id)"><span><b>${esc(m.name)}</b><small>${esc(m.operators)}</small></span><span class="kDelta">${kDelta(delta)}</span></label>`}).join('');
 const filters={all:K.rows.length,candidates:t,derived:c.derived,primitive:c.primitive,anchored:c.anchored,partial:c.partial,hold:c.hold,none:c.none,disabled:c.disabled,residual:rem};
 const names={...Klabels,all:'All',candidates:'Self-contained',residual:'Remaining'};
 $('kFilters').innerHTML=Object.entries(filters).filter(([id,v])=>v||ks.filter===id).map(([id,v])=>`<button aria-pressed="${ks.filter===id}" onclick="kChoose('${id}')">${names[id]} <span>${fmt(v)}</span></button>`).join('');
 $('kHint').textContent=Kexplain[ks.filter];kDraw()
}
function kDelta(d){return d===0?'0':(d>0?'+':'−')+fmt(Math.abs(d))}
function kChoose(f){ks.filter=f;ks.limit=20;ks.query='';$('kFind').value='';ks.category='';kRefresh()}
function kReset(){ks.sort='status';$('kSort').value='status';kChoose('all')}
function kMatches(r){
 const b=kBucket(r),candidate=b==='primitive'||b==='derived',f=ks.filter;
 return (f==='all'||f===b||(f==='candidates'&&candidate)||(f==='residual'&&!candidate))&&(!ks.query||r.find.includes(norm(ks.query)))
}
function kDraw(){
 const rows=K.rows.filter(kMatches),counts=new Map;
 for(const r of rows)counts.set(r.category,(counts.get(r.category)||0)+1);
 $('kCategory').innerHTML='<option value="">All categories ('+fmt(rows.length)+')</option>'+K.cats.filter(c=>counts.has(c)||ks.category===c).map(c=>`<option value="${esc(c)}" ${ks.category===c?'selected':''}>${esc(c)} (${fmt(counts.get(c)||0)})</option>`).join('');
 ks.visible=rows.filter(r=>!ks.category||r.category===ks.category);
 const order=['derived','primitive','anchored','partial','hold','disabled','none'];
 const metric=r=>ks.sort==='modules'?(r.formula?r.requires.length:100):order.indexOf(kBucket(r));
 if(ks.sort==='label')ks.visible.sort((a,b)=>D[a.i].l.localeCompare(D[b.i].l,'en'));
 else if(ks.sort!=='reach')ks.visible.sort((a,b)=>metric(a)-metric(b));
 $('kMatch').textContent=fmt(ks.visible.length)+' matching '+(ks.visible.length===1?'sense':'senses');
 $('kCsv').disabled=!ks.visible.length;
 $('kCards').innerHTML=ks.visible.length?ks.visible.slice(0,ks.limit).map(kCard).join(''):'<div class="kCard">No matches with these filters. Clear filters or enable more modules.</div>';
 kEnd()
}
function kEnd(){
 const left=ks.visible.length-ks.limit;
 $('kEnd').innerHTML=left>0?`<button class="btn outline" onclick="kMore()">Show ${Math.min(left,30)} more · ${fmt(left)} left</button>`:''
}
function kMore(){const end=ks.limit+30;$('kCards').insertAdjacentHTML('beforeend',ks.visible.slice(ks.limit,end).map(kCard).join(''));ks.limit=end;kEnd()}
function kDownload(){
 const csv=v=>typeof v==='number'?String(v):'"'+String(v).replace(/^[=+@-]/,"'$&").replaceAll('"','""')+'"';
 const list=[['sense','id','concept','english','wordnet_original','formula','status_now','full_status','proposal','requires','missing','anchors','reason','review','category','audit','syntax','reach','direct','module_mask']];
 for(const r of ks.visible){const e=D[r.i],g=def(r.i)[0];list.push([e.l,e.id,G[e.g],g,changes[r.i]?.[1]??g,r.formula,kBucket(r),r.bucket,r.basis,r.requires.join(' '),kMissing(r).join(' | '),r.anchors.join(' | '),r.reason,r.review,r.category,r.note,r.syntax,r.reach,r.direct,ks.bits])}
 const a=document.createElement('a');a.href=URL.createObjectURL(new Blob(['\uFEFF'+list.map(r=>r.map(csv).join(',')).join('\r\n')],{type:'text/csv;charset=utf-8'}));a.download='Kernel-'+ks.bits+'-'+ks.filter+'.csv';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),2500)
}

function kGuide(){
 modal('Symbol key',`<div class="kDialog"><p>The kernel is a collection of operations with agreed meanings. The English entry stays in place. Its notation describes a proposed mathematical reading.</p>
 <div class="kExample"><b>How to read a formula</b>
 <div class="kMath">λ x:U, y:U. x = y</div>
 <p>Take two objects of the same type and test their identity. The colon declares the type. The dot starts the expression. The symbol λ lists the inputs. These conventions are always supplied.</p></div>
 <p>In the following example <i>a ∈ M</i> means that one animal is a member of the set of mammals. <i>M ⊆ A</i> says every mammal is an animal. Many other classes also satisfy this inclusion. A complete definition must distinguish mammals from those classes.</p>
 <h3>${K.modules.length} optional modules</h3>
 ${K.modules.map((m,i)=>`<section><div class="kFlex"><b>${esc(m.name)}</b><small>${ks.bits&(1<<i)?'Enabled':'Off'}</small></div><div class="kMath">${esc(m.operators)}</div><p>${esc(m.description)}</p></section>`).join('')}
 <h3>What the reader already knows</h3><p>Binding, application, variable types, punctuation and the interpretation of the selected mathematical structures are supplied. Some modules contain substantial prior knowledge, including counting or distances. These switches measure the recorded notation. They do not establish the smallest possible mathematical basis.</p>
 <button class="kText" onclick="kMethod()">How we count ${icon('right')}</button></div>`)
}
function kMethod(){
 const s=K.rows.filter(r=>r.review==='screen').length;
 modal('How we count',`<div class="kDialog">
 <p>The revised English reading order has 3,403 starting senses across 3,329 concepts. Here each sense retains its stable ID and English wording. This edition adds annotations without changing the order or the English links.</p>
 <h3>An expression is available when all its required modules are on.</h3>
 <p>Disabling one module hides its proposals from the active counts. They remain visible under <b>Switched off</b>. A different formula might express the same idea with fewer modules. All ${fmt(K.counts.length)} switch combinations use the same fixed proposals.</p>
 ${Object.entries(Klabels).map(([k,t])=>`<p><b>${t}.</b> ${esc(Kexplain[k])}</p>`).join('')}
 <h3>What remains</h3><p>Remaining is the number of English starting senses we would still need if every active self-contained proposal were adequate. Achieving the smaller count requires teaching the mathematical conventions too. No semantic minimum or overall compression is claimed.</p>
 <p>${fmt(s)} senses received only the automatic screen. Categories help organize the search. They can misclassify individual meanings. A second reading of the proposed self-contained formulas looked for counterexamples. It was unblinded and cannot establish equivalence.</p>
 <p>Reach counts distinct other senses whose active English chains use a start. It is independent of the module selection. The 11 incomplete English entries remain unchanged.</p>
 <button class="kText" onclick="kEffect()">Compare sets ${icon('right')}</button></div>`)
}
function kEffect(){
 const b=ks.bits,c=kCount(b),t=kTotal(c);
 let lines='';
 for(let n=0;n<=K.modules.length;n++){
   const m=(1<<n)-1,h=kCount(m);
   lines+=`<tr><td><button class="kText" onclick="kApply(${m})">${n?'+ '+esc(K.modules[n-1].name):'None'}</button></td><td>${kTotal(h)}</td><td>${h.derived}</td><td>${h.anchored}</td><td>${h.partial}</td></tr>`
 }
 const tableHead='<tr><th>Module</th><th>Self-contained</th><th>Derived</th><th>Anchored</th><th>Partial</th></tr>';
 modal('Compare sets',`<div class="kDialog"><h3>Change one switch</h3>
 <p>Changes from your current selection. Derived is a subset of self-contained. Choose a row to see the affected senses.</p>
 <div class="kTable"><table><thead>${tableHead}</thead><tbody><tr><td>Now</td><td>${t}</td><td>${c.derived}</td><td>${c.anchored}</td><td>${c.partial}</td></tr>
 ${K.modules.map((m,i)=>{
   const bit=1<<i,h=kCount(b^bit);return `<tr><td><button class="kText" onclick="kDifference(${i})">${b&bit?'Remove':'Add'} ${esc(m.name)}</button></td><td>${kDelta(kTotal(h)-t)}</td><td>${kDelta(h.derived-c.derived)}</td><td>${kDelta(h.anchored-c.anchored)}</td><td>${kDelta(h.partial-c.partial)}</td></tr>`
 }).join('')}</tbody></table></div>
 ${kRange()}<h3>Build up from an empty set</h3><p>Each row keeps the previous modules. Choose a row to apply that set. The gains depend on the order shown.</p>
 <div class="kTable"><table><thead>${tableHead}</thead><tbody>${lines}</tbody></table></div>
 <p>Each family is a package of symbols. A method defined with one package might have a different derivation. The reference English order stays fixed.</p></div>`)
}
function kApply(b){closeModal();ks.bits=b;ks.filter='all';ks.limit=20;ks.category=ks.query='';kernelPage();window.scrollTo(0,0)}
let kDiff=[];
function kDifference(index){
 const bit=1<<index,a=ks.bits,b=a^bit,m=K.modules[index];
 kDiff=K.rows.filter(r=>kBucket(r,a)!==kBucket(r,b)).sort((x,y)=>K.types.indexOf(x.bucket)-K.types.indexOf(y.bucket));
 modal((a&bit?'Remove ':'Add ')+m.name,`<div class="kDialog"><div class="kFlex"><button class="kText" onclick="kEffect()">‹ Compare sets</button><button class="btn" onclick="kApply(${b})">Apply change</button></div>
 <p>${kDiff.length} recorded expressions would become ${a&bit?'unavailable':'available'}. ${kDiff.filter(r=>['derived','primitive'].includes(r.bucket)).length} are self-contained candidates.</p>
 <div id="kDList"></div></div>`);kDiffRows(0)
}
function kDiffRows(start){
 const end=Math.min(kDiff.length,start+25);
 $('kLoadDiff')?.remove();
 $('kDList').insertAdjacentHTML('beforeend',kDiff.slice(start,end).map(r=>`<section><button class="kText" onclick="go(${r.i})">${esc(D[r.i].l)} ↗</button> ${kPill(r.bucket)}<p>${esc(def(r.i)[0])}</p>${kFormula(r)}</section>`).join('')+(end<kDiff.length?`<button class="kText" id="kLoadDiff" onclick="kDiffRows(${end})">Show more</button>`:''));
}


function kRange(){
 const values=K.counts.map((c,mask)=>({mask,count:mask.toString(2).replace(/0/g,'').length,n:c[K.types.indexOf('derived')]}));
 const denom=Math.max(1,kCount(Kall).derived);let body='';
 for(let j=0;j<=K.modules.length;j++){
  const options=values.filter(v=>v.count===j),lo=Math.min(...options.map(v=>v.n)),hi=Math.max(...options.map(v=>v.n));
  const best=options.filter(v=>v.n===hi),b=best[0].mask;
  const names=K.modules.filter((m,i)=>b&(1<<i)).map(m=>m.name).join(', ')||'No modules';
  body+=`<div class="kRangeRow"><button class="kBand" onclick="kApply(${b})" title="Apply ${esc(names)}"><span>${j} on</span><span class="kTrack"><i style="width:${100*hi/denom}%"></i><b style="width:${100*lo/denom}%"></b></span><span>${lo===hi?hi:lo+'–'+hi}</span></button>
   <details class="kDetail"><summary>${best.length===1?'Best set':'One of '+best.length+' tied sets'}</summary><p>${esc(names)}</p></details></div>`
 }
 return `<h3>How many modules do we need?</h3><p>Range of derived candidates over every combination of the same size. Click a bar to apply one of the best sets. Ties use the smallest numeric mask.</p><div class="kLegend"><span>Minimum</span><span>Maximum</span></div>${body}<p>Only the number of modules is fixed here. They differ in complexity. The best sets at consecutive sizes can use different symbols.</p>`
}

