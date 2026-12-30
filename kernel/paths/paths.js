// Reader-only navigation. Numeric IDs always address the original inventory.
// Named entries are exhibits. They never change the orders, formulas or scores.
const P={id:null,english:false,extra:new Map(),users:new Map(),catalog:new Map(),
  direct:new Set(),list:[],bits:[1,1,0],reverse:[],flags:null,views:new Map()};
const pRoot=()=>P.id??cur, pExtra=x=>P.extra.get(x), pWord=x=>typeof x==='number';
const pTitle=x=>pWord(x)?name(x):pExtra(x).title;
const pSummary=x=>pWord(x)?summary(x):pExtra(x).description;
const pKey=x=>pWord(x)?(mode===2?anonymous[x]:D[x].l):pExtra(x).kind;
const pCall=x=>pWord(x)?'go('+x+')':"pOpen('"+x+"')";
const pLink=(x,label=pTitle(x))=>`<button class="kText" onclick="${pCall(x)}">${esc(label)}</button>`;
function pRegister(id,title,kind,description,notation,inputs=[],sense=null){
 if(P.extra.has(id)||!/^[a-z0-9-]+$/.test(id))throw Error('Duplicate or unsafe exhibit');
 P.extra.set(id,{title,kind,description,notation,inputs,sense});
 for(const j of inputs){
   if(!P.extra.has(j))throw Error('Exhibit must use earlier inputs');
   onList(P.users,j,id);
 }
}
function pInit(){
 const hub='math';
 pRegister(hub,'Mathematical kernel','Formal starting point',
 'The shared symbols and rules used to express the dictionary’s formulas. Each entry can use a different part of this vocabulary. Physical formulas also rely on assumptions about the world.','');
 for(const m of K.modules){
   const id='part-'+m.id;
   pRegister(id,m.name,'Kernel module',m.description,m.operators);
   P.users.set(id,[]);
 }
 P.reverse=Array.from({length:D.length},()=>[]);
 P.flags=new Uint8Array(D.length);
 P.sense=byLabel.get('sensation_s1');
 P.formal=new Int32Array(D.length).fill(-1);P.sensory=new Int32Array(D.length).fill(-1);
 P.degree=new Uint16Array(D.length);
 for(const key of ['some','only','formula','bridge','felt','both'])P.catalog.set(key,[]);
 P.sensory[P.sense]=0;
 // bit 1 = some path uses notation, 2 = non-mathematical input,
 // 4 = English start, 8 = unlinked gloss. These flags may co-occur.
 for(const i of R.order){
   const ds=rDeps(i),t=rRead(i);
   P.degree[i]=ds.length;let flags=0;
   if(t){
     if(!t.modules?.length&&!t.local?.includes('math'))throw Error('Unknown formula type');
     P.direct.add(i);onList(P.users,hub,i);flags=1;P.formal[i]=0;
     if((t.anchors||t.local||[]).some(a=>a!=='math'))flags|=2;
     for(const m of t.modules||[])P.users.get('part-'+m).push(i);
   }else if(!ds.length)flags=D[i].s?4:8;
   for(const j of ds){
     P.reverse[j].push(i);flags|=P.flags[j];
     for(const d of [P.sensory,P.formal])if(d[j]>=0&&(d[i]<0||d[i]>d[j]+1))d[i]=d[j]+1
   }
   if(flags&1)P.catalog.get('some').push(i);
   if(flags===1){
     P.catalog.get('only').push(i);P.catalog.get(t?'formula':'bridge').push(i)
   }
   if(P.sensory[i]>0){
     P.catalog.get('felt').push(i);
     if(flags&1)P.catalog.get('both').push(i)
   }
   P.flags[i]=flags;
 }
 pExamples();
}
function pInputs(x){
 if(!pWord(x))return pExtra(x).inputs;
 if(P.english)return D[x].d;
 return P.direct.has(x)?['math',...rDeps(x)]:rDeps(x)
}
function pOutput(x){
 return pWord(x)?(P.english?D[x].in:P.reverse[x]):P.users.get(x)||[]
}
function pCount(x){return pWord(x)?(P.english?D[x].d.length:P.degree[x]):pInputs(x).length}
function pSort(a,b){
 const n=pCount(b)-pCount(a);
 if(n)return n;
 const x=pKey(a),y=pKey(b);
 return x<y?-1:x>y?1:0
}
function pRanked(x){
 if(!P.views.has(x))P.views.set(x,[...pOutput(x)].sort(pSort));
 return P.views.get(x)
}
function pReach(x){
 const seen=new Set(),stack=[x];
 while(stack.length){
  for(const j of pOutput(stack.pop()))if(!seen.has(j)){seen.add(j);stack.push(j)}
 }
 return [...seen].sort(pSort)
}
function pStops(x){
 const seen=new Set([x]),stack=[x],ends=[];
 while(stack.length){
  const j=stack.pop(),ds=pInputs(j);
  if(!ds.length||(!P.english&&pWord(j)&&P.direct.has(j)&&!pCount(j)))ends.push(j);
  for(const k of ds)if(!seen.has(k)){seen.add(k);stack.push(k)}
 }
 return ends.sort((a,b)=>Number(pWord(a))-Number(pWord(b))||pSort(a,b))
}
function pMark(x){
 if(!pWord(x)){
   const t=pExtra(x);
   if(x==='math'||x.startsWith('part-'))return ['math','∑ Kernel','Mathematical notation'];
   if(!t.inputs.length)return ['start','◆ Given',t.kind+' · no earlier inputs in this example'];
   return ['example',t.kind,t.description]
 }
 if(!pCount(x)){
   if(!P.english&&P.direct.has(x)){
     return P.flags[x]===1?['math','∑ Math only','No earlier senses · formula uses the kernel alone']:
       ['model','∑ Model input','No earlier senses · kernel and further assumptions']
   }
   return D[x].s?['start','◆ Start','Starting sense · no prerequisites']:['empty','◇ No links','No recorded prerequisites · check for gaps']
 }
 const mark=!P.english&&P.flags[x]&1;
 const n=pCount(x),msg=n+(n===1?' input':' inputs');
 return [mark?'uses':'word',(mark?'∑ · ':'')+msg,msg+(mark?' · reaches notation on at least one path':'')]
}
function pHash(){
 if(P.id)return '#view-'+P.id;
 return '#'+(P.english?'english-':'')+encodeURIComponent(D[cur].l)
}
function pTrack(first,record){
 const h=pHash();
 if(record&&trail[position]!==h){trail.splice(position+1);trail.push(h);position=trail.length-1}
 if(mode!==2&&location.hash!==h)try{history[first?'replaceState':'pushState']({},'',h)}catch{}
}
function pEnglish(yes){
 if(yes!==P.english){P.english=yes;P.views.clear()}
}
function pOpen(id,first=false,record=true){
 if(!ready||!pExtra(id))return;
 closeModal();dismiss();pEnglish(false);P.id=id;page='explore';
 if(mode===2){mode=0;searchInit('mainFind',-1)}
 pTrack(first,record);render();if(!first)window.scrollTo({top:0,behavior:'instant'})
}
function pRoute(hash,first=true,record=true){
 let k;
 try{k=decodeURIComponent(hash.slice(1)).toLowerCase()}catch{k=''}
 if(['reduction','atlas','kernel'].includes(k)){page=k;P.id=null;render();return}
 if(k.startsWith('view-')&&pExtra(k.slice(5)))return pOpen(k.slice(5),first,record);
 const en=k.startsWith('english-')&&!byLabel.has(k);
 pEnglish(en);
 go(byLabel.get(en?k.slice(8):k)??byLabel.get('pressure_s1'),first,record)
}
function walk(dir){
 const k=position+dir;
 if(k>=0&&k<trail.length){position=k;pRoute(trail[k],false,false)}
}
window.addEventListener('popstate',()=>{if(ready&&mode!==2)pRoute(location.hash)});
function pSelect(english){pEnglish(english);go(cur)}
function pStudy(x){
 if(x===P.id){noBig();document.querySelector('.pEssays')?.scrollIntoView({behavior:'smooth'});return}
 if(pWord(x))return details(x);
}
function pListing(kind,x=pRoot()){
 const all=kind==='reach',ends=kind==='ends',out=kind==='out';
 const groups={some:'Any path to mathematics',only:'Only mathematics recorded',formula:'Math-only paths · formulas',bridge:'Math-only paths · English',felt:'Downstream from sensation',both:'Paths to math and sensation'};
 P.list=P.catalog.has(kind)?P.catalog.get(kind):all?pReach(x):ends?pStops(x):out?pRanked(x):pInputs(x);
 const title=groups[kind]||(all?'All downstream entries':ends?'Where paths end':out?'Direct dependents':'Direct prerequisites');
 const msg=P.catalog.has(kind)?'Shown in Study III order. Open an entry to inspect its shortest paths.':all?'Each reachable entry appears once, including direct users.':ends?'Unique starting points, unlinked entries and formulas with no earlier senses. Model assumptions are listed on their entries.':out?'Ordered by the number of direct inputs, then by sense ID. The kernel badge adds no word to this count.':'All immediate inputs in the selected view.';
 modal(title,`<div class="pListHead"><b>${esc(pTitle(x))}</b> · ${fmt(P.list.length)}<p class="meta">${msg}</p>
 <input id="pQuery" aria-label="Filter entries" placeholder="Filter by name or ID" type="search" oninput="pFilter()"></div><div id="pRows"></div>`);
 $('pQuery').value='';pFilter()
}
function pFilter(offset=0){
 const k=norm($('pQuery').value);
 if(offset===0)P.found=k?P.list.filter(x=>norm(pTitle(x)+' '+pKey(x)).includes(k)):P.list;
 const items=P.found,end=Math.min(offset+40,items.length);
 const nav=`<div class="pPager"><button class="tool" ${!offset?'disabled':''} onclick="pFilter(${offset-40})">Previous</button>
 <small>${items.length?fmt(offset+1)+'–'+fmt(end)+' of '+fmt(items.length):'No matches'}</small>
 <button class="tool" ${end===items.length?'disabled':''} onclick="pFilter(${end})">Next</button></div>`;
 $('pRows').innerHTML=nav+items.slice(offset,end).map(x=>`<button class="pRow" onclick="${pCall(x)}"><span><b>${esc(pTitle(x))}</b> <small>${esc(pKey(x))}</small>
 <span>${esc(pSummary(x))}</span></span><strong>${pCount(x)}<small> inputs</small></strong></button>`).join('')+(items.length>8?nav:'');
 $('modal').scrollTop=0;$('dbody').scrollTop=0
}

