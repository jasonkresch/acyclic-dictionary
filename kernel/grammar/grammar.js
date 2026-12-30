// The archived tag is attached to a span of a particular English gloss.
// A form card is a concordance filter. It assigns no POS or sense to a spelling.
const GR={by:new Map,rows:[],memo:[],all:[],raw:0,records:0,expanded:0,forms:new Set,
 model:[],english:[],cache:new Map,reach:new Uint8Array,englishReach:new Uint8Array};
const gKinds={
 link:['Connectives','Connect propositions or phrases and mark scope. Check coordination, exclusions and whether alternatives can overlap.'],
 amount:['Quantification','Restrict a domain or say how many members satisfy a condition. The relevant domain can be implicit.'],
 article:['Articles','Introduce a discourse referent or help the reader identify a familiar one. A generic reading can behave differently.'],
 reference:['Reference','Refer back to an entity, speaker or situation. Context supplies the assignment.'],
 clause:['Clause links','Connect a modifier to the expression it restricts, or mark the role of a clause inside another one.'],
 verb:['Auxiliaries and copulas','Combine predicates with a subject or mark time, aspect, voice, permission or possibility. Several forms also have lexical uses.'],
 relation:['Relations','Connect participants, locations or events. A single spelling can mark distinct spatial, temporal or abstract relations.'],
 degree:['Comparison and focus','Set a comparison class, standard or focus. A context can be essential even for a short expression.'],
 number:['Number or literal','Check whether this gives a number, count, ratio or date. A year usually requires a calendar. Digits alone cannot determine the role.'],
 notation:['Symbol or fragment','Inspect the original case and context. Symbols, units and affixes may need a domain-specific interpretation.'],
 review:['Review in context','The source assigned a grammar tag. The form may supply lexical content, a name, or part of an idiom. Verify it in the complete gloss.']
};
const gHint=new Map;
for(const [group,s] of Object.entries({
 link:'and or but nor either neither if unless though although whereas because so provided not yet',
 amount:'all every some each any no none both more most many few much less several another other others little',
 article:'a an the',
 reference:"i we you he she it they us him her them oneself yourself myself himself herself ourselves itself themselves their theirs our his its your my mine this that these those something anything nothing someone somebody one’s one's whatever whoever what",
 clause:'who whom whose which when where whether why how whereby wherein whenever',
 verb:'am is be are was were being been have has had do did does can could shall should will would must may might ought',
 relation:'of for in on at to from by into onto with without before after about above under below over through among between around across through throughout although during while beyond outside inside behind beside besides since until underneath within toward towards along upon except against than as like out towards per via beneath up off past near including despite versus',
 degree:'especially even only such rather very almost also more mostly just chiefly approximately generally typically usually often particularly primarily',
 number:'zero one dozen two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty thirty forty fifty sixty seventy eighty ninety hundred thousand million billion trillion'
}))for(const k of s.split(' '))if(!gHint.has(k))gHint.set(k,group);
const gRules={
 'and':['P(x) ∧ Q(x)','For shared predication, require both properties. “John and Lee lifted it” may describe a joint action.'],
 or:['P ∨ Q','Inclusive disjunction permits both. Add ¬(P ∧ Q) only when the context excludes both.'],
 nor:['¬P ∧ ¬Q','In “neither P nor Q,” reject both alternatives.'],
 not:['¬P','Negate the expression inside the scope of the negation.'],
 but:['P ∧ Q','This captures the truth conditions of a simple contrast. It leaves the expectation of contrast implicit.'],
 if:['P ⇒ Q','In a material conditional, exclude P ∧ ¬Q. Causal and counterfactual readings need more.'],
 every:['∀x (A(x) ⇒ B(x))','Every A is B. An empty A makes the implication vacuously true in this model.'],
 each:['∀x (A(x) ⇒ B(x))','Distribute the property over the individuals in a specified domain.'],
 all:['A ⊆ B','All members of A are in B. Collective readings require care.'],
 some:['∃x (A(x) ∧ B(x))','At least one A is B. This permits all of them to be B.'],
 no:['¬∃x (A(x) ∧ B(x))','No A is B. A response or a chemical abbreviation has a different use.'],
 both:['|A| = 2 ∧ A ⊆ B','Assume a relevant pair and require the property of each member.'],
 most:['|A ∩ B| > |A ∖ B|','For finite A, a strict majority of its members are in B.'],
 a:['∃x (A(x) ∧ B(x))','One possible reading of “an A is B” introduces an instance. Generic definitions may express a general rule.'],
 an:['∃x (A(x) ∧ B(x))','Use this for an existential indefinite. Generic or predicative phrases need a different analysis.'],
 the:['ιx A(x)','A possible singular reading selects a unique contextually relevant A. This assumes a domain and uniqueness.'],
 is:['P(x)  or  x = y','Distinguish predication from identity. Auxiliary uses require a separate analysis.'],
 be:['P(x)  or  x = y','A copula can connect a subject to a property or identify two referents.'],
 that:['A(x) ∧ B(x)','For a restrictive relative clause, intersect the two properties. Demonstratives and complement clauses need other treatments.'],
 who:['Person(x) ∧ P(x)','One restrictive reading of “a person who P.” The class of persons still needs interpretation.'],
 which:['A(x) ∧ B(x)','In “an A which is B,” restrict the domain to the intersection.'],
 with:['∃y (B(y) ∧ R(x,y))','Supply the relevant relation R, such as having a part. This leaves R open.'],
 without:['¬∃y (B(y) ∧ R(x,y))','For “x lacks a B,” negate possession or another specified relation. “Without delay” needs its own reading.'],
 in:['x ∈ A  or  region(x) ⊆ region(y)','Set membership and spatial containment give different readings. Neither accounts for “in charge of.”'],
 above:['h(x) > h(y)','A point comparison requires an orientation and a reference frame.'],
 below:['h(x) < h(y)','Compare point heights along the same oriented axis.'],
 before:['end(a) < start(b)','A strict temporal ordering of two disjoint events. Other uses can concern priority or space.'],
 after:['start(a) > end(b)','A strict time reading presupposes ordered instants.'],
 between:['min(a,b) < x < max(a,b)','A strict scalar reading excludes the endpoints. Spatial and social readings need more.'],
 of:['R(x,y)','A placeholder for a relation. Compare a part of a machine, a cup of tea and a portrait of a person.'],
 can:['◇P','A modal reading requires a choice of possible states or actions.'],
 must:['□P','Necessity depends on the alternatives allowed by the context.'],
 one:['1','A numeral reading is possible. A pronoun or substitute for a noun requires context.'],
 two:['2','The cardinal reading counts two items.'],
 ten:['10','Read as a count of ten.'],
 twelve:['12','Read as a count of twelve.'],
 dozen:['12','A dozen groups twelve units.'],
 billion:['10⁹','Under the short-scale convention.'],
 worth:['','In “be worth it,” the evaluation depends on what is gained, its cost and who values it. The copula alone cannot express this.'],
 charge:['','In “in charge of,” responsibility or authority matters. Treat the whole construction as a candidate for review.']
};
function gClass(k){
 if(gHint.has(k))return gHint.get(k);
 if(/^[-+$]?[0-9]|^\.\d/.test(k)||/^(twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety)-/.test(k))return 'number';
 return /[^a-z]|^[a-z]$/.test(k)?'notation':'review'
}
function gRule(f){
 if(gRules[f.key])return gRules[f.key];
 if(/^[0-9]+$/.test(f.key))return [f.key+'₍₁₀₎','A base-ten literal is a candidate for arithmetic. Check for a date, name or identifier before interpreting it as a quantity.'];
 return ['',gKinds[f.kind][1]]
}
function gStatus(i){return P.direct.has(i)?'Formula':D[i].s&&!R.found.has(i)?'Start':'Active'}
function gInit(){
 GR.reach=new Uint8Array(D.length);GR.englishReach=new Uint8Array(D.length);
 for(const i of R.order){
   const c=D[i].c;
   if(!GR.memo[c]){
     const [gloss,,ts]=def(i),batch=new Map;
     for(const [a,b,refs,k] of ts){
       if(k!==3)continue;
       if(refs.length||a>=b||b>gloss.length)throw Error('Unexpected grammar span');
       const lit=gloss.slice(a,b),key=lit.toLowerCase();
       let f=GR.by.get(key);
       if(!f){
         f={key,kind:gClass(key),variants:new Set,raw:0,records:0,expanded:0,all:[],model:0,english:0};
         GR.by.set(key,f);GR.rows.push(f)
       }
       GR.forms.add(lit);GR.raw++;f.raw++;f.variants.add(lit);
       batch.set(f,(batch.get(f)||0)+1)
     }
     GR.memo[c]=[...batch];
     if(batch.size)GR.records++;
     for(const f of batch.keys())f.records++
   }
   const forms=GR.memo[c],live=gStatus(i)==='Active',en=!D[i].s;
   if(forms.length){
     GR.all.push(i);
     if(live)GR.model.push(i);
     if(en)GR.english.push(i);
     for(const [f,count] of forms){
       f.expanded+=count;GR.expanded+=count;f.all.push(i);
       if(live)f.model++;
       if(en)f.english++
     }
   }
   GR.reach[i]=Number(Boolean(live&&forms.length||rDeps(i).some(j=>GR.reach[j])))
 }
 for(const i of aRevised.order)GR.englishReach[i]=Number(Boolean(!D[i].s&&gForms(i).length||D[i].d.some(j=>GR.englishReach[j])));
 GR.rows.sort((a,b)=>b.raw-a.raw||(a.key<b.key?-1:1));
 const desc='Grammar tells a reader how to combine meanings, track referents and recover who did what to whom. A language can use word order, inflection or separate words for these jobs.';
 for(const en of [false,true]){
   const id=en?'grammar-en':'grammar';
   pRegister(id,'Grammar','Reading rules',desc,'');
   GR.rows.forEach((f,k)=>{
     f.n=k;f.label=f.variants.has(f.key)?f.key:[...f.variants][0];
     const key=gId(f,en);
     pRegister(key,f.label,'Tagged form',gKinds[f.kind][0]+' · '+gRule(f)[1],gRule(f)[0]);
     P.extra.get(key).form=f
   })
 }
 GR.zero=GR.model.filter(i=>!rDeps(i).length);
 if(GR.zero.some(i=>!gParses.has(def(i)[0])||def(i)[2].some(t=>t[3]!==3)))throw Error('Unexpected zero-link gloss');
 GR.remaining=P.catalog.get('only').filter(i=>!GR.reach[i]);
 GR.affected=P.catalog.get('only').filter(i=>GR.reach[i]);
}
const gForms=i=>GR.memo[D[i].c]||[];
const gHub=()=>P.english?'grammar-en':'grammar';
const gId=(f,en=P.english)=>(en?'form-en-':'form-')+f.n;
const gIs=x=>typeof x==='string'&&(x==='grammar'||x==='grammar-en'||x.startsWith('form-'));
const gLive=i=>Boolean(gForms(i).length&&(P.english?!D[i].s:gStatus(i)==='Active'));
function gUsers(x){
 const f=pExtra(x).form,en=x==='grammar-en'||x.startsWith('form-en-');
 if(!f)return en?GR.english:GR.model;
 if(!GR.cache.has(x))GR.cache.set(x,f.all.filter(i=>en?!D[i].s:gStatus(i)==='Active'));
 return GR.cache.get(x)
}
function gInline(i,lit){
 const f=GR.by.get(lit.toLowerCase());
 return f?`<button class="gTagged" title="Grammar annotation · ${esc(gKinds[f.kind][0])}" onclick="pOpen('${gId(f)}')">${esc(lit)}</button>`:esc(lit)
}
function gWord(i){
 if(mode===2)return '';
 const tags=gForms(i),own=GR.by.get(D[i].n.toLowerCase());
 if(!tags.length&&!own)return '';
 const active=gLive(i);
 return `<div class="gWord">${tags.length?`<button class="gBadge" onclick="pOpen('${gHub()}')">¶ Grammar</button>
 <span>${active?'In this reading':'Reference gloss only'}</span> ${tags.map(([f,k])=>`<button onclick="pOpen('${gId(f)}')">${esc(f.label)}${k>1?' ×'+k:''}</button>`).join(' ')}`:''}
 ${own?pLink(gId(own),'Tagged uses of this spelling ↗'):''}</div>`
}
function gTSV(){
 const lines=[['folded_form','observed_forms','review_group','tagged_spans','gloss_records','sense_occurrences','sense_labels','active_model_labels','active_English_labels','candidate_only','interpretation']];
 for(const f of GR.rows)lines.push([f.key,[...f.variants].join(' | '),gKinds[f.kind][0],f.raw,f.records,f.expanded,f.all.length,f.model,f.english,...gRule(f)]);
 return lines.map(r=>r.map(v=>String(v).replace(/[\t\n\r]/g,' ')).join('\t')).join('\n')+'\n'
}
function gSave(){
 const a=document.createElement('a'),url=URL.createObjectURL(new Blob([gTSV()],{type:'text/tab-separated-values;charset=utf-8'}));
 a.href=url;a.download='grammar-forms.tsv';a.click();setTimeout(()=>URL.revokeObjectURL(url),2000)
}
function gInputLabel(x){
 const extra=pInputs(x).filter(k=>!pWord(k)).map(k=>k==='math'?'∑':k==='fields'?'Ψ':'¶');
 return [...(pCount(x)?[fmt(pCount(x))]:[]),...extra].join(' + ')
}
