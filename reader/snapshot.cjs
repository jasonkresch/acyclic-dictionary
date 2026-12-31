// Recover exactly the displayed glosses and their active and optional links from the pinned reader.
const fs=require('node:fs'),assert=require('node:assert/strict'),path=require('node:path');
const [file,work]=process.argv.slice(2),html=fs.readFileSync(file,'utf8');
const script=html.split('<script>\n').at(-1).split('\nboot();')[0];
const check=null;
const categoryMarker=process.argv[4]==='--category',notation=categoryMarker||process.argv[4]==='--notation',prior=notation||process.argv[4]==='--audited';
assert.equal(require('node:crypto').createHash('sha256').update(html).digest('hex'),categoryMarker?'3e120d0e6cd55cb0ecd1da57df88d33bdd7e76e3a35198a8f76dfac68f0dd84c':notation?
  '98beccac39772d12209de80cc909ded1913c8be9237b5a974bbbb40b9e74f10f':prior?
  'e6bf33683785e27bd91241bd92807b607312eaa9d84203f31b569a792ad0c5c6':'e2b0afc4fe5af68fbff35a9c9228f79982e4f7c35ae47c5f07956522519bfbe3');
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
if(prior){
 const bytes=require('node:zlib').gunzipSync(Buffer.from(element('dataset').textContent,'base64'));
 const info=JSON.parse(bytes.subarray(4,4+bytes.readUInt32LE(0)).toString());
 fs.writeFileSync(path.join(work,'info.json'),JSON.stringify(info));
}
const doc={body:element('body'),getElementById:element,createElement:()=>element('download'),querySelector:element,addEventListener:noop,querySelectorAll:()=>[],fonts:{ready:Promise.resolve()}};
const win={addEventListener:noop,scrollTo:noop};
async function run(){
 const body='const addEventListener=window.addEventListener;'+script+`
 await boot();
 assert(ready,'Reader failed to initialize');

 const counts={},seen=new Set(),file=fs.openSync(path.join(work,'live.jsonl'),'w');
 let chunk='';
 for(let i=0;i<D.length;i++){
   const {l,n,g,c,d,p,s,h,reach,usage}=D[i], [t,e,ts]=def(i);
   const rec=[l,n,p,g,t,d,s,rRead(i)||null,ts,e,h,reach];
   chunk+=JSON.stringify(rec)+'\\n';
   if(chunk.length>2000000){fs.writeSync(file,chunk);chunk=''}
   const key=h<=8?h:'more',r=counts[key]??=[0,0,0,0,0,0,0,0];r[0]++;r[1]+=d.length;
   if(!seen.has(c)){seen.add(c);r[2]++}
   for(const [a,b,refs,k,m] of ts)if(refs.length){r[3]++;if(m===2)r[4]++;if(k===1)r[5]++;if(m===9)r[6]++}
   if(rRead(i))r[7]++
 }
 fs.writeSync(file,chunk);fs.closeSync(file);return counts;
  `;
 const test=new (Object.getPrototypeOf(async()=>{}).constructor)('document','window','location','history','localStorage','URL','setTimeout','assert','check','fs','path','work','__dirname',body);
 console.log(await test(doc,win,{hash:''},{replaceState:noop,pushState:noop},{getItem:()=>null,setItem:noop},URL,fn=>fn(),assert,check,fs,path,work,__dirname))
}
run().catch(e=>{console.error(e);process.exitCode=1});
