// Test the built artifact in Node with a small DOM fixture, including its emitted
// handlers. Browser layout and native controls are covered by browser.cjs.
const fs=require('node:fs'),assert=require('node:assert/strict'),path=require('node:path');
const [file,work]=process.argv.slice(2),html=fs.readFileSync(file,'utf8');
const script=html.split('<script>\n').at(-1).split('\nboot();')[0];
const check=JSON.parse(fs.readFileSync(path.join(work,'audit.json')));
const nodes=new Map(),noop=()=>{};
function element(id){
 if(!nodes.has(id))nodes.set(id,{id,setAttribute:noop,remove:noop,addEventListener:noop,click:noop,
  clientWidth:1120,clientHeight:382,querySelector:s=>element(id+s),querySelectorAll:()=>[],style:{},
  classList:{add:noop,remove:noop,toggle:noop,contains:()=>false},value:'',innerHTML:'',textContent:'',
  showModal(){this.open=true},close(){this.open=false},blur:noop,focus:noop,scrollIntoView:noop,
  insertAdjacentHTML(_,s){this.innerHTML+=s}});
 return nodes.get(id)
}
element('dataset').textContent=html.split('id="dataset">')[1].split('</script>')[0];
element('dataset').frozen=element('dataset').textContent;
const doc={body:element('body'),getElementById:element,createElement:()=>element('download'),querySelector:element,addEventListener:noop,querySelectorAll:()=>[],fonts:{ready:Promise.resolve()}};
const win={addEventListener:noop,scrollTo:noop};
async function run(){
 const body='const addEventListener=window.addEventListener;'+script+`
 await boot();
 assert(ready,'Reader failed to initialize');
 const changed=new Set(check.changed);
 if(check.review.combined){
   assert.deepEqual(illustrations,JSON.parse(fs.readFileSync(path.join(work,'illustrations.json'))));
   for(const [k,[text,links,kind]] of Object.entries(illustrations)){
     assert(['Example','Context'].includes(kind));
     let at=0;
     for(const [a,b,j,m] of links){
       assert(a>=at && b>a && b<=text.length && D[j] && Number.isInteger(m),D[k].l);
       at=b
     }
     assert(examplePanel(+k,'').includes('Optional'))
   }
 }
 const plan=JSON.parse(fs.readFileSync(path.join(work,'plan.json')));
 for(const [index,[t,ds,spans]] of Object.entries(plan)){
   const i=Number(index),[text,,ts]=def(i);
   assert.equal(text,t,D[i].l);assert.deepEqual(D[i].d,ds,D[i].l);
   assert.deepEqual(ts.filter(s=>s[2].length),spans.filter(s=>s[2].length),D[i].l);
   for(const s of spans)if(!s[2].length)assert(ts.some(r=>r[0]===s[0]&&r[1]===s[1]&&r[3]===3),D[i].l)
 }
 let misses=0;
 for(const [i,line] of fs.readFileSync(path.join(work,'input.jsonl'),'utf8').trimEnd().split('\\n').entries()){
   const [l,n,p,g,t,d]=JSON.parse(line);
   assert.equal(D[i].l,l);assert.equal(D[i].n,n);assert.equal(D[i].p,p);assert.equal(D[i].g,g);
   if(changed.has(l))continue;
   assert.equal(def(i)[0],t);
   if(d.join()!==D[i].d.join()){if(misses++<5)console.log(l,t,d,D[i].d,def(i)[2])}
 }
 assert.equal(misses,0);
 const id=l=>byLabel.get(l),pageHTML=()=>$('page').innerHTML,world=()=>$('world').innerHTML;
 const enter=l=>{const bar=$('mainFindinput');bar.value=l;bar.oninput();bar.onkeydown({key:'Enter',preventDefault(){}});assert.equal(D[cur].l,l)};
 const directPreview=()=>graph.nodes.filter(n=>n.side===1&&n.depth===1).map(n=>n.x);
 function click(html,re){
   const action=html.match(re)?.[1];assert(action,String(re));
   assert(/^(go|flip|pOpen|level|pListing|walk)[(]/.test(action),action);eval(action)
 }
 assert.equal(D.length,check.senses);assert.equal(D[cur].l,'organism_s1');
 assert(pageHTML().includes('id="graph"'));assert(pageHTML().includes('id="sensePicker"'));
 assert(world().includes('pNode')&&world().includes(' left')&&world().includes(' right'));
 assert(world().includes('alive_s1'));
 for(const width of [1440,390]){
   $('canvas').clientWidth=width-56;render();
   click(pageHTML(),/class="gTagged"[^>]*onclick="(pOpen[^"]+)">a</);
   assert.equal(P.id,gId(GR.by.get('a')));walk(-1);
   assert.equal(D[cur].l,'organism_s1');assert(pageHTML().includes('id="sensePicker"'))
 }
 $('canvas').clientWidth=1120;render();
 click(world(),/onclick="(flip[^"]+)"/);assert(graph.nodes.some(n=>n.depth===2));
 click(pageHTML(),/onclick="(go[(][0-9]+[)])">living</);
 assert.equal(D[cur].l,'alive_s1');
 click(pageHTML(),/onclick="(go[(][0-9]+[)])">having</);
 assert.equal(D[cur].l,'have_s2');
 assert(pageHTML().includes('id="treeRank"'));
 assert.equal(priority,'reach');
 assert(rankMenu('treeRank').includes('value="reach" selected>Widest reach'));
 assert(rankMenu('listRank').includes('value="reach" selected>Widest reach'));
 assert(!D[cur].d.length);
 assert(pageHTML().includes('>sense</button>'));
 assert(pageHTML().includes('Lookup only · Contextual reading'));
 assert(!pageHTML().includes('>have</button> or'));
 for(const l of ['have_s2','organism_s1','water_s1','sensation_s1','electron_s1','sense_s2']){
   const i=id(l);
   const sample=pPreview(i);
   console.log(l, P.reverse[i].length, sample.map(j=>D[j].l).join(', '));
   assert.equal(new Set(sample.map(j=>D[j].g)).size,sample.length);
   assert.equal(new Set(sample.map(j=>D[j].key)).size,sample.length);
   assert(sample.every(j=>D[j].d.includes(i)));
 }
 assert.deepEqual(directPreview(),pPreview(cur));
 for(const key of ['usage','reach','examples','alpha','typical']){
   setPriority(key);assert.equal(priority,key);
   const all=pRanked(cur);
   assert.equal(all.length,P.reverse[cur].length);
   if(key!=='alpha')for(let k=1;k<all.length;k++){
     const score=i=>key==='typical'?D[i].typical*(D[i].lead===cur?1.5:1):D[i][key];
     assert(score(all[k-1])>=score(all[k]));
   }
   assert.deepEqual(directPreview(),pPreview(cur));
 }
 pListing('out');$('pQuery').value='give_s2';pFilter();
 assert.equal(P.found[0],id('give_s2'));assert($('pRows').innerHTML.includes('<mark>have</mark>'));
 setPriority('reach');assert.equal(P.found[0],id('give_s2'));
 assert($('dbody').innerHTML.includes('listRank'));closeModal();setPriority('reach');
 details(cur);assert($('dbody').innerHTML.includes('sense_s2')&&$('dbody').innerHTML.includes('Contextual reading'));closeModal();
 click(pageHTML(),/onclick="(go[(][0-9]+[)])">sense</);
 assert.equal(D[cur].l,'sense_s2');walk(-1);assert.equal(D[cur].l,'have_s2');walk(-1);assert.equal(D[cur].l,'alive_s1');
 enter('concrete_s4');click(pageHTML(),/onclick="(go[(][0-9]+[)])">senses</);assert.equal(D[cur].l,'sense_s3');
 enter('sensible_s4');assert(pageHTML().includes('Uncertain reading'));
 enter('writer_s2');assert(!D[cur].d.includes(id('have_s2')));
 assert(pageHTML().includes('>has</button>')&&pageHTML().includes('Grammar annotation · Auxiliaries and copulas'));
 const cold=def(id('cold_s4'))[2];
 assert(cold.some(([a,b,ds,k])=>a===0&&ds.includes(id('have_s2'))&&k===1));
 assert(cold.some(([a,b,ds,k])=>a===77&&k===3));
 const review=fs.readFileSync(path.join(__dirname,'sense-review.tsv'),'utf8').trimEnd().split('\\n').slice(1);
 for(const line of review){
   const [l,from,to,why]=line.split('\\t'),i=id(l);
   const matches=def(i)[2].filter(([a,b,refs])=>refs.includes(id(to)));
   // The example may have moved but must still link to the reviewed reading.
   const ex=illustrations[i]?.[1]||[];
   for(const [a,b,j,m] of ex)if(j===id(to))matches.push([a,b,[j],1,m]);
   if(from!==to)assert(!ex.some(s=>s[2]===id(from)),l);
   assert(matches.length,l);
   // The revised reading retains the independently checked sense under a new annotation.
   const expected=changed.has(l)&&['literally_s1','alert_s4','alarm_s6'].includes(l)?17:why.startsWith('Uncertain.')?14:12;
   assert(matches.every(s=>s[4]===expected),l);
   if(from!==to)assert(!def(i)[2].some(([a,b,refs])=>refs.includes(id(from))),l);
 }
 for(const [label,word,to] of [['addition_s2','act','act_s2'],['unicellular_s1','consisting','consist_s4'],['attitude_s1','act','act_s7'],['statute_s1','act','act_s1'],['paul_mccartney_s1','rock star','rock_star_s1'],['paul_mccartney_s1','bass','bass_s9'],['potential_s2','electric charge','electric_charge_s1'],['separate_s16','not','not_s1']]){
   enter(label);
   assert(pageHTML().includes('onclick="go('+id(to)+')">'+word+'</button>'),label+' '+word+' '+to)
 }
 for(const width of [1440,390]){
   $('canvas').clientWidth=width-56;
   for(const [label,word] of [['act_s2','to'],['group_s1','of'],['addition_s2','of'],['addition_s2','to'],['manner_s1','how']]){
     enter(label);
     const handler=new RegExp('class="gTagged"[^>]*onclick="(pOpen[^"]+)">'+word+'<');
     click(pageHTML(),handler);
     assert.equal(P.id,gId(GR.by.get(word)));assert(pageHTML().includes('Grammar · tagged form'));
     assert($('gCases').innerHTML.includes('gCase'));walk(-1);
     assert.equal(D[cur].l,label);assert(pageHTML().includes('id="sensePicker"'));
   }
 }
 $('canvas').clientWidth=1120;
 enter('bank_s1');assert(pageHTML().includes('bank_s2'));
 const select=pageHTML().match(/<select id="sensePicker"[^>]+onchange="([^"]+)"/)[1];
 const opt=pageHTML().match(/<option value="([0-9]+)"[^>]*>bank_s2/)[1];
 (function(){eval(select)}).call({value:opt});
 assert.equal(D[cur].l,'bank_s2');assert.equal(graph.nodes[0].x,cur);
 enter('manner_s1');
 click(pageHTML(),/onclick="(go[(][0-9]+[)])">performed</);
 assert.equal(D[cur].l,'perform_s1');
 enter('irrigation_s1');assert(pageHTML().includes('>dry land</button>'));
 enter('sensation_s1');assert(!D[cur].d.length);assert(pageHTML().includes('term lookup'));
 click(pageHTML(),/onclick="(go[(][0-9]+[)])">awareness</);assert.equal(D[cur].l,'awareness_s2');
 if(check.review.combined){
   enter('beer_s1');assert(!D[cur].s && D[cur].d.includes(id('hops_s1')));
   click(pageHTML(),/onclick="(go[(][0-9]+[)])">hops</);assert.equal(D[cur].l,'hops_s1');
   for(const l of ['hops_s1','hop_s2']){
     enter(l);
     assert(!D[cur].d.includes(id('beer_s1')));
     assert(!linked(cur).html.includes('beer'));
     assert(P.reverse[cur].includes(id('beer_s1'))===(l==='hops_s1'));
     assert(pageHTML().includes('Example only') && pageHTML().includes('>beer</button>'));
     assert(!graph.nodes.some(n=>n.side<0 && n.x===id('beer_s1')));
     details(cur);assert($('dbody').innerHTML.includes('Example only'));closeModal();
     click(pageHTML(),/onclick="(go[(][0-9]+[)])">beer</);assert.equal(D[cur].l,'beer_s1')
   }
   enter('aquatic_mammal_s1');
   assert.equal(def(cur)[0],'a mammal adapted to life in water');
   assert.deepEqual(D[cur].d.map(j=>D[j].l),['mammal_s1','adapt_s1','life_s4','water_s1']);
   click(pageHTML(),/onclick="(go[(][0-9]+[)])">whale</);assert.equal(D[cur].l,'whale_s2')
 }
 enter('unpaired_s1');
 assert(!pageHTML().includes('sock_s1'));assert(pageHTML().includes('∖'));
 click(pageHTML(),/onclick="(go[(][0-9]+[)])">pair</);assert.equal(D[cur].l,'pair_s1');
 enter('water_s1');assert(pageHTML().includes('hydrogen_s1'));assert(world().includes('Mathematical kernel'));
 click(world(),/onclick="(pOpen[(]'math'[)])"/);assert.equal(P.id,'math');
 assert(pOutput('math').includes(id('water_s1'))&&!pOutput('math').includes(id('organism_s1')));
 pListing('out');assert($('pRows').innerHTML.includes('pRow'));closeModal();
 for(const m of K.modules)pOpen('part-'+m.id);
 for(const x of ['nand','full','experience','grammar',gId(GR.by.get('the')),'fields'])pOpen(x);
 gProbe();closeModal();licenses();assert($('dbody').innerHTML.includes('Princeton'));closeModal();
 pRoute('#compact-shared~gamete_s1');assert.equal(D[cur].l,'gamete_s1');
 assert.equal(pInputs(cur).includes(id('unpaired_s1')),true);
 const from=cur;level(2);level(3);level(1);
 $('canvas').clientWidth=334;draw();
 for(const n of graph.nodes.filter(n=>n.depth===1))assert(n.cx*graph.z+graph.x>=0&&n.cx*graph.z+graph.x<=334);
 click(world(),/class="pName" onclick="(go[(][0-9]+[)])"/);assert(D[from].d.includes(cur));
 enter('electron_s1');assert(pageHTML().includes('Particle physics'));
 setMode(1);setMode(2);setMode(0);
 coverage();
 for(const [query,target] of [['sensation_s1','sensation_s1'],['have in mind','have_in_mind_s1'],['form_s18','form_s18'],['principle_s1','principle_s1'],['principle_s3','principle_s3'],['have','have_s2']]){
   cvFind(query);const j=CV.rows[CV.k-1][0];assert.equal(D[j].l,target);
   assert($('cvNow').innerHTML.includes(cvWord(j)));assert(cvWord(j).includes('>'+esc(D[j].n)+'</a>'));
 }
 assert.equal(CV.max,check.starts);
 if(check.review.category){
   const n=JSON.parse(fs.readFileSync(path.join(work,'eval.json'))).word_forms;
   assert(pageHTML().includes('href="#view-grammar"')&&pageHTML().includes(fmt(n)+' word forms'));
   assert.equal(GR.rows.filter(gWordForm).length,n);
   assert(gWordForm({key:"one's"})&&gWordForm({key:'non-zero'})&&!gWordForm({key:'10s'}));
   pOpen('grammar');$('gWords').checked=true;gFilter(0);
   assert($('gRows').innerHTML.includes('1–10 of '+fmt(n)+'</small>'));
   $('gRoles').checked=true;gFilter(0);
   const both=GR.rows.filter(f=>gWordForm(f)&&gHasRole(f));
   assert($('gRows').innerHTML.includes('1–10 of '+fmt(both.length)+'</small>'));
   assert(['a','the','to'].every(k=>both.includes(GR.by.get(k))));
   $('gWords').checked=$('gRoles').checked=false;
   console.log({wordForms:n,roleForms:GR.rows.filter(gHasRole).length,wordFormsWithRoles:both.length});
   coverage()
 }
 for(const [k,p] of check.thresholds)assert.equal(CV.v.findIndex((v,j)=>cvRate(j)>=k),p);
 for(const den of ['all','lexical']){
   cvSet('den',den);assert.equal(CV.v.at(-1),D.length);
   for(const [i] of CV.rows){
     const link=cvWord(i);assert(link.includes('href="#'+encodeURIComponent(D[i].l)+'"'));
     assert(link.includes('>'+esc(D[i].n)+'</a>'));assert($('cvBody').innerHTML.includes(link))
   }
   let rank=new Uint32Array(D.length),known=Array(CV.rows.length+1).fill(0);
   CV.rows.forEach(([i,t,d],k)=>{assert.equal(P.reverse[i].length,d);assert(!D[i].d.length);rank[i]=k+1});
   for(const i of R.order){
     for(const j of D[i].d)rank[i]=Math.max(rank[i],rank[j]);known[rank[i]]++
   }
   for(let k=1;k<known.length;k++)known[k]+=known[k-1];assert.deepEqual(known,CV.v)
 }
 cvLink(CV.rows[0][0]);assert.equal(cur,CV.rows[0][0]);
 for(const [key,val] of Object.entries(check.checks)){
   const i=id(key);assert.equal(pReach(i).length,val.downstream);assert.equal(D[i].reach,val.downstream);
   assert.deepEqual(rDeps(i).map(j=>D[j].l),val.inputs)
 }
 if(typeof readerNotes!=='undefined'){
   const packed=s=>s.split('id="dataset">')[1].split('</script>')[0];
   const prior=fs.readFileSync(path.join(work,check.review.category?'source.html':'prior.html'),'utf8');
   if(check.review.category){
     assert.equal(D.length,check.senses);
     for(const [word,label] of [['attack','attack_s5'],['fight','fight_s2'],['anxiety','anxiety_s2'],['orderly','orderly_s4'],['find','find_s4'],['object','object_s1'],['art','art_s2'],['lisp','lisp_s1']]){
       const bar=$('mainFindinput');bar.value=word;bar.oninput();bar.onkeydown({key:'Enter',preventDefault(){}});
       assert.equal(D[cur].l,label);enter(word+'_s1');
     }
     for(const label of ['fear_s1','fright_s1','fearfulness_s1']){
       const i=id(label),links=illustrations[i][1];
       for(const l of ['fight_s6','flee_s1']){
         assert(links.some(row=>row[2]===id(l)));assert(!D[i].d.includes(id(l)))
       }
     }
     for(const [label,optional] of Object.entries({
       head_s1:['face_s1','brain_s1','skull_s1','neck_s1'],
       face_s1:['forehead_s1','chin_s1','ear_s3'],
       hire_s3:['job_s2'],pay_s2:['good_s4','service_s1']
     })){
       const i=id(label),links=illustrations[i][1];
       for(const key of optional){
         assert(links.some(row=>row[2]===id(key))&&!D[i].d.includes(id(key)),label+' context '+key)
       }
     }
     assert(!D[id('use_s8')].d.includes(id('put_to_work_s1')));
     for (const [label,inputs] of Object.entries({
       lisp_s1:['s_s5','z_s2','digraph_s1'],pothook_s1:['s_s5'],
       object_s1:['entity_s1'],object_s3:['grammar_s1'],physical_object_s1:['entity_s1'],
       word_s1:['language_s1'],grammar_s1:['language_s1','word_s1'],form_s1:['word_s1'],
       find_s4:['perceive_s2'],find_s3:['find_s4'],find_s5:['find_s4','search_s6'],
       come_upon_s1:['find_s4','unexpectedly_s1'],chlorophyll_s1:['find_s4'],convict_s3:['find_s13'],
       art_s1:['art_s2'],work_of_art_s1:['art_s1'],art_s2:['creation_s1'],
       body_s1:['organism_s1'],head_s1:['body_s1','sense_organ_s1'],face_s1:['head_s1'],
       body_s5:['body_s1','head_s1','neck_s1','limb_s1'],forehead_s1:['face_s1'],
       hire_s3:['work_s1','agree_s2','pay_s2'],pay_s2:['exchange_s4'],
       employee_s1:['hire_s3','job_s1'],chartered_s1:['hire_s4'],
       chemical_compound_s1:['chemical_bond_s1','chemical_element_s1'],
       bound_s10:['union_s4'],union_s1:['employee_s1'],
       person_s1:['human_being_s1'],person_s4:['entity_s1','have_s2','mind_s1'],
       human_being_s1:['human_s1','person_s4'],human_s4:['human_being_s1'],
       piece_s1:['part_s1'],deem_s1:['form_s17','judgment_s1'],
       print_s8:['put_s3','print_s1'],written_symbol_s1:['symbol_s1','write_s7'],
       printing_s3:['written_symbol_s1'],fear_s1:['emotion_s1','danger_s3'],
       attack_s1:['attack_s5','military_force_s1'],fight_s2:['fight_s6'],
       military_service_s1:['armed_forces_s1'],conscription_s1:['military_service_s3'],
       cognac_s1:['brandy_s1'], armagnac_s1:['brandy_s1'], chianti_s1:['wine_s1','tuscany_s1'],
       gregorian_calendar_s1:['date_s6','solar_calendar_s1'], solar_calendar_s1:['calendar_s1']
     })){
       enter(label);
       for (const target of inputs){
         const j=id(target);
         assert(D[cur].d.includes(j) && D[j].h<D[cur].h,label+' -> '+target);
         assert(displayTokens(cur).some(t=>t[3]===0 && t[2].includes(j)),target+' must be a linked word');
         assert(P.reverse[j].includes(cur))
       }
     }
     enter('person_s4');
     assert.deepEqual(others(cur).map(j=>D[j].l),['person_s1','person_s2','person_s3','person_s4']);
     assert(pageHTML().includes('first-person perspective'));
     assert(!D[cur].d.includes(id('human_s1')));
     assert.equal(D[cur].h,1);
     enter('human_s1');
     assert(D[cur].s && !D[cur].d.length);
     assert(pPreview(cur).includes(id('human_being_s1')));
     assert(displayTokens(cur).some(t=>t[3]===1 && t[2].includes(id('genus_homo_s1'))));
     assert(!D[id('human_s4')].s && !D[id('human_being_s1')].s);
     assert.equal(CR.new.size,3);assert(!('review' in CR));assert(!pExtra('categories'));
     assert.equal(CR.geo.length,202);
     for(const {i,j} of CR.geo)assert(D[i].d.includes(j),D[i].l);
     assert.equal(D.filter(d=>d.s).length,check.starts);
     for(const width of [390,1440]){
       $('canvas').clientWidth=width-56;
       pRoute('#view-countries');assert.equal(P.id,'countries');
       categorySelect('all');categoryMove(20);assert($('categoryResults').innerHTML.includes('21–40'));
       categorySelect('continent_s1');assert($('categoryResults').innerHTML.includes('1–7 of 7'));
       categorySelect('country_s1');assert($('categoryResults').innerHTML.includes('1–20 of 195'));
       enter('sage_s3');assert(!D[cur].s);
       click(pageHTML(),/onclick="(go[(][0-9]+[)])">genus Salvia</i);
       assert.equal(cur,id('genus_salvia_s1'));assert(!D[cur].d.includes(id('sage_s3')));
       assert(pageHTML().includes('Example only') && pageHTML().includes('>sage</button>'));
       pOpen('countries');categorySelect('country_s1');CR.query='France';categoryRows();
       assert($('categoryResults').innerHTML.includes('france_s1'));
       enter('france_s1');assert(D[cur].d.includes(id('europe_s1')));
       click(pageHTML(),/onclick="(go[(][0-9]+[)])">country</);assert.equal(cur,id('country_s1'));
       for(const i of CR.new){enter(D[i].l);assert(pageHTML().includes('Country · '))}
     }
   }else assert.equal(packed(prior)===$('dataset').frozen,true,'Packed graph, primary annotations and coverage must be identical');
   assert.equal(P.direct.size,1101);
   assert.equal(supplements.size,52);
   assert.equal(readingLinks.size,check.review.category?Object.keys(readerNotes.links).length:254);
   let recovered=0,fixed=0,choices=0;
   for(const i of P.direct)assert(formula(i).includes(esc(rRead(i).formula)),D[i].l);
   for(const [i,f] of supplements){
     assert(!rRead(i)&&!P.direct.has(i));
     assert(formula(i).includes(esc(f.formula))&&formula(i).includes(esc(f.note)));
     if(f.source==='kernel-1')recovered++;
     for(const m of f.modules)assert(notationList('part-'+m).includes(i));
   }
   assert.equal(recovered,18);
   for(const [i,ts] of readingLinks){
     const h=linked(i).html;
     assert.equal(h.replace(/<[^>]*>/g,''),esc(def(i)[0]));
     for(const [idx,[a,b,targets,k,m]] of ts.entries()){
       if(m!==16)continue;
       const literal=esc(def(i)[0].slice(a,b));
       if(k===4){
         choices++;assert(h.includes('lookupChoices('+i+','+idx+')">'+literal+'</button>'));
         lookupChoices(i,idx);assert($('dbody').innerHTML.includes(literal.toLowerCase()+'_s1'));closeModal()
       }else{
         fixed++;assert(k===1&&targets.length===1&&!D[i].d.includes(targets[0]));
         assert(h.includes('go('+targets[0]+')">'+literal+'</button>'));
       }
     }
   }
   if(check.review.category){
     const old=JSON.parse(prior.split('const readerNotes=')[1].split(';\\nconst encodedAudit=')[0]);
     const {gregorian_calendar_s1:calendar,...other}=readerNotes.notes;
     assert(calendar.formula.includes('4 ∣ y')&&calendar.formula.includes('100 ∤ y')&&calendar.formula.includes('400 ∣ y'));
     assert.deepEqual({...other,gregorian_calendar_s1:old.notes.gregorian_calendar_s1},old.notes);
     enter('gregorian_calendar_s1');
     assert(pageHTML().includes('1752')&&pageHTML().includes('400 ∣ y'));
     assert(!D[cur].d.includes(id('julian_calendar_s1')));
     enter('leap_year_s1');assert(pageHTML().includes('1900')&&!D[cur].d.includes(id('gregorian_calendar_s1')));
     for(const [key,spans] of Object.entries(old.links))if(!changed.has(key))assert.deepEqual(readerNotes.links[key],spans,key);
     assert.equal(fixed+choices,Object.values(readerNotes.links).flat().length)
   }else{assert.equal(fixed,201);assert.equal(choices,92)}
   for(const width of [1440,390]){
     $('canvas').clientWidth=width-56;
     for(const level of [0,1]){
       setMode(level);enter('whole_s2');assert(pageHTML().includes('∃!w ViewedAs'));
       assert(pageHTML().includes('Dotted underlines'));
       assert(D[id('one_s8')].d.includes(id('separate_s16')));
       assert(D[id('separate_s16')].d.includes(cur));
       details(cur);assert($('dbody').innerHTML.includes('one_s8'));closeModal();
       click(pageHTML(),/onclick="(go[(][0-9]+[)])">one</);
       assert.equal(D[cur].l,'one_s8');
       click(pageHTML(),/onclick="(go[(][0-9]+[)])">1 · the number/);
       assert.equal(D[cur].l,'one_s1');assert(pageHTML().includes('1 ≔ S(0) = {0} = {∅}'));
       enter('1_s1');assert(pageHTML().includes('1 ≔ S(0)'));
       enter('one_s5');assert(!pageHTML().includes('1 ≔ S(0)'));
       enter('two_s1');assert(pageHTML().includes('2 = S(1) = 1 + 1'));
       click(pageHTML(),/onclick="(go[(][0-9]+[)])">one</);assert.equal(D[cur].l,'one_s1');
       enter('number_s1');assert(pageHTML().includes('n = #(A)'));
       enter('not_s1');assert(pageHTML().includes('¬p ≡ p ↑ p')&&pageHTML().includes('¬true = false'));
       click(pageHTML(),/onclick="(pOpen[(]'not'[)])"/);assert.equal(P.id,'not');
       walk(-1);assert.equal(D[cur].l,'not_s1');
       setMode(2);assert(!pageHTML().includes('¬p')&&!pageHTML().includes('Supplementary notation'));
       setMode(0)
     }
   }
   $('canvas').clientWidth=1120;
   pOpen('math');assert(pageHTML().includes('52 supplementary readings'));
   showNotation('math');assert.equal(shown.length,52);closeModal();
   pOpen('part-logic');assert(pageHTML().includes('supplementary readings'));
   showNotation('part-logic');assert(shown.includes(id('not_s1')));closeModal();
   pOpen(gId(GR.by.get('one')));assert(pageHTML().includes('one_s1'));
   console.log({recovered,fixed,choices,formulas:P.direct.size+supplements.size})
 }
 if(typeof MA!=='undefined'){
   assert.equal(MA.words.size,check.starts+31);assert.equal(MA.forms.size,GR.rows.length);
   assert.equal(MA.rows.audit.length,check.starts);
   assert.deepEqual(MA.rows.audit.filter(r=>r.status==='exact').map(r=>r.key).sort(),['number_s1','previous_s1']);
   assert.equal(MA.rows['audit-inputs'].filter(r=>r.status==='exact').length,12);
   assert.equal(MA.forms.get('007').status,'notation');
   assert.equal(MA.forms.get('9/11').status,'notation');
   assert.equal(MA.forms.get('of').review[0],'mixed');
   assert.equal(MA.forms.get('not').formula,'¬p');
   assert.equal(MA.forms.get('3/4').formula,'4 · x = 3');
   assert.equal(MA.forms.get('and').review[0],'mixed');
   for(const [i,r] of MA.words){
     assert(!D[i].d.length);assert.equal(r.key,D[i].l);
     assert.equal(r.direct,P.reverse[i].length);assert.equal(r.weight,D[i].reach);
     if(!r.formula){assert.equal(auditFinding(r),'');continue}
     assert(auditFinding(r).includes(esc(r.note)));
     if(r.formula)assert(auditFinding(r).includes(esc(r.formula)))
   }
   for(const f of GR.rows){
     const r=MA.forms.get(f.key);
     assert.equal(r.target,gId(f));assert.equal(r.weight,f.raw);
     assert(auditFinding(r).includes(esc(r.note)));
     if(r.formula)assert(auditFinding(r).includes(esc(r.formula)))
   }
   for(const width of [1440,390]){
     $('canvas').clientWidth=width-56;
     pRoute('#view-audit');assert.equal(P.id,'audit');
     assert.equal(pHash(),'#view-notation');pRoute('#view-notation');assert.equal(P.id,'audit');
     assert(pageHTML().includes('Words and symbols'));assert($('maResults').innerHTML.includes('human ↗'));
     auditFilter('status','exact');assert($('maResults').innerHTML.includes('>previous ↗'));
     auditFilter('query','previous');assert(!$('maResults').innerHTML.includes('>number ↗'));
     click($('maResults').innerHTML,/onclick="(go[(][0-9]+[)])">previous ↗/);
     assert.equal(cur,id('previous_s1'));assert(pageHTML().includes('no intervening element'));
     setMode(2);assert(!pageHTML().includes('class="maNote"'));setMode(0);
     pOpen('audit');auditFilter('query','');auditFilter('status','');auditTurn(24);
     assert($('maResults').innerHTML.includes('25–48'));auditTurn(-24);
     pOpen('grammar');click(pageHTML(),/onclick="(pOpen[(]'audit-grammar'[)])"/);
     auditFilter('query','without');assert($('maResults').innerHTML.includes('without ↗'));auditFilter('query','');
     pOpen(gId(GR.by.get('in')));assert(pageHTML().includes('In context'));
     pOpen('math');click(pageHTML(),/onclick="(pOpen[(]'audit-inputs'[)])"/);
     assert.equal(P.id,'audit-inputs');
     if(check.review.category){
       const expected=JSON.parse(fs.readFileSync(path.join(work,'eval.json')));
       for(const [scenario,values] of Object.entries(expected.summary)){
         MA.scenario=scenario;
         for(const [k,rank] of expected.ranks.entries()){
           MA.rank=rank;auditStress();assert($('maImpact').innerHTML.includes(fmt(values[k])+' of '+fmt(D.length)+' available'))
         }
       }
     }else{
     MA.rank=300;MA.scenario='without_personally_s1';auditStress();
     assert($('maImpact').innerHTML.includes('13,505')&&$('maImpact').innerHTML.includes('6.53%'));
     MA.scenario='top_3_only';auditStress();assert($('maImpact').innerHTML.includes('201,679'));
     MA.scenario='published';auditStress();assert($('maImpact').innerHTML.includes('204,026'));
     }
     for(const scenario of Object.keys(MA.summary)){MA.scenario=scenario;auditStress();assert(!$('maImpact').innerHTML.includes('NaN'))}
   }
   console.log('Audit navigation, all current judgments and all coverage scenarios passed')
 }
 let edges=0,inline=0,withLookups=0;const linkCounts={};
 for(const [i,d] of D.entries()){
   const [text,example,ts]=def(i);
   const {html:h,missing}=linked(i);const refs=new Set(missing);
   if(h.includes('class="term'))withLookups++;
   else assert(h.includes('gTagged')&&GR.zero.includes(i),d.l);
   assert.equal(h.replace(/<[^>]*>/g,''),esc(text));
   for(const match of text.matchAll(/(?<![\\w'-])(?:to|of)(?![\\w'-])/gi)){
     const a=match.index,b=a+2;
     const tag=ts.find(([x,y])=>x<=a&&y>=b);
     assert(tag,d.l+' '+a);
     if(tag[3]===3&&tag[0]===a&&tag[1]===b){
       const form=gId(GR.by.get(match[0].toLowerCase()));
       assert(h.includes("pOpen('"+form+"')\\">"+match[0]+"</button>"),d.l)
     }
   }
   let last=0;
   for(const [a,b,targets,k,source] of ts){
     assert(a>=last,d.l);last=b;
     if(targets.length){
       const counts=linkCounts[source]??={active:0,lookup:0};
       for(const j of targets)counts[d.d.includes(j)?'active':'lookup']++;
     }
     assert(a>=0&&a<b&&b<=text.length);
     for(const j of targets){assert(D[j]);if(!k&&d.d.includes(j))refs.add(j);if(k===1)assert(!d.d.includes(j))}
   }
   assert.equal(refs.size,d.d.length);
   for(const j of d.d){assert(D[j].h<d.h);assert(refs.has(j));edges++}
   inline+=d.d.length-missing.length
 }
 assert.deepEqual(linkCounts,check.sources);assert.equal(edges,check.edges);assert.equal(inline,check.inline_edges);assert.equal(withLookups,check.inline_any);
 return {senses:D.length,edges,inline,withLookups,grammar:GR.zero.length,tree:'ok',navigation:'ok'}
 `;
 const test=new (Object.getPrototypeOf(async()=>{}).constructor)('document','window','location','history','localStorage','URL','setTimeout','assert','check','fs','path','work','__dirname',body);
 console.log(await test(doc,win,{hash:''},{replaceState:noop,pushState:noop},{getItem:()=>null,setItem:noop},URL,fn=>fn(),assert,check,fs,path,work,__dirname))
}
run().catch(e=>{console.error(e);process.exitCode=1});
