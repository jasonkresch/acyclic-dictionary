// Small explanation graphs, separate from the lexical graph.
function pExamples(){
 const add=pRegister;
 add('bit','Bit','Formal input','Choose two distinguishable states. The labels 0 and 1 are conventional. The following circuits also assume we can copy a signal and connect an output to an input.','B = {0, 1}');
 add('nand','NAND','Gate','The result is 0 exactly when both inputs are 1. Read ↑ as NAND. This four-row relation and the wiring rules suffice for the finite circuits here.','a ↑ b = ¬(a ∧ b)',['bit']);
 add('not','NOT','Gate','Connect the same input to both pins.','¬a = a ↑ a',['nand']);
 add('and','AND','Gate','Invert the output of a NAND gate. The result is 1 when both inputs are 1.','a ∧ b = ¬(a ↑ b)',['nand','not']);
 add('or','OR','Gate','Invert both inputs before applying NAND. The result is 1 when either input is 1.','a ∨ b = (¬a) ↑ (¬b)',['nand','not']);
 add('xor','XOR','Gate','The inputs differ. Four NAND gates suffice if we reuse the first output, t.','t = a ↑ b   ·   a ⊕ b = (a ↑ t) ↑ (b ↑ t)',['nand']);
 add('half','Half adder','Circuit','Adding two bits produces a sum bit and a carry bit. The carry has twice the weight of the sum.','s = a ⊕ b   ·   c = a ∧ b   ·   a + b = 2c + s',['xor','and']);
 add('full','Full adder','Circuit','Use one half adder on a and b, another on its sum and the carry-in k. The two carry outputs feed an OR gate. Connect the result to the next position to add longer strings.','(u, v) = H(a, b)   ·   (s, w) = H(u, k)   ·   c = v ∨ w',['half','or']);
 // The actual WordNet entries below are cross-references, never extra edges.
 const sense=k=>{const i=byLabel.get(k);if(i===undefined)throw Error('Missing example');return i};
 add('experience','Sensation','Experience','Begin with how something feels or appears to this observer. No stimulus, detector, brain or account of its cause is presupposed here.','',[],sense('sensation_s1'));
 add('compare','Recognition','Assumption','Grant a capacity to compare present impressions with remembered ones. This step carries a substantive assumption about retention and recognition.','');
 add('coincide','Alignment','Judgment','Two marks appear to meet. Record a yes or a no. The record encodes the judgment while leaving open what the appearance is like.','meet(a, b) ∈ {0, 1}',['experience','compare']);
 add('standard','Repeatable unit','Assumption','Suppose a reference interval stays stable as we move it. Overlap its endpoints with previous marks to test this assumption. Disagreement across trials is informative.','r₁ ≈ r₂ ≈ …',['coincide']);
 add('count','Counting','Structure','Assume finite sequences and the ability to append a mark and count it. This explicitly supplies mathematical structure.','n ↦ n + 1');
 add('span','Endpoint count','Observation','Lay the reference end to end along a straight span. Count complete placements between the chosen endpoints. This illustration uses exact fits.','N(X) = n',['standard','count']);
 add('length','Length ratio','Estimate','Compare two spans with the same reference. Observers can use different units and agree on the ratio. The estimate applies to the selected axis of each span.','L(X) / L(Y) ≈ N(X) / N(Y)   ·   N(Y) > 0',['span'],sense('length_s1'));
 add('shared','Shared ratio','Cross-check','Compare the ratios that two observers report. This requires a way to match the two spans across observers and exchange records. Agreement alone cannot rule out a shared bias.','N₁(X) N₂(Y) = N₂(X) N₁(Y)',['length']);
 add('warm','Felt warmth','Judgment','Rank two occasions by how warm they feel. Different skin conditions can give different rankings for the same objects.','A feels warmer than B',['experience','compare']);
 add('fixed','Calibration','Assumption','Assume a repeatable instrument, two fixed points, equilibrium with the sample and a linear response over the interval of interest. A reading can then be compared across occasions.','s₀ ≠ s₁',['coincide']);
 add('temperature','Temperature reading','Estimate','Interpolate an instrument reading s between two calibrated readings. The calibration supplies a scale. Felt warmth alone leaves this scale undetermined.','T = T₀ + (T₁ − T₀)(s − s₀)/(s₁ − s₀)',['fixed','count'],sense('temperature_s1'));
 add('contrast','Warmth and temperature','Cross-check','Touch two materials in the same room. They may feel different despite equal instrument readings. Keep the personal ranking and the instrument scale separate.','T(A) = T(B) is compatible with unequal felt warmth',['warm','temperature']);
}
function pGate(a,b,k){
 const nand=(x,y)=>1-x*y,neg=x=>nand(x,x),both=(x,y)=>neg(nand(x,y)),either=(x,y)=>nand(neg(x),neg(y));
 const xor=(x,y)=>{const t=nand(x,y);return nand(nand(x,t),nand(y,t))};
 const h=(x,y)=>[xor(x,y),both(x,y)], [u,v]=h(a,b), [s,w]=h(u,k);
 return {nand:nand(a,b),not:neg(a),and:v,or:either(a,b),xor:u,half:[u,v],full:[s,either(v,w)]}
}
function pTable(){
 const gate=pRoot(),full=gate==='full',pair=full||gate==='half',single=gate==='not';
 const [a,b,k]=P.bits;
 const head=['a',...(single?[]:['b']),...(full?['k']:[]),...(pair?['Sum','Carry']:[gate==='bit'?'NAND':pTitle(gate)])];
 const rows=[];
 for(let i=0;i<2;i++)for(let j=0;j<(single?1:2);j++)for(let l=0;l<(full?2:1);l++){
   const v=pGate(i,j,l)[gate==='bit'?'nand':gate];
   const cells=[i,...(single?[]:[j]),...(full?[l]:[]),...[v].flat()];
   const on=a===i&&(single||b===j)&&(!full||k===l);
   rows.push(`<tr class="${on?'hit':''}">${cells.map(x=>'<td>'+x+'</td>').join('')}</tr>`)
 }
 return `<div class="pTruth"><div><div class="caption">Try the inputs</div>${P.bits.slice(0,single?1:full?3:2).map((n,i)=>`<button aria-label="Toggle ${head[i]}" aria-pressed="${!!n}" onclick="pToggle(${i})">${head[i]} = ${n}</button>`).join('')}
 ${pair?`<p>${a} + ${b}${full?' + '+k:''} = ${a+b+(full?k:0)} &nbsp;·&nbsp; ${pGate(a,b,k)[gate].slice().reverse().join('')}₂</p>`:''}</div>
 <table aria-label="Truth table"><thead><tr>${head.map(c=>'<th>'+c+'</th>').join('')}</tr></thead><tbody>${rows.join('')}</tbody></table></div>`
}
function pToggle(i){
 P.bits[i]^=1;
 $('pBits').innerHTML=pTable();
 $('pBits').querySelectorAll('button')[i].focus({preventScroll:true})
}
const pBoolean=x=>['bit','nand','not','and','or','xor','half','full'].includes(x);
function pModuleGrid(){
 return `<div class="pModules">${K.modules.map(m=>`<button onclick="pOpen('part-${m.id}')">
 <span><b>${esc(m.name)}</b><small>${pOutput('part-'+m.id).length} entries ↗</small></span>
 <div class="kMath">${esc(m.operators)}</div><p>${esc(m.description)}</p></button>`).join('')}</div>`
}
function pExtraBody(x){
 if(x==='math')return `${pOverview()}<h2>Notation by module</h2><p>Choose a module to see its definition and the entries tagged with it. ${A.route.first} entries specify modules. The other ${R.active.size} use a general mathematics tag. Counts overlap.</p>
 ${pModuleGrid()}<p>Explore ${pLink('nand','the NAND construction')} for finite Boolean operations or <button class="kText" onclick="closeModal();switchPage('kernel')">Kernel I</button> to vary the modules in the original study.</p>`;
 if(x.startsWith('part-'))return `${pSymbols(x.slice(5))}<p>This is a filtered view of the ${pLink('math','mathematical kernel')}. The list covers explicit module tags only. Additional formulas may use this notation without an individual tag.</p>
 ${x==='part-logic'?`<p>${pLink('nand','Build the finite Boolean operations from NAND ↗')} Quantifiers also need a domain and an interpretation.</p>`:''}`;
 if(pBoolean(x))return `<h2>From gates to addition</h2>
 <div class="pShortcuts">${['bit','nand','not','and','or','xor','half','full'].map(j=>pLink(j)).join('')}</div>
 <p>The gates can express every Boolean function of finitely many bits. To run general programs we also need an encoding, a rule for advancing the computation and memory that can grow without a fixed bound. This example covers the finite Boolean part of ${pLink('part-logic','logic')}. It makes no claim about reducing real numbers or experiences to bits.</p>`;
 return `<h2>What can two observers agree on?</h2><p>Suppose each counts placements of a unit along X and Y. The second observer starts with a unit half as long. Vary the counts and see which changes preserve agreement.</p>
 <div class="pMeasure">${[6,4,12,8].map((v,i)=>`<label>Observer ${1+(i>>1)} · ${i%2?'Y':'X'} <input id="pVal${i}" type="number" min="1" max="1000" value="${v}" oninput="pRatio()"></label>`).join('')}</div>
 <output id="pRatio" aria-live="polite">6 / 4 = 12 / 8 · Both observers get 1.5</output>
 <p>This is a proposed route to evidence. Stable references, memory, comparison and communication are assumptions. The example leaves the causes of sensation open. It contributes no edges to the studies.</p>
 <div class="pShortcuts">${['experience','length','shared','warm','temperature','contrast'].map(j=>pLink(j)).join('')}</div>`
}
function pRatio(){
 const ns=[0,1,2,3].map(i=>Number($('pVal'+i).value)),[a,b,c,d]=ns;
 $('pRatio').textContent=ns.every(x=>Number.isInteger(x)&&x>0&&x<=1000)?
 `${a} / ${b} ${a*d===b*c?'=':'≠'} ${c} / ${d} · ${a*d===b*c?'Ratios agree':'Ratios differ'}`:'Choose whole numbers from 1 to 1,000.'
}

