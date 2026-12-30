// Cumulative coverage. The same display runs in the full reader and in the light file.
const CV={key:'compact',den:'lexical',measure:'known',k:0,ready:false,n:206941};
const cvNames={compact:'Fewer starts',window:'Balanced',fast:'Shortest depth',before:'Earlier model',english:'Original English'};
const cvMetrics={known:'Known + derived',derived:'Derived only',nonterminal:'Of nonterminals'};
async function cvInit(){
 const data='__COVERAGE__';
 const bytes=Uint8Array.from(atob(data),c=>c.charCodeAt(0));
 CV.all=await new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))).json();
 CV.ready=true
}
function cvExisting(){return typeof ZC!=='undefined'}
function cvLabel(i){return cvExisting()?D[i].l:CV.all.labels[i][0]}
function cvGloss(i){return cvExisting()?def(i)[0]:CV.all.labels[i][1]}
function cvLink(i){
 if(!cvExisting()){cvMove(CV.rows.findIndex(x=>x[0]===i)+1,true);return}
 if(['before','english'].includes(CV.key)){pEnglish(CV.key==='english');go(i);return}
 if(CV.key!==ZC.key)zInit(CV.key);
 zGo(i)
}
function cvRate(k,mode=CV.measure){
 const a=CV.v[k],b=a-CV.free-k;
 return mode==='known'?100*a/CV.n:mode==='derived'?100*b/CV.n:100*b/(CV.n-CV.record.terms.length)
}
function cvStr(x){return x.toFixed(x<Math.ceil(x)&&Math.ceil(x)-x<.005?4:2)+'%'}
function cvSet(key,val){
 CV[key]=val;
 if(key==='key'||key==='den')CV.k=Math.min(CV.k,CV.all[CV.key][CV.den].length-1);
 cvPage()
}
function cvPage(){
 const c=CV,rec=c.record=c.all[c.key];
 c.v=rec[c.den];c.rows=rec.terms.filter(r=>c.den==='all'||!r[3]);
 c.free=rec.terms.length-c.rows.length;c.max=c.rows.length;
 c.k=Math.min(c.k,c.max);
 document.title='Starting senses · Acyclic Dictionary';
 const opts=(list,active)=>Object.entries(list).map(([id,t])=>`<option value="${id}" ${active===id?'selected':''}>${t}</option>`).join('');
 const keys=[50,90,95,99],indexes=keys.map(p=>c.v.findIndex((v,k)=>cvRate(k)>=p));
 const pills=keys.map((p,j)=>`<button ${indexes[j]<0?'disabled':''} onclick="cvMove(${indexes[j]},true)"><span>${p}%</span><b>${indexes[j]<0?'—':fmt(indexes[j])}</b></button>`).join('');
 const choices=Object.keys(cvNames).map(key=>`<button aria-pressed="${key===c.key}" onclick="cvSet('key','${key}')">${cvNames[key]}</button>`).join('');
 const flag=c.den==='all'?'Every zero-input sense is ranked. No terminals are supplied in advance.':c.key==='english'?'The 31 unlinked entries are supplied at rank zero.':'Rank zero grants 53 formula terminals and 31 unlinked entries. The model and its assumptions stay available.';
 const full=cvExisting();
 $('page').innerHTML=`<article class="cvBox panel"><div class="cvHead"><div><div class="cvTag">Starting senses &nbsp; / &nbsp; ${fmt(c.n)} WordNet senses</div>
 <h1>How much can you define?</h1></div><div class="cvEditions">${choices}</div></div>
 <div class="cvLayout"><div class="cvChart">
 <div class="cvFlex"><label>Coverage <select aria-label="Coverage measure" onchange="cvSet('measure',this.value)">${opts(cvMetrics,c.measure)}</select></label>
 <label><input type="checkbox" ${c.den==='all'?'checked':''} onchange="cvSet('den',this.checked?'all':'lexical')"> Rank all terminals</label></div>
 ${cvChart()}
 <input type="range" id="cvSlider" min="0" max="${c.max}" value="${c.k}" aria-label="Number of starting senses" oninput="cvMove(+this.value,true)">
 <div class="cvFlex cvAxis"><span>0</span><span>Starting senses supplied</span><span>${fmt(c.max)}</span></div></div>
 <aside><div class="cvTag">First rank to reach each threshold</div><div class="cvPills">${pills}</div>
 <div id="cvNow"></div></aside></div>
 <div class="cvFlex cvTools"><div class="cvFlex"><label>Go to rank <input id="cvRank" type="number" min="0" max="${c.max}" value="${c.k}" onchange="cvMove(+this.value,true)"></label>
 <label><input type="search" id="cvFind" placeholder="Find a starting sense…" aria-label="Find a starting sense" oninput="cvFind(this.value)"></label><span id="cvFound"></span></div>
 <button class="tool" onclick="cvSave()">↓ Save table</button></div>
 <div class="cvScroll" id="cvScroll"><table><thead><tr><th>Rank</th><th>Starting sense</th><th title="Distinct other senses that depend on this one, directly or indirectly">Downstream</th><th class="cvOpt">Direct</th><th title="Newly derivable at this rank, excluding supplied senses">New</th><th class="cvOpt">Derived</th><th class="${c.measure!=='known'?'cvTint':''}">${c.measure==='nonterminal'?'Of nonterminals':'Derived %'}</th><th class="${c.measure==='known'?'cvTint':''}">Covered %</th></tr></thead><tbody id="cvBody"></tbody></table></div>
 <div class="cvFoot"><p><b>Read down the table.</b> Each row grants the named sense and every one above it. A definition becomes available when all its inputs are known, recursively. Each downstream sense counts once per start. Ties use the label. ${flag}</p>
 <p><b>Derived %</b> excludes supplied terminals from the numerator. <b>Covered %</b> includes them. Both divide by ${fmt(c.n)}. Choose <b>Of nonterminals</b> to divide derived senses by the ${fmt(c.n-rec.terms.length)} entries with inputs. A dash means the threshold cannot be reached. New counts only additional definitions. The order is fixed within each edition.</p>
 <p>${full?'Choose a label to inspect its definition. Return with the Coverage tab.':'Choose a row to read its original gloss.'} Each curve measures reach in the recorded dependency graph. It gives all senses equal weight, regardless of usage frequency. Edited definitions are experimental.</p></div></article>`;
 $('cvBody').innerHTML=c.v.map((a,k)=>{
  const r=c.rows[k-1],derived=a-c.free-k,add=k?a-c.v[k-1]-1:derived,rate=cvRate(k,'known'),pure=cvRate(k,c.measure==='nonterminal'?'nonterminal':'derived');
  return `<tr id="cvRow${k}" onclick="cvMove(${k},false)"><td>${fmt(k)}</td><td>${k?`<button title="${esc(cvGloss(r[0]))}" onclick="event.stopPropagation();cvLink(${r[0]})">${esc(cvLabel(r[0]))}</button>${r[3]?r[3]===1?' ∑':' ◇':''}`:'Initial inputs'}</td><td>${k?fmt(r[1]):'—'}</td><td class="cvOpt">${k?fmt(r[2]):'—'}</td><td>${fmt(add)}</td><td class="cvOpt">${fmt(derived)}</td><td style="--pct:${pure}%" class="cvBar">${cvStr(pure)}</td><td class="cvBar" style="--pct:${rate}%">${cvStr(rate)}</td></tr>`
 }).join('');
 cvMove(c.k,true)
}
function cvChart(){
 const c=CV;
 const pts=c.v.map((_,k)=>((k/c.max)*750).toFixed(2)+','+(202-2*cvRate(k)).toFixed(2)).join(' ');
 return `<div class="cvFrame"><svg id="cvPlot" viewBox="0 0 750 206" preserveAspectRatio="none" role="img" aria-label="Cumulative coverage by number of starting senses" onclick="cvPoint(event)" onpointermove="if(event.buttons===1)cvPoint(event)">
 <defs><linearGradient x1="0" y1="0" x2="0" y2="1" id="cvFade"><stop offset="0%" stop-color="#6baf95" stop-opacity=".38"/><stop offset="100%" stop-color="#6baf95" stop-opacity=".06"/></linearGradient></defs>
 ${[0,25,50,75,100].map(p=>`<line x1="0" x2="750" y1="${202-p*2}" y2="${202-p*2}" stroke="#d3dfd6" stroke-dasharray="4 4"/>`).join('')}
 <polygon points="0,202 ${pts} 750,202" fill="url(#cvFade)"/><polyline fill="none" stroke="#11634d" stroke-width="2.5" vector-effect="non-scaling-stroke" points="${pts}"/>
 <line id="cvLine" x1="0" x2="0" y1="0" y2="202" stroke="#ac5821" stroke-width="1.5" stroke-dasharray="4 3"/><circle id="cvDot" r="5.5" fill="#ab5020" stroke="white" stroke-width="2"/>
 </svg><div class="cvY"><span>100%</span><span>75%</span><span>50%</span><span>25%</span></div></div>`
}
function cvPoint(e){const r=$('cvPlot').getBoundingClientRect();cvMove(Math.round((e.clientX-r.left)*CV.max/r.width),true)}
function cvMove(n,jump){
 const c=CV,k=Math.min(c.max,Math.max(0,Math.round(n)||0)),entry=c.rows[k-1];
 $('cvRow'+c.k)?.classList.remove('cvCurrent');
 c.k=k;
 const row=$('cvRow'+k),box=$('cvScroll'),x=750*k/c.max,y=202-2*cvRate(k);
 row?.classList.add('cvCurrent');
 if(jump&&row?.getBoundingClientRect&&box?.getBoundingClientRect)box.scrollTop+=row.getBoundingClientRect().top-box.getBoundingClientRect().top-box.clientHeight*.38;
 $('cvRank').value=k;$('cvSlider').value=k;
 for(const side of ['x1','x2'])$('cvLine').setAttribute(side,x);
 $('cvDot').setAttribute('cx',x);$('cvDot').setAttribute('cy',y);
 const amount=c.measure==='known'?c.v[k]:c.v[k]-k-c.free;
 const denom=c.measure==='nonterminal'?c.n-c.record.terms.length:c.n;
 $('cvNow').innerHTML=`<div><b>${cvStr(cvRate(k))}</b> with ${fmt(k)} ranked starts</div><p>${fmt(amount)} of ${fmt(denom)} · ${cvMetrics[c.measure]}</p><div class="cvGloss">${entry?`<strong>${esc(cvLabel(entry[0]))}</strong> · ${esc(cvGloss(entry[0]))}`:'Move the slider, select a percentage or choose a row.'}</div>`
}
function cvFind(value){
 const query=value.trim().replaceAll(' ','_').toLowerCase(),c=CV;
 if(!query){$('cvFound').textContent='';return}
 let idx=c.rows.findIndex(r=>cvLabel(r[0]).toLowerCase()===query);
 if(idx<0)idx=c.rows.findIndex(r=>cvLabel(r[0]).toLowerCase().startsWith(query));
 $('cvFound').textContent=idx<0?'No match':'';
 if(idx>=0)cvMove(idx+1,true)
}
function cvSave(){
 const c=CV,rows=[['rank','sense','downstream','direct','new_definitions','derived','derived_pct_of_corpus','covered','covered_pct_of_corpus','derived_pct_of_nonterminals']];
 c.v.forEach((a,k)=>{
  const r=c.rows[k-1],d=a-k-c.free;
  rows.push([k,r?cvLabel(r[0]):'-',r?r[1]:null,r?r[2]:null,k?a-c.v[k-1]-1:d,d,cvRate(k,'derived').toFixed(6),a,cvRate(k,'known').toFixed(6),cvRate(k,'nonterminal').toFixed(6)])
 });
 const url=URL.createObjectURL(new Blob([rows.map(row=>row.join('\t')).join('\n')+'\n'],{type:'text/tab-separated-values'})),a=document.createElement('a');
 a.href=url;a.download='coverage-'+c.key+'-'+c.den+'.tsv';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000)
}
