function modal(title,html){
 hideTip();dismiss();$('dTitle').textContent=title;$('dbody').innerHTML=html;
 if(!$('modal').open)$('modal').showModal();$('modal').scrollTop=0
}
function closeModal(){if($('modal').open)$('modal').close()}
$('modal').addEventListener('click',e=>{if(e.target===$('modal')){const a=e.target.getBoundingClientRect();if(e.clientX<a.left||e.clientX>a.right||e.clientY<a.top||e.clientY>a.bottom)closeModal()}});
let shown=[];
function showList(title,list,description='',blank='No entries here yet.'){
 shown=list;
 modal(title,(description?'<p class="meta">'+description+'</p>':'')+(list.length?'<div id="shownList"></div>':'<p class="empty">'+esc(blank)+'</p>'));
 if(list.length)moreList(0)
}
function moreList(offset){const end=Math.min(offset+40,shown.length);
 $('showMore')?.remove();$('shownList').insertAdjacentHTML('beforeend',shown.slice(offset,end).map((j,n)=>row(j,String(n+offset+1))).join('')+(end<shown.length?'<button id="showMore" class="btn outline" style="margin-top:18px" onclick="moreList('+end+')">Show more · '+fmt(shown.length-end)+' left</button>':''))}
function drawer(kind){
 if(!ready)return;
 switch(kind){
 case 'senses':return showList('Senses of '+D[cur].n,others(cur),'Each label selects one meaning of this spelling.');
 case 'other':return showList('Other senses',others(cur).filter(i=>i!==cur));
 case 'saved':return showList('Saved senses',saved,'Bookmarks stay in this browser when storage is available.','Use the bookmark next to a word to save a sense.');
 case 'history':return showList('Recently explored',historyList);
 case 'direct':return showList('Direct prerequisites',D[cur].d);
 case 'reverse':return showList('Used in definitions',D[cur].in,'These definitions directly refer to this sense.');
 case 'depth':return showList('One longest path',under(cur),'Depth counts links from the current sense to a terminal sense. Ties can produce other paths of equal length.');
 case 'all':return showList('All prerequisites',related(cur).all,'Each reachable sense is counted once, in prerequisite order.','No outgoing dependencies.');
 case 'base':return showList('Starting senses',bases(cur),'The distinct starting senses reached from this entry, including the entry itself if it is a start.','No starting sense is reachable.');
 case 'text':return outline(cur);
 case 'details':return details(cur)
 }}
function bases(i){return D[i].s?[i]:related(i).base}
function branch(i){let r=D[i],t='<b>'+tx(i)+'</b>'+(mode===0?' <small>'+code(i)+'</small>':'');
 if(!r.d.length)return '<div class="branch"><button class="link" onclick="go('+i+')">'+t+'</button> <span class="pill flag">'+(r.s?'Start':'No links')+'</span></div>';
 return '<details class="branch" ontoggle="fillBranch(this,'+i+')"><summary>'+t+' <small> · '+r.d.length+' direct</small></summary></details>'}
