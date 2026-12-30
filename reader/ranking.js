// The tree samples immediate users. All navigation, counts and edges still
// operate on individual sense labels, even when the preview hides duplicates.
const rankings={
 typical:['Representative','Favors widely reused meanings, familiar spellings and concise definitions. Direct users get a boost when the selected sense is the first word input in the text.'],
 usage:['Most reused','Number of different WordNet synonym groups that directly use this sense. Each group counts once.'],
 reach:['Widest reach','Number of individual senses that depend on this sense, directly or indirectly. Shared descendants count once.'],
 examples:['Example frequency','Number of distinct example sentences containing this spelling, across all meanings.'],
 alpha:['A–Z','Alphabetical by headword and then by sense number.']
};
let priority='typical';
function compareUse(a,b){
 if(!pWord(a)||!pWord(b))return Number(pWord(b))-Number(pWord(a))||pSort(a,b);
 const x=D[a],y=D[b];
 if(priority!=='alpha'){
   const diff=y[priority]-x[priority]||y.usage-x.usage||y.examples-x.examples||y.reach-x.reach;
   if(diff)return diff
 }
 const k=mode===2?pKey(a):x.key,h=mode===2?pKey(b):y.key;
 return k<h?-1:k>h?1:x.num-y.num
}
function directScore(x,i){
 return D[i].typical*(D[i].lead===x?1.5:1)
}
function directOrder(x,a,b){
 if(priority==='typical'&&pWord(x)&&pWord(a)&&pWord(b)){
   const diff=directScore(x,b)-directScore(x,a);if(diff)return diff
 }
 return compareUse(a,b)
}
function pRanked(x){
 if(!P.views.has(x))P.views.set(x,[...pOutput(x)].sort((a,b)=>directOrder(x,a,b)));
 return P.views.get(x)
}
function pPreview(x){
 const list=pRanked(x),chosen=[],groups=new Set(),words=new Set();
 if(pWord(x)){groups.add(D[x].g);words.add(D[x].key)}
 for(const y of list){
   if(pWord(y)){
     const d=D[y];if(words.has(d.key)||groups.has(d.g))continue;
     words.add(d.key);groups.add(d.g)
   }
   chosen.push(y);if(chosen.length===4)break
 }
 // A preview must never imply that a nonempty branch ends here.
 return chosen.length?chosen:list.slice(0,1)
}
function rankMenu(id){
 return `<label class="rankMenu">Dependents <select id="${id}" aria-label="Order dependents" onchange="setPriority(this.value)">
 ${Object.entries(rankings).map(([key,[title]])=>`<option value="${key}" ${priority===key?'selected':''}>${title}</option>`).join('')}</select></label>`
}
function setPriority(key){
 if(!Object.hasOwn(rankings,key)||key===priority)return;
 priority=key;P.views.clear();
 const menu=$('treeRank');if(menu)menu.value=key;
 if(graph){
   // A right-side index no longer denotes the same node after reordering.
   for(const k of graph.state.keys())if(k.startsWith('r'))graph.state.delete(k);
   draw()
 }
 if($('modal').open&&P.sorted){
   const query=$('pQuery').value;
   pListing(P.lastListing,P.lastRoot);
   $('pQuery').value=query;pFilter();$('listRank').focus()
 }
}
function pSnippet(i){
 if(P.lastListing!=='out'||!pWord(P.lastRoot)||!pWord(i)||mode===2)return esc(pSummary(i));
 const [text,,spans]=def(i);let html='',last=0;
 for(const [a,b,refs,k] of spans)if(!k&&refs.includes(P.lastRoot)){
   html+=esc(text.slice(last,a))+'<mark>'+esc(text.slice(a,b))+'</mark>';last=b
 }
 return html+esc(text.slice(last))+(last?'':' <small>· Separate input</small>')
}
function pMetric(i){
 if(!P.sorted||!pWord(i))return `${fmt(pCount(i))} <small>inputs</small>`;
 const d=D[i];
 const key=priority==='reach'?'reach':priority==='examples'?'examples':'usage';
 const unit=key==='reach'?'downstream':key==='examples'?'examples':'direct uses';
 return `${fmt(d[key])} <small>${unit}</small>`
}
function rankBadge(i,tag){
 const d=D[i],prefix=tag.startsWith('∑')?'∑ · ':'';
 if(priority==='reach')return prefix+fmt(d.reach)+' downstream';
 if(priority==='examples')return prefix+fmt(d.examples)+' examples';
 return prefix+fmt(d.usage)+(d.usage===1?' use':' uses')
}
function rankHelp(){
 return `<p>${rankings[priority][1]} </p>
 <p>Uses count distinct groups of direct users. The tree shows up to four direct dependents with different headwords and meanings. The full lists include every label. Example frequency counts exact spellings in ${fmt(P.exampleCount)} distinct dictionary examples, across all meanings. It is a rough guide to familiarity.</p>`
}
