// Separate overlay. The earlier reader's counts and links stay in their original views.
const ZC={filter:'rescued',start:0,query:'',side:0};
const ZDATA=__EDITION_JSON__;
function zChoose(key){
 zInit(key);zPage();
 try{history.replaceState({},'',zHash(cur))}catch{}
}
function zInit(key='compact'){
 const z=ZC;
 const variant=ZDATA.variants?.[key];
 Object.assign(z,ZDATA,{key},variant||{});
 if(variant){
  z.starts=ZDATA.starts.map(([i,s,x,y,path,cert],k)=>[i,s,x,variant.reach[k],path,cert]);
 }
 const n=D.length,H=new Uint16Array(n),H0=new Uint16Array(n),degree=new Uint16Array(n),rev=Array.from({length:n},()=>[]),order=[];
 z.map=new Map(z.edits.map(r=>[r[0],r]));z.roots=new Map(z.starts.map(r=>[r[0],r]));
 z.impact=new Map(z.impacts.filter(r=>z.map.get(r[0])?.[2]===ZDATA.edits.find(e=>e[0]===r[0])?.[2]).map(r=>[r[0],r]));z.scores=new Map(z.priority);
 for(const i of R.order){
  for(const j of rDeps(i))H0[i]=Math.max(H0[i],H0[j]+1);
  for(const j of zDeps(i)){degree[i]++;rev[j].push(i)}
  if(!degree[i])order.push(i)
 }
 for(const i of order)for(const j of rev[i]){
  H[j]=Math.max(H[j],H[i]+1);
  if(!--degree[j])order.push(j)
 }
 if(order.length!==n||order.filter(i=>!H[i]).length!==z.report[key].terminals)throw Error('Compact edition does not close');
 if(variant)for(const row of z.starts)if(!H[row[0]]&&row[1]==='derived')row[1]='held';
 Object.assign(z,{H,H0,rev,order});
 z.home=z.impact.keys().next().value??z.edits[0]?.[0]??byLabel.get('sensation_s1');
 z.lists={
  rescued:['Newly defined',z.starts.filter(a=>a[1]==='derived').sort((a,b)=>b[2]-a[2]).map(r=>r[0]),'Earlier downstream reach'],
  kept:['Remaining starts',z.starts.filter(a=>a[1]!=='derived').sort((a,b)=>b[3]-a[3]).map(r=>r[0]),'Current downstream reach'],
  self:['Self-links',z.starts.filter(a=>a[4].length===1).map(r=>r[0]),'Original loop length'],
  pairs:['Two-step loops',z.starts.filter(a=>a[4].length===2).map(r=>r[0]),'Original loop length'],
  tests:['One-edit trials',[...z.impact.keys()],'Senses shortened in isolation'],
  levers:['Next 100 targets',[...z.scores.keys()],'Senses helped by one level'],
  edits:['All changes',[...z.map.keys()].sort((a,b)=>(H0[b]-H[b])-(H0[a]-H[a])),'Depth before → after'],
  deep:['All senses',order.slice().reverse(),'Depth before → after']
 };
 if(!z.impact.size)z.filter='edits';
 else if(!z.initialized)z.filter='tests';
 z.initialized=true;z.start=0;z.query=''
}
function zDeps(i){return ZC.map.get(i)?.[1]??rDeps(i)}
function zHash(i){return '#compact-'+ZC.key+'~'+encodeURIComponent(D[i].l)}
function zRoute(k){
 const raw=k.slice(8),cut=raw.indexOf('~');
 const key=cut<0?'compact':raw.slice(0,cut),label=raw.slice(cut+1);
 if(['fast','window','compact'].includes(key)&&ZC.key!==key)zInit(key);
 zGo(byLabel.get(label)??ZC.home,false)
}
function zGo(i,track=true){
 if(!D[i])return;
 if(mode===2){mode=0;searchInit('mainFind',-1)}
 const stay=page==='compact';
 P.id=null;page='compact';cur=i;ZC.side=0;closeModal();dismiss();
 if(track&&location.hash!==zHash(i))try{history.pushState({},'',zHash(i))}catch{}
 render();
 if(track&&(!stay||$('zFocus').getBoundingClientRect().top<0||window.innerWidth<800))$('zFocus').scrollIntoView({block:'start'})
}
function zText(i){return ZC.map.get(i)?.[3]??def(i)[0]}
function zLink(i,t=D[i].l){return `<button class="zcRef" title="${esc(zText(i))}" onclick="zGo(${i})">${esc(t)}</button>`}
function zTrail(i,after){
 const h=after?ZC.H:ZC.H0,path=[i];
 while(h[i]){
  i=(after?zDeps(i):rDeps(i)).find(j=>h[j]===h[i]-1);
  path.push(i)
 }
 return path.map(j=>zLink(j)).join(' <span>→</span> ')
}
function zGroup(list,top,tag){
 const ds=list.slice().sort((i,j)=>zDeps(j).length-zDeps(i).length||i-j);
 const show=j=>`<div class="zcRow">${zLink(j)}<small>${ZC.H[j]|| (P.direct.has(j)?'∑':ZC.roots.has(j)?'◆':'◇')}</small></div>`;
 return `<aside><div class="zcMark">${tag} · ${fmt(ds.length)}</div>${ds.slice(0,top).map(show).join('')||'<small>None</small>'}
 ${ds.length>top?`<button class="kText" onclick="zMore(${tag==='Prerequisites'?0:1})">See all ${fmt(ds.length)} ↗</button>`:''}</aside>`
}
function zMore(right,off=0){
 const ds=(right?ZC.rev[cur]:zDeps(cur)).slice().sort((i,j)=>zDeps(j).length-zDeps(i).length||i-j);
 modal((right?'Uses this sense':'Prerequisites')+' · '+D[cur].l,`<div class="zcPager">${ib('left','zMore('+right+','+(off-60)+')','Previous').replace('<button',off?'<button':'<button disabled')} ${fmt(off+1)}–${fmt(Math.min(ds.length,off+60))} of ${fmt(ds.length)} ${ib('right','zMore('+right+','+(off+60)+')','Next').replace('<button',off+60<ds.length?'<button':'<button disabled')}</div>${ds.slice(off,off+60).map(j=>`<p>${zLink(j)} · ${esc(zText(j))}</p>`).join('')}`)
}
function zFocus(i){
 const z=ZC,d=D[i],edit=z.map.get(i),root=z.roots.get(i),test=z.impact.get(i),t=rRead(i);
 let badge=edit?(root?'Newly defined':'Revised link or reading'):root?'English start':P.direct.has(i)?'Model':'Original reading';
 const why={held:'Kept for a shorter reading order. Select Fewer starts to see the derivation.', 'no new wording':'No alternative was submitted. This remains an open editing task.','protected':'Kept as an experiential starting point by design.','joint choice':'Can be removed on its own if other starts are restored.','held for review':'The submitted reading is outside the tested set.','still circular':'Even with the available alternatives, the reading depends on itself.'};
 return `<div class="zcWord" id="zFocus">
 ${zGroup(zDeps(i),5,'Prerequisites')}
 <section><div class="zcMark">${badge} · ${esc(d.p)}</div>
 <h1>${esc(d.n)}</h1><div class="zcMeta">${esc(d.l)} &nbsp; · &nbsp; Depth ${z.H0[i]} → ${z.H[i]}</div>
 <div class="zcReading">${esc(zText(i))}</div>
 ${t?.formula?`<div class="kMath">${esc(t.formula)}</div>`:''}
 ${edit?`<div class="zcOld"><b>Original</b> &nbsp;${esc(def(i)[0])}${rDeps(i).length?`<div>${rDeps(i).map(j=>zLink(j)).join(' · ')}</div>`:''}</div>`:''}
 ${test?`<p class="zcCall">This change alone shortens the deepest route for <b>${fmt(test[1])}</b> senses. Mean depth falls by ${test[2].toFixed(2)} links.</p>`:''}
 ${root?`<p class="zcCall">${why[root[1]]||'Now derivable from earlier senses.'} ${fmt(root[3])} other senses reach it in this edition.</p>
 <div class="zcLoop"><b>Original loop · ${root[4].length} ${root[4].length===1?'link':'links'}</b><br>${[...root[4],i].map(j=>zLink(j)).join(' → ')}</div>`:''}
 ${z.scores.has(i)?`<p class="zcCall">Shortening this sense by one level would shorten ${fmt(z.scores.get(i))} senses, including this one.</p>`:''}
 ${d.l==='use_s8'&&edit?'<p class="zcCall"><b>Review this link.</b> The inherited path through “put to work” reaches employment. Test whether it also fits tools and other objects. Balanced keeps the original starting sense.</p>':''}
 <button class="kText" onclick="go(${i})">Open the earlier tree ↗</button>
 </section>
 ${zGroup(z.rev[i],5,'Used by')}</div>
 <div class="zcTrail">${[true,false].map(b=>`<details><summary>${b?'Selected':'Earlier'} · longest chain (${b?z.H[i]:z.H0[i]})</summary><div>${zTrail(i,b)}</div></details>`).join('')}</div>`
}
function zFilter(key,val){ZC[key]=val;ZC.start=0;zList()}
function zList(off=ZC.start){
 const z=ZC,[label,all,metric]=z.lists[z.filter],key=norm(z.query);
 const rows=key?all.filter(i=>norm(D[i].l).includes(key)):all;
 z.start=off;
 const cut=rows.slice(off,off+20),detail=i=>{
  const rt=z.roots.get(i);
  switch(z.filter){
   case 'rescued':return fmt(rt[2]);
   case 'kept':return fmt(rt[3]);
   case 'pairs':case 'self':return rt[4].length;
   case 'tests':return fmt(z.impact.get(i)[1]);
   case 'levers':return fmt(z.scores.get(i));
   default:return z.H0[i]+' → '+z.H[i]
  }
 };
 $('zcRows').scrollTop=0;
 $('zcRows').innerHTML=`<div class="zcPager"><button class="tool" ${off===0?'disabled':''} onclick="zList(${off-20})">←</button><span>${rows.length?fmt(off+1)+'–'+fmt(off+cut.length):'0'} of ${fmt(rows.length)}</span><button class="tool" ${off+20>=rows.length?'disabled':''} onclick="zList(${off+20})">→</button></div><div class="zcMark">${metric}</div>${cut.map(i=>`<button class="zcItem ${i===cur?'zcSel':''}" onclick="zGo(${i})"><span>${esc(D[i].l)}</span><b>${detail(i)}</b></button>`).join('')||'<p>No matching senses in this list.</p>'}`
}
function zPage(){
 const z=ZC,{before:a,fixed_lower}=z.report,b=z.report[z.key];
 document.title=D[cur].n+' · Compact dictionary';
 const stats=[['English starts',fmt(a.english),fmt(b.english)],['Mean depth',a.mean.toFixed(1),b.mean.toFixed(1)],['Longest chain',a.maximum,b.maximum],['Mean walk',a.walk.toFixed(2),b.walk.toFixed(2)]];
 $('page').innerHTML=`<article class="panel zc">
 <div class="zcIntro"><div><div class="zcMark">Study VI &nbsp; / &nbsp; Experimental readings</div><h2>Shorter paths through the dictionary</h2></div>
 <div class="seg zcSwitch" aria-label="Choose reading order">${Object.entries({compact:'Fewer starts',window:'Balanced',fast:'Shortest depth'}).map(([key,title])=>`<button aria-pressed="${key===z.key}" class="${key===z.key?'on':''}" onclick="zChoose('${key}')">${title}</button>`).join('')}</div></div>
 <div class="zcStats">${stats.map(([k,x,y])=>`<div><span>${k}</span><div>${x} <em>→</em> <strong>${y}</strong></div></div>`).join('')}</div>
 <div class="zcBody"><div>${zFocus(cur)}
 <details class="zcInfo"><summary>How to read the counts</summary><p>Fewer starts keeps the smallest set found in 32 deletion orders. Balanced keeps the smallest tested set within 10% of the best mean depth while keeping the mean walk at or below its earlier value. Shortest depth holds all earlier starts. The earlier model and the selected trial contain the same ${fmt(D.length)} senses. A starting sense has no active word inputs. A ◆ marks an English start, ∑ a formula with no word inputs and ◇ another entry with no links. The latter two groups add 53 and 31 terminals in both editions. Numbers beside links show depth.</p>
 <p>Depth counts the longest chain from each sense. A walk follows a uniformly chosen input at each step. Each sense gets equal weight. One-edit trials replay a change alone. The next 100 targets rank hypothetical one-level savings, including the sense itself.</p>
 <p>With all prior gloss links restored, ${fmt(fixed_lower)} loops share no vertices. Each requires a cut. Rewording can change those loops. A loop here is a shortest return through the old reading when just that start is reopened. Earlier downstream reach counts all other entries leading to a sense.</p>
 <p>These are editorial proposals. Acyclicity checks the listed inputs. Semantic fidelity and complete coverage of the prose still need review. Use the top search for any sense, or choose a list. Other tabs retain the earlier data.</p></details>
 </div>
 <aside class="zcDirectory"><div class="zcMark">Browse the evidence</div>
 <select aria-label="Results list" onchange="zFilter('filter',this.value)">${Object.entries(z.lists).map(([k,[title,arr]])=>`<option value="${k}" ${k===z.filter?'selected':''}>${title} (${fmt(arr.length)})</option>`).join('')}</select>
 <input type="search" placeholder="Filter this list…" aria-label="Filter this list" value="${esc(z.query)}" oninput="zFilter('query',this.value)">
 <div id="zcRows"></div></aside></div></article>`;
 zList()
}
