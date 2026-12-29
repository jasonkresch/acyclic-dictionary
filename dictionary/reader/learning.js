function compare(){
 const sets=pair.map(i=>new Set(bases(i)));
 const shared=[...sets[0]].filter(j=>sets[1].has(j)),left=[...sets[0]].filter(j=>!sets[1].has(j)),right=[...sets[1]].filter(j=>!sets[0].has(j));
 cmpSet=[left,shared,right];const total=left.length+right.length+shared.length;
 const cards=pair.map((i,k)=>'<section class="panel"><div class="find" id="choose'+k+'"></div><h2>'+tx(i)+'</h2><div class="flow">'+(mode===2?'':'<span class="mono">'+code(i)+'</span><span class="part">'+esc(pos(i))+'</span>')+(D[i].s?'<span class="pill flag">Starting sense</span>':'')+'</div><div class="definition '+(mode?'labelled':'')+'">'+prose(i)+'</div><div class="meta">'+fmt(related(i).all.length)+' prerequisites · '+fmt(sets[k].size)+' starts · depth '+D[i].h+'</div><div class="pm"><button class="textAction" onclick="go('+i+')">'+icon('book')+'Open sense</button></div></section>').join('');
 const groups=['Only in the first','Shared starting senses','Only in the second'];
 const pct=n=>total?n/total*100:0;
 $('page').innerHTML='<div class="sectionIntro"><h2>Compare senses</h2><p>Which starting senses would you need to know to read both definitions?</p></div><div class="twins">'+cards+'</div><section class="panel" style="margin-top:20px"><div class="align"><h2>'+fmt(shared.length)+' shared out of '+fmt(total)+' distinct starts</h2><strong>'+pct(shared.length).toFixed(1)+'% overlap</strong></div><div class="bar">'+cmpSet.map(a=>'<span style="width:'+pct(a.length)+'%"></span>').join('')+'</div><div class="align meta"><span>'+fmt(left.length)+' first only</span><span>'+fmt(shared.length)+' shared</span><span>'+fmt(right.length)+' second only</span></div>'+(!D[pair[0]].ok||!D[pair[1]].ok?'<div class="note">Some words are unresolved. The comparison covers linked senses only.</div>':'')+[1,0,2].map(k=>'<div class="subblock"><h3>'+groups[k]+'</h3><div class="chips">'+(cmpSet[k].length?cmpSet[k].slice(0,12).map(chip).join(''):'<small>None</small>')+(cmpSet[k].length>12?'<button class="chip" onclick="showList(\''+groups[k]+'\',cmpSet['+k+'])">View all '+fmt(cmpSet[k].length)+'</button>':'')+'</div></div>').join('')+'</section>';
 searchInit('choose0',0);searchInit('choose1',1)
}
let stepOf=[],unlocks=[],counts=[],played=0;
function learningIndex(){
 if(stepOf.length)return;
 for(let [idx,i] of study.entries()){stepOf[i]=idx+1;unlocks[idx+1]=[]}
 for(let i of study){if(!D[i].d.length)continue;const k=Math.max(...D[i].d.map(j=>stepOf[j]));unlocks[k].push(i)}
 let t=D.filter(x=>!x.s&&!x.d.length).length;for(let n=1;n<=D.length;n++){t+=unlocks[n].length;counts[n]=t}
}
function setStep(n){
 index=Math.min(D.length,Math.max(1,Math.trunc(+n)||1));put('progress',index);if(page!=='learn')return;
 const i=study[index-1],r=D[i],unit=unlocks[index];$('rang').value=index;$('num').value=index;$('here').textContent=fmt(index);$('up').disabled=index>=D.length;$('back').disabled=index===1;
 $('progress').style.width=100*index/D.length+'%';$('score').textContent=fmt(counts[index])+' definitions have all their linked prerequisites in the first '+fmt(index)+' senses.';
 $('lesson').innerHTML='<div class="align"><div class="caption">Step '+fmt(index)+'</div><div class="pill '+(r.s?'flag':'')+'">'+(r.s?'Starting sense':'Depth '+r.h)+'</div></div><h2>'+tx(i)+'</h2>'+(mode!==2?'<div class="flow"><span class="part">'+esc(pos(i))+'</span><span class="mono">'+code(i)+'</span></div>':'')+(r.s?'<p class="note">Take this meaning as given. The original gloss is for reference.</p>':'')+'<div class="definition '+(mode?'labelled':'')+'">'+prose(i)+'</div>'+(r.d.length?'<h3>Already introduced</h3><div class="chips">'+r.d.map(j=>'<button class="chip" onclick="setStep('+stepOf[j]+')" data-tip="'+j+'">'+tx(j)+' · '+fmt(stepOf[j])+'</button>').join('')+'</div>':'')+'<div class="pm"><button class="textAction" onclick="go('+i+')">'+icon('tree')+'Explore this sense</button></div><hr><h3>Newly readable at this step · '+fmt(unit.length)+'</h3>'+(unit.length?unit.slice(0,4).map(j=>row(j)).join('')+(unit.length>4?'<button class="link" onclick="showList(\'Newly readable\',unlocks[index])">View all '+fmt(unit.length)+'</button>':''):'<p class="meta">No definition gets its last linked prerequisite in this step.</p>');
 if(index>=D.length)stopPlay()
}
function stopPlay(){clearInterval(played);played=0;if($('play'))$('play').textContent='Play'}
function play(){if(played){stopPlay();return}if(index===D.length)setStep(1);$('play').textContent='Pause';played=setInterval(()=>{if(page==='learn'&&!$('modal').open)setStep(index+1)},1750)}
function learn(){
 learningIndex();$('page').innerHTML='<div class="sectionIntro"><h2>Learn in order</h2><p>Each sense comes after all its linked prerequisites. Move through the vocabulary in order of depth.</p></div><div class="learnGrid"><div class="panel"><div class="caption">Senses introduced</div><div class="bigNumber" id="here"></div><span class="meta">of '+fmt(D.length)+'</span><div class="bar"><span id="progress"></span></div><p id="score"></p><input aria-label="Learning step" id="rang" type="range" min="1" max="'+D.length+'" oninput="setStep(this.value)"><div class="flow"><button id="back" class="btn outline" onclick="setStep(index-1)">Previous</button><button id="play" class="btn" onclick="play()">Play</button><button id="up" class="btn outline" onclick="setStep(index+1)">Next</button></div><div class="flow"><label for="num">Go to step</label><input id="num" class="mini" type="number" min="1" max="'+D.length+'" onchange="setStep(this.value)" onkeydown="if(event.key===\'Enter\')this.blur()"></div><div class="pm"><button class="link" onclick="setStep(1)">First start</button><button class="link" onclick="setStep(seeds.length+1)">First definition</button><button class="link" onclick="setStep(stepOf[cur])">Current entry</button></div><p class="meta">“Readable” counts only the included links. Unresolved words and grammar may still need interpretation.</p></div><article class="panel learning" id="lesson"></article></div>';setStep(index)
}
document.fonts.ready.then(()=>{if(graph)draw()});
boot();
