const revText={repair:'Reading repair',alternative:'Alternative definition',rewrite:'Rewritten definition',unchanged:'Reading order'};
let revisionIndex=null, revFilter='changed', revQuery='', revMatches=[], revLimit=24;
function revisionTypes(){
 if(revisionIndex)return revisionIndex;
 let changed=Object.keys(changes).map(Number), removed=[...prior].filter(j=>!D[j].s),added=seeds.filter(j=>!prior.has(j));
 const r={changed,removed,added,starts:seeds.slice(),gaps:[],zero:[]};
 for(let i=0;i<D.length;i++){if(!D[i].ok)r.gaps.push(i);if(!D[i].d.length)r.zero.push(i)}
 for(const key of ['repair','alternative','rewrite'])r[key]=changed.filter(j=>changes[j][0]===key);
 for(const list of Object.values(r))list.sort((a,b)=>D[a].l<D[b].l?-1:1);
 revisionIndex=r;return r
}
function revisionLink(i){
 if(!changes[i]&&prior.has(i)===!!D[i].s)return '';
 let msg=prior.has(i)&&!D[i].s?'Former starting sense':!prior.has(i)&&D[i].s?'New starting sense':revText[changes[i]?.[0]]||'Revised';
 return '<div class="revLink"><button onclick="reviewChange('+i+')">'+icon('layers')+esc(msg)+' · View change</button></div>'
}
function localReading(i,j,a,b){
 const part=def(i)[0].slice(a,b);
 modal('Explained in place','<p>The reader gets a local explanation of <b>'+code(j)+'</b> in this entry. The graph counts the senses in that explanation as external prerequisites. It does not assume you already know the highlighted expression.</p>'+(mode===2?'':'<p class="revisionQuote">'+esc(part)+'</p>')+'<p class="meta">This treatment is provisional. Decide whether the added words are sufficient to understand the expression in context.</p><div class="pm"><button class="btn outline" onclick="reviewChange('+i+')">Inspect change</button><button class="link" onclick="go('+j+')">Open separate sense</button></div>')
}
function srcChips(items){return items.length?'<div class="chips">'+items.map(chip).join('')+'</div>':'<p class="meta">No active lexical links</p>'}
function description(i){return D[i].s?'Supplied as a starting sense':'Defined in the reading order'}
function inspectSide(i,current){
 let change=changes[i],before=prior.has(i),isBase=current?D[i].s:before,
 blocked=!current&&edition.blocked.includes(D[i].l),text=current||!change?def(i)[0]:change[1], links=isBase||blocked?[]:current||!change?dataList(i):change[2];
 return '<div class="revSide"><div class="align"><b>'+(current?'Revised order':'Original order')+'</b><span class="pill '+(isBase?'flag':'')+'">'+(blocked?'Withheld':isBase?'Starting sense':'Defined')+'</span></div><p class="revisionQuote">'+(mode===2?(isBase?'Starting sense':links.map(code).join(' · ')):esc(text))+'</p>'+(isBase||blocked?'<small>Reference gloss only</small>':srcChips(links))+'</div>'
}
function reviewChange(i){
 let ch=changes[i],kind=ch?.[0]||'unchanged';
 const why=kind==='unchanged'?'The reading order changed while the definition stayed the same.':kind==='repair'?'A word or phrase was assigned a revised reading.':kind==='alternative'?'A different explanation was selected for this reading.':'The definition was edited or expanded. Check whether it preserves the original sense.';
 modal((mode===0?D[i].n+' · ':'')+(mode===2?anonymous[i]:D[i].l),'<p>'+esc(why)+'</p>'+inspectSide(i,false)+inspectSide(i,true)+'<p class="meta">These are experimental readings. Acyclicity alone cannot establish equivalence.</p><div class="pm"><button class="btn" onclick="go('+i+')">Explore sense</button><button class="btn outline" onclick="details('+i+')">Sense details</button></div>')
}
const revLabels={changed:'All edits',rewrite:'Rewrites',alternative:'Alternatives',repair:'Repairs',removed:'Former starts',added:'New starts',starts:'Current starts',zero:'Zero dependencies',gaps:'Incomplete'};
function revisionPage(){
 let counts=revisionTypes();if(!counts[revFilter]?.length)revFilter=counts.changed.length?'changed':'starts';
 const pct=100*(1-seeds.length/prior.size);
 $('page').innerHTML='<div class="sectionIntro"><h2>What changed?</h2><p>Compare two reading orders for the same '+fmt(D.length)+' WordNet senses. All changes await independent review.</p></div>'+
 '<div class="panel revisionSummary"><div class="revMeasure">'+[
 ['Original starts',prior.size],['Revised starts',seeds.length],['Net reduction',prior.size-seeds.length],['Zero dependencies',edition.zero]
 ].map(([k,n])=>'<div><small>'+k+'</small><h2>'+fmt(n)+'</h2></div>').join('')+'</div>'+
 '<div class="bar"><span style="background:var(--teal);width:'+Math.min(100,100-pct)+'%"></span></div><p><b>'+pct.toFixed(1)+'% fewer starting senses.</b> '+fmt(counts.removed.length)+' left the original set and '+fmt(counts.added.length)+' joined it. Another '+fmt(edition.no_links)+' definitions have no lexical links under the grammar conventions.</p><p class="meta">'+fmt(edition.spellingStarts)+' distinct spellings are represented among the revised starts. The baseline also withheld '+edition.blocked.length+' incomplete senses. No sense is withheld in the revision.</p><div class="pm"><button class="textAction" onclick="stages()">'+icon('steps')+'How the count fell</button></div></div>'+
 '<div class="revBrowse"><div class="align"><h2>Browse the evidence</h2><div class="searchbar">'+icon('search')+'<input id="revSearch" type="search" autocomplete="off" aria-label="Filter senses" placeholder="Filter these senses…" value="'+esc(revQuery)+'"></div></div><div id="revFilters" class="chips"></div><div id="revResults"></div></div>';
 $('revSearch').oninput=e=>{revQuery=e.target.value;revLimit=24;revList()};revList()
}
function revChoose(key){revQuery='';$('revSearch').value='';revFilter=key;revLimit=24;revList()}
function revList(){
 const idx=revisionTypes(),v=norm(revQuery);
 $('revFilters').innerHTML=Object.entries(revLabels).filter(([k])=>idx[k]?.length).map(([k,t])=>'<button class="chip '+(revFilter===k?'chosen':'')+'" onclick="revChoose(\''+k+'\')">'+t+' · '+fmt(idx[k].length)+'</button>').join('');
 revMatches=idx[revFilter].filter(i=>!v||norm(name(i)).includes(v)||mode!==2&&norm(D[i].l).includes(v));
 const drawItem=i=>{const alt=changes[i],text=mode===2?summary(i):def(i)[0];
 return '<button class="item revItem" onclick="'+(alt||prior.has(i)!==!!D[i].s?'reviewChange':'go')+'('+i+')"><div><strong>'+tx(i)+'</strong>'+(mode===0?'<small>'+code(i)+'</small>':'')+'<div class="preview">'+esc(text)+'</div></div><span class="pill '+(D[i].s?'flag':'')+'">'+(D[i].s?'Start':!D[i].ok?'Incomplete':alt?esc(revText[alt[0]]||'Revised'):'Defined')+'</span></button>'};
 $('revResults').innerHTML=(revMatches.length?revMatches.slice(0,revLimit).map(drawItem).join(''):'<p class="empty">No matching senses in this group.</p>')+(revMatches.length>revLimit?'<button class="btn outline" style="margin-top:18px" onclick="revLimit+=24;revList()">Show more · '+fmt(revMatches.length-revLimit)+' left</button>':'')
}

