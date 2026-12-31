// Recover exactly the displayed glosses and their active and optional links from the pinned reader.
const fs=require('node:fs'),assert=require('node:assert/strict'),path=require('node:path');
const [file,work]=process.argv.slice(2),html=fs.readFileSync(file,'utf8');
const script=html.split('<script>\n').at(-1).split('\nboot();')[0];
const check=null;
assert.equal(require('node:crypto').createHash('sha256').update(html).digest('hex'),
  '9ab3df866421d74a813da9a43068c7f5ab4a25f8101536c9d2af00fd820945a0');
fs.mkdirSync(work,{recursive:true});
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
const doc={body:element('body'),getElementById:element,createElement:()=>element('download'),querySelector:element,addEventListener:noop,querySelectorAll:()=>[],fonts:{ready:Promise.resolve()}};
const win={addEventListener:noop,scrollTo:noop};
async function run(){
 const body='const addEventListener=window.addEventListener;'+script+`
 await boot();
 assert(ready,'Reader failed to initialize');


 fs.writeFileSync(path.join(work,'notices.json'),JSON.stringify(notices));
 const counts=GR.rows.map(f=>[f.key, f.kind, f.raw, gHasRole(f)]);
 fs.writeFileSync(path.join(work,'forms.json'),JSON.stringify(counts));
 const file=fs.openSync(path.join(work,'reader.jsonl'),'w');
 let chunk='';
 for(let i=0;i<D.length;i++){
   const {l,p,c,d,h}=D[i], [t,,ts]=def(i);
   // The reader measures offsets in UTF-16. Python slices Unicode code points.
   const spans=t.length===[...t].length?ts:ts.map(([a,b,...rest])=>[
       [...t.slice(0,a)].length, [...t.slice(0,b)].length,...rest]);
   chunk+=JSON.stringify([l,p,c,t,d,h,spans,gStatus(i)])+'\\n';
   if(chunk.length>2000000){fs.writeSync(file,chunk);chunk=''}
 }
 fs.writeSync(file,chunk);fs.closeSync(file);return [D.length,GR.raw];
  `;
 const test=new (Object.getPrototypeOf(async()=>{}).constructor)('document','window','location','history','localStorage','URL','setTimeout','assert','check','fs','path','work','__dirname',body);
 console.log(await test(doc,win,{hash:''},{replaceState:noop,pushState:noop},{getItem:()=>null,setItem:noop},URL,fn=>fn(),assert,check,fs,path,work,__dirname))
}
run().catch(e=>{console.error(e);process.exitCode=1});
