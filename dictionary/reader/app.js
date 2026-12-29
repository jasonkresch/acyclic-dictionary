'use strict';
const $=id=>document.getElementById(id), q=s=>document.querySelector(s), qa=s=>Array.from(document.querySelectorAll(s)), fmt=n=>n.toLocaleString('en-US'), norm=s=>s.toLowerCase().replaceAll('_',' ').trim(), esc=x=>String(x).replace(/[&<>"']/g,s=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[s]));
const paths={
dice:'M5 3h14a2 2 0 012 2v14a2 2 0 01-2 2H5a2 2 0 01-2-2V5a2 2 0 012-2Z M7 7h.3 M17 7h.3 M12 12h.3 M7 17h.3 M17 17h.3',
save:'M6 3h12a1 1 0 011 1v17l-7-5-7 5V4a1 1 0 011-1Z',info:'M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 11v5m0-9v.4',
book:'M2 4q5-2 10 1 5-3 10-1v15q-5-2-10 1-5-3-10-1Z M12 5v15',
compare:'M15 12a6.5 6.5 0 1 1-13 0 6.5 6.5 0 1 1 13 0 M22 12a6.5 6.5 0 1 1-13 0 6.5 6.5 0 1 1 13 0',
steps:'M2 19h6v-5h6V9h6V4h2 M2 22h20',search:'M17.5 10.25a7.25 7.25 0 1 1-14.5 0 7.25 7.25 0 1 1 14.5 0 M16 16l5 5',close:'M6 6l12 12M6 18L18 6',right:'M9 6l6 6-6 6',left:'M15 6l-6 6 6 6',down:'M6 9l6 6 6-6',
tree:'M3 10h5v5H3ZM16 3h5v5h-5ZM16 16h5v5h-5ZM8 12.5h4 M16 5.5h-2q-2 0-2 2v9q0 2 2 2h2',more:'M5 12h.2 M12 12h.2 M19 12h.2',expand:'M9 4H4v5m11-5h5v5M9 20H4v-5m11 5h5v-5',shrink:'M4 9h5V4m11 5h-5V4M4 15h5v5m11-5h-5v5',
plus:'M5 12h14M12 5v14',minus:'M5 12h14',fit:'M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0M15 12a3 3 0 1 1-6 0 3 3 0 1 1 6 0 M12 1v3m0 16v3M1 12h3m16 0h3',
list:'M8 6h13M8 12h13M8 18h13M3 6h.3M3 12h.3M3 18h.3',history:'M3 10a9 9 0 118 11 9 9 0 01-7-5 M3 4v6h6 M12 7v5l3 2',
link:'M10 13a4.6 4.6 0 007 0l3-3a4.6 4.6 0 00-6.5-6.5L11 6 M14 11a4.6 4.6 0 00-7 0l-3 3a4.6 4.6 0 006.5 6.5L13 18',
layers:'M2 7l10-5 10 5-10 5ZM2 12l10 5 10-5M2 17l10 5 10-5',check:'M4 12l5 5L20 6',reload:'M3 10a9 9 0 1 1 1 7M3 4v6h6'};
function icon(n){return '<svg class="ico" aria-hidden="true" viewBox="0 0 24 24" stroke="currentColor" stroke-width="'+(n==='dice'||n==='more'?2.2:1.8)+'" fill="none" stroke-linecap="round" stroke-linejoin="round"><path d="'+paths[n]+'"/></svg>'}
qa('[data-i]').forEach(s=>s.innerHTML=icon(s.dataset.i));
const ib=(name,call,msg,cls='')=>'<button class="iconBtn '+cls+'" onclick="'+call+'" aria-label="'+esc(msg)+'" title="'+esc(msg)+'">'+icon(name)+'</button>';
const byName=new Map, byLabel=new Map, synonyms=new Map, byCode=new Map, study=[], seeds=[], sources=[], suffix=['noun','verb','adjective','adverb','other'];
let changes={},prior=new Set,witnesses={},D=[],C=[],G=[],cur=0,homeId=0,page='explore',mode=0,saved=[],trail=[],position=-1,historyList=[],pair=[],index=1,graph=null,toastTimer=0,ready=false,groupKeys=[],cache=new Map,anonymous=[],byForm=new Map,focusStep=1,cmpSet=null,learnMode=0;
const get=(k,d)=>{try{return JSON.parse(localStorage.getItem('acdFull1_'+k))??d}catch{return d}}, put=(k,v)=>{try{localStorage.setItem('acdFull1_'+k,JSON.stringify(v));return true}catch{return false}};
function tell(t){$('toast').textContent=t;$('toast').classList.add('show');clearTimeout(toastTimer);toastTimer=setTimeout(()=>$('toast').classList.remove('show'),2400)}
function onList(m,k,v){if(!m.has(k))m.set(k,[]);m.get(k).push(v)}
const clean=x=>x.replaceAll('_',' '), name=i=>mode===2?anonymous[i]:mode===1?D[i].l:D[i].n, tx=i=>esc(name(i)), pos=i=>mode===2?'':D[i].p, code=i=>esc(mode===2?anonymous[i]:D[i].l), def=i=>C[D[i].c], others=i=>byName.get(norm(D[i].n))||[i];
const dataList=(i)=>Array.from(new Set(def(i)[2].flatMap(r=>r[2]).filter(x=>x>=0)));
const methodNames=['Princeton manual','Princeton automatic','Inferred','Grammar','Punctuation','Unresolved','Mixed','Other','Explained inline','Rewritten','Alternative wording','Repaired reading'];
function related(i){if(cache.has(i))return cache.get(i);const known=new Set,stack=[...D[i].d];while(stack.length){const j=stack.pop();if(known.has(j))continue;known.add(j);stack.push(...D[j].d)}
 const all=Array.from(known).sort((a,b)=>a-b),base=all.filter(j=>D[j].s);const res={all,base};if(cache.size>12)cache.clear();cache.set(i,res);return res}
function under(i){const a=[i];while(D[i].d.length){i=D[i].d.reduce((x,y)=>D[y].h>D[x].h?y:x);a.push(i)}return a}
function anonDef(i){return displayTokens(i).map(([a,b,refs,k])=>refs.length?refs.map(z=>anonymous[z]).join('/'):(k===4?'':'·')).filter(Boolean).join(' ')}
function summary(i){return mode===2?anonDef(i):def(i)[0]}
async function boot(){
 try{
 const el=$('dataset');let src=el.textContent.trim();el.remove();let raw;
 if(Uint8Array.fromBase64)raw=Uint8Array.fromBase64(src);
 else{const tmp=atob(src);raw=new Uint8Array(tmp.length);for(let n=0;n<tmp.length;n++)raw[n]=tmp.charCodeAt(n)}
 src='';el.textContent='';
 const bytes=new Blob([raw]).stream().pipeThrough(new DecompressionStream('gzip'));raw=null;const pack=await new Response(bytes).json();
 $('loadtxt').textContent='Connecting senses';await new Promise(r=>setTimeout(r,0));
 C=pack.glosses;G=pack.concepts;witnesses=pack.witnesses;changes=pack.changes;prior=new Set(pack.prior);
 D=pack.entries.map(([l,n,p,c,s,u,ok,id,t,g],i)=>({l,n,p:suffix[p]||p,c,s,u,ok,id,t,g,d:[],in:[],h:0}));
 pack.entries=null; for(let i=0;i<D.length;i++){let r=D[i];byLabel.set(r.l.toLowerCase(),i);onList(byName,norm(r.n),i);onList(synonyms,r.g,i);if(r.t)sources.push(i);
 r.d=r.s?[]:dataList(i);if(r.s)seeds.push(i);
 for(let j of r.d){if(j>=i||j<0)throw Error('Out-of-order link');D[j].in.push(i);r.h=Math.max(r.h,D[j].h+1)}
 
 }
 $('loadtxt').textContent='Preparing the search index';await new Promise(r=>setTimeout(r,0));
 for(const list of byName.values())if(list.length>1)list.sort((i,j)=>seq(i)-seq(j));groupKeys=[...byName.keys()].sort();
 // The reader can locate an inflected token as it appears in a gloss.
 for(const [text,ex,tokens] of C){for(const [a,b,refs] of tokens){if(!refs.length)continue;let f=norm(text.slice(a,b));if(!f||byName.has(f))continue;for(const j of refs){if(!byForm.has(f))byForm.set(f,new Set);if(byForm.get(f).size<14)byForm.get(f).add(j)}}}
 for(const k of D.map((_,i)=>i).sort((a,b)=>D[a].h-D[b].h||D[b].s-D[a].s||a-b))study.push(k);
 const valid=i=>Number.isInteger(i)&&i>=0&&i<D.length;
 saved=get('saved',[]).map(l=>byLabel.get(l)).filter(valid);historyList=get('recent',[]).map(l=>byLabel.get(l)).filter(valid);
 homeId=byLabel.get(edition.initial.toLowerCase())??sources[0]??0;
 let doi;try{doi=byLabel.get(decodeURIComponent(location.hash.slice(1)).toLowerCase())}catch{}cur=doi??homeId;
 pair=[cur,byLabel.get(edition.second.toLowerCase())??(sources[3]||1)];index=Math.max(1,Math.min(D.length,Number(get('progress',study.indexOf(cur)+1))||1));
 $('scope').textContent='WordNet 3.0  ·  '+fmt(edition.targets)+' headwords & expressions  ·  '+fmt(D.length)+' senses';
 ready=true;searchInit('mainFind',-1);go(cur,true);
 }catch(e){console.error(e);$('page').innerHTML='<div class="loading"><h2>The index couldn’t open</h2><p>Use a recent browser with JavaScript and gzip decompression enabled.</p><p>'+esc(e.message)+'</p></div>'}
}
const seq=i=>Number(D[i].l.match(/_s(\d+)$/)?.[1]||0);
function setMode(m){if(!ready)return;if(m===2)symbols();mode=m;try{history.replaceState({},'',mode===2?location.pathname+location.search:'#'+encodeURIComponent(D[cur].l))}catch{}hideTip();searchInit('mainFind',-1);render()}
function render(){if(!ready)return;stopPlay();noBig();hideTip();graph=null;
 qa('#tabs button').forEach(x=>{x.classList.toggle('active',x.dataset.page===page);x.setAttribute('aria-pressed',x.dataset.page===page)});
 qa('#modes button').forEach((b,i)=>{b.classList.toggle('on',mode===i);b.setAttribute('aria-pressed',mode===i)});
 document.title=name(cur)+' · Acyclic Dictionary';if(page==='explore')entry();else if(page==='compare')compare();else if(page==='revisions')revisionPage();else learn();
}
function switchPage(p){if(!ready)return;if(p==='compare'&&page==='explore'){if(cur!==pair[0])pair=[cur,cur===pair[1]?pair[0]:pair[1]]}page=p;render()}
function home(){if(ready){mode=0;searchInit('mainFind',-1);go(homeId)}}
function go(i,first=false,record=true){if(!ready||!D[i])return;closeModal();dismiss();page='explore';cur=i;
 if(record&&trail[position]!==i){trail.splice(position+1);trail.push(i);position=trail.length-1}
 historyList=[i,...historyList.filter(j=>j!==i)].slice(0,45);put('recent',historyList.map(j=>D[j].l.toLowerCase()));
 const h='#'+encodeURIComponent(D[i].l);if(mode!==2&&location.hash!==h){try{history[first?'replaceState':'pushState']({},'',h)}catch{}}
 if($('mainFind').querySelector('input'))$('mainFind').querySelector('input').value='';
 render();if(!first)window.scrollTo({top:0,behavior:'instant'})}
function walk(dir){if(position+dir>=0&&position+dir<trail.length){position+=dir;go(trail[position],false,false)}}
window.addEventListener('popstate',()=>{if(!ready||mode===2)return;let label;try{label=decodeURIComponent(location.hash.slice(1)).toLowerCase()}catch{return}const i=byLabel.get(label);if(i!==undefined)go(i,true)});
function randomEntry(){if(ready)go(sources[Math.floor(Math.random()*sources.length)])}
function saveIt(i){if(saved.includes(i)){saved=saved.filter(j=>j!==i);tell('Removed from saved senses')}else{saved.unshift(i);tell('Sense saved')}if(!put('saved',saved.map(j=>D[j].l.toLowerCase())))tell('Saved for this session');render()}
function dismiss(){for(const x of qa('.results'))x.innerHTML='';for(const x of qa('.searchbar input'))x.setAttribute('aria-expanded','false')}
function searchInit(id,where){const root=$(id);root.innerHTML='<div class="searchbar">'+icon('search')+'<input autocomplete="off" type="text" spellcheck="false" role="combobox" aria-controls="'+id+'List" aria-label="Search the dictionary" aria-expanded="false" placeholder="'+(mode===2?'Find a symbol…':where<0?'Search a word or sense…':'Choose another word…')+'">'+(where<0?'<kbd>/</kbd>':'')+'</div><div id="'+id+'List" class="results" role="listbox"></div>';
 const inp=root.querySelector('input'),results=root.querySelector('.results');let items=[],sel=0;
 function choose(i){dismiss();inp.blur();inp.value='';if(where===-1){go(i)}else{pair[where]=i;render()}}
 function fill(){sel=0;const v=inp.value.trim().toLowerCase(),k=norm(v);let title;
 if(!v){title='Recently explored';items=historyList.slice(0,6);if(!items.length){title='Suggestions';items=[homeId]}}
 else if(mode===2){items=[];for(const [n,i] of byCode)if(n.startsWith(v)){items.push(i);if(items.length===9)break}}
 else{let ids=new Set();if(byLabel.has(v))ids.add(byLabel.get(v));for(const i of byName.get(k)||[])ids.add(i);if(!ids.size&&byForm.has(k)){for(const i of byForm.get(k))ids.add(i);title='Matching word forms'}
 if(ids.size<8){let low=0,hi=groupKeys.length;while(low<hi){let mid=(low+hi)>>1;if(groupKeys[mid]<k)low=mid+1;else hi=mid}
 for(let m=low;m<groupKeys.length&&ids.size<12&&groupKeys[m].startsWith(k);m++)ids.add(byName.get(groupKeys[m])[0])}
 items=[...ids].slice(0,65)}
 results.innerHTML=(title?'<div class="rinfo">'+title+'</div>':'')+(items.length?items.map((i,j)=>'<button role="option" tabindex="-1" class="item '+(j?'':'selected')+'" data-idx="'+j+'" id="'+id+'opt'+j+'"><div><strong>'+tx(i)+'</strong><small>'+(mode===2?'':esc(pos(i))+' · '+code(i))+'</small><span class="preview">'+esc(summary(i))+'</span></div></button>').join(''):'<div class="rinfo">No match in this pilot. Try another spelling.</div>');
 inp.setAttribute('aria-expanded','true');if(items.length)inp.setAttribute('aria-activedescendant',id+'opt0');results.scrollTop=0}
 results.onclick=e=>{let b=e.target.closest('button');if(b)choose(items[+b.dataset.idx])};
 inp.oninput=fill;inp.onfocus=()=>{dismiss();fill()};inp.onclick=()=>{if(!results.innerHTML)fill()};
 inp.onkeydown=e=>{if(e.key==='Escape'){dismiss();inp.blur();return}if(!items.length)return;
 if(e.key==='Enter'){e.preventDefault();choose(items[sel])}
 if(e.key==='ArrowDown'||e.key==='ArrowUp'){e.preventDefault();sel=(sel+(e.key==='ArrowDown'?1:-1)+items.length)%items.length;results.querySelectorAll('button').forEach((b,j)=>{b.classList.toggle('selected',sel===j);b.setAttribute('aria-selected',sel===j)});const elt=$(id+'opt'+sel);if(elt){inp.setAttribute('aria-activedescendant',elt.id);elt.scrollIntoView({block:'nearest'})}}};
}
document.addEventListener('pointerdown',e=>{if(!e.target.closest('.find'))dismiss()});
document.addEventListener('keydown',e=>{if(!ready||$('modal').open)return;if(e.key==='Escape'){dismiss();noBig();hideTip()}if(e.key==='/'&&e.target.tagName!=='INPUT'){e.preventDefault();noBig();q('#mainFind input').focus()}});
function row(i,number=''){return '<button class="item" onclick="go('+i+')">'+(number?'<span class="num">'+esc(number)+'</span>':'')+'<div><strong>'+tx(i)+'</strong><small>'+(mode===2?'':esc(pos(i))+(mode===1?'':' · '+code(i)))+'</small><span class="preview">'+esc(summary(i))+'</span></div>'+icon('right')+'</button>'}
function chip(i){return '<button class="chip" data-tip="'+i+'" onclick="go('+i+')">'+tx(i)+'</button>'}
function showTip(el){const i=+el.dataset.tip;if(!D[i]||$('modal').open)return;const tip=$('tooltip'),r=el.getBoundingClientRect();tip.innerHTML='<div class="tn"><b>'+tx(i)+'</b><small>'+(mode===2?'':code(i)+' · '+esc(pos(i)))+'</small></div>'+esc(summary(i))+'<div><small>'+(D[i].s?'Starting sense · source gloss':'Depth '+D[i].h)+(el.dataset.method?' · '+esc(el.dataset.method):'')+'</small></div>';tip.style.display='block';tip.style.left=Math.max(6,Math.min(innerWidth-tip.offsetWidth-8,r.left+r.width/2-tip.offsetWidth/2))+'px';tip.style.top=(r.top-tip.offsetHeight>13?r.top-tip.offsetHeight-8:Math.min(innerHeight-tip.offsetHeight-6,r.bottom+9))+'px'}
function hideTip(){$('tooltip').style.display='none'}
document.addEventListener('mouseover',e=>{const b=e.target.closest('[data-tip]');if(b&&matchMedia('(hover:hover)').matches)showTip(b)});
document.addEventListener('mouseout',e=>{if(e.target.closest('[data-tip]'))hideTip()});
document.addEventListener('focusin',e=>{if(e.target.dataset.tip&&e.target.matches(':focus-visible'))showTip(e.target)});document.addEventListener('focusout',hideTip);addEventListener('scroll',hideTip,{passive:true});

function symbols(){if(anonymous.length)return;
const rnd=Array.from(D.keys());for(let i=rnd.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[rnd[i],rnd[j]]=[rnd[j],rnd[i]]}
 anonymous=rnd.map((n,i)=>{let h='W'+String(n+1).padStart(6,'0');byCode.set(h.toLowerCase(),i);return h});
}
