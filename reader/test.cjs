// Test the built artifact in Node with a small DOM fixture, including its emitted
// handlers. Browser layout and native controls are covered by browser.cjs.
const fs=require('node:fs'),assert=require('node:assert/strict'),path=require('node:path');
const [file,work]=process.argv.slice(2),html=fs.readFileSync(file,'utf8');
const script=html.split('<script>\n').at(-1).split('\nboot();')[0];
const check=JSON.parse(fs.readFileSync(path.join(work,'audit.json')));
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
 const changed=new Set(check.changed);
 let misses=0;
 for(const [i,line] of fs.readFileSync(path.join(work,'input.jsonl'),'utf8').trimEnd().split('\\n').entries()){
   const [l,n,p,g,t,d]=JSON.parse(line);
   assert.equal(D[i].l,l);assert.equal(D[i].n,n);assert.equal(D[i].p,p);assert.equal(D[i].g,g);
   if(changed.has(l))continue;
   assert.equal(def(i)[0],t);
   if(d.join()!==D[i].d.join()){if(misses++<5)console.log(l,t,d,D[i].d,def(i)[2])}
 }
 assert.equal(misses,0);
 const id=l=>byLabel.get(l),pageHTML=()=>$('page').innerHTML,world=()=>$('world').innerHTML;
 const enter=l=>{const bar=$('mainFindinput');bar.value=l;bar.oninput();bar.onkeydown({key:'Enter',preventDefault(){}});assert.equal(D[cur].l,l)};
 function click(html,re){
   const action=html.match(re)?.[1];assert(action,String(re));
   assert(/^(go|flip|pOpen|level|pListing|walk)[(]/.test(action),action);eval(action)
 }
 assert.equal(D.length,check.senses);assert.equal(D[cur].l,'organism_s1');
 assert(pageHTML().includes('id="graph"'));assert(pageHTML().includes('id="sensePicker"'));
 assert(world().includes('pNode')&&world().includes(' left')&&world().includes(' right'));
 assert(world().includes('alive_s1'));
 click(world(),/onclick="(flip[^"]+)"/);assert(graph.nodes.some(n=>n.depth===2));
 click(pageHTML(),/onclick="(go[(][0-9]+[)])">living</);
 assert.equal(D[cur].l,'alive_s1');
 click(pageHTML(),/onclick="(go[(][0-9]+[)])">having</);
 assert.equal(D[cur].l,'have_s2');walk(-1);assert.equal(D[cur].l,'alive_s1');
 enter('bank_s1');assert(pageHTML().includes('bank_s2'));
 const select=pageHTML().match(/<select id="sensePicker"[^>]+onchange="([^"]+)"/)[1];
 const opt=pageHTML().match(/<option value="([0-9]+)"[^>]*>bank_s2/)[1];
 (function(){eval(select)}).call({value:opt});
 assert.equal(D[cur].l,'bank_s2');assert.equal(graph.nodes[0].x,cur);
 enter('manner_s1');
 click(pageHTML(),/onclick="(go[(][0-9]+[)])">performed</);
 assert.equal(D[cur].l,'perform_s1');
 enter('irrigation_s1');assert(pageHTML().includes('>dry land</button>'));
 enter('sensation_s1');assert(!D[cur].d.length);assert(pageHTML().includes('term lookup'));
 click(pageHTML(),/onclick="(go[(][0-9]+[)])">awareness</);assert.equal(D[cur].l,'awareness_s2');
 enter('unpaired_s1');
 assert(!pageHTML().includes('sock_s1'));assert(pageHTML().includes('∖'));
 click(pageHTML(),/onclick="(go[(][0-9]+[)])">pair</);assert.equal(D[cur].l,'pair_s1');
 enter('water_s1');assert(pageHTML().includes('hydrogen_s1'));assert(world().includes('Mathematical kernel'));
 click(world(),/onclick="(pOpen[(]'math'[)])"/);assert.equal(P.id,'math');
 assert(pOutput('math').includes(id('water_s1'))&&!pOutput('math').includes(id('organism_s1')));
 pListing('out');assert($('pRows').innerHTML.includes('pRow'));closeModal();
 for(const m of K.modules)pOpen('part-'+m.id);
 for(const x of ['nand','full','experience','grammar',gId(GR.by.get('the')),'fields'])pOpen(x);
 gProbe();closeModal();licenses();assert($('dbody').innerHTML.includes('Princeton'));closeModal();
 pRoute('#compact-shared~gamete_s1');assert.equal(D[cur].l,'gamete_s1');
 assert.equal(pInputs(cur).includes(id('unpaired_s1')),true);
 const from=cur;level(2);level(3);level(1);
 $('canvas').clientWidth=334;draw();
 for(const n of graph.nodes.filter(n=>n.depth===1))assert(n.cx*graph.z+graph.x>=0&&n.cx*graph.z+graph.x<=334);
 click(world(),/class="pName" onclick="(go[(][0-9]+[)])"/);assert(D[from].d.includes(cur));
 enter('electron_s1');assert(pageHTML().includes('Particle physics'));
 setMode(1);setMode(2);setMode(0);
 coverage();cvFind('sensation_s1');assert($('cvNow').innerHTML.includes('sensation_s1'));
 assert.equal(CV.max,check.starts);
 for(const [k,p] of check.thresholds)assert.equal(CV.v.findIndex((v,j)=>cvRate(j)>=k),p);
 for(const den of ['all','lexical']){
   cvSet('den',den);assert.equal(CV.v.at(-1),D.length);
   let rank=new Uint32Array(D.length),known=Array(CV.rows.length+1).fill(0);
   CV.rows.forEach(([i,t,d],k)=>{assert.equal(P.reverse[i].length,d);assert(!D[i].d.length);rank[i]=k+1});
   for(const i of R.order){
     for(const j of D[i].d)rank[i]=Math.max(rank[i],rank[j]);known[rank[i]]++
   }
   for(let k=1;k<known.length;k++)known[k]+=known[k-1];assert.deepEqual(known,CV.v)
 }
 cvLink(CV.rows[0][0]);assert.equal(cur,CV.rows[0][0]);
 for(const [key,val] of Object.entries(check.checks)){
   const i=id(key);assert.equal(pReach(i).length,val.downstream);
   assert.deepEqual(rDeps(i).map(j=>D[j].l),val.inputs)
 }
 let edges=0,inline=0,withLookups=0;
 for(const [i,d] of D.entries()){
   const [text,example,ts]=def(i);
   const {html:h,missing}=linked(i);const refs=new Set(missing);
   if(h.includes('class="term'))withLookups++;
   else assert(h.includes('gTagged')&&GR.zero.includes(i),d.l);
   assert.equal(h.replace(/<[^>]*>/g,''),esc(text));
   for(const [a,b,targets,k] of ts){
     assert(a>=0&&a<b&&b<=text.length);
     for(const j of targets){assert(D[j]);if(!k&&d.d.includes(j))refs.add(j);if(k===1)assert(!d.d.includes(j))}
   }
   assert.equal(refs.size,d.d.length);
   for(const j of d.d){assert(D[j].h<d.h);assert(refs.has(j));edges++}
   inline+=d.d.length-missing.length
 }
 assert.equal(edges,check.edges);assert.equal(inline,check.inline_edges);assert.equal(withLookups,check.inline_any);
 return {senses:D.length,edges,inline,withLookups,grammar:GR.zero.length,tree:'ok',navigation:'ok'}
 `;
 const test=new (Object.getPrototypeOf(async()=>{}).constructor)('document','window','location','history','localStorage','URL','setTimeout','assert','check','fs','path','work',body);
 console.log(await test(doc,win,{hash:''},{replaceState:noop,pushState:noop},{getItem:()=>null,setItem:noop},URL,fn=>fn(),assert,check,fs,path,work))
}
run().catch(e=>{console.error(e);process.exitCode=1});