function stages(){
 const stages=[['Full WordNet baseline',5041,491],['Repair readings',4198,262],['Change the order',4094,173681],['Select alternative wording',4055,42],['Rewrite definitions',3936,11],['Expand in place and review',3403,11]];
 modal('How the count fell','<p>Every stage uses the same 206,941 lexical senses. The size of a change depends on which steps came before it.</p><table class="tbl"><thead><tr><th>Stage</th><th>Starts</th><th>Incomplete</th></tr></thead><tbody>'+stages.map(([n,k,g])=>'<tr><td>'+n+'</td><td>'+fmt(k)+'</td><td>'+fmt(g)+'</td></tr>').join('')+'</tbody></table><p class="meta" style="margin-top:12px">Reordering briefly propagated a small number of gaps through much of the vocabulary. We kept this intermediate result in the record. The baseline also withheld 21 entries, counted among its incomplete senses.</p><h3>Inspect an example</h3><div class="chips">'+['whine_s5','centare_s1','a._conan_doyle_s1','pitching_s1'].map(l=>byLabel.get(l)).filter(j=>j!==undefined).map(j=>'<button class="chip" onclick="reviewChange('+j+')">'+tx(j)+'</button>').join('')+'</div><p class="meta">Each revision is a candidate. For instance, a phrase such as “this position” can remove a link without explaining the position well.</p>')
}
