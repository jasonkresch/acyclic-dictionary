// Use the same terminal records and reach order as the full ranking.
function cvInputToggle(c){
 return `<button type="button" id="cvToggle" aria-expanded="${!!c.expanded}" aria-controls="cvInputs" onclick="event.stopPropagation();cvExpand(!CV.expanded)"><span aria-hidden="true">▶</span> ${fmt(c.free)} model &amp; grammar inputs</button>`
}
function cvInputPanel(c){
 const groups=[
  ['Mathematics','These meanings are expressed using mathematical notation alone.',[]],
  ['Physical models and conventions','These formulas also depend on assumptions about the world, measurements or conventions.',[]],
  ['Grammar only','These definitions use only words marked as grammar. The senses themselves can be numbers, names or ordinary words.',[]]
 ];
 for(const [i,reach,direct,kind] of c.record.terms){
  if(!kind)continue;
  const group=groups[kind===2?2:cvContextual.has(i)?1:0];
  group[2].push(`<li id="cvInput-${i}">${cvWord(i)}<span title="${fmt(direct)} direct">${fmt(reach)}</span></li>`)
 }
 return `<tr id="cvInputs" ${c.expanded?'':'hidden'}><td colspan="8">
 <div class="cvInputList"><p><b>${fmt(c.free)} supplied + ${fmt(c.v[0]-c.free)} derived = ${fmt(c.v[0])} covered</b></p>
 <p>These inputs are available before the first English starting sense. The number beside each word counts all other senses that depend on it. Counts overlap.</p>
 ${groups.map(([name,note,items])=>`<section><h3>${name} <span>${items.length}</span></h3><p>${note}</p><ul>${items.join('')}</ul></section>`).join('')}
 <button type="button" onclick="cvExpand(false);$('cvToggle').focus({preventScroll:true})">Collapse inputs</button></div>
 </td></tr>`
}
function cvRowClick(k){
 if(k===0&&CV.free)cvExpand(!CV.expanded);
 else cvMove(k,false)
}
function cvExpand(open){
 if(!CV.free)return;
 CV.expanded=open;
 $('cvInputs').hidden=!open;
 $('cvToggle').setAttribute('aria-expanded',String(open));
 cvMove(0,false);
 $('cvScroll').scrollTop=0
}
function cvFind(value){
 const query=value.trim().replaceAll(' ','_').toLowerCase(),c=CV;
 for(const node of document.querySelectorAll('#cvInputs .cvMatch'))node.classList.remove('cvMatch');
 $('cvFound').textContent='';
 if(!query)return;
 const terms=c.record.terms;
 const match=terms.find(([i])=>cvLabel(i).toLowerCase()===query)||
             terms.find(([i])=>cvName(i).toLowerCase().replaceAll(' ','_')===query)||
             c.rows.find(([i])=>cvLabel(i).toLowerCase().startsWith(query))||
             terms.find(([i])=>cvLabel(i).toLowerCase().startsWith(query));
 if(!match){$('cvFound').textContent='No match';return}
 if(!c.free||!match[3]){cvMove(c.rows.indexOf(match)+1,true);return}
 cvExpand(true);
 $('cvFound').textContent='Rank 0';
 const item=$('cvInput-'+match[0]),box=$('cvScroll');
 item.classList.add('cvMatch');
 if(item.getBoundingClientRect)box.scrollTop+=item.getBoundingClientRect().top-box.getBoundingClientRect().top-box.clientHeight*.4
}