function fillBranch(el,i){if(el.open&&el.children.length===1)el.insertAdjacentHTML('beforeend','<p>'+esc(summary(i))+'</p><button class="link" onclick="go('+i+')">Open entry</button>'+D[i].d.map(branch).join(''))}
function outline(i){modal('Expand definitions','<p class="meta">Open a branch to read its definition and follow all its direct prerequisites. The same sense can occur along several paths.</p><h3>'+tx(i)+'</h3><p>'+esc(summary(i))+'</p>'+(D[i].d.length?D[i].d.map(branch).join(''):'<p class="note">The chain stops here.</p>'))}
function details(i){
 const r=D[i],[text,examples,tokens]=def(i);
 let head=mode===2?'':('<p><b>'+code(i)+'</b> · '+esc(r.p)+' · '+(r.t?'target':'supporting sense')+'</p><p class="mono" style="white-space:normal">ID '+esc(r.id)+'<br>WordNet synset '+esc(G[r.g])+'</p>');
 let rows=tokens.map(([a,b,refs,k,g,bind])=>'<tr><td>'+(mode===2?'·':esc(text.slice(a,b)))+'</td><td>'+(bind!==undefined?code(bind)+' (local) ':'')+refs.map(j=>'<button onclick="go('+j+')">'+code(j)+'</button>').join('<br>')+'</td><td>'+esc(methodNames[k])+'</td></tr>').join('');
 modal('Sense & source',head+revisionLink(i)+'<p>'+(r.s?'This is a starting sense. Its original gloss is here for reference. Its links are excluded from the acyclic dictionary.':'This sense has '+fmt(r.d.length)+' distinct direct prerequisites.')+'</p><p class="meta">'+fmt(r.u)+' unresolved here · '+(r.ok?'No unresolved tokens in the active chain':'Unresolved material in the active chain')+'</p>'+(r.s?'<div class="pm"><button class="link" onclick="walkCycle('+i+')">See the cycle this breaks</button></div>':'')+'<h3>Reading annotations</h3><table class="tbl"><thead><tr><th>Text</th><th>Sense</th><th>Method</th></tr></thead><tbody>'+rows+'</tbody></table>'+(mode!==2&&examples.length?'<h3>Usage examples</h3>'+examples.map(x=>'<blockquote>“'+esc(x)+'”</blockquote>').join(''):'')+'<div class="pm"><button class="link" onclick="about()">How to read the annotations</button></div>')
}
function prose(i){
 const [text,ex]=def(i),toks=displayTokens(i);let out='',off=0;
 if(D[i].s)return mode===2?'Starting sense':esc(text);
 // Render source spans as supplied. Every annotation, including overlaps, remains in the source table.
 for(let [a,b,refs,k,g,bind,begin,end] of toks){if(a<off||b<=a)continue;
 if(mode!==2)out+=esc(text.slice(off,a));const literal=esc(text.slice(a,b));off=b;
 if(k===8&&bind!==undefined){out+='<button class="inlineTerm" title="Explained within this definition" onclick="localReading('+i+','+bind+','+begin+','+end+')">'+(mode?code(bind):literal)+'</button>'+(mode===2?' ':'');continue}
 if(!refs.length){if(mode===2){if(k!==4)out+='· '}else out+=k===5?'<span class="uncertain" title="Unresolved word">'+literal+'</span>':literal;continue}
 if(mode===0&&refs.length>1)out+='<button title="Multiple annotations. Inspect source" onclick="drawer(\'details\')">'+literal+'</button>';
 else out+=refs.map(j=>'<button class="'+(D[j].s?'st':'')+'" data-tip="'+j+'" data-method="'+esc(methodNames[k])+'" onclick="go('+j+')">'+(mode===0?literal:code(j))+'</button>').join(' / ')+(mode===2?' ':'')
 }
 return out+(mode===2?'':esc(text.slice(off)))
}
function section(title,ids,kind,empty){
 return '<section><div class="flex sectiontitle"><h2>'+title+'<span class="count">'+fmt(ids.length)+'</span></h2>'+(ids.length>4?'<button class="textAction" onclick="drawer(\''+kind+'\')">View all</button>':'')+'</div>'+(ids.length?ids.slice(0,4).map(j=>row(j)).join(''):'<p class="empty">'+empty+'</p>')+'</section>'}
