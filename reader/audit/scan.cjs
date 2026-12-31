// Read-only inventory from the published single-file dictionary.
const fs=require('node:fs'),assert=require('node:assert/strict'),path=require('node:path');
const [file,work]=process.argv.slice(2),html=fs.readFileSync(file,'utf8');
const script=html.split('<script>\n').at(-1).split('\nboot();')[0];
const check=null;
assert.equal(require('node:crypto').createHash('sha256').update(html).digest('hex'),
 '2a19caca308f3e1aebd335dda6ae7da270130dfb654b2fee947fab13bf8b690a');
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


 {
 const count=GR.rows.map(()=>({})),visited=new Set();
 for(const i of R.order){
   const c=D[i].c;
   if(visited.has(c))continue;
   visited.add(c);
   const [t,,ts]=def(i);
   for(const [a,b,refs,k] of ts){
     if(k!==3)continue;
     const text=t.slice(a,b),n=GR.by.get(text.toLowerCase()).n;
     assert(!refs.length);
     const bins=count[n];
     bins[text]=(bins[text]||0)+1
   }
 }
 assert.equal(visited.size,C.length);
 for(const f of GR.rows)assert.equal(Object.values(count[f.n]).reduce((a,b)=>a+b,0),f.raw);
 const terms=new Map(CV.all.current.terms.map(([i,reach,users,kind])=>[i,kind]));
 const graph=R.order.map(i=>[i,D[i].l,D[i].d,terms.get(i)??-1,D[i].reach,D[i].g]);
 fs.writeFileSync(path.join(work,'graph.json'),JSON.stringify(graph));
 const fixture=fs.openSync(path.join(work,'input.jsonl'),'w');
 fs.writeFileSync(path.join(work,'plan.json'),'{}');
 fs.writeFileSync(path.join(work,'illustrations.json'),JSON.stringify(illustrations));
 const auditFile=fs.openSync(path.join(work,'tags.jsonl'),'w');
 let auditBuf='',fixtureBuf='';
 for(let i=0;i<D.length;i++){
   const [text,,ts]=def(i);
   const {l,n,p,g,d}=D[i];
   fixtureBuf+=JSON.stringify([l,n,p,g,text,d])+'\\n';
   if(fixtureBuf.length>2000000){fs.writeSync(fixture,fixtureBuf);fixtureBuf=''}
   auditBuf+=JSON.stringify([text,ts.filter(t=>t[3]===3)])+'\\n';
   if(auditBuf.length>2000000){fs.writeSync(auditFile,auditBuf);auditBuf=''}
 }
 fs.writeSync(auditFile,auditBuf);fs.closeSync(auditFile);
 fs.writeSync(fixture,fixtureBuf);fs.closeSync(fixture);
 const records=GR.rows.map(f=>{
   const seen=new Set(),samples=[];
   for (const i of f.all){
     const [s,,ts]=def(i);if(seen.has(s))continue;seen.add(s);
     const a=ts.find(([a,b,t,k])=>k===3&&s.slice(a,b).toLowerCase()===f.key);
     if(!a)continue;
     samples.push([D[i].l,s,a[0],a[1]]);
     if(samples.length>=6)break
   }
   return [f.key,[...f.variants],f.kind,f.raw,f.records,f.expanded,f.all.length,f.model,f.english,gRule(f),samples]
 });
 const starts=CV.all.current.terms.filter(r=>D[r[0]].s).map(([i,reach])=>[D[i].l,D[i].p,def(i)[0],reach,D[i].s,supplements.get(i)||null]);
 const zero=GR.zero.map(i=>[D[i].l,D[i].p,def(i)[0],D[i].reach]);
 fs.writeFileSync(path.join(work,'inventory.json'),JSON.stringify({records,starts,zero,probes:gProbeTSV(),modules:K.modules,count,coverage:CV.all.current.lexical}));
 return [records.length,GR.raw,GR.expanded,starts.length,zero.length]
 }
  `;
 const test=new (Object.getPrototypeOf(async()=>{}).constructor)('document','window','location','history','localStorage','URL','setTimeout','assert','check','fs','path','work','__dirname',body);
 console.log(await test(doc,win,{hash:''},{replaceState:noop,pushState:noop},{getItem:()=>null,setItem:noop},URL,fn=>fn(),assert,check,fs,path,work,__dirname))
}
run().catch(e=>{console.error(e);process.exitCode=1});
