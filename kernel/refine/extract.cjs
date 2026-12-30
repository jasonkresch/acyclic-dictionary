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
 searchInit=render=()=>{};
 modal=(name,body)=>{$('dialogResult').innerHTML=body};
 return (async()=>{
  await boot();
  assert(ready,'Reader failed to initialize');
  return D.map((d,i)=>{
    const [s,e,ts]=def(i), k=P.direct.has(i)?'model':ZC.roots.has(i)&&!ZC.H[i]?'base':zDeps(i).length?'word':'other';
    return [d.l,d.p,d.g,k,zText(i),zDeps(i),k==='base'?dataList(i):zDeps(i),ZC.H[i],ZC.rev[i].length,rRead(i)?.formula||'',(s===zText(i)?ts:[]).map(([a,b,js,k])=>[a,b,js,k]),d.u];
  })
 })()`;
 const test=new Function('document','window','location','localStorage','URL','setTimeout','assert','english',body);
 const data=await test(doc,win,{hash:''},{getItem:()=>null,setItem:noop},URL,fn=>fn(),assert,process.argv[4]==='--english');
 const out=fs.openSync(process.argv[3],'w');
 for(let i=0;i<data.length;i+=2000)fs.writeSync(out,data.slice(i,i+2000).map(x=>JSON.stringify(x)).join('\n')+'\n');
 fs.closeSync(out);
}
run().catch(e=>{console.error(e);process.exitCode=1});