// Shortest witnesses follow the stored order, with stable input order breaking ties.
function pWitness(i,subjective){
 const distance=subjective?P.sensory:P.formal;
 if(distance[i]<0)return [];
 const path=[i];
 while(distance[i]>0){
   i=rDeps(i).find(j=>distance[j]===distance[i]-1);
   path.push(i)
 }
 if(!subjective)path.push('math');
 return path.reverse()
}
function pShowPath(subjective){
 const path=pWitness(cur,subjective);
 modal('One shortest path',`<p class="meta">Each row supplies an input to the next. Review the sense choices and the words treated as grammar before drawing conclusions.</p>
 ${path.map((x,i)=>`<div class="pStep"><b>${i+1}</b><div>${pLink(x,pKey(x))}<p>${esc(pWord(x)&&rRead(x)?rRead(x).formula:pSummary(x))}</p></div></div>`).join('')}`)
}
function pRoutes(i){
 if(P.english||mode===2)return '';
 const buttons=[false,true].map(s=>{
   const ds=s?P.sensory:P.formal;
   if(ds[i]<0||s&&i===P.sense)return '';
   const steps=ds[i]+(s?0:1);
   return `<button class="kText" onclick="pShowPath(${s})">${s?'Sensation':'∑ Kernel'} → ${esc(name(i))} · ${steps} ${steps===1?'step':'steps'} ↗</button>`
 }).join('');
 const review=P.flags[i]===1&&!P.direct.has(i);
 if(!buttons&&!review&&i!==P.sense)return '';
 const omitted=review?displayTokens(i).filter(t=>t[3]===3).map(t=>def(i)[0].slice(t[0],t[1])).join(' '):'';
 return `<div class="pRoutes"><div class="caption">Shortest recorded paths</div>
 <div class="pShortcuts">${buttons}${i===P.sense?`<button class="kText" onclick="pListing('felt')">${fmt(P.catalog.get('felt').length)} downstream senses ↗</button>`:''}</div>
 ${review?`<p class="pNote"><b>Check the English link.</b> Every recorded path reaches mathematics. ${omitted?`The reader treats “${esc(omitted)}” as grammar. `:''}A missing link can make this entry look self-contained. <button class="kText" onclick="details(cur)">Inspect annotations ↗</button></p>`:''}</div>`
}
function pOverview(){
 const stat=(k,label)=>`<button onclick="pListing('${k}','math')"><strong>${fmt(P.catalog.get(k).length)}</strong>${label} ↗</button>`;
 return `<h2>How far does the kernel reach?</h2>
 <p>One path is enough for the first count. For the second, every recorded path must end in mathematics with no extra model assumptions. Both counts describe the links we recorded. Neither certifies a complete definition.</p>
 <div class="pStats">${stat('some','Any path to math')}${stat('only','Only math recorded')}${stat('formula','Of these, formula entries')}${stat('bridge','Of these, English entries')}</div>
 <p>Look at ${pLink(byLabel.get('pay_s8'),'pay_s8')}. Its English definition “be worth it” has just one link, to “be.” The annotation treats “worth” as grammar. That omission explains why the entry passes the all-path test.</p>
 <p>${pLink(P.sense,'Sensation')} also has a wide reach. ${fmt(P.catalog.get('felt').length)} senses have a path to that particular sense. <button class="kText" onclick="pListing('both','math')">${fmt(P.catalog.get('both').length)} reach both starting points ↗</button>. Inspect the shortest paths on any of those words. Shared reach alone says nothing about which starting point is more fundamental.</p>
 <p>For example, ${pLink(byLabel.get('asleep_s2'),'asleep_s2')} means “lacking sensation.” One path leads straight to sensation. The other runs through “lack” to “be” and the kernel. The reader treats “without” as grammar. That choice deserves review.</p>`
}
