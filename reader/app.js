// One graph serves the definition, autocomplete, sense chooser, map and coverage.
let notices,usage,illustrations={},K={},R={order:[],found:new Set()},annotations;
const rRead=i=>annotations[i],rDeps=i=>D[i].d,displayTokens=i=>mode===2?def(i)[2]:readingLinks.get(i)||def(i)[2];
const CV={key:'current',den:'lexical',measure:'known',k:0};
const cvMetrics={known:'Known + derived',derived:'Derived only',nonterminal:'Of nonterminals'};
const cvLabel=i=>D[i].l,cvGloss=i=>def(i)[0],cvLink=i=>go(i),cvExisting=()=>true;
function readCurrent(bytes){
 const v=new DataView(bytes.buffer,bytes.byteOffset,bytes.byteLength);let at=0;
 const next=()=>{const n=v.getUint32(at,true);at+=4;const a=bytes.subarray(at,at+n);at+=n;return a};
 const obj=()=>JSON.parse(new TextDecoder().decode(next()));
 const packed=()=>{let col=next(),j=0;return ()=>{let x=0,b,s=0;do{b=col[j++];x|=(b&127)<<s;s+=7}while(b&128);return x}};
 const first=()=>{const read=packed();let fresh=0;return ()=>{const a=read();return a?a-1:fresh++}};
 const info=obj(),names=obj(),seq=packed(),group=first(),reading=first(),flags=next();
 notices=info.notices;usage=info.usage;illustrations=info.illustrations||{};K.modules=info.modules;CV.all={current:info.coverage};CV.n=names.length;
 const texts=obj(),examples=obj(),count=packed(),gap=packed(),width=packed(),code=packed(),multi=obj(),inputs=obj();
 annotations=obj();let m=0,mi=0;
 const method=next(),usageCount=packed(),exampleFrequency=packed(),reachCount=packed();
 P.exampleCount=info.exampleCount;
 C=texts.map((t,c)=>{
   const end=count(),spans=[];let b=0;
   for(let k=0;k<end;k++){
     const a=b+gap();b=a+width();const val=code();
     const targets=val===0?[]:val===1?multi[m++]:[val%2?-(val>>1):val>>1];
     const refs=targets.map(x=>Math.abs(x)-1);
     // Status 3 is a grammar tag. 1 marks lookups only. 0 marks word links.
     spans.push([a,b,refs,!val?3:targets.some(x=>x>0)?0:1,method[mi++]])
   }
   return [t,examples[c]||'',spans]
 });
 if(at!==bytes.length||m!==multi.length||mi!==method.length)throw Error('Incomplete data');
 D=names.map((n,i)=>{
   const l=n.toLowerCase().replaceAll(' ','_')+'_s'+seq(),g=group(),c=reading(),f=flags[i];
   const d=inputs[i]||[...new Set(C[c][2].flatMap(([a,b,refs,k])=>k?[]:refs))];
   byLabel.set(l,i);onList(byName,norm(n),i);onList(synonyms,g,i);sources.push(i);
   if(f&4)seeds.push(i);
   const usage=usageCount(),examples=exampleFrequency(),reach=reachCount();
   const typical=Math.log(2+usage)*Math.log(3+examples)/Math.sqrt(2+d.length);
   const lead=C[c][2].find(t=>t[3]===0)?.[2].find(j=>d.includes(j));
   return {l,n,g,c,d,lead,p:suffix[f&3],s:!!(f&4),h:0,key:n.toLowerCase(),num:+l.split('_s').at(-1),usage,examples,reach,typical}
 });
}
async function boot(){
 try{
   const el=$('dataset');let src=el.textContent.trim();el.remove();el.textContent='';
   const raw=Uint8Array.fromBase64?Uint8Array.fromBase64(src):Uint8Array.from(atob(src),c=>c.charCodeAt(0));
   src='';
   const stream=new Blob([raw]).stream().pipeThrough(new DecompressionStream('gzip'));
   readCurrent(new Uint8Array(await new Response(stream).arrayBuffer()));
   $('loadtxt').textContent='Connecting senses';await new Promise(r=>setTimeout(r,0));
   const deg=new Uint16Array(D.length);
   P.reverse=Array.from({length:D.length},()=>[]);
   D.forEach((d,i)=>{
     for(const j of d.d)P.reverse[j].push(i);
     if(!(deg[i]=d.d.length))R.order.push(i)
   });
   for(const i of R.order)for(const j of P.reverse[i]){
     D[j].h=Math.max(D[j].h,D[i].h+1);if(!--deg[j])R.order.push(j)
   }
   if(R.order.length!==D.length||byLabel.size!==D.length)throw Error('Invalid reading order');
   for(const group of byName.values())if(group.length>1)group.sort((a,b)=>seq(a)-seq(b));
   groupKeys=[...byName.keys()].sort();
   for(const [text,,tokens] of C)for(const [a,b,refs] of tokens){
     if(!refs.length)continue;
     const f=norm(text.slice(a,b));if(!f||byName.has(f))continue;
     if(!byForm.has(f))byForm.set(f,new Set);
     for(const j of refs)if(byForm.get(f).size<14)byForm.get(f).add(j)
   }
   const restore=k=>get(k,[]).map(l=>byLabel.get(l)).filter(Number.isInteger);
   saved=restore('saved');historyList=restore('recent');
   homeId=cur=byLabel.get('organism_s1');
   $('scope').textContent='Princeton WordNet 3.0 · '+fmt(byName.size)+' headwords & expressions · '+fmt(D.length)+' senses';
   indexNotation();pInit();ready=true;searchInit('mainFind',-1);pRoute(location.hash);
 }catch(e){
   ready=false;console.error(e);
   $('page').innerHTML='<div class="loading"><h2>The dictionary couldn’t open</h2><p>Download the complete HTML file and open it in a recent browser with JavaScript and gzip decompression enabled.</p><p>'+esc(e.message)+'</p></div>'
 }
}
function pRoute(hash,first=true,record=true){
 let k='';try{k=decodeURIComponent(hash.slice(1)).toLowerCase()}catch{}
 if(k==='coverage')return coverage(first,record);
 if(k.startsWith('view-')&&pExtra(k.slice(5)))return pOpen(k.slice(5),first,record);
 k=k.replace(/^compact-(?:[^~]+~)?/,'').replace(/^english-/,'');
 go(byLabel.get(k)??homeId,first,record)
}
function pHash(){return page==='coverage'?'#coverage':P.id?'#view-'+P.id:'#'+encodeURIComponent(D[cur].l)}
function coverage(first=false,record=true){
 if(!ready)return;
 closeModal();dismiss();page='coverage';P.id=null;
 if(mode===2){mode=0;searchInit('mainFind',-1)}
 pTrack(first,record);render();if(!first)window.scrollTo(0,0)
}
function setMode(m){
 if(!ready)return;
 if(m===2)symbols();
 mode=m;P.views.clear();hideTip();searchInit('mainFind',-1);
 try{history.replaceState({},'',m===2?location.pathname+location.search:pHash())}catch{}
 render()
}
function render(){
 if(!ready)return;noBig();hideTip();graph=null;
 const section=page==='coverage'?'coverage':!P.id?'explore':gIs(P.id)?'grammar':P.id==='fields'?'fields':'math';
 qa('#tabs button').forEach(x=>{x.classList.toggle('active',x.dataset.page===section);x.setAttribute('aria-pressed',x.dataset.page===section)});
 $('modes').hidden=section!=='explore';
 qa('#modes button').forEach((b,i)=>{b.classList.toggle('on',mode===i);b.setAttribute('aria-pressed',mode===i)});
 if(page==='coverage')return cvPage();
 if(gIs(P.id))return gPage();
 if(P.id==='fields')return fieldPage();
 if(P.id)return pExtraPage();
 entry()
}
function pBar(){
 const x=pRoot(),word=pWord(x);
 const nav=ib('left','walk(-1)','Previous entry').replace('<button',position>0?'<button':'<button disabled')+
 ib('right','walk(1)','Next entry').replace('<button',position<trail.length-1?'<button':'<button disabled')+
 ib('history',"drawer('history')",'Recent words');
 return `<div class="pBar"><div class="pager">${nav}</div>
 <div class="pChoices">${word?mode===2?'':`<span class="sampleLabel">Explore</span>${['unpaired_s1','organism_s1','manner_s1','water_s1','electron_s1','sensation_s1'].map(l=>pLink(byLabel.get(l),D[byLabel.get(l)].n)).join('')}`:
 pLink(cur,'← '+D[cur].n)+' '+pLink('nand','NAND')+' '+pLink('experience','Evidence')}</div>
 ${word?ib('save','saveIt('+x+')',saved.includes(x)?'Remove bookmark':'Save this sense','save '+(saved.includes(x)?'hearted':'')):ib('info','pHelp()','About the tree')}</div>`
}
function drawer(kind){
 if(!ready)return;
 if(kind==='saved')return showList('Saved senses',saved,'Bookmarks stay in this browser.','Use the bookmark next to a word to save a sense.');
 if(kind==='history')return showList('Recently explored',historyList);
 if(kind==='senses')return showList('Senses of '+D[cur].n,others(cur));
 if(kind==='depth')return showList('One longest path',under(cur),'Each entry links to the next.');
}
function annotation(i,k){
 const [a,b,refs]=displayTokens(i)[k];
 modal(def(i)[0].slice(a,b),'<p>Choose a reading for this phrase.</p>'+refs.map(j=>'<div class="caption">'+(D[i].d.includes(j)?'Prerequisite':'Lookup only')+'</div>'+row(j)).join(''))
}
const linkSources={0:'Princeton manual tag',1:'Princeton automatic tag',2:'Inferred',6:'Mixed sources',9:'Project alignment',10:'Alternate wording',12:'Project review',14:'Reviewed · uncertain',15:'Context rule',16:'Supplementary lookup'};
const sourceLabel=k=>linkSources[k]||'Other annotation';
function linked(i){
 const text=def(i)[0],spans=displayTokens(i),ds=D[i].d;
 if(mode===2)return {html:ds.map(j=>chip(j)).join(' ')||'◆',missing:[],reference:false};
 let at=0,html='',reference=false;
 const shown=new Set();
 spans.forEach(([a,b,refs,k,source],idx)=>{
   html+=esc(text.slice(at,a));at=b;const literal=esc(text.slice(a,b));
   if(k===3){html+=gInline(i,text.slice(a,b));return}
   if(k===4){
     reference=true;
     html+='<button class="term lookup" title="Choose a reading · lookup only" onclick="lookupChoices('+i+','+idx+')">'+literal+'</button>';
     return
   }
   const active=refs.filter(j=>ds.includes(j)),target=refs[0];
   active.forEach(j=>shown.add(j));
   const ref=!active.length;reference||=ref;
   const many=refs.length>1,action=many?'annotation('+i+','+idx+')':'go('+target+')';
   const title=(many?'Choose an annotated sense':ref?'Lookup only':'Prerequisite')+' · '+sourceLabel(source);
   const extra=many?' title="'+title+'"':' data-tip="'+target+'" data-method="'+title+'"';
   html+=`<button class="term${ref?' lookup':D[target].s?' st':''}"${extra} onclick="${action}">${literal}</button>`
 });
 return {html:html+esc(text.slice(at)),missing:ds.filter(j=>!shown.has(j)),reference}
}
function details(i){
 const d=D[i],{missing}=linked(i);
 if(mode===2)return showList(name(i),d.d);
 const text=def(i)[0],spans=displayTokens(i);
 const rows=spans.flatMap(([a,b,refs,k,method],idx)=>k===4?
   ['<div class="linkOrigin"><button class="kText" onclick="lookupChoices('+i+','+idx+')">'+esc(text.slice(a,b))+' · choose a reading ↗</button></div>']:
   refs.map(j=>{
   const role=d.d.includes(j)?'Prerequisite':'Lookup only';
   return `<div class="linkOrigin"><b>${esc(text.slice(a,b))}</b> · ${role} · ${sourceLabel(method)}</div>${row(j)}`
 }));
 for(const j of missing)rows.push('<div class="linkOrigin">Additional prerequisite</div>'+row(j));
 const note=illustrations[i];
 if(note)for(const [a,b,j,m] of note[1])rows.push('<div class="linkOrigin"><b>'+esc(note[0].slice(a,b))+'</b> · '+note[2]+' only · '+sourceLabel(m)+'</div>'+row(j));
 modal('Sense links in '+d.l,`<p class="meta">Select a meaning to open it. A lookup is optional. Inferred links and context rules are estimates. A project review can also be mistaken.</p>
 ${rows.join('')||'<p>Only grammar is linked in this entry.</p>'}`)
}
function selector(i){
 const d=D[i],list=others(i),num=list.indexOf(i)+1;
 const choices=list.map(j=>{
   const text=def(j)[0],short=text.length>96?text.slice(0,95)+'…':text;
   return `<option value="${j}" ${j===i?'selected':''}>${esc(D[j].l+' · '+D[j].p+' · '+short)}</option>`
 }).join('');
 return `<div class="senseLine flex"><span class="part">${esc(d.p)}</span>
 <label class="sensePick tool"><span>${esc(d.l)}</span>${icon('down')}
 <select id="sensePicker" aria-label="Choose a sense of ${esc(d.n)}" title="Choose a sense" onchange="go(Number(this.value))">${choices}</select></label>
 <span>${num} of ${list.length}</span></div>`
}
// Optional annotations never enter rRead, def, P.direct, or the dependency graph.
const supplements=new Map(),readingLinks=new Map();
function indexNotation(){
 if(typeof readerNotes==='undefined')return;
 for(const [label,f] of Object.entries(readerNotes.notes)){
   const i=byLabel.get(label);
   if(i==null||rRead(i)||f.modules.some(m=>!K.modules.some(x=>x.id===m)))throw Error('Invalid notation for '+label);
   supplements.set(i,f)
 }
 for(const [label,lookups] of Object.entries(readerNotes.links)){
   const i=byLabel.get(label),[text,,raw]=def(i);
   let spans=raw.slice();
   for(const [a,b,word,to] of lookups){
     const j=byLabel.get(to),choose=to==='?';
     if(text.slice(a,b)!==word||(!choose&&(j==null||D[i].d.includes(j))))throw Error('Invalid lookup for '+label);
     // A numeric occurrence may already have a grammar tag. Keep that tag in
     // the grammar panel, while linking the printed word to its reviewed sense.
     spans=spans.filter(t=>!(t[0]===a&&t[1]===b&&t[3]===3));
     if(spans.some(t=>t[0]<b&&a<t[1]))throw Error('Overlapping lookup in '+label);
     spans.push([a,b,choose?[]:[j],choose?4:1,16])
   }
   readingLinks.set(i,spans.sort((a,b)=>a[0]-b[0]))
 }
}
function lookupChoices(i,k){
 const [a,b]=displayTokens(i)[k],literal=def(i)[0].slice(a,b),key=norm(literal);
 const tag=GR.by.get(key),words=byName.get(key)||[];
 modal(literal,'<p class="meta">No single sense was selected for this use. These links are optional.</p>'+
   (tag?pLink(gId(tag),'Grammar of “'+literal+'” ↗'):'')+words.map(j=>row(j)).join(''))
}
function grammarReadings(key){
 const matches=(byName.get(norm(key))||[]).filter(i=>supplements.has(i));
 if(!matches.length)return '';
 return '<div class="pShortcuts"><small>Related notation</small>'+matches.map(i=>pLink(i,D[i].l)).join('')+'</div>'
}
function notationList(x){
 return [...supplements.keys()].filter(i=>x==='math'||supplements.get(i).modules.includes(x.slice(5)))
}
function showNotation(x){
 showList('Supplementary notation',notationList(x),'These formulas explain a reading of the English. They leave prerequisites and coverage unchanged.')
}
function notationIndex(x){
 const count=notationList(x).length;
 if(!count)return '';
 return `<div class="extraMath"><button class="kText" onclick="showNotation('${x}')">${count} supplementary readings ↗</button> · excluded from graph counts</div>`
}
function formula(i){
 if(mode===2)return '';
 const extra=supplements.get(i),f=rRead(i)||extra;
 if(!f)return '';
 const links=[],l=D[i].l;
 if(extra){
   if(l==='not_s1')links.push(pLink('not','Try the NOT gate ↗'));
   if(['whole_s2','one_s2','one_s3','one_s8'].includes(l))links.push(pLink(byLabel.get('one_s1'),'1 · the number ↗'));
   if(l==='one_s1')links.push(pLink(byLabel.get('one_s3'),'Exactly one ↗'))
 }
 const explanation=esc(f.note)+(f.review?' '+esc(f.review):'');
 return `<div class="pFormula${extra?' supplement':''}">
 ${extra?'<div class="caption">Supplementary notation</div>':''}<div class="kMath">${esc(f.formula)}</div>
 ${extra?'<p class="pNote">'+explanation+'</p>':''}
 ${links.length?'<div class="pShortcuts">'+links.join('')+'</div>':''}
 <details><summary>Notation and assumptions</summary><p>${extra?'This reading supplements the English. It adds no prerequisites and leaves coverage unchanged.':explanation}</p>
 ${f.anchors?.length?'<p>Further assumptions include '+f.anchors.map(esc).join(' · ')+'</p>':''}
 <div class="pShortcuts">${pLink('math','∑ Kernel')}${f.modules.map(m=>pLink('part-'+m)).join('')}</div></details></div>`
}
// Example links are deliberately outside the dictionary's word graph.
function examplePanel(i,quote){
 const note=illustrations[i];
 if(mode===2||(!quote&&!note))return '';
 const parts=[];
 if(note){
   const [text,spans]=note;
   let at=0,html='';
   for(const [a,b,j,m] of spans){
     html+=esc(text.slice(at,a));
     html+='<button class="term lookup" data-tip="'+j+'" data-method="'+note[2]+' only · '+sourceLabel(m)+'" onclick="go('+j+')">'+esc(text.slice(a,b))+'</button>';
     at=b
   }
   parts.push('<div class="illustration">'+html+esc(text.slice(at))+'</div>')
 }
 if(quote)parts.push('<div class="quote">“'+esc(quote)+'”</div>');
 return '<aside class="examples" aria-label="Examples and context"><div class="exampleTitle"><b>'+
   (note?.[2]==='Context'?quote?'Context and usage':'Context':parts.length>1?'Examples':'Example')+'</b><span>Optional</span></div>'+parts.join('')+'</aside>'
}
function entry(){
 const i=cur,d=D[i],{html,missing,reference}=linked(i),ex=def(i)[1];
 const syn=synonyms.get(d.g).filter(j=>j!==i);
 document.title=name(i)+' · Acyclic Dictionary';
 const mark=d.s?'◆ Starting sense':!d.d.length?pMark(i)[1]:d.h+' '+(d.h===1?'level':'levels')+' deep';
 const note=reference?'Dotted underlines open related senses without adding prerequisites.':'';
 $('page').innerHTML=`<article class="panel pPage">${pBar()}<div class="pHeading">
 <div><h1 class="${name(i).length>12?'long':''}">${tx(i)}</h1>${mode===2?'':selector(i)}
 <button class="depthKey" onclick="drawer('depth')">${esc(mark)} ${d.d.length?'↗':''}</button></div>
 <div><div class="definition">${html}</div>
 ${missing.length?`<div class="pShortcuts"><small>${P.direct.has(i)?'Formula inputs':'Other inputs'}</small>${missing.map(j=>pLink(j,D[j].l)).join('')}</div>`:''}
 ${mode!==2&&displayTokens(i).some(t=>t[2].length||t[3]===4)?`<div class="pNote checkLinks"><button class="kText" onclick="details(${i})">Inspect sense links ↗</button> ${note}</div>`:''}${formula(i)}${mode!==2&&usage[i]?`<p class="pNote">${esc(usage[i])}</p>`:''}
 ${mode===1?`<div class="pShortcuts">${d.d.map(j=>pLink(j,D[j].l)).join('')}</div>`:''}
 ${examplePanel(i,ex)}</div></div>
 ${mapShell()}${pRoutes(i)}${fieldNote(i)}
 <div class="wordNotes">${mode===2?'':`${syn.length?`<div class="pShortcuts"><span class="caption">Synonyms</span>${syn.map(chip).join('')}</div>`:''}${gWord(i)}${gSmallProbe(i)}`}
 <div class="pShortcuts"><button onclick="pListing('in')">All prerequisites · ${fmt(d.d.length)} word senses</button><button onclick="pListing('out')">All direct dependents · ${fmt(P.reverse[i].length)}</button>
 ${mode!==2&&others(i).length>1?`<button onclick="drawer('senses')">Compare ${others(i).length} senses</button>`:''}</div></div></article>`;
 initGraph()
}
function about(){
 modal('Acyclic Dictionary',`<p>Look up a word or its exact sense label. Use the menu beside the part of speech to switch meanings. Ordinary underlines lead to the senses used here. Dotted underlines are optional lookups. Brown dotted words open a grammar guide for that form.</p>
 <p>Supplementary notation shows a mathematical reading alongside the English. The tree and coverage use the original inputs for those entries.</p>
 <p>Each word in the graph depends only on earlier senses. Examples illustrate a meaning or a use. Their links are optional and never enter the tree or the coverage calculation. A starting sense can have an English gloss without requiring the reader to derive it from that gloss.</p>
 <p>Only recorded links are counted. Choose Inspect sense links to see how each word was annotated. Inferred senses can be wrong even when the graph has no cycles. Glosses, sense choices and mathematical readings are experimental. Some words have no aligned span. Their inputs are available beside the definition and in the tree.</p>
 <p>Jason K. Resch · Based on Princeton WordNet 3.0 and the Princeton WordNet Gloss Corpus.</p>
 <p><button class="kText" onclick="licenses()">Sources and licenses ↗</button> · <a href="https://github.com/jasonkresch/acyclic-dictionary/tree/mathematical-kernel/reader">Research archive and code ↗</a></p>`)
}
function pHelp(){
 modal('Reading the tree',`<p>Prerequisites appear to the left. The right side shows senses that use this one. Use either heading for the complete list. Change the order with the Dependents menu.</p>
 ${rankHelp()}
 <p>Select a word to center it. Use + to open branches in place. Drag to pan, or use the zoom and fit controls.</p>
 <p>◆ marks a starting sense. ◇ means there is no recorded word link. ∑ marks a path to the mathematical kernel, sometimes with additional assumptions. ¶ links to grammar and Ψ to particle physics. These guides and optional lookups do not add words to the graph.</p>`)
}
