// Export only reading facts from the archived reader. Node 22+.
const assert=require('node:assert/strict'),fs=require('node:fs');
const [file,dir]=process.argv.slice(2),html=fs.readFileSync(file,'utf8');
const script=html.split('<script>').at(-1).split('</script>')[0];
const nodes=new Map(),noop=()=>{};
function element(id){
 if(!nodes.has(id))nodes.set(id,{setAttribute:noop,remove:noop,addEventListener:noop,click:noop,clientWidth:1090,clientHeight:382,querySelector:()=>null,style:{},classList:{add:noop,remove:noop,toggle:noop},value:'',innerHTML:'',textContent:''});
 return nodes.get(id);
}
for(const key of ['dataset','atlasData','kernelData','reductionData'])element(key).textContent=html.split('id="'+key+'">')[1].split('</script>')[0];
const doc={body:{classList:{contains:()=>false}},getElementById:element,createElement:()=>element('download'),addEventListener:noop,querySelectorAll:()=>[],fonts:{ready:Promise.resolve()}};
const win={addEventListener:noop,scrollTo:noop};
const path=require("node:path");
fs.mkdirSync(dir,{recursive:true});
assert.equal(require("node:crypto").createHash("sha256").update(html).digest("hex"),"71e2aa0b25f9599331a492519a766475dfea6f6f1680aba8e171b2e9199012b7");
async function run(){
 const body='const addEventListener=window.addEventListener;'+script.slice(0,script.lastIndexOf('boot();'))+`
 searchInit=()=>{};
 modal=(name,body)=>{$('dialogResult').innerHTML=body};
 return (async()=>{
  await boot();
  assert(ready && ZC.key==='shared');
  const info={notices,modules:K.modules};
  function formula(i){
   if(!P.direct.has(i)||ZC.map.has(i))return null;
   const f=rRead(i),anchors=(f.anchors||f.requires||f.local||[]).filter(k=>k!=='math');
   return {formula:f.formula,note:f.note||'',review:f.review||f.audit||'',modules:f.modules||[],
     anchors:anchors.map(k=>rPackages[k]||A.names[k]?.[0]||k),
     contextual:!!((f.anchors||f.local||[]).some(a=>a!=='math'))};
  }
  return {info,row(i){
    const d=D[i],original=def(i),text=zText(i),same=text===original[0];
    const inputs=zDeps(i),start=!inputs.length&&ZC.roots.has(i);
    return [d.l,d.n,d.p,d.g,text,inputs,start,formula(i),same?displayTokens(i):null,
     same?original[1]?.[0]||'':'',d.id];
  },count:D.length};
 })()`;
 const runArchive=new Function('document','window','location','localStorage','URL','setTimeout','assert',body);
 const {info,row,count}=await runArchive(doc,win,{hash:''},{getItem:()=>null,setItem:noop},URL,fn=>fn(),assert);
 fs.writeFileSync(path.join(dir,'info.json'),JSON.stringify(info));
 const fd=fs.openSync(path.join(dir,'input.jsonl'),'w');
 let chunk='';
 for(let i=0;i<count;i++){
   chunk+=JSON.stringify(row(i))+'\n';
   if(i%4096===4095){fs.writeSync(fd,chunk);chunk=''}
 }
 fs.writeSync(fd,chunk);fs.closeSync(fd);
 console.log('Extracted',count,'senses');
}
run().catch(e=>{console.error(e);process.exitCode=1});
