// Unit test the packaged reader's data loading, formula templates, route and export.
// Plain object doubles collect strings. This does not check browser layout.
const assert=require('node:assert/strict'),fs=require('node:fs');
const [file,expected]=process.argv.slice(2),html=fs.readFileSync(file,'utf8');
const script=html.split('<script>').at(-1).split('</script>')[0];
const nodes=new Map(),noop=()=>{};
function element(id){
 if(!nodes.has(id))nodes.set(id,{remove:noop,addEventListener:noop,click:noop,style:{},classList:{add:noop,remove:noop,toggle:noop},value:'',innerHTML:'',textContent:''});
 return nodes.get(id);
}
for(const key of ['dataset','atlasData','kernelData'])element(key).textContent=html.split('id="'+key+'">')[1].split('</script>')[0];
const doc={getElementById:element,createElement:()=>element('download'),addEventListener:noop,querySelectorAll:()=>[],fonts:{ready:Promise.resolve()}};
const win={addEventListener:noop,scrollTo:noop};
let output;
async function run(){
 const body='const addEventListener=window.addEventListener;'+script.slice(0,script.lastIndexOf('boot();'))+`
 searchInit=render=()=>{};
 modal=(name,body)=>{$('dialogResult').innerHTML=body};
 return (async()=>{
  await boot();
  assert(ready,'Reader failed to initialize');
  for(const item of A.rows)assert(aCard(item).includes('kMath'),item.label);
  for(const topic of ['molecules','particles','route','coverage']){
    A.topic=topic;aPage();assert($('aDemo').innerHTML.length>200);
  }
  A.iso=1;A.numeric=true;aMolecules();assert($('aDemo').innerHTML.includes('two carbon neighbors'));
  A.iso=0;aMolecules();assert($('aDemo').innerHTML.includes('one carbon neighbor'));
  A.law=false;aParticles();assert($('aDemo').innerHTML.includes('properties agree'));
  A.law=true;aParticles();assert($('aDemo').innerHTML.includes('Octet'));
  aWater();assert($('dialogResult').innerHTML.includes('specific_gravity_s1'));
  aRoute();assert.equal(A.rank,479);
  for(const label of ['hydrogen_s1','oxygen_s1','water_s1','manner_s1']){
    $('aLabel').value=label;aRankSearch();
    assert($('aCurrent').innerHTML.includes(label));
  }
  assert($('aCurrent').innerHTML.includes('do_s5'));
  assert($('aCurrent').innerHTML.includes('happen_s1'));
  for(let step=1;step<=A.route.first;step++){
    aStep(step);assert($('aCurrent').innerHTML.includes('kMath'),D[A.route.order[step-1]].l);
  }
  aStep(D.length);assert($('aNext').disabled);
  aStep(1);assert($('aPrev').disabled);
  aExportRoute();
  return {cards:A.rows.length,ranked:A.route.order.length};
 })()`;
 const test=new Function('document','window','location','localStorage','URL','setTimeout','assert',body);
 const result=await test(doc,win,{hash:''},{getItem:()=>null},{createObjectURL:b=>{output=b},revokeObjectURL:noop},fn=>fn(),assert);
 assert.equal((await output.text())===fs.readFileSync(expected,'utf8'),true,'Export differs from checked order');
 console.log('Packaged reader unit tests passed',result);
}
run().catch(e=>{console.error(e);process.exitCode=1});
