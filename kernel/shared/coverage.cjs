// Run both ranking modes for every comparison in the stand-alone table.
const assert=require('node:assert/strict'),fs=require('node:fs');
const [file,report]=process.argv.slice(2);
const s=fs.readFileSync(file,'utf8').split('<script>').at(-1).split('</script>')[0];
const nodes=new Map();
const document={getElementById(id){
 if(!nodes.has(id))nodes.set(id,{id,innerHTML:'',textContent:'',value:'',style:{},setAttribute(){},addEventListener(){},classList:{toggle(){},remove(){},add(){}}});
 return nodes.get(id);
}};
const expected=JSON.parse(fs.readFileSync(report,'utf8')).selected;
const test=new Function('document','assert','expected',s.slice(0,s.lastIndexOf('cvInit().then('))+`
 return (async()=>{
 await cvInit();cvPage();
 assert.equal(CV.key,'shared');
 assert.equal(CV.max,expected.english);
 assert.equal(CV.record.terms.length-CV.max,83);assert(CV.v[0]>=83);
 assert($('page').innerHTML.includes('52 model stops'));
 for(const key of Object.keys(cvNames)){
  cvSet('key',key);
  for(const den of ['lexical','all']){
   cvSet('den',den);
   assert.equal(CV.v[CV.max],206941);
   assert.equal(CV.v.length,CV.rows.length+1);
   assert.equal(cvRate(CV.max,'nonterminal'),100);
   for(let k=1;k<=CV.max;k++)assert(CV.v[k]>CV.v[k-1]);
   cvMove(1,true);
   assert(cvLabel(CV.rows[0][0]).length>0);
  }
 }
 console.log('Stand-alone coverage checks passed')
 })()`);
test(document,assert,expected).catch(e=>{console.error(e);process.exitCode=1});

