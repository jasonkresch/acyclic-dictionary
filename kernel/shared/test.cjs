// Export only reading facts from the archived reader. Node 22+.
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
 searchInit=()=>{};
 modal=(name,body)=>{$('dialogResult').innerHTML=body};
 return (async()=>{
  await boot();
  assert(ready,'Reader failed to initialize');
  assert.equal(page,'compact');
  const z=ZC;
  assert($('page').innerHTML.includes('English starts'));
  const stat=z.report.shared;
  assert.equal(z.key,'shared');
  assert.equal(D[cur].l,'organism_s1');
  assert(z.H[cur]>0);
  assert(z.H0[cur]===0);
  assert(zDeps(cur).includes(byLabel.get('alive_s1')));
  assert(zFocus(cur).includes('living '));
  assert.deepEqual(zDeps(byLabel.get('alive_s1')).slice().sort(),[byLabel.get('have_s2'),byLabel.get('life_s4')].sort());
  assert.equal(z.lists.wider[1].length,z.added);
  for (const j of z.lists.wider[1])assert(zFocus(j).includes('One start in place of'));
  assert.equal(z.lists.longer[1].length,z.expanded);

  assert.equal(z.lists.rescued[1].length+z.lists.kept[1].length,1233+z.lists.wider[1].length);
  assert.equal(z.lists.kept[1].length,stat.english);
  let edgeCount=0;
  const walk=new Float64Array(D.length);
  for(const i of z.order){
   const ds=zDeps(i);
   for(const j of ds){assert(z.H[j]<z.H[i]);edgeCount++;walk[i]+=walk[j]}
   if(ds.length)walk[i]=1+walk[i]/ds.length;
   if(P.direct.has(i)&&D[i].l!=='organism_s1')assert.deepEqual(ds,rDeps(i));
   if(z.map.has(i)){
    assert((ds.length||z.roots.has(i))&&zText(i).length);
    assert(ds.every(j=>D[i].g!==D[j].g));
   }
  }
  assert.equal(edgeCount,stat.edges);
  assert.equal(z.H.reduce((a,b)=>a+b,0)/D.length,stat.mean);
  assert(Math.abs(walk.reduce((a,b)=>a+b,0)/D.length-stat.walk)<1e-8);
  assert.equal(z.H.reduce((a,b)=>Math.max(a,b)),stat.maximum);
  assert.equal(z.H[byLabel.get('sensation_s1')],0);
  assert.equal(z.starts.filter(r=>!z.H[r[0]]).length,stat.english);
  assert.equal(z.starts.length,1233+z.lists.wider[1].length);
  for(const key in z.lists){
   zFilter('filter',key);
   const rows=z.lists[key][1];
   if(rows.length)assert($('zcRows').innerHTML.includes(esc(D[rows[0]].l)));
  }
  zFilter("filter","deep");
  for(const name of ['sensation_s1','electron_s1','happen_s1','manner_s1','bank_account_s1','water_s1',stat.deepest]){
   pRoute('#compact-'+name);
   assert.equal(D[cur].l,name);
   assert($('page').innerHTML.includes(esc(name)));
  }
  zFilter('query','sensation_s1');
  assert($('zcRows').innerHTML.includes('sensation_s1'));
  zMore(0);
  for(const [i] of z.edits.slice(0,40)){
   assert(zFocus(i).includes(esc(zText(i))));
   assert(zFocus(i).includes(esc(def(i)[0])));
  }
  for(const [i] of z.starts){
   assert(zFocus(i).includes(esc(D[i].l)));
   for(const j of zDeps(i))assert(z.H[j]<z.H[i])
  }
  for(const key of ['window','fast','compact','refined','shared']){
   zChoose(key);
   const b=z.report[key];
   assert.equal(z.H.reduce((x,y)=>x+y,0)/D.length,b.mean);
   assert.equal(z.rev.reduce((x,y)=>x+y.length,0),b.edges);
   assert.equal(z.lists.kept[1].length,b.english);
   assert.equal(z.lists.rescued[1].length,z.starts.length-b.english);
   assert(zDeps(byLabel.get('happen_s1')).includes(byLabel.get('point_in_time_s1')));
   assert(zDeps(byLabel.get('place_s9')).includes(byLabel.get('space_s1')));
   assert(zDeps(byLabel.get('bank_account_s1')).includes(byLabel.get('withdrawal_s2')));
   const hops=new Float64Array(D.length);
   for(const i of z.order){
    const refs=zDeps(i);
    for(const j of refs){assert(z.H[j]<z.H[i]);hops[i]+=hops[j]}
    if(refs.length)hops[i]=1+hops[i]/refs.length;
   }
   assert(Math.abs(hops.reduce((x,y)=>x+y,0)/D.length-b.walk)<1e-8)
  }
  pRoute('#coverage');
  assert.equal(page,'coverage');
  assert.equal(CV.max,stat.english);
  const base=new Set(z.lists.kept[1]);
  for (const [i,num,users,type] of CV.record.terms) {
   assert.equal(z.H[i],0);
   assert.equal(z.rev[i].length,users);
   if(type===0){assert(base.has(i));assert.equal(z.roots.get(i)[3],num)}
  }
  cvSet('key','compact');
  assert.equal(CV.max,2434);
  assert.equal(CV.v[562],104867);
  assert.equal(CV.v[989],186304);
  assert.equal(CV.v[1225],196610);
  assert.equal(CV.v[1825],204872);
  assert.equal(CV.v.findIndex((v,k)=>cvRate(k,'derived')>=90),1004);
  cvMove(562,true);
  assert($('cvNow').innerHTML.includes('arthropod_s1'));
  cvFind('human_being_s1');
  assert.equal(CV.k,1);
  for(const key of Object.keys(cvNames)){
    cvSet('key',key);
    for(const den of ['all','lexical']){
      cvSet('den',den);
      assert.equal(CV.v[CV.max],D.length);
      assert.equal(CV.v.length,CV.rows.length+1);
      assert.equal(cvRate(CV.max,'nonterminal'),100);
      for(let k=1;k<=CV.max;k++)assert(CV.v[k]>CV.v[k-1]);
    }
  }
  return [D.length,edgeCount,z.edits.length,'Reader checks passed']
 })()`;
 const test=new Function('document','window','location','localStorage','URL','setTimeout','assert',body);
 console.log(await test(doc,win,{hash:''},{getItem:()=>null,setItem:noop},URL,fn=>fn(),assert));
}
run().catch(e=>{console.error(e);process.exitCode=1});
