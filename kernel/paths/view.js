function pBar(){
 const x=pRoot(),word=pWord(x);
 const nav=ib('left','walk(-1)','Previous entry').replace('<button',position>0?'<button':'<button disabled')+
 ib('right','walk(1)','Next entry').replace('<button',position<trail.length-1?'<button':'<button disabled')+
 ib('history',"drawer('history')",'Recent words');
 const evidence=word?({length_s1:'length',temperature_s1:'temperature'})[D[x].l]||'experience':'experience';
 return `<div class="pBar"><div class="pager">${nav}</div>
 <div class="pChoices">${word?`<div class="seg"><button onclick="pSelect(false)" aria-pressed="${!P.english}" class="${P.english?'':'on'}">Model</button><button class="${P.english?'on':''}" aria-pressed="${P.english}" onclick="pSelect(true)">English</button></div>`:pLink(cur,'Back to word')}
 ${mode===2?'':`<button class="tool pK" onclick="pOpen('math')">∑ Kernel</button>
 <button class="tool" onclick="pOpen('nand')">NAND</button>
 <button class="tool" onclick="pOpen('${evidence}')">Evidence</button>`}</div>
 ${word?ib('save','saveIt('+x+')',saved.includes(x)?'Remove bookmark':'Save this sense','save '+(saved.includes(x)?'hearted':'')):ib('info','pHelp()','About these views')}</div>`
}
function pHelp(){
 modal('How to read the tree',`<h3>Read from left to right</h3>
 <p>Choose a node to center it. Open a branch with +. Drag to pan and use Fit to see the whole selection. The preview shows up to four neighbors per side. Click the headings for complete lists. Dependents with the most direct sense inputs come first. Ties follow sense ID.</p>
 <h3>What counts as a prerequisite?</h3><p><b>English</b> follows the linked glosses. <b>Model</b> uses the full physical reading order from Study III, including mathematical expressions, model assumptions and restored links. The gloss and word statistics describe the English layer in both views. The kernel is a navigation aid and adds no sense to either graph.</p>
 <p><b>◆ Start</b> means a deliberately retained starting sense. <b>◇ No links</b> means that there are no active word links. A gap can also end a path.</p>
 <p><b>∑ Math only</b> means that the recorded formula has no earlier senses or outside assumptions beyond the kernel. <b>∑ Model input</b> has no earlier senses but takes additional assumptions. Elsewhere <b>∑</b> means at least one path reaches notation. Other paths may end elsewhere.</p>
 <p>Each formula links to the kernel once. A module lists the subset explicitly tagged with that module. The NAND and Evidence examples are separate illustrations. Neither changes a dictionary definition or the recorded results.</p>`)
}
function pFormula(i){
 if(mode===2)return '';
 if(D[i].l==='sensation_s1')return `<div class="pNote">A starting sense in both views. A detection report alone cannot establish how an experience feels. ${pLink('experience','Follow the evidence example ↗')}</div>`;
 if(P.english)return D[i].s?'<div class="pNote">The original gloss is for reference. The English chain ends here.</div>':'';
 const t=rRead(i);
 if(!t)return R.found.has(i)?'<div class="pNote">This order restores the links from the English gloss.</div>':'';
 const tags=(t.anchors||t.requires||[]).filter(k=>k!=='math').map(k=>esc(rPackages[k]||A.names[k]?.[0]||k));
 return `<div class="pFormula"><div class="kMath">${esc(t.formula)}</div>
 <details><summary>${esc(rTag(i))} · assumptions &amp; notation</summary>
 <p>${esc(t.note||'')} ${esc(t.review||t.audit||'')}</p>
 <div class="pShortcuts">${pLink('math','∑ Kernel')}${(t.modules||[]).map(k=>pLink('part-'+k)).join('')}</div>
 ${tags.length?`<p>Further assumptions include ${tags.join(' · ')}</p>`:''}
 <button class="kText" onclick="rGo(${i})">Inspect step ${fmt(R.ranks[i])} ↗</button></details></div>`
}
function pWordPage(i,intro,body,metrics,other){
 const r=D[i],audit=rAside(i)+aAside(i)+kAside(i);
 const refs=`<div class="below">${mode!==2?section('Other senses',other,'other','This is the only included sense of this spelling.'):section('English inputs',r.d,'direct','No prerequisites.')}${section('Used in English definitions',r.in,'reverse','No other English definition directly uses this sense.')}</div>`;
 $('page').innerHTML=`<article class="panel pPage">${pBar()}<div class="pHeading">
 <div>${intro}${revisionLink(i)}</div><div>
 <div class="definition ${mode===2?'labelled':''}">${prose(i)}</div>${pFormula(i)}</div></div>
 ${mapShell()}${pRoutes(i)}<div class="pBelow"><div><div class="caption">English reading</div>${aSenseKey(i)}${body}${metrics}
 <button class="kText" onclick="outline(cur)">Open the English outline ↗</button></div>
 <div>${mode===2?'':`<button class="kText" onclick="rGo(${i})">Study III · step ${fmt(R.ranks[i])} ↗</button>`}${audit}</div></div></article>${refs}`;
 initGraph()
}
function pExtraPage(){
 const x=P.id,t=pExtra(x);
 document.title=t.title+' · Acyclic Dictionary';
 const hub=x==='math',module=x.startsWith('part-'),gates=pBoolean(x);
 const badge=hub||module?'Mathematical kernel':gates?'Boolean construction':'Evidence example';
 $('page').innerHTML=`<article class="panel pPage">${pBar()}<div class="pHeading">
 <div><div class="caption">${badge}</div><h1 class="${t.title.length>12?'long':''}">${esc(t.title)}</h1>
 <div class="meta">${esc(t.kind)}${t.sense!=null?' · '+pLink(t.sense,D[t.sense].l+' ↗'):''}</div></div>
 <div><p class="pLead">${esc(t.description)}</p>${t.notation?`<div class="kMath">${esc(t.notation)}</div>`:''}
 ${hub?`<div class="pShortcuts">${K.modules.map(m=>pLink('part-'+m.id)).join('')}</div>`:''}
 ${module?`<div class="pShortcuts">${pLink('math','All notation ↗')}${x==='part-logic'?pLink('nand','Try NAND ↗'):''}</div>`:''}
 ${gates?'':!hub&&!module?'<small>Illustration only · independent of the dictionary order</small>':''}</div></div>
 ${gates?`<div id="pBits" aria-live="polite">${pTable()}</div>`:''}
 ${mapShell()}<section class="pEssays">${pExtraBody(x)}</section></article>`;
 initGraph()
}
function mapShell(){
 const x=pRoot(),l=pInputs(x).length,r=pOutput(x).length;
 const title=pWord(x)?P.english?'English definitions':'Model dependencies':x==='math'?'Entries using notation':x.startsWith('part-')?'Explicit module tags':pBoolean(x)?'Circuit construction':'From experience to evidence';
 const list=(label,n,kind)=>`<button onclick="pListing('${kind}')" ${n?'':'disabled'}>${label} <b>${kind==='in'&&pWord(x)&&!P.english&&P.direct.has(x)?(n===1?'∑':fmt(n-1)+' + ∑'):fmt(n)}</b>${n?' ↗':''}</button>`;
 return `<section class="graph pGraph" id="graph" aria-label="Two-way definition tree"><div class="mapHead">
 <h3>${icon('tree')}${title}${ib('info','pHelp()','Tree guide')}</h3><div class="flex maptools">
 <div class="seg" id="levels">${[1,2,3].map(l=>`<button onclick="level(${l})">${l} ${l===1?'level':'levels'}</button>`).join('')}</div>
 ${ib('expand','toggleBig()','Expand tree','wide')}</div></div>
 <div class="pAxes">${list('Prerequisites',l,'in')}<span>Selected entry</span>${list('Dependents',r,'out')}</div>
 <div id="canvas" class="canvas"><div id="world" class="world"></div></div>
 <div class="mapfoot flex"><div class="pLegend"><button onclick="pHelp()"><b>◆</b> Start &nbsp; ◇ Unlinked &nbsp; <em>∑</em> Reaches kernel</button>
 <span id="pLimit">Highest input counts first on the right</span></div>
 <div class="flex maptools"><button class="kText" onclick="pListing('ends')">Endpoints</button>
 <button class="kText" onclick="pListing('reach')">All downstream</button>
 <div class="controls">${ib('minus','zoom(.8)','Zoom out')}${ib('plus','zoom(1.25)','Zoom in')}${ib('fit','fitTree(true)','Fit all visible branches')}</div></div></div></section>`
}
function fitTree(force=false){
 if(!graph)return;
 const g=graph,c=$('canvas'),w=c.clientWidth,h=c.clientHeight;
 const fit=Math.min(1.08,(w-10)/g.w,(h-10)/g.h);
 g.z=force?fit:Math.max(.70,fit);g.x=w/2-g.w*g.z/2;g.y=h/2-g.h*g.z/2;transformTree()
}
function level(l){graph.state.clear();graph.level=l;draw()}
function flip(key){
 const g=graph,v=g.nodes.find(o=>o.key===key);
 if(!v)return;
 g.state.set(key,!v.open);draw(key)
}
function draw(anchor=null){
 if(!graph)return;
 hideTip();const g=graph,c=$('canvas'),w=c.clientWidth,h=c.clientHeight;
 qa('#levels button').forEach((b,i)=>{b.classList.toggle('on',!g.state.size&&i+1===g.level);b.setAttribute('aria-pressed',b.classList.contains('on'))});
 const mini=w<600, pad=mini?17:28, gap=mini?26:Math.max(54,Math.min(138,w*.112));
 const width=Math.max(88,Math.min(254,Math.floor((w-2*gap-2*pad-10)/3)));
 const tall=mini?76:64,spacing=tall+14,step=width+gap;
 const root={x:pRoot(),key:'c',side:0,depth:0,y:0},nodes=[root];
 let depth=1,span=1,clipped=false;
 // Allocate disjoint leaf intervals on each side. The two subtrees share only the center.
 for(const side of [-1,1]){
   let cursor=0;const start=nodes.length;
   function branch(x,parent,key){
     const d=parent.depth+1,links=side<0?pInputs(x):pRanked(x);
     const n={x,parent,key,side,depth:d,more:links.length,open:links.length>0&&(g.state.get(key)??d<g.level)};
     nodes.push(n);depth=Math.max(depth,d);
     if(n.open&&(nodes.length>=245||d>=20)){clipped=true;n.open=false}
     if(n.open){
       const children=links.slice(0,4).map((v,i)=>branch(v,n,key+i));
       n.y=(children[0].y+children.at(-1).y)/2
     }else n.y=cursor++;
     return n
   }
   const links=side<0?pInputs(root.x):pRanked(root.x);
   links.slice(0,4).forEach((x,j)=>branch(x,root,(side<0?'l':'r')+j));
   for(let i=start;i<nodes.length;i++)nodes[i].y-=(cursor-1)/2;
   span=Math.max(span,cursor)
 }
 g.w=2*depth*step+width+pad*2;g.h=span*spacing;g.nodes=nodes;
 let strokes='',html='';
 for(const n of nodes){
   n.cx=g.w/2+n.side*n.depth*step;n.cy=g.h/2+spacing*n.y;
   const x=n.x, [kind,tag,detail]=pMark(x),title=esc(pTitle(x));
   const extra=pWord(x)&&mode===0?code(x):'',call=n.side?pCall(x):'pStudy(pRoot())';
   if(n.side){
     const a=n.side<0?n:n.parent,b=n.side<0?n.parent:n;
     const x0=a.cx+width/2,x1=b.cx-width/2-3,m=(x0+x1)/2;
     strokes+=`<path marker-end="url(#pArrow)" d="M${x0} ${a.cy} C${m} ${a.cy} ${m} ${b.cy} ${x1} ${b.cy}"/>`
   }
   html+=`<div data-key="${n.key}" class="pNode ${kind} ${n.side<0?'left':n.side>0?'right':'selected'}" style="width:${width}px;height:${tall}px;left:${n.cx}px;top:${n.cy}px">
   <button class="pName" onclick="${call}" title="${esc(pKey(x)+' · '+detail+' — '+pSummary(x))}" aria-label="${n.side?'Explore':'Inspect'} ${esc(pKey(x))} · ${title} · ${esc(detail)}">
   <strong>${title}</strong><small>${esc(tag)}${extra&&!mini?' <span>'+extra+'</span>':''}</small></button>
   ${n.more?`<button class="pFold" aria-label="${n.open?'Collapse':'Expand'} ${title} · ${n.more} ${n.side<0?(n.more===1?'prerequisite':'prerequisites'):(n.more===1?'dependent':'dependents')}" aria-expanded="${n.open}" onclick="flip('${n.key}')">${icon(n.open?'minus':'plus')}</button>`:''}</div>`
 }
 $('world').className='world'+(mini?' compact':'');
 $('world').innerHTML=`<svg class="edges" width="${g.w}" height="${g.h}" aria-hidden="true"><defs><marker id="pArrow" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="5" markerHeight="5" orient="auto-start-reverse"><polygon points="0,0 8,4 0,8" fill="#719886"/></marker></defs>${strokes}</svg>${html}`;
 $('pLimit').textContent=clipped?'Preview limited · select a node to continue':'Up to four per side · most inputs first on the right';
 fitTree();
 if(anchor&&(g.h*g.z>h||g.w*g.z>w)){
   const n=nodes.find(v=>v.key===anchor);
   if(n){g.y=h/2-n.cy*g.z;g.x=w/2-(n.cx+(n.open?n.side*step*.45:0))*g.z;transformTree()}
 }
}
