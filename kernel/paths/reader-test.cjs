// Unit test the packaged reader's data loading, graph navigation, endpoints and exhibits.
// Plain object doubles collect strings. This does not check browser layout.
const assert=require('node:assert/strict'),fs=require('node:fs');
const [file]=process.argv.slice(2),html=fs.readFileSync(file,'utf8');
const script=html.split('<script>').at(-1).split('</script>')[0];
const nodes=new Map(),noop=()=>{};
function element(id){
 if(!nodes.has(id))nodes.set(id,{setAttribute:noop,remove:noop,addEventListener:noop,click:noop,clientWidth:1090,clientHeight:382,querySelector:()=>null,style:{},classList:{add:noop,remove:noop,toggle:noop},value:'',innerHTML:'',textContent:''});
 return nodes.get(id);
}
for(const key of ['dataset','atlasData','kernelData','reductionData'])element(key).textContent=html.split('id="'+key+'">')[1].split('</script>')[0];
const doc={body:{classList:{contains:()=>false}},getElementById:element,createElement:()=>element('download'),addEventListener:noop,querySelectorAll:()=>[],fonts:{ready:Promise.resolve()}};
const win={addEventListener:noop,scrollTo:noop};
let output;
async function run(){
 const body='const addEventListener=window.addEventListener;'+script.slice(0,script.lastIndexOf('boot();'))+`
 searchInit=render=()=>{};
 modal=(name,body)=>{$('dialogResult').innerHTML=body};
 return (async()=>{
  await boot();
  assert(ready,'Reader failed to initialize');
  const word=k=>byLabel.get(k);
  assert.equal(cur,word('pressure_s1'));assert.equal(page,'explore');
  let edges=0,math=0,physical=0,unlinked=0,starts=0;
  for(const i of R.order){
    for(const j of P.reverse[i]){
      assert(rDeps(j).includes(i));assert(R.ranks[i]<R.ranks[j]);edges++
    }
    assert.equal(new Set(P.reverse[i]).size,P.reverse[i].length);
    if(!pCount(i)){
      const k=pMark(i)[0];
      if(k==='start')starts++;else if(k==='empty')unlinked++;else if(k==='math')math++;else if(k==='model')physical++;else assert.fail(k)
    }
    const ids=pRanked(i);
    for(let j=1;j<ids.length;j++)assert(pSort(ids[j-1],ids[j])<=0)
  }
  assert.equal(edges,R.order.reduce((n,i)=>n+rDeps(i).length,0));
  assert.equal(edges,1126372);assert.equal(math,A.route.pure+3);assert.equal(physical,21);assert.equal(starts+math+physical,R.full.remaining);assert.equal(unlinked,31);
  assert.equal(P.direct.size,1081);
  assert.equal(pOutput('math').length,1081);
  assert.equal(new Set(K.modules.flatMap(m=>pOutput('part-'+m.id))).size,481);
  for(const m of K.modules)for(const i of pOutput('part-'+m.id))assert(rRead(i).modules.includes(m.id));
  const reach=pReach('math');
  assert.equal(reach.length,R.order.filter(i=>P.flags[i]&1).length);
  assert.equal(reach.length,new Set(reach).size);
  assert.deepEqual(pInputs(word('sensation_s1')),[]);
  assert.equal(pMark(word('point_s1'))[0],'math');
  assert.equal(pMark(word('electron_s1'))[0],'model');
  assert.deepEqual(pInputs(word('water_s1')),['math',word('hydrogen_s1'),word('oxygen_s1')]);
  for(let a=0;a<=1;a++)for(let b=0;b<=1;b++)for(let k=0;k<=1;k++){
   const t=pGate(a,b,k);
   assert.equal(t.nand,Number(!(a&&b)));assert.equal(t.or,a|b);assert.equal(t.not,1-a);
   assert.equal(t.and,a&b);assert.equal(t.xor,a^b);
   assert.equal(t.half[0]+2*t.half[1],a+b);assert.equal(t.full[0]+2*t.full[1],a+b+k)
  }
  for(const x of P.extra.keys()){
    pOpen(x);entry();assert($('page').innerHTML.includes(esc(pTitle(x))));
    for(const j of pInputs(x))assert(pOutput(j).includes(x));
    if(pBoolean(x)||pExtra(x).inputs.length)assert(!pReach(x).includes(x));
  }
  pOpen('math');entry();pListing('out');assert.equal(P.found.length,1081);
  $('pQuery').value='water_s1';pFilter();assert(P.found.includes(word('water_s1')));
  pListing('reach');assert.equal(P.found.length,reach.length);
  pRoute('#view-nand');assert.equal(P.id,'nand');
  pRoute('#english-water_s1');assert(P.english);assert.equal(P.id,null);
  assert.deepEqual(pInputs(cur),[]);assert.equal(pOutput(cur),D[cur].in);
  pSelect(false);assert.equal(pInputs(cur).length,3);
  walk(-1);assert(P.english);walk(1);assert(!P.english);
  pOpen('math');walk(-1);assert.equal(P.id,null);walk(1);assert.equal(P.id,'math');
  pRoute('#pressure_s1');entry();
  for(const w of [320,380,620,1280]){
   $('canvas').clientWidth=w;
   for(let l=1;l<=3;l++){
    level(l);const c=graph.nodes[0];
    for(const a of graph.nodes.slice(1)){
      assert(a.side*(a.cx-a.parent.cx)>0);
      for(const b of graph.nodes)if(a!==b&&a.cx===b.cx)assert(Math.abs(a.cy-b.cy)>=76);
    }
    if(l===1){
      assert(graph.nodes.some(n=>n.x==='math'&&n.side===-1));
      assert.deepEqual(graph.nodes.filter(n=>n.side>0).map(n=>n.x),pRanked(cur).slice(0,4));
      assert(graph.nodes.every(n=>n.cx*graph.z+graph.x>0&&n.cx*graph.z+graph.x<w));
      const branch=graph.nodes.find(n=>n.side>0&&n.more);
      if(branch){flip(branch.key);assert(graph.nodes.some(n=>n.key===branch.key&&n.open))}
    }
   }
  }
  for(const label of ['pressure_s1','length_s1','sensation_s1','water_s1','manner_s1','be_s2','point_s1','electron_s1']){
    go(word(label));entry();assert($('page').innerHTML.includes('pGraph'));
    pListing('ends');pListing('out');pListing('in')
  }
  mode=1;const m=word('manner_s1');assert.equal(prose(m).replace(/<[^>]+>/g,''),'how something is done or how it happens');
  assert(aSenseKey(m).includes('do_s5'));assert(aSenseKey(m).includes('happen_s1'));
  mode=0;rPage();aPage();kernelPage();
  const sensory=pReach(P.sense);
  const seen=new Set(sensory);
  assert.equal(P.catalog.get('both').length,reach.filter(i=>seen.has(i)).length);
  assert.equal(sensory.length,P.catalog.get('felt').length);
  assert.equal(P.catalog.get('only').length,54);assert.equal(P.catalog.get('formula').length,41);
  assert.equal(P.catalog.get('bridge').length,13);assert(P.catalog.get('bridge').includes(word('pay_s8')));
  assert.equal(P.catalog.get('some').length,reach.length);
  const pay=word('pay_s8');assert.deepEqual(pWitness(pay,false),['math',word('be_s2'),pay]);
  assert(pRoutes(pay).includes('worth it'));assert.equal(pWitness(pay,true).length,0);
  for(const i of P.catalog.get('both').slice(0,100))for(const s of [true,false]){
    const path=pWitness(i,s);
    assert.equal(path[0],s?P.sense:'math');assert.equal(path.at(-1),i);
    for(let k=1;k<path.length;k++)assert(pInputs(path[k]).includes(path[k-1]))
  }
  // Independent check using whole-graph sets and inherited package tags.
  const nonMath=new Set(),open=new Set();
  for(const i of R.order){
    const t=rRead(i),deps=rDeps(i);
    if((t?.round?t.requires:t?.anchors||[]).some(k=>k!=='math')||deps.some(j=>nonMath.has(j)))nonMath.add(i);
    if((!deps.length&&!t)||deps.some(j=>open.has(j)))open.add(i);
  }
  assert.deepEqual([...reach].filter(i=>!open.has(i)&&!nonMath.has(i)).sort(),P.catalog.get('only').slice().sort());
  assert.equal(pOutput(P.sense).length,115);
  assert(pOutput(P.sense).every(i=>P.formal[i]>=0));
  assert.equal(P.catalog.get('both').length,179861);
  assert.equal(reach.length,201883);
  const tops=pRanked(word('pressure_s1')).slice(0,4).map(i=>[D[i].l,pCount(i)]);
  const audit=[['rank','sense','reading','immediate_senses','grammar_spans_in_active_English','formula_or_gloss']];
  for(const i of P.catalog.get('only')){
   const t=rRead(i),ignored=t?[]:displayTokens(i).filter(z=>z[3]===3).map(([a,b])=>def(i)[0].slice(a,b));
   audit.push([R.ranks[i],D[i].l,t?'formula':'English',rDeps(i).map(j=>D[j].l).join(' '),ignored.join(' | '),t?t.formula:def(i)[0]]);
  }
  return {audit,both:P.catalog.get('both').length,sensation:sensory.length,senses:D.length,edges,starts,math,physical,unlinked,direct:P.direct.size,reachable:reach.length,pressure:tops,
   modules:Object.fromEntries(K.modules.map(m=>[m.id,pOutput('part-'+m.id).length]))};

 })()`;
 const test=new Function('document','window','location','localStorage','URL','setTimeout','assert',body);
 const result=await test(doc,win,{hash:''},{getItem:()=>null,setItem:noop},{createObjectURL:b=>{output=b},revokeObjectURL:noop},fn=>fn(),assert);
 const {audit}=result;delete result.audit;
 const tsv=audit.map(row=>row.map(x=>String(x).replace(/[\t\r\n]/g,' ')).join('\t')).join('\n')+'\n';
 if(process.argv[3]&&process.argv[3]!=='--export-audit')assert.equal(tsv,fs.readFileSync(process.argv[3],'utf8'),'Audit file differs');
 if(process.argv.includes('--export-audit')){process.stdout.write(tsv);return}
 console.log('Packaged reader unit tests passed',result);
}
run().catch(e=>{console.error(e);process.exitCode=1});
