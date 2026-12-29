function walkCycle(i){
 let path=witnesses[i],parts=[];if(!path)return details(i);
 for(let j=0;j+1<path.length;j++){
 const a=path[j],b=path[j+1],d=def(a),hit=d[2].find(x=>x[2].includes(b)),method=methodNames[hit[3]];
 const gloss=mode===2?esc(summary(a)):esc(d[0].slice(0,hit[0]))+'<mark>'+esc(d[0].slice(hit[0],hit[1]))+'</mark>'+esc(d[0].slice(hit[1]));
 parts.push('<div class="route"><div class="align"><button class="link mono" onclick="go('+a+')">'+code(a)+'</button><small>'+(j===0?'Source link set aside':'Active link')+'</small></div><p>'+gloss+'</p><small>'+esc(method)+' · refers to <button class="link" onclick="go('+b+')">'+code(b)+'</button></small></div>')
 }
 modal('Why the chain stops here','<p>Restoring this one definition would '+(path.length===2?'make the sense depend on itself.':'bring back a cycle of '+(path.length-1)+' links.')+' The path below follows the recorded readings back to <b>'+code(i)+'</b>.</p><p class="meta">This shows why the sense is needed given the other choices. Different readings or a different starting set could change the path.</p>'+parts.join('')+'<div class="pm"><button class="btn outline" onclick="allStarts()">All starting senses</button></div>')
}
function allStarts(){showList('All starting senses',seeds,'This edition assumes '+fmt(seeds.length)+' lexical senses. Open one to see a cycle that would return if its source links were restored.')}
function reviewGaps(){showList('Incomplete entries',D.map((r,j)=>j).filter(j=>!D[j].ok).sort((a,b)=>D[b].u-D[a].u),''+fmt(edition.directGaps)+' senses have unresolved text. Another '+fmt(edition.inherited)+' depend on those gaps.')}
function routeGap(i){const list=[i];while(!D[i].u){i=D[i].d.find(j=>!D[j].ok);if(i===undefined)break;list.push(i)}showList('Path to unresolved text',list,'One route to an unresolved expression. Inspect the last entry for the original wording.')}
function displayTokens(i){
 let grouped=[];
 for(let [a,b,refs,k,g,...binding] of def(i)[2]){
 let prev=grouped.at(-1);
 if(prev&&g&&prev[4]===g&&a>=prev[1]&&!def(i)[0].slice(prev[1],a).trim()&&refs.length===1&&refs[0]===prev[2][0]&&prev[2].length===1){
 prev[1]=b;if(k!==prev[3])prev[3]=6;
 }else grouped.push([a,b,refs,k,g,...binding])
 }
 return grouped
}
