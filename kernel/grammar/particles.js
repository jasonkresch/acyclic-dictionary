// Optional physics notes indexed by the sense's WordNet synset.
// These annotations are independent of the recorded study order and its scores.
const FP={notes:new Map,primary:[],speed:0.6};
function fieldInit(){
 pRegister('fields','Particle physics','Field equations','Spacetime symmetry classifies possible one-particle states. The field equations also specify how matter responds to electromagnetic and strong fields.','');
 const add=(key,symbol,kind,charge,gen,flavor,comment)=>{
   const i=byLabel.get(key+'_s1');
   if(i===undefined)throw Error('Unknown physics sense '+key);
   const t={key,symbol,kind,charge,gen,flavor,comment,i};FP.primary.push(t);
   for(const j of synonyms.get(D[i].g)){
     if(FP.notes.has(j))throw Error('Overlapping physics notes');
     FP.notes.set(j,t);onList(P.users,'fields',j)
   }
 };
 add('electron','e⁻','lepton','−1',1,'e','The lightest charged lepton. Its Dirac field couples to the electromagnetic potential. Its color representation is trivial.');
 add('positron','e⁺','lepton','+1',1,'e','The antiparticle of the electron. The equation uses the charge-conjugate field, with the same mass and opposite electromagnetic coupling.');
 add('muon','μ⁻','lepton','−1',2,'μ','Another negatively charged lepton. Its larger mass distinguishes it from the electron. Weak decay is outside this equation.');
 add('quark','q','quark','+⅔ or −⅓','1–3','f','Six flavors of spinor fields carry the fundamental color representation. Choose a flavor to specialize the coupling.');
 for(const [j,k] of ['up','down','charm','strange','top','bottom'].entries()){
   const comment=(j<2?'The old “607 times” estimate is unsuitable as a current quark mass. ':k==='top'?'The top quark has been observed despite the historical wording of the gloss. ':'')+
   'Use a specified mass definition. A running mass also needs a scheme and scale. The electromagnetic and strong terms shown here omit weak interactions.';
   add(k+'_quark','udcstb'[j],'quark',j%2?'−⅓':'+⅔',1+(j>>1),'udcstb'[j],comment)
 }
 add('antiquark','q̄','anti','−⅔ or +⅓','1–3','f','Charge conjugation reverses electric charge and replaces the fundamental color representation by its complex conjugate.');
 add('photon','γ','em','0',null,'','A massless electromagnetic excitation with helicities +1 and −1. This is the source-free Maxwell equation in vacuum.');
 add('gluon','g','strong','0',null,'','The eight gluon fields form the adjoint color representation. The nonlinear field strength allows gluons to interact with each other. The equation shown is the source-free case.');
 add('quantum_electrodynamics','QED','qed',null,null,'','A charged Dirac field couples to the electromagnetic potential. This Lagrangian shows one species and the photon field.');
 add('quantum_chromodynamics','QCD','qcd',null,null,'','The gluon field strength and quark kinetic terms together describe the strong sector. Here D includes the color connection alone.');
}
const fxG='G<sup>a</sup><sub>μν</sub> = ∂<sub>μ</sub>B<sup>a</sup><sub>ν</sub> − ∂<sub>ν</sub>B<sup>a</sup><sub>μ</sub> + g<sub>s</sub> f<sup>abc</sup> B<sup>b</sup><sub>μ</sub>B<sup>c</sup><sub>ν</sub>';
const fxF='F<sub>μν</sub> = ∂<sub>μ</sub>A<sub>ν</sub> − ∂<sub>ν</sub>A<sub>μ</sub>';
function fieldEquation(t){
 const op='iγ<sup>μ</sup>D<sub>μ</sub>',m='m<sub>'+t.flavor+'</sub>',psi='ψ<sub>'+t.flavor+'</sub>'+(['positron','antiquark'].includes(t.key)?'<sup>c</sup>':'');
 if(t.kind==='em')return [fxF,'∂<sub>μ</sub>F<sup>μν</sup> = 0'];
 if(t.kind==='strong')return [fxG,'(D<sub>μ</sub> G<sup>μν</sup>)<sup>a</sup> = 0'];
 if(t.kind==='qed')return ['ℒ = −¼ F<sub>μν</sub>F<sup>μν</sup> + ψ̄ ('+op+' − m) ψ','D<sub>μ</sub> = ∂<sub>μ</sub> + i e Q A<sub>μ</sub>',fxF];
 if(t.kind==='qcd')return ['ℒ = −¼ G<sup>a</sup><sub>μν</sub>G<sup>a μν</sup> + ∑<sub>f</sub> ψ̄<sub>f</sub> ('+op+' − m<sub>f</sub>) ψ<sub>f</sub>','D<sub>μ</sub> = ∂<sub>μ</sub> − i g<sub>s</sub> T<sup>a</sup> B<sup>a</sup><sub>μ</sub>',fxG];
 const em=({'−1':'− i e','+1':'+ i e','+⅔':'+ ⅔ i e','−⅓':'− ⅓ i e'})[t.charge]||'+ i e Q';
 const strong=t.kind==='lepton'?'':' − i g<sub>s</sub> '+(t.kind==='anti'?'T̄':'T')+'<sup>a</sup> B<sup>a</sup><sub>μ</sub>';
 return ['('+op+' − '+m+') '+psi+' = 0','D<sub>μ</sub> = ∂<sub>μ</sub> '+em+' A<sub>μ</sub>'+strong]
}
function fieldText(t){
 const fermion=Boolean(t.gen),color=t.kind==='anti'?'3̄':t.kind==='quark'?'3':t.kind==='strong'?'8':'1';
 const tags=t.charge===null?[]:[fermion?'Spin ½':'Spin 1','Q = '+t.charge,'Color '+color,...(fermion?['Generation '+t.gen]:[])];
 return `<div class="fxCard"><div class="fxTags"><strong>${t.symbol}</strong>${tags.map(h=>`<span>${h}</span>`).join('')}</div>
 <div class="fxMath">${fieldEquation(t).join('<br>')}</div><p>${esc(t.comment)}</p></div>`
}
function fieldCaveat(t){
 const quark=['quark','anti','strong','qcd'].includes(t.kind);
 return `<p>${quark?'Colored quarks and gluons do not occur as isolated asymptotic particles. Treat these as field labels. A color triplet has three components. The antitriplet uses T̄ᵃ = −(Tᵃ)*.':'Spacetime symmetry constrains the state. Electric charge and the choice of interactions require additional information.'}</p>
 <p>We use ℏ = c = 1 and the metric (+, −, −, −). The displayed theory covers electromagnetism and/or the strong interaction. It omits the weak sector, gravity and the choice of state. The model supplies the masses and couplings.</p>`
}
function fieldNote(i){
 const t=FP.notes.get(i);
 if(!t||mode===2)return '';
 return `<section class="fxNote"><div class="gLine"><b>Particle physics</b> ${pLink('fields','Compare fields and observers ↗')}</div>
 ${fieldText(t)}<details><summary>Interpretation, notation and limits</summary>${fieldCaveat(t)}${fieldKey()}</details></section>`
}
function fieldKey(){
 return `<dl class="fxKey">
 <dt>ψ<sub>f</sub>, m<sub>f</sub></dt><dd>Dirac spinor field of species f and its mass parameter. A superscript c denotes charge conjugation.</dd>
 <dt>γ<sup>μ</sup></dt><dd>Dirac matrices obeying γ<sup>μ</sup>γ<sup>ν</sup> + γ<sup>ν</sup>γ<sup>μ</sup> = 2η<sup>μν</sup>I, where η is the metric.</dd>
 <dt>D<sub>μ</sub></dt><dd>Covariant derivative. Remove the gauge potentials and it becomes the ordinary partial derivative ∂<sub>μ</sub>.</dd>
 <dt>Q, e, A<sub>μ</sub></dt><dd>Signed charge in units of the positive elementary charge, the elementary charge itself and the electromagnetic potential. F is its field strength.</dd>
 <dt>g<sub>s</sub>, T<sup>a</sup>, B<sup>a</sup><sub>μ</sub></dt><dd>Strong coupling, color generators and eight gluon potentials. G is the color field strength. The constants f<sup>abc</sup> specify the generator commutators. In the gluon equation D acts in the adjoint representation.</dd>
 <dt>ℒ, ψ̄</dt><dd>Lagrangian density and Dirac adjoint ψ†γ⁰. Repeated spacetime and color indices are summed. We use opposite written signs for the electromagnetic and color connections, consistently with the displayed field strengths.</dd></dl>`
}
function fieldPage(){
 const start=FP.notes.get(cur)||FP.primary[0];FP.selected=start;
 document.title='Particles and invariants · Acyclic Dictionary';
 $('page').innerHTML=`<article class="panel pPage">${pBar()}<div class="pHeading">
 <div><div class="caption">Physical model</div><h1 class="long">Particle physics</h1></div>
 <div><p class="pLead">${esc(pExtra('fields').description)}</p><div class="pShortcuts"><button class="kText" onclick="fxJump('fxSym')">Poincaré symmetry ↓</button><button class="kText" onclick="fxJump('fxLab')">Two observers ↓</button>${pLink('math','∑ Kernel')}</div></div></div>
 <section class="gSection"><div class="fxPick" id="fxPick">${FP.primary.map((t,n)=>`<button aria-pressed="${t===start}" onclick="fxChoose(${n},this)">${esc(D[t.i].n)}</button>`).join('')}</div>
 <div id="fxSelected" aria-live="polite">${fxSelected(start)}</div>
 <p class="meta">These equations supplement the historical glosses. The tree lists the senses with a field note. Selecting another example changes the card above.</p></section>
 ${mapShell()}<section class="pEssays">
 <h2 id="fxSym">Which properties survive a change of frame?</h2>
 <p>In flat spacetime the Poincaré group combines translations with Lorentz transformations. For a massive, positive-energy one-particle state, an irreducible unitary representation of the covering group of the connected Poincaré group fixes two invariant labels, mass m and spin s.</p>
 <div class="fxMath">P<sub>μ</sub>P<sup>μ</sup> = m² &nbsp; · &nbsp; W<sub>μ</sub>W<sup>μ</sup> = −m²s(s + 1)</div>
 <p>P is four-momentum. The Pauli–Lubanski vector W combines P with the generators of Lorentz transformations. For spin ½ the second eigenvalue is −3m²/4. A Dirac spinor describes how the field components transform. The one-particle representation acts on the space of states.</p>
 <p>An electron and a positron have identical mass and spin. They have opposite electric charges. Spacetime symmetry alone leaves this difference open. Quark fields carry a further internal symmetry, SU(3) color. The massive one-particle example below assumes a free particle and does not treat quarks as isolated objects.</p>
 <div class="fxLab" id="fxLab"><div class="caption">Intersubjectivity · a shared test</div><h2>Two observers, one particle</h2>
 <p>Observer A measures a particle moving at 0.60 c. Change observer B’s velocity along the same line. Both observers use the same units, with the particle’s rest mass set to 1.</p>
 <label for="fxSpeed">B’s velocity relative to A &nbsp; <output id="fxSpeedVal">0.60 c</output></label>
 <input id="fxSpeed" type="range" min="-95" max="95" value="${Math.round(FP.speed*100)}" step="1" oninput="fxUpdate(this.value/100)">
 <div class="gLine"><button class="tool" onclick="fxUpdate(0)">Same frame</button><button class="tool" onclick="fxUpdate(.6)">Ride with the particle</button><button class="tool" onclick="fxUpdate(-.6)">Move opposite</button></div>
 <div id="fxRead" aria-live="polite">${fxTable(FP.speed)}</div>
 <div class="fxMath">E′ = γ(E − βp) &nbsp; · &nbsp; p′ = γ(p − βE) &nbsp; · &nbsp; γ = 1/√(1 − β²)</div>
 <p>β is B’s velocity in units of c. Here γ is the Lorentz factor. The observers can predict each other’s reports and recover the same mass. Simple agreement could arise from a shared error. Testing the transformation gives them a stronger check.</p>
 ${pLink('length','Compare with observers using different rulers ↗')}</div>
 <h2>Where the equations come from</h2>
 <p>These source links open online. All examples run offline.</p><ul>
 <li><a href="https://www.math.columbia.edu/~woit/QM/qmbook.pdf#page=461">Peter Woit · The Poincaré group and its representations</a></li>
 <li><a href="https://www.damtp.cam.ac.uk/user/tong/qft/qfthtml/S4.html">David Tong · The Dirac equation</a> and <a href="https://www.damtp.cam.ac.uk/user/tong/qft/qfthtml/S6.html">quantum electrodynamics</a></li>
 <li><a href="https://pdg.lbl.gov/2024/reviews/rpp2024-rev-qcd.pdf">Particle Data Group · Quantum chromodynamics</a> and <a href="https://pdg.lbl.gov/2025/reviews/rpp2025-rev-quark-masses.pdf">quark masses</a></li>
 <li><a href="https://home.cern/science/physics/standard-model/">CERN · The Standard Model</a></li></ul></section></article>`;
 initGraph();fxUpdate(FP.speed)
}
function fxJump(id){$(id).scrollIntoView({behavior:'smooth',block:'start'})}
function fxSelected(t){
 return `<div class="gLine"><b>${esc(D[t.i].n)}</b>${pLink(t.i,D[t.i].l+' ↗')}</div>
 ${fieldText(t)}<details><summary>Read the symbols and assumptions</summary>${fieldCaveat(t)}${fieldKey()}</details>`
}
function fxChoose(n,el){
 FP.selected=FP.primary[n];
 for(const b of qa('#fxPick button'))b.setAttribute('aria-pressed',b===el);
 $('fxSelected').innerHTML=fxSelected(FP.selected)
}
function fxBoost(b){
 const y=1/Math.sqrt(1-b*b);
 const e=y*(1.25-b*.75),p=y*(.75-b*1.25);
 return [e,p,e*e-p*p]
}
function fxTable(b){
 const rows=[fxBoost(0),fxBoost(b)];
 return `<table class="tbl"><thead><tr><th>Observer</th><th>Energy E</th><th>Momentum p</th><th>E² − p²</th></tr></thead><tbody>${rows.map(([e,p,m],i)=>`<tr><td>${i?'B':'A'}</td><td>${e.toFixed(3)}</td><td>${p.toFixed(3)}</td><td>${m.toFixed(3)}</td></tr>`).join('')}</tbody></table>`
}
function fxUpdate(b){
 FP.speed=b;$('fxSpeed').value=Math.round(100*b);$('fxSpeedVal').textContent=b.toFixed(2)+' c';$('fxRead').innerHTML=fxTable(b)
}