function pSymbols(id){
 const symbols={
 identity:[['x = y','x and y denote the same value.'],['x ≠ y','The values differ.']],
 logic:[['¬p','p is false.'],['p ∧ q','Both are true.'],['p ∨ q','At least one is true.'],['p ⇒ q','If p holds, q holds.'],['p ⇔ q','p and q agree in truth value.'],['∀x','For every x in the domain.'],['∃x','For some x in the domain.'],['∃!x','For exactly one x.']],
 predicates:[['P(x)','Test whether x has property P.'],['⟨x ⊢ P⟩','The clause whose subject is x and predicate is P.']],
 sets:[['x ∈ A','x belongs to A.'],['A ⊆ B','Every element of A belongs to B.'],['A ∪ B','Elements in either set, including both.'],['A ∩ B','Elements common to both.'],['A ∖ B','Elements of A outside B.'],['#A','Number of distinct members.'],['{x ∈ D ∣ P(x)}','Members of D that pass test P.']],
 relations:[['⟨x, y⟩','An ordered pair.'],['R(x,y)','x stands in relation R to y.'],['f(x)','Value assigned by f to x.'],['A × B','Pairs drawn in order from A and B.'],['R⁺','Reachability by one or more R steps.']],
 arithmetic:[['ℤ · ℚ · ℝ','Integers, rational numbers and real numbers.'],['+  −  ·  /','Addition, subtraction, multiplication and division by a nonzero number.'],['x ^ y','x raised to power y where defined.'],['|x|','Absolute value.'],['⌊x⌋','Greatest integer at most x.']],
 order:[['x < y','x precedes y.'],['x ≤ y','x precedes or equals y.'],['x > y','y precedes x.'],['x ≥ y','y precedes or equals x.']],
 analysis:[['lim','Value approached as the argument tends to a specified point.'],['log₁₀ x','Exponent giving x as a power of ten.'],['inf S','Greatest lower bound of S.'],['sup S','Least upper bound of S.']],
 geometry:[['E · E²','Euclidean space and its two-dimensional case.'],['⟨u,v⟩','Inner product of vectors u and v.'],['d(x,y)','Distance between x and y.'],['∥v∥','Length of vector v.'],['∂S','Boundary of S.']]
 };
 return `<h2>Read the symbols</h2><div class="pSymbols">${symbols[id].map(([k,t])=>`<div class="pStep"><b class="kMath">${esc(k)}</b> <span>${esc(t)}</span></div>`).join('')}</div>`
}
