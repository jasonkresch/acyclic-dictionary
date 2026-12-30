// Study III. All indices refer to the original entry array. Only this view changes edges.
const R={active:new Map,review:new Map,base:new Map,view:'trace',filter:'all',search:'',sort:'reach',limit:30,trace:[]};
const rNames={modeled:'New inputs',input:'Model input',self:'Self-link',cycle:'Longer loop',math:'Math input',restored:'Restored English'};
const rPackages={math:'Mathematics',frame:'Reference frame',time:'Physical time',region:'Bodies & paths',fields:'Fields & interactions',gravity:'Gravity',dynamics:'Mechanics',stats:'Thermodynamics',bonds:'Atomic structure & bonding',constants:'Measured parameters',si:'SI standards',convention:'Conventions',context:'Context & thresholds',life:'Living systems',design:'Purpose & design',signal:'Signals & perception'};
async function rInit(){
 const el=$('reductionData'),data=Uint8Array.from(atob(el.textContent),c=>c.charCodeAt(0));el.remove();
 Object.assign(R,await new Response(new Blob([data]).stream().pipeThrough(new DecompressionStream('gzip'))).json());
 R.roots.forEach(t=>R.base.set(t.i,t));
 R.found=new Set(R.restored);R.extraSet=new Set(R.extra);R.ranks=new Int32Array(D.length);
 R.rows.forEach(t=>{if(t.active)R.active.set(t.i,t);onList(R.review,t.i,t)});
 R.order.forEach((i,k)=>{R.ranks[i]=k+1});
 if(R.order.length!==D.length||R.ranks.some(x=>!x))throw Error('Missing physical rank');
 for(const i of R.order)for(const j of rDeps(i))if(!(R.ranks[j]<R.ranks[i]))throw Error('Late physical input');
 R.alts=new Map(R.ratios.map(t=>[t.i,t]));
 R.altNeeds=new Map;
 for(const i of R.order){
   const t=R.active.get(i);
   if(!t)continue;
   const alt=R.alts.get(i);
   R.altNeeds.set(i,new Set([...(alt?.local||t.local),...(alt?.inputs||t.inputs).flatMap(j=>[...(R.altNeeds.get(j)||[])])]));
 }
 R.full=R.stats.scenarios.at(-1);R.enabled=new Set(R.packages);R.i=byLabel.get('capillary_action_s1');
}
function rDeps(i){return R.active.get(i)?.inputs??(R.found.has(i)?dataList(i):aDependencies(i))}
function rFlag(i){return R.ranks[i]<=A.route.first?'Atlas':R.active.has(i)?'formula':R.found.has(i)?'restored':'English'}
function rRead(i){
 let t=R.active.get(i);
 if(t)return t;
 if(R.ranks[i]<=A.route.first){
   const o=A.by.get(D[i].l)||[];return o.find(x=>['key','derived','primitive','model'].includes(x.level)&&x.source!=='first')||o[0]
 }
}
function rTag(i){
 const a=R.active.get(i);
 if(a)return a.inputs.length?'Round '+a.round+' · '+a.group:'Model input · '+a.group;
 if(R.found.has(i))return 'English links restored';
 if(R.ranks[i]<=A.route.first)return R.ranks[i]<=A.route.pure?'Atlas · Mathematics':R.ranks[i]<=A.route.pure+4?'Atlas · Field input':'Atlas · Physical model';
 if(R.extraSet.has(i))return 'English · All paths reach the model';
 return rNames[R.base.get(i)?.status]||(!rDeps(i).length?'Unlinked English':'English definition')
}
function rGo(i,drill=false){
 if(!D[i])return;
 if(drill)R.trace.push(R.i);else R.trace=[];
 R.i=i;R.view='trace';
 if(page!=='reduction')switchPage('reduction');else rPage();
 window.scrollTo(0,0)
}
function rTrail(k){const i=R.trace[k];R.trace=R.trace.slice(0,k);R.i=i;rPage()}
function rTab(name){R.view=name;rPage()}
function rPage(){
 if(mode===2){$('page').innerHTML='<div class="panel"><button class="btn" onclick="setMode(0)">Show English and notation</button></div>';return}
 document.title='Physical reduction · Acyclic Dictionary';
 const c=R.full;
 $('page').innerHTML=`<div class="rr">
 <div class="rHeading"><div><div class="kCap">Study III &nbsp; / &nbsp; 206,941 senses</div><h1>Physical reduction</h1></div>
 <div class="rTools"><button class="kText" onclick="rMethod()">How to read the counts</button><button class="btn outline" onclick="rSave()">Save order ↓</button></div></div>
 <div class="rStrip">
 <div><small>Atlas foundations</small><strong>3,370</strong></div>
 <div><small>Given earlier inputs</small><strong>−${c.roots_linked}</strong></div>
 <div><small>English restored</small><strong>−${c.restored}</strong></div>
 <div><small>New model inputs</small><strong>+${c.new_terminals}</strong></div>
 <div><small>Foundations now</small><strong>${fmt(c.remaining)}</strong></div>
 </div>
 <div class="rNav">${Object.entries({trace:'Follow a definition',list:'Foundations by reach',models:'Assumptions'}).map(([k,v])=>`<button aria-pressed="${R.view===k}" onclick="rTab('${k}')">${v}</button>`).join('')}</div>
 <div id="rBody"></div></div>`;
 if(R.view==='trace')rInspect();else if(R.view==='models')rModels();else rList()
}
function rInspect(){
 const i=R.i,t=rRead(i),j=R.ranks[i],ds=rDeps(i),root=R.base.get(i),others=(R.review.get(i)||[]).filter(a=>!a.active);
 const prev=R.trace.map((v,k)=>`<button class="kText" onclick="rTrail(${k})">${esc(D[v].l)}</button>`).join(' › ');
 const lead=(a)=>a&&a.formula?`<div class="rFormula"><div class="kCap">Notation · ${a.round?'Model reading':'Atlas'}</div><div class="kMath">${esc(a.formula)}</div><p>${esc(a.note)}</p>${a.review?'<p class="rWarning">'+esc(a.review)+'</p>':''}</div>`:'';
 const external=t?.round?t.requires:t?.anchors||[];
 const buttons=[['resonance_s5','Vocal resonance'],['capillary_action_s1','Capillary action'],['boil_s2','Boiling point'],['airplane_s1','Airplane'],['gear_s2','Gears'],['water_s1','Water'],['sensation_s1','Sensation'],['manner_s1','Manner']];
 $('rBody').innerHTML=`<div class="rBar"><div class="rSearch"><input type="search" id="rFind" aria-label="Find a word or sense" placeholder="Find a word or sense ID" onkeydown="if(event.key==='Enter')rFindWord()"><button class="btn" onclick="rFindWord()">Find</button></div>
 <div class="rStep"><button aria-label="Previous rank" onclick="rGo(R.order[${j-2}])" ${j===1?'disabled':''}>←</button>
 <label>Step <input aria-label="Reading rank" type="number" min="1" max="${D.length}" value="${j}" onchange="rGo(R.order[Math.max(0,Math.min(D.length-1,Math.trunc(+this.value)-1))])"></label>
 <span>of ${fmt(D.length)}</span><button aria-label="Next rank" onclick="rGo(R.order[${j}])" ${j===D.length?'disabled':''}>→</button></div></div>
 <div class="rTry">${buttons.map(([k,l])=>`<button aria-pressed="${D[i].l===k}" onclick="rGo(${byLabel.get(k)})">${l}</button>`).join('')}</div>
 ${prev?'<div class="rBread">'+prev+' › '+esc(D[i].l)+'</div>':''}
 <div class="rStudy"><section><div class="kCap">${esc(rTag(i))}</div>
 <div class="rTitle"><h2>${esc(D[i].n)}</h2><button class="kText" onclick="go(${i})">${esc(D[i].l)} ↗</button></div>
 <p class="rEng">${esc(def(i)[0])}</p>${lead(t)}
 ${external.length?`<div class="rTags">${external.map(k=>`<span>${esc(rPackages[k]||A.names[k]?.[0]||k)}</span>`).join('')}</div><small class="rHelp">Earlier model steps contribute their assumptions. The Atlas prefix stays fixed.</small>`:''}
 ${root&&['cycle','self','modeled','restored'].includes(root.status)?`<div class="rLine"><button class="kText" onclick="rWhy(${i})">${root.baseline?'Why the English links already worked':root.status==='cycle'||root.status==='self'?'Show the unresolved loop':'Show the previous loop'} ↗</button></div>`:''}
 ${others.map(a=>`<details class="rHold" ${!t?'open':''}><summary>${a.level==='partial'?'Partial reading':a.level==='hold'?'Alternate reading':'Missing prerequisites'} · excluded</summary><div class="kMath">${esc(a.formula)}</div><p>${esc(a.note)} ${esc(a.review)}</p>${a.missing.map(h=>`<button class="kText" onclick="rGo(${h})">${esc(D[h].l)} ↗</button>`).join(' ')}</details>`).join('')}
 </section><aside><div class="rSide"><b>Earlier inputs</b><span>${ds.length}</span></div>
 <p class="rHelp">${ds.length?'Choose an input to trace it one step further.':t?'This reading uses the stated model without an earlier word.':'The lexical chain stops here.'}</p>
 ${ds.map(v=>`<button class="rInput" onclick="rGo(${v},true)"><small>STEP ${fmt(R.ranks[v])}</small><strong>${esc(D[v].n)} <span>→</span></strong><small>${esc(D[v].l)}</small></button>`).join('')}
 ${root?`<div class="rFoot">Other senses using this entry<br><strong>${fmt(root.reach)}</strong> <small>in Study III</small><br>${fmt(root.old)} in the Atlas</div>`:''}</aside></div>
 <p class="rHelp">The order uses the full model. Formulas may describe a limited physical reading. The English text stays intact. <button class="kText" onclick="rMethod()">Study notes ↗</button></p>`
}
function rFindWord(){
 const s=$('rFind').value.trim().toLowerCase(),i=byLabel.get(s.replaceAll(' ','_'))??byName.get(norm(s))?.[0]??[...(byForm.get(norm(s))||[])][0];
 if(i===undefined){tell('No match. Try a word or an exact sense ID.');return}
 rGo(i)
}
function rPath(i,old){
 const prior=new Int32Array(D.length);prior.fill(-1);
 const q=[i];prior[i]=i;
 for(let k=0;k<q.length;k++){
   const v=q[k],a=v===i?dataList(i):old?aDependencies(v):rDeps(v);
   for(const u of a){
      if(u===i){const p=[i];let x=v;while(x!==i){p.push(x);x=prior[x]}p.push(i);return p.reverse()}
      if(prior[u]===-1){prior[u]=v;q.push(u)}
   }
 }
 return []
}
function rWhy(i){
 const r=R.base.get(i),old=!['cycle','self'].includes(r.status);
 const path=rPath(i,old);
 modal(path.length?(old?'The earlier loop':'Why this sense remains'):'An earlier opportunity',`<div class="kDialog"><p>${path.length?'Each label requires the next if we restore the English wording’s links in '+(old?'the original Atlas.':'the current order. The last step returns to the start.'):'The original Atlas had already broken every return path for this definition. Its English links could be restored without the added model.'}</p><p>${path.map(j=>`<button class="kText" onclick="closeModal();rGo(${j})">${esc(D[j].l)}</button>`).join(' → ')}</p>
 <p>These paths use the stored choice of sense for each word. A direct self-link can result from an annotation error or a word used inside its own definition.</p></div>`)
}
function rList(){
 $('rBody').innerHTML=`<p class="rHelp">The 3,366 original starts left in the Atlas. Reach counts distinct other entries depending on each sense, directly or through any number of steps. An entry can gain prerequisites and still have high reach.</p>
 <div class="rFilters"><input id="rQuery" aria-label="Filter foundations" type="search" placeholder="Search labels and English wording" value="${esc(R.search)}" oninput="R.search=this.value;rFilter()">
 <select aria-label="Filter by outcome" onchange="R.filter=this.value;rFilter()">${Object.entries({all:'All outcomes',remain:'Still supplied',...rNames,added:'Added notation',blocked:'Excluded proposals',new:'Newly restorable'}).map(([k,v])=>`<option value="${k}" ${k===R.filter?'selected':''}>${v}</option>`).join('')}</select>
 <select aria-label="Choose order" onchange="R.sort=this.value;rFilter()">${Object.entries({reach:'Study III reach',old:'Atlas reach',rank:'Reading order',name:'A to Z'}).map(([k,v])=>`<option value="${k}" ${k===R.sort?'selected':''}>${v}</option>`).join('')}</select>
 <button class="kText" onclick="rSave(true)">Save list ↓</button></div>
 <div id="rTable"></div>`;rFilter()
}
function rFilter(more=false){
 if(!more)R.limit=30;
 const f=R.filter,s=norm(R.search),l=R.roots.filter(t=>{
 if(f!=='all'&&f!==t.status&&!(f==='remain'&&!rDeps(t.i).length)&&!(f==='added'&&R.active.has(t.i))&&!(f==='blocked'&&R.review.has(t.i)&&!R.active.has(t.i))&&!(f==='new'&&t.status==='restored'&&!t.baseline))return false;
 return !s||norm(D[t.i].l+' '+def(t.i)[0]).includes(s)
 }).sort((a,b)=>(R.sort==='name'?0:R.sort==='rank'?R.ranks[a.i]-R.ranks[b.i]:b[R.sort]-a[R.sort])||D[a.i].l.localeCompare(D[b.i].l));
 R.filtered=l;
 $('rTable').innerHTML=`<div class="rCol rHeader"><b>${fmt(l.length)} matches</b><span>Outcome</span><span>Atlas reach</span><span>New reach</span></div>`+l.slice(0,R.limit).map(t=>`<button class="rCol" onclick="rGo(${t.i})"><span><b>${esc(D[t.i].l)}</b><small>${esc(def(t.i)[0])}</small></span><span>${rNames[t.status]}</span><span>${fmt(t.old)}</span><span>${fmt(t.reach)}</span></button>`).join('')+(l.length>R.limit?'<button class="btn" onclick="R.limit+=50;rFilter(true)">Show more</button>':'')
}
function rEnabled(){
 return [...R.active.values()].filter(t=>(R.useRatio?[...R.altNeeds.get(t.i)]:t.requires).every(x=>R.enabled.has(x)))
}
function rModels(){
 const live=rEnabled(),root=live.filter(t=>R.base.has(t.i)),c=R.full;
 const tile=(k)=>`<label><input type="checkbox" ${R.enabled.has(k)?'checked':''} onchange="this.checked?R.enabled.add('${k}'):R.enabled.delete('${k}');rModels()">${rPackages[k]}</label>`;
 $('rBody').innerHTML=`<div class="rStudy"><section><div class="kCap">Assumptions beyond the Atlas</div><h2>Which formulas survive?</h2>
 <p>Switch off an assumption to remove every new formula that needs it, including indirectly. The first 481 steps stay fixed.</p>
 <label class="rRatio"><input type="checkbox" ${R.useRatio?'checked':''} onchange="R.useRatio=this.checked;rModels()"> Use reference ratios for mass, energy and pressure</label>
 <div class="rToggles">${R.packages.map(tile).join('')}</div>
 <div class="rTry">${['Physical','Ratios','With units','With context','All','None'].map((s,i)=>`<button onclick="R.useRatio=${i===1};R.enabled=new Set(R.packages.slice(0,${[10,10,12,13,16,0][i]}));rModels()">${s}</button>`).join('')}</div>
 <p class="rHelp">The switches change formula availability here. Follow a definition and the saved order always use the full model. Each group can supply many facts.</p></section>
 <aside><div class="kCap">Available formulas</div><h2>${live.length} / ${c.admitted}</h2><p>They cover <b>${root.length}</b> original starts, including <b>${root.filter(t=>t.inputs.length).length}</b> with at least one earlier input.</p>
 <details><summary>Browse available formulas</summary><div class="rModelList">${live.map(t=>`<button class="kText" onclick="rGo(${t.i})">${esc(D[t.i].l)}</button>`).join(' ')}</div></details></aside></div>
 <details class="rRatioMath" ${R.useRatio?'open':''}><summary>Three alternative readings without SI units</summary>
 <p>Quantities can be compared with an arbitrary reference. In the physical configuration, this changes the number of available formulas from ${R.stats.scenarios[1].admitted} to ${R.relative.length}. A reference object or state is still required.</p>
 ${R.ratios.map(a=>`<h3>${esc(D[a.i].l)}</h3><div class="kMath">${esc(a.formula)}</div><p>${esc(a.note)}</p>`).join('')}</details>
 <h2>Independent graph checks</h2><p class="rHelp">For each configuration we also retested the stored English links and charged newly supplied labels. The first row tries restorations alone. Ratios uses alternative physics formulas with a reference scale. No repairs withholds four scientific corrections. The reference ratio switch affects the availability counts above.</p>
 <div class="rCol rHeader"><span>Additional models</span><span>Linked starts</span><span>Restored</span><span>Remaining</span></div>${R.stats.scenarios.map((t,k)=>`<div class="rCol"><span>${k===0?'None':t.scenario}</span><span>${t.roots_linked}</span><span>${t.restored}</span><b>${fmt(t.remaining)}</b></div>`).join('')}
 <p class="rHelp">The full configuration includes context, design, biology and perception. Reachability alone does not establish semantic equivalence.</p>`
}
function rMethod(){
 const c=R.full;
 modal('What changed?',`<div class="kDialog"><p>The Atlas began with 3,366 original starting labels and four field references. We kept the first 481 steps, including 29 mathematical candidates, and added ${c.admitted} model readings in ${c.rounds} rounds. Each input must appear before the word that uses it.</p>
 <p>Of ${c.root_notation} starting labels with a new model, ${c.roots_linked} now use earlier labels. The rest still count as supplied. The new model also introduces ${c.new_terminals} lexical inputs, namely ${R.stats.paid.map(esc).join(', ')}.</p>
 <p>Restoring English links accounts for another ${c.restored} entries. ${c.retained_from_eight} of those were already possible under the Atlas. Every remaining ordinary start has a return path if restored individually. Click its label in Foundations by reach to see the loop.</p>
 <p><b>${fmt(c.remaining)} supplied senses</b> plus 31 unlinked entries give ${fmt(c.zero_links)} zero-input labels. This counts words. It assigns no information cost to a physical theory, convention or functional description.</p>
 <p>${fmt(c.closed)} labels reach only the chosen model and the fixed Atlas prefix, including ${c.indirect_closure} by ordinary English links. This includes idealized species identities and readings with extra assumptions. Partial and held formulas receive no credit.</p>
 <p>Explore, Atlas and Kernel I preserve their own earlier views. The physical study is separate. The appearance of an English link in an acyclic order does not certify its linguistic accuracy.</p></div>`)
}
function rSave(list=false){
 const a=document.createElement('a'),rows=list?['label\toutcome\tatlas_reach\tnew_reach\trank']:['rank\tlabel\troute\tinput_ranks'];
 if(list){for(const t of R.filtered)rows.push([D[t.i].l,t.status,t.old,t.reach,R.ranks[t.i]].join('\t'))}
 else for(const i of R.order)rows.push([R.ranks[i],D[i].l,rFlag(i),rDeps(i).map(v=>R.ranks[v]).join(' ')].join('\t'));
 a.href=URL.createObjectURL(new Blob([rows.join('\n')+'\n'],{type:'text/tab-separated-values;charset=utf-8'}));a.download=list?'foundations.tsv':'order.tsv';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),4000)
}
function rAside(i){
 if(mode===2||(!R.review.has(i)&&!R.base.has(i)&&!R.found.has(i)&&!R.extraSet.has(i)))return '';
 const a=R.active.get(i);
 return `<div class="rAside"><button class="kText" onclick="rGo(${i})">Physical reduction · Step ${fmt(R.ranks[i])} ↗</button>${a?`<div class="kMath">${esc(a.formula)}</div><p>${esc(a.note)}</p>`:''}<small>${esc(rTag(i))}</small></div>`
}
