// Run the archived reader checks with the new category badges, then independently
// count the original tag spans, reconcile each index and test the demonstrations.
const fs=require('node:fs'),path=require('node:path');
const base=fs.readFileSync(path.join(__dirname,'../paths/reader-test.cjs'),'utf8');
function hook(text,before,after){
 if(text.split(before).length!==2)throw Error('Unexpected harness: '+before);
 return text.replace(before,()=>after)
}
let suite=hook(base,"assert.equal(cur,word('pressure_s1'))","assert.equal(cur,word('electron_s1'))");
suite=hook(suite,"else if(k==='empty')","else if(k==='grammar'||k==='empty')");
suite=hook(suite,"for(const x of P.extra.keys()){","for(const x of P.extra.keys()){if(gIs(x))continue;");
suite=hook(suite,"return {audit,both:",String.raw`
  const unique=new Set(),actual=new Map();
  let raw=0,expanded=0,tagged=0,records=0;
  const active=[],eng=[];
  for(const i of R.order){
    const [s,,ts]=def(i),fresh=!unique.has(D[i].c),keys=new Set;
    unique.add(D[i].c);
    for(const [a,b,refs,method] of ts){
      if(method!==3)continue;
      const k=s.slice(a,b).toLowerCase();
      if(!actual.has(k))actual.set(k,{uses:0,raw:0,senses:0});
      const t=actual.get(k);t.uses++;expanded++;keys.add(k);
      if(fresh){raw++;t.raw++}
    }
    for(const k of keys)actual.get(k).senses++;
    if(keys.size){
      if(fresh)records++;
      tagged++;
      if(!D[i].s)eng.push(i);
      if((!D[i].s||R.restored.includes(i))&&!R.active.has(i)&&R.ranks[i]>A.route.first)active.push(i)
    }
  }
  assert.deepEqual(active,GR.model);assert.deepEqual(eng,GR.english);
  assert.equal(raw,GR.raw);assert.equal(expanded,GR.expanded);assert.equal(expanded,edition.grammar);
  assert.equal(tagged,GR.all.length);assert.equal(records,GR.records);assert.equal(actual.size,GR.rows.length);
  assert.equal(raw,482688);assert.equal(GR.forms.size,2517);assert.equal(actual.size,2507);
  for(const f of GR.rows){
    const t=actual.get(f.key);
    assert.equal(t.senses,f.all.length);
    assert.equal(t.uses,f.expanded);assert.equal(t.raw,f.raw);
    assert.equal(f.model,pOutput(gId(f,false)).length);assert.equal(f.english,pOutput(gId(f,true)).length);
    assert(gKinds[f.kind]);assert(gRule(f)[1].length);
  }
  for(const en of [false,true]){
    pEnglish(en);
    const hub=gHub(),parents=pOutput(hub),members=new Set(parents);
    const closure=new Set(parents),stack=[...parents];
    while(stack.length)for(const i of pOutput(stack.pop()))if(!closure.has(i)){closure.add(i);stack.push(i)}
    const flags=en?GR.englishReach:GR.reach;
    for(const i of R.order){
      assert.equal(pInputs(i).includes(hub),members.has(i));
      assert.equal(!!flags[i],closure.has(i))
    }
    pOpen(hub);entry();assert.equal(P.english,en);
    assert($('gRows').innerHTML.includes('gRow'));$('gFind').value='without';gFilter(0);
    assert($('gRows').innerHTML.includes('without'));$('gFind').value='';
    for(const key of ['without','in','charge','worth','a','607','every','no','and','or','most','1','10s']){
       const f=GR.by.get(key);pOpen(gId(f));entry();
       assert.equal(P.english,en);assert($('gCases').innerHTML.includes('<mark>'));
       assert.equal(GR.cases.length,f.all.length);
       $('gScope').value='live';gShowCases(0);assert.equal(GR.cases.length,pOutput(P.id).length);
       $('gScope').value='';
    }
  }
  pEnglish(false);
  assert.equal(GR.zero.length,31);assert.equal(gProbeRows().length,15);
  assert.equal(gProbeRows().filter(row=>row[2]==='Arithmetic').flatMap(row=>row[1]).length,8);
  assert.deepEqual(GR.affected,P.catalog.get('bridge'));assert.equal(GR.remaining.length,41);
  for(const j of GR.zero){assert.deepEqual(pInputs(j),['grammar']);assert(gSmallProbe(j).length)}
  assert(pInputs(word('lack_s2')).includes('grammar'));assert(!pInputs(word('sensation_s1')).includes('grammar'));
  assert.equal(gHighlight(word('pay_s8'),GR.by.get('worth')),'be <mark>worth</mark> it');
  for(let i=0;i<=4;i++){
    const bits=[0,1,2,3].map(j=>j<i);
    assert.deepEqual(gTruth(bits).map(a=>a[2]),[i===4,i>0,i===0,i>2])
  }
  assert.equal(FP.notes.size,24);assert.equal(FP.primary.length,15);
  assert(!FP.notes.has(word('quark_s2')));
  assert.equal(FP.primary.filter(t=>t.key.endsWith('_quark')).length,6);
  assert.equal(pOutput('fields').length,24);
  for(const [i,t] of FP.notes){
    assert(pInputs(i).includes('fields'));
    assert(fieldNote(i).includes(fieldEquation(t)[0]));
    if(t.gen)assert(fieldEquation(t)[0].includes('γ'));
    if(t.kind==='lepton')assert(!fieldEquation(t)[1].includes('T<sup>'));
    if(t.kind==='quark')assert(fieldEquation(t)[1].includes('T<sup>'));
    go(i);entry();assert($('page').innerHTML.includes('Particle physics'));
  }
  for(const [k,q] of [['electron','− i e'],['positron','+ i e'],['up_quark','+ ⅔ i e'],['down_quark','− ⅓ i e']])assert(fieldEquation(FP.notes.get(word(k+'_s1')))[1].includes(q));
  for(let k=-95;k<=95;k++){
    const [e,p,m2]=fxBoost(k/100);assert(e>=1-1e-12);assert(Math.abs(m2-1)<1e-12)
  }
  assert.deepEqual(fxBoost(.6),[1,0,1]);
  const fieldExport=[['sense','primary','symbol','type','charge_e','generation','equations','limits']];
  for(const [i,t] of FP.notes)fieldExport.push([D[i].l,D[t.i].l,t.symbol,t.kind,t.charge,t.gen,fieldEquation(t).join(' | '),t.comment]);
  // Frequency prefixes measure spelling coverage only. Require every tagged form for an entire record.
  const rank=a=>a.reduce((n,[f])=>Math.max(n,f.n+1),0);
  const glossRanks=GR.memo.filter(a=>a&&a.length).map(rank);
  const modelRanks=GR.model.map(i=>rank(gForms(i)));
  const coverage=[['forms','spans','percent_spans','complete_tag_sets_gloss_records','complete_tag_sets_model_labels']];
  for(const k of [1,5,10,16,32,64,100,128,256,512,1024,GR.rows.length]){
    const n=GR.rows.slice(0,k).reduce((a,t)=>a+t.raw,0);
    coverage.push([k,n,(100*n/raw).toFixed(3),glossRanks.filter(r=>r<=k).length,modelRanks.filter(r=>r<=k).length]);
  }
  assert.equal(coverage.at(-1)[1],raw);assert.equal(coverage.at(-1)[3],records);assert.equal(coverage.at(-1)[4],active.length);
  const tables={'coverage.tsv':coverage.map(r=>r.join('\\t')).join('\\n')+'\\n','grammar-forms.tsv':gTSV(),'grammar-only.tsv':gProbeTSV(),'field-notes.tsv':fieldExport.map(r=>r.join('\\t')).join('\\n')+'\\n'};
  return {audit,tables,raw,expanded,tagged,records,forms:actual.size,active:active.length,eng:eng.length,
  modelReach:GR.reach.reduce((a,b)=>a+b,0),englishReach:GR.englishReach.reduce((a,b)=>a+b,0),
  proposed:GR.rows.filter(f=>gRules[f.key]&&gRules[f.key][0]).length,
  notation:GR.rows.filter(f=>gRule(f)[0]).length,fields:FP.notes.size,both:`);
suite=suite.slice(0,suite.indexOf(' const {audit}=result;'))+String.raw`
 const {tables,audit}=result;delete result.tables;delete result.audit;
 const path=require('node:path');
 const dir=process.argv[3];
 for(const [name,tsv] of Object.entries(tables)){
   const f=path.join(dir,name);
   if(process.argv.includes('--export'))fs.writeFileSync(f,tsv);
   else assert.equal(tsv,fs.readFileSync(f,'utf8'),'Table differs: '+name);
 }
 console.log('Packaged reader checks passed',result);
}
run().catch(e=>{console.error(e);process.exitCode=1});
`;
new Function('require','process',suite)(require,process)