function metric(n,label,kind){return '<button class="metric" onclick="drawer(\''+kind+'\')"><strong>'+fmt(n)+'</strong><span>'+label+'</span></button>'}
function entry(){
 let i=cur,r=D[i],o=others(i),other=o.filter(j=>j!==i),syn=synonyms.get(r.g).filter(j=>j!==i),ex=def(i)[1],b=saved.includes(i);
 const prev=ib('left','walk(-1)','Previous sense').replace('<button',position>0?'<button':'<button disabled'),next=ib('right','walk(1)','Next sense').replace('<button',position<trail.length-1?'<button':'<button disabled');
 const nav='<div class="flex entrybar"><div class="flex navTrail"><div class="pager">'+prev+next+ib('history',"drawer('history')",'Recently explored')+'</div></div>'+ib('save','saveIt('+i+')',b?'Remove bookmark':'Save this sense','save '+(b?'hearted':''))+'</div>';
 const selector=mode===2?'':'<span class="part">'+esc(pos(i))+'</span><span class="bullet"></span><div class="sensePick"><button class="tool" onclick="drawer(\'senses\')" title="Choose a sense"><span>'+code(i)+'</span>'+icon('down')+'</button></div><span>'+(o.indexOf(i)+1)+' of '+o.length+'</span>';
 const intro='<h1 class="'+(name(i).length>12?'long':'')+'">'+tx(i)+'</h1><div class="flex senseLine">'+selector+(r.s?'<span class="pill flag">Starting sense</span>':'')+'</div>';
 let body=(r.s?'<p class="note">The chain stops here. '+(mode===2?'':'The gloss below is for reference.')+'<button class="link" onclick="walkCycle('+i+')">See the cycle this breaks</button></p>':'')+'<div class="definition '+(mode?'labelled':'')+'">'+prose(i)+'</div>';
 if(mode!==2&&ex.length)body+='<blockquote>“'+esc(ex[0])+'”</blockquote>';
 if(!r.s&&!r.ok&&!r.u)body+='<div class="meta"><button onclick="routeGap('+i+')">Trace an unresolved word</button></div>';else if(!r.s&&!r.ok)body+='<div class="meta"><button onclick="drawer(\'details\')">'+(r.u?fmt(r.u)+' unresolved here':'Unresolved words further down')+'</button></div>';
 if(mode!==2&&syn.length)body+='<div class="subblock"><div class="caption">Synonyms</div><div class="chips">'+syn.map(chip).join('')+'</div></div>';
 const metrics='<div class="numbers"><div class="metrics">'+metric(r.h,'Depth','depth')+metric(related(i).all.length,'Prerequisites','all')+metric(bases(i).length,'Starting senses','base')+'</div><div class="moreRow flex"><button class="textAction" onclick="drawer(\'details\')">'+icon('info')+'Sense details</button><button class="textAction" onclick="switchPage(\'compare\')">'+icon('compare')+'Compare</button></div></div>';
 $('page').innerHTML='<div class="spread"><article class="entry">'+nav+intro+revisionLink(i)+body+metrics+'</article>'+mapShell()+'</div><div class="below">'+(mode!==2?section('Other senses',other,'other','This is the only included sense of this spelling.'):section('Direct prerequisites',r.d,'direct','No prerequisites.'))+section('Used in definitions',r.in,'reverse','No other included definition directly uses this sense.')+'</div>';
 initGraph()
}
function licenses(){modal('Sources & licenses','<p>This edition uses the <b>Princeton WordNet Gloss Corpus</b> with Princeton WordNet 3.0. The project contributed additional readings, provisional rewrites and the acyclic reading order.</p><p>All dictionary data, code and fonts needed to use this reader are embedded in this page.</p>'+Object.entries(notices).map(([n,t])=>'<details><summary>'+esc(n)+'</summary><pre>'+esc(t)+'</pre></details>').join(''))}
function about(){
 if(!ready)return;
 modal('About this edition','<p>This trial asks what happens when each occurrence in a definition points to a specific meaning and every chain of definitions has to stop.</p><h3>What’s included</h3><p>'+esc(edition.scope)+'</p><p>'+esc(edition.method)+'</p><div class="pm"><button class="btn outline" onclick="allStarts()">All starting senses</button><button class="btn outline" onclick="reviewGaps()">Incomplete entries</button></div><h3>Reading a tree</h3><p>Click a word to follow its sense. Use + or − to open or close a branch. Drag the tree to pan. The outline lets you follow any path in text. Click a count to inspect a path or a full list.</p><p>A gold diamond marks a starting sense. You must know its meaning already. Its original WordNet gloss remains available for inspection and contributes no dependencies. Examples, synonyms and browsing links also lie outside the tree.</p><h3>What is uncertain?</h3><p>'+esc(edition.limit)+'</p><p>Sense details lists the evidence for each link. A dotted underline marks unresolved text. A complete chain can still contain an incorrect sense assignment.</p><h3>Reading modes</h3><p>Plain shows the selected text. A revision badge opens the source comparison. Labeled shows linked sense labels. Anonymous hides words behind randomly assigned symbols for this session. Dots stand in for unlinked words. This illustration is unsuitable for a blind test.</p><p class="meta">Browser storage keeps recent items, saved words and your learning position when available. WordNet contains dated language and sensitive material.</p><div class="pm"><button class="btn outline" onclick="licenses()">Sources & licenses</button></div>')
}
