// The audit uses separate records. None are dependencies or kernel assignments.
const MA={pages:{'audit':'English starts','audit-grammar':'Grammar forms','audit-inputs':'Grammar-only inputs'},
 status:{exact:'Full candidate',disputed:'Disputed',anchored:'Needs an anchor',partial:'Partial',outside:'No useful formula',
 formal:'Formal use',conditional:'Conditional',literal:'Numeral syntax',grammar:'Grammar',lexical:'Content or name',notation:'Symbol or fragment',uncertain:'Uncertain'},
 rows:{},words:new Map(),forms:new Map(),filter:{},scenario:'without_personally_s1',rank:300};
async function loadAudit(){
 const bytes=Uint8Array.from(atob(encodedAudit),x=>x.charCodeAt(0));
 const stream=new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'));
 const {senses,forms,summary,scope}=await new Response(stream).json();
 MA.summary=summary;MA.scope=scope;
 for(const [id,name] of Object.entries(MA.pages)){
   pRegister(id,name,'Mathematical audit','Assessment of possible symbolic readings.','');
   MA.rows[id]=[];MA.filter[id]={query:'',status:'',domain:'',order:'weight',start:0}
 }
 for(const [key,status,domain,formula,note] of senses){
   const target=byLabel.get(key),d=D[target],page=d.s?'audit':'audit-inputs';
   if(!d.s&&!GR.zero.includes(target))throw Error('Unknown starting sense');
   const row={key,target,page,status,domain,formula,note,weight:d.reach,direct:P.reverse[target].length,text:def(target)[0]};
   MA.rows[page].push(row);MA.words.set(target,row)
 }
 for(const [n,key,status,domain,formula,note] of forms){
   const f=GR.rows[n];
   if(f.key!==key)throw Error('Unexpected grammar form');
   const row={key,review:scope[n],target:gId(f),page:'audit-grammar',status,domain,formula,note,weight:f.raw,direct:f.records,text:[...f.variants].join(' / ')};
   MA.rows[row.page].push(row);MA.forms.set(key,row)
 }
 if(MA.forms.size!==GR.rows.length||MA.words.size!==531)throw Error('Incomplete audit')
}
function auditReview(row){
 if(!row.review)return '';
 const [verdict,example,reason]=row.review;
 return '<div class="maReview"><b>12-context check · '+esc(verdict)+'</b> '+(example?esc(example)+' · ':'')+esc(reason)+'</div>'
}
function auditFinding(row){
 if(!row||mode===2)return '';
 const {status,domain,formula,note,page}=row;
 const hide=(!formula&&!row.review)||MA.words.has(row.target)&&supplements.has(row.target);
 return `<details class="maNote" ${hide?'':'open'}><summary>Mathematical audit · ${MA.status[status]}</summary>
 ${formula?`<div class="kMath">${esc(formula)}</div>`:''}<p>${esc(note)}</p>
 ${auditReview(row)}<small>${esc(domain)} · review only · ${pLink(page,MA.pages[page]+' ↗')}</small></details>`
}
function auditOptions(pairs,current){
 return pairs.map(([k,v])=>`<option value="${esc(k)}" ${k==current?'selected':''}>${esc(v)}</option>`).join('')
}
function auditSensitivity(){
 const names=[['published','All 31 supplied'],['no_grammar_terminals','None supplied']];
 const byReach=MA.rows['audit-inputs'].slice().sort((a,b)=>b.weight-a.weight||a.key.localeCompare(b.key));
 for(let k=1;k<=5;k++)names.push(['top_'+k+'_only','Only the top '+k+' by reach']);
 for(const r of byReach)names.push(['without_'+r.key,'All except '+r.key]);
 return `<section class="maStress"><h2>How much does coverage depend on these inputs?</h2>
 <p>Keep the 52 mathematical and model inputs. Choose which of the 31 grammar-only senses are supplied. Every other rule and link stays fixed.</p>
 <div class="maTools"><label>Grammar-only senses<select id="maScenario" onchange="MA.scenario=this.value;auditStress()">${auditOptions(names,MA.scenario)}</select></label>
 <label>English starts<select id="maRank" onchange="MA.rank=Number(this.value);auditStress()">${auditOptions([0,100,200,300,400,500].map(n=>[n,n]),MA.rank)}</select></label></div>
 <div id="maImpact" role="status"></div>
 <small>This tests the recorded graph. A single link can carry most of a sense’s reach. Words may still have alternative definitions.</small></section>`
}
function auditStress(){
 const k=MA.rank/100,n=MA.summary[MA.scenario][k],baseline=MA.summary.published[k];
 const pct=v=>(100*v/D.length).toFixed(2)+'%';
 const byReach=MA.rows['audit-inputs'].slice().sort((a,b)=>b.weight-a.weight||a.key.localeCompare(b.key));
 const top=MA.scenario.startsWith('top_')?Number(MA.scenario.split('_')[1]):0;
 const held=MA.scenario.startsWith('without_')?MA.words.get(byLabel.get(MA.scenario.slice(8))):null;
 $('maImpact').innerHTML=`<div class="maMeasure"><b>${pct(n)}</b> ${fmt(n)} of ${fmt(D.length)} available · ${fmt(baseline-n)} fewer than the published ${pct(baseline)}</div>
 ${top?'Supplied inputs include '+byReach.slice(0,top).map(r=>pLink(r.target,r.key)).join(', '):''}
 ${held?pLink(held.target,held.key)+' has '+fmt(held.direct)+' direct '+(held.direct===1?'dependent':'dependents')+(held.direct?' · '+pLink(pRanked(held.target)[0],'Open a direct dependent ↗'):''):''}`
}
function auditPage(){
 const id=P.id,grammar=id==='audit-grammar',data=MA.rows[id],state=MA.filter[id];
 const counts=new Map(),domains=new Set();
 for(const r of data){counts.set(r.status,1+(counts.get(r.status)||0));domains.add(r.domain)}
 const buttons=Object.keys(MA.pages).map(k=>`<button aria-pressed="${id===k}" onclick="pOpen('${k}')">${MA.pages[k]} <b>${fmt(MA.rows[k].length)}</b></button>`).join('');
 const classes=[['','All assessments'],...Object.entries(MA.status).filter(([s])=>counts.has(s)).map(([k,v])=>[k,v+' · '+fmt(counts.get(k))])];
 const sort=[['weight',grammar?'Most tags':'Widest reach'],['direct',grammar?'Most glosses':'Most direct users'],['alpha','Alphabetical']];
 document.title='Mathematical audit · '+MA.pages[id]+' · Acyclic Dictionary';
 $('page').innerHTML=`<article class="panel pPage">${pBar()}<div class="maPage">
 <div class="caption">Mathematical kernel · editorial review</div><h1>Mathematical audit</h1>
 <p>Which meanings can the kernel express, and what extra information do the others need? Each judgment applies to the cited sense or construction. The published graph is unchanged.</p>
 <nav aria-label="Audit sections" class="maTabs">${buttons}</nav>
 <p>${grammar?'The reader counts tags once per stored gloss. A formal use describes one construction. Numeral syntax covers the written number only. The 100 most frequent forms have a second check across 12 contexts each. A sample cannot establish a universal reading. Select any form for its examples.':
 id==='audit-inputs'?'These 31 sense labels share 15 definitions made entirely of grammar tags. The published coverage calculation supplies all 31 separately from the 500 English starts.':
 'The 500 supplied English senses appear in order of downstream reach. Reach counts distinct dependent senses at any distance. Direct users refer to this sense in one step.'}</p>
 ${id==='audit-inputs'?auditSensitivity():''}
 <details class="maLegend"><summary>How to read these judgments</summary><p>${grammar?
 'A formal use fits an operator in a particular construction. A conditional reading requires additional assumptions. Grammar covers structural functions. Content words, names and technical fragments can carry source tags even when they serve other roles.':
 'A full candidate covers the stated meaning under the nine kernel modules. Disputed means the reviews differed on full coverage. An anchored reading requires an interpreted relation, standard or frame. A partial formula captures one aspect. No useful formula means the review found none under the present rules.'}</p>
 <p>Notation is local to each row. These are proposals for review, including assumptions that may be debatable. No formula here earns coverage credit. ${pLink('math','Explore the kernel ↗')}</p></details>
 <div class="maTools"><label>Search<input type="search" id="maQuery" value="${esc(state.query)}" placeholder="Word, label, symbol or reason" oninput="auditFilter('query',this.value)"></label>
 <label>Assessment<select id="maStatus" onchange="auditFilter('status',this.value)">${auditOptions(classes,state.status)}</select></label>
 <label>Domain<select id="maDomain" onchange="auditFilter('domain',this.value)">${auditOptions([['','All domains'],...[...domains].sort().map(v=>[v,v])],state.domain)}</select></label>
 <label>Order<select id="maOrder" onchange="auditFilter('order',this.value)">${auditOptions(sort,state.order)}</select></label></div>
 <div id="maResults"></div></div></article>`;
 if(id==='audit-inputs')auditStress();auditRows()
}
function auditFilter(key,value){
 const state=MA.filter[P.id];state[key]=value;state.start=0;auditRows()
}
function auditTurn(delta){
 MA.filter[P.id].start+=delta;auditRows();$('maResults').scrollIntoView({block:'start'})
}
function auditRows(){
 const id=P.id,grammar=id==='audit-grammar',state=MA.filter[id],needle=state.query.trim().toLowerCase();
 const list=MA.rows[id].filter(r=>(!state.status||r.status===state.status)&&(!state.domain||r.domain===state.domain)&&
   (!needle||[r.key,r.text,r.formula,r.note,...(r.review||[])].join(' ').toLowerCase().includes(needle)));
 list.sort((a,b)=>(state.order==='alpha'?0:b[state.order]-a[state.order])||a.key.localeCompare(b.key));
 const start=state.start,step=24,end=Math.min(list.length,start+step);
 const pager=`<div class="maPager"><span role="status">${list.length?fmt(start+1)+'–'+fmt(end)+' of '+fmt(list.length):'No matches'}</span>
 <button ${start?'':'disabled'} onclick="auditTurn(-24)">← Previous</button><button ${end<list.length?'':'disabled'} onclick="auditTurn(24)">Next →</button></div>`;
 const rows=list.slice(start,end).map(r=>`<tr><th scope="row">${pLink(r.target,r.key+' ↗')}
 <small>${fmt(r.weight)} ${grammar?'tags':'downstream'} · ${fmt(r.direct)} ${grammar?'glosses':'direct'}</small>${grammar?'':'<span>'+esc(r.text)+'</span>'}</th>
 <td><b>${MA.status[r.status]}</b><small>${esc(r.domain)}</small></td>
 <td>${r.formula?'<div class="kMath">'+esc(r.formula)+'</div>':''}${esc(r.note)}${auditReview(r)}</td></tr>`).join('');
 $('maResults').innerHTML=pager+(rows?`<table class="maTable"><thead><tr><th>${grammar?'Form':'Sense and definition'}</th><th>Assessment</th><th>Mathematical reading and limits</th></tr></thead><tbody>${rows}</tbody></table>`:'')+(list.length>step?pager:'')
}
