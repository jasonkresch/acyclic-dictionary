// Pack only the selected gloss, word links, examples and notation for each sense.
const fs=require('node:fs'),path=require('node:path'),zlib=require('node:zlib'),assert=require('node:assert/strict');
const dir=process.argv[2],to=f=>path.join(dir,f);
const rows=fs.readFileSync(to('input.jsonl'),'utf8').trimEnd().split('\n').map(s=>JSON.parse(s));
const index=new Map(rows.map((r,i)=>[r[0],i])),info=JSON.parse(fs.readFileSync(to('info.json')));
const id=l=>{assert(index.has(l),l);return index.get(l)};
const n=rows.length;assert.equal(index.size,n);
const snapshot=process.argv[3]==='--audited';
const patches=new Map(),review=new Map(),touched=new Set(),sources={};
let report={};
if(snapshot){
 // This snapshot already includes the preceding edition's corrections.
 for(const r of rows)r.plan=r[8];
}else{
const changes=['pairs.json','self.json','resolve.json'].flatMap(file=>JSON.parse(fs.readFileSync(path.join(__dirname,file))));
info.usage={};
for(const edit of changes)for(const label of edit.labels){
 const i=id(label),r=rows[i];
 assert(!patches.has(i));patches.set(i,edit);
 r[4]=edit.text;r[5]=[...new Set(edit.spans.map(t=>id(t[1])))];r[6]=false;
 if(r[7])assert.equal(edit.formula,r[7].formula);
 r[7]=edit.formula?{formula:edit.formula,note:edit.note,modules:edit.modules,anchors:r[7]?.anchors||[],contextual:true}:null;
 if(!r[7]&&edit.note)info.usage[i]=edit.note;
 r[8]=null;r[9]=edit.example||(label.startsWith('sense_s')?r[9]:'');
}
// Retarget only the reviewed sense tokens. A lookup stays a lookup. Change
// the actual lexical edge whenever a token was a required input.
report={entries:0,changed:0,active:0,lookups:0,uncertain:0,auxiliary_tokens:0,auxiliary_entries:0,auxiliary_edges_removed:0};
const lines=fs.readFileSync(path.join(__dirname,'sense-review.tsv'),'utf8').trimEnd().split('\n');
for(const line of lines.slice(1)){
 const [l,from,to,reason]=line.split('\t'),i=id(l),r=rows[i],a=id(from),b=id(to);
 assert(!review.has(i)&&!patches.has(i));
 assert(rows[a][1]==='sense'&&rows[b][1]==='sense'&&reason);
 const active=r[5].includes(a),spans=(r[8]||[]).filter(s=>s[2].includes(a));
 assert(spans.length||active,l);
 const uncertain=reason.startsWith('Uncertain.');
 review.set(i,{target:b,method:uncertain?14:12});
 for(const s of spans){
   assert.equal(s[3],2);
   s[2]=s[2].map(j=>j===a?b:j);s[3]=review.get(i).method
 }
 report.entries++;if(uncertain)report.uncertain++;
 if(a!==b){
   touched.add(i);report.changed++;report[active?'active':'lookups']++;
   if(active)r[5]=[...new Set(r[5].map(j=>j===a?b:j))];
 }
}
assert.equal(review.size,268);
for(let i=0;i<n;i++){
 const r=rows[i];
 if(r[5].some(j=>rows[j][1]==='sense')||(r[8]||[]).some(s=>s[2].some(j=>rows[j][1]==='sense')))assert(review.has(i),r[0]);
}
// The opening headword in this supplied gloss repeats the selected meaning.
const have=rows[id('have_s2')];
assert(have[6]&&have[4].startsWith('have or possess'));
have[8]=have[8].filter(([a,b])=>a!==0||b!==4);

// The archived gloss sometimes uses the same have label for a main verb
// and the perfect auxiliary. Keep any separate lexical use, even in one gloss.
const auxiliary=new Map(),slots=new Set();
for(const line of fs.readFileSync(path.join(__dirname,'perfect.tsv'),'utf8').trimEnd().split('\n').slice(1)){
 const [l,a,phrase]=line.split('\t'),t=rows[id(l)][4];
 assert.equal(t.slice(+a,+a+phrase.length),phrase);
 if(!auxiliary.has(t))auxiliary.set(t,new Set());
 auxiliary.get(t).add(+a);
}
for(const [i,r] of rows.entries()){
 const positions=auxiliary.get(r[4]);if(!positions||!r[8])continue;
 const tags=[],was=new Set();
 for(const s of r[8]){
   const [a,b,refs,k]=s;
   if(!positions.has(a)||k!==2||refs.length!==1)continue;
   if(!/^(?:has|have|having|had)$/i.test(r[4].slice(a,b)))continue;
   const j=refs[0];if(rows[j][1]!=='have'||rows[j][2]!=='verb')continue;
   slots.add(r[4]+'@'+a);report.auxiliary_tokens++;was.add(j);
   s[2]=[];s[3]=3;tags.push(s)
 }
 if(!tags.length)continue;
 touched.add(i);report.auxiliary_entries++;
 for(const j of was)if(r[5].includes(j)&&!r[8].some(s=>s[2].includes(j))){
   r[5]=r[5].filter(k=>k!==j);report.auxiliary_edges_removed++;
   assert(r[5].length,r[0]);
 }
 r.aux=tags
}
assert.equal(slots.size,605);
}
// Apply the reviewed reading to the graph before computing any rankings.
const overlay=JSON.parse(fs.readFileSync(to('plan.json')));
for(const [sid,[text,inputs,spans]] of Object.entries(overlay)){
 const i=Number(sid),r=rows[i];
 if(snapshot){
   assert(inputs.length>0 && !r[7],r[0]);
   r[6]=false;
 }else assert.equal(Boolean(r[5].length),Boolean(inputs.length),r[0]);
 r[4]=text;r[5]=inputs;r.plan=spans;touched.add(i);
 if(!snapshot&&r[0]==='electric_potential_s1'){
   r[7].note='For an electrostatic field, choose zero at the reference point. The integral gives the change in potential from a to b in volts.'
 }
}
if(snapshot){
 info.illustrations=JSON.parse(fs.readFileSync(to('illustrations.json')));
 report=JSON.parse(fs.readFileSync(to('summary.json')));
}
const rev=Array.from({length:n},()=>[]),deg=new Uint16Array(n),order=[],terms=[],depth=new Uint16Array(n);
let edges=0;
for(let i=0;i<n;i++){
 const r=rows[i],ds=r[5];deg[i]=ds.length;edges+=ds.length;
 assert.equal(new Set(ds).size,ds.length);
 for(const j of ds)rev[j].push(i);
 if(!ds.length){order.push(i);terms.push([i,0,rev[i].length,r[6]?0:r[7]?1:2])}
}
for(const i of order)for(const j of rev[i]){
 depth[j]=Math.max(depth[j],depth[i]+1);if(!--deg[j])order.push(j)
}
assert.equal(order.length,n,'Cycle');
// Exact reach is computed once at build time for every word in the reader.
const downstream=JSON.parse(require('node:child_process').execFileSync('python3',[path.join(__dirname,'reach.py')],{
 input:JSON.stringify([rows.map(r=>r[5]),order]),maxBuffer:8<<20,encoding:'utf8'}));
const reuse=rev.map(users=>new Set(users.map(i=>rows[i][3])).size);
const sample=new Set(rows.map(r=>r[9].toLowerCase().trim()).filter(Boolean));
const names=new Set(rows.map(r=>r[1].toLowerCase())),frequency=new Map();
const maxWords=Math.max(...[...names].reduce((s,w)=>s.add(w.split(' ').length),new Set()));
for(const text of sample){
 const words=text.match(/[a-z0-9]+(?:['-][a-z0-9]+)*/g)||[],seen=new Set();
 for(let k=0;k<words.length;k++){
   let phrase='';
   for(let q=k;q<Math.min(k+maxWords,words.length);q++){
     phrase+=(q===k?'':' ')+words[q];
     if(names.has(phrase))seen.add(phrase)
   }
 }
 for(const w of seen)frequency.set(w,(frequency.get(w)||0)+1)
}
const familiarity=rows.map(r=>frequency.get(r[1].toLowerCase())||0);
info.exampleCount=sample.size;

const upstream=i=>{
 const s=new Set(rows[i][5]);for(const j of s)for(const k of rows[j][5])s.add(k);return s
};
for(const [i] of patches){
 const s=upstream(i);for(const j of s)assert(rows[i][3]!==rows[j][3],rows[i][0]+' returns to '+rows[j][0]);
}
for(const [i] of terms)assert(!patches.has(i),'no new stops');
if(snapshot)for(const i of touched)assert(rows[i][5].length,'empty definition');
// Exact reach, one bit per zero-input sense. Count each distinct user once.
const reach=Array(n).fill(0n);
terms.forEach(([i],k)=>reach[i]=1n<<BigInt(k));
const freq=new Map();
for(const i of order){
 for(const j of rows[i][5])reach[i]|=reach[j];
 freq.set(reach[i],(freq.get(reach[i])||0)+1)
}
terms.forEach((t,k)=>{t[1]=-1;t[2]=rev[t[0]].length});
for(const [mask,count] of freq){
 let bits=mask,base=0;
 while(bits){
   let word=Number(bits&0xffffffffn);
   while(word){const k=31-Math.clz32(word&-word);terms[base+k][1]+=count;word&=word-1}
   bits>>=32n;base+=32
 }
}
for(const [i,used] of terms)assert.equal(downstream[i],used,rows[i][0]);
terms.sort((a,b)=>b[1]-a[1]||(rows[a[0]][0]<rows[b[0]][0]?-1:1));
function cumulative(all){
 const rank=new Uint32Array(n),count=[0];let k=0;
 for(const [i,,,s] of terms)if(all||!s){rank[i]=++k;count.push(0)}
 for(const i of order){
   for(const j of rows[i][5])rank[i]=Math.max(rank[i],rank[j]);
   count[rank[i]]++
 }
 for(let i=1;i<count.length;i++)count[i]+=count[i-1];
 assert.equal(count.at(-1),n);
 return count
}
info.coverage={terms,lexical:cumulative(false),all:cumulative(true)};
const audit={senses:n,edges,starts:terms.filter(r=>!r[3]).length,models:terms.filter(r=>r[3]===1).length,unlinked:terms.filter(r=>r[3]===2).length,
 longest:depth.reduce((a,b)=>Math.max(a,b)),mean:depth.reduce((a,b)=>a+b)/n,
 thresholds:[50,90,95,99].map(p=>[p,info.coverage.lexical.findIndex(x=>100*x>=p*n)]),changed:[...new Set([...patches.keys(),...touched])].map(i=>rows[i][0]),review:report,examples:sample.size,sources,checks:{}};
for(const l of [...(snapshot?['hops_s1','hop_s2','beer_s1']:[]),'act_s1','act_s2','consist_s1','consist_s4','sexual_s2','involve_s5','have_s2','sense_s1','sense_s2','sense_s3','sense_s4','sense_s5','unpaired_s1','paired_s1','pair_s1','sock_s1','hosiery_s1','gamete_s1','organism_s1','pour_out_s2']){
 const i=id(l),s=new Set(rev[i]);for(const j of s)for(const k of rev[j])s.add(k);
 const up=upstream(i);
 audit.checks[l]={inputs:rows[i][5].map(j=>rows[j][0]),downstream:s.size,depth:depth[i],requires_sock:up.has(id('sock_s1')),requires_hosiery:up.has(id('hosiery_s1'))}
}
for(const l of ['paired_s1','unpaired_s1','gamete_s1']){
 assert(!audit.checks[l].requires_sock&&!audit.checks[l].requires_hosiery,l)
}
// Supply spelling matches only within an entry's declared inputs. Preserve source
// annotations for unchanged glosses, including reference-only and grammar spans.
const lookups={leg_s1:['human_s4','limb_s1','knee_s1','ankle_s1','part_s3'],spoken_s1:['express_s4','speech_s2'],establish_s3:['show_s7','evidence_s1','valid_s1']};
const irregular={life:'lives',thief:'thieves',sew:'sewn',rebuild:'rebuilt',dwell:'dwelt',thallus:'thalli',cactus:'cacti',wolf:'wolves',alga:'algae',flagellum:'flagella',hoof:'hooves',vertebra:'vertebrae',clergyman:'clergymen',mean:'meant',withdraw:'withdrew withdrawn',leaf:'leaves',fungus:'fungi',teach:'taught',bear:'borne born bore',lead:'led',larva:'larvae',genus:'genera',sorus:'sori',grind:'ground',overthrow:'overthrew overthrown',half:'halves',understand:'understood',shoot:'shot',drink:'drank drunk',throw:'threw thrown',fight:'fought',forbid:'forbids forbade forbidden',underlie:'underlies underlay underlying',equip:'equipped equipping',win:'won winning',stimulus:'stimuli','2nd':'second','7th':'seventh',be:'is are was were been being am',have:'has had having',do:'did done does doing',make:'made',feel:'felt',give:'gave given',take:'took taken',hold:'held',see:'saw seen',bring:'brought',keep:'kept',know:'known knew',find:'found',lose:'lost',think:'thought',write:'wrote written',go:'went gone',put:'putting',run:'ran running',person:'people',child:'children',woman:'women',man:'men',foot:'feet',tooth:'teeth',body:'bodies',mouse:'mice',leave:'left',eat:'ate eaten',get:'got getting gotten',use:'used using',come:'came',say:'said',begin:'begun began beginning',set:'setting',build:'built',lie:'lay lain lying',grow:'grew grown',die:'dying',strike:'struck',break:'broke broken',send:'sent',rise:'rose risen',speak:'spoke spoken',cut:'cutting',move:'moved moving',carry:'carried carries',sit:'sat sitting',stand:'stood',sell:'sold',buy:'bought',choose:'chose chosen',read:'read',pay:'paid',become:'became',drive:'drove driven',fall:'fell fallen',fly:'flew flown',draw:'drew drawn',wear:'worn wore'};
function forms(w){
 if(w.includes(' ')){
   const tokens=w.split(' ');
   const out=new Set([w]);
   for(const k of [0,tokens.length-1])for(const f of forms(tokens[k]))out.add(tokens.with(k,f).join(' '));
   return [...out]
 }
 const a=[w,...(irregular[w]||'').split(' ').filter(Boolean),w+'s',w+'es',w+'ed',w+'ing',w+'er',w+'est'];
 if(w.endsWith('e'))a.push(w+'d',w.slice(0,-1)+'ing',w+'r',w+'st');
 if(w.endsWith('y'))for(const x of ['ies','ied','ier','iest'])a.push(w.slice(0,-1)+x);
 if(/[^aeiou][aeiou][b-df-hj-np-tv-z]$/.test(w))for(const x of ['ing','ed','er','est'])a.push(w+w.at(-1)+x);
 return a
}
function align(i){
 const [l,,,group,text,ds,start]=rows[i],lower=text.toLowerCase(),options=[];
 const add=(word,j,priority)=>{
   let at=-1;while((at=lower.indexOf(word,at+1))>=0){
     const b=at+word.length;
     if(/[a-z0-9]/.test(lower[at-1]||'')||/[a-z0-9]/.test(lower[b]||''))continue;
     options.push([at,b,j,priority])
   }
 };
 if(patches.has(i)){
   for(const [word,key] of patches.get(i).spans)add(word.toLowerCase(),id(key),4)
 }else{
   for(const j of start?(lookups[l]||[]).map(id):ds){
     const w=rows[j][1].toLowerCase();
     if(w.includes('-'))for(const f of forms(w.replaceAll('-',' ')))add(f,j,2);
     if(w.includes(' '))add(w.replaceAll(' ','-'),j,2);
     if(w.includes("'"))add(w.replaceAll("'","’"),j,2);
     for(const f of forms(w))add(f,j,f===w?3:1);
   }
   if(l==='organism_s1')add('living',id('alive_s1'),4)
 }
 const chosen=[];
 options.sort((a,b)=>b[3]-a[3]||(b[1]-b[0])-(a[1]-a[0]));
 for(const [a,b,j,p] of options){
   if(chosen.some(([x,y])=>a<y&&b>x))continue;
   if(options.some(([x,y,k,q])=>a===x&&b===y&&j!==k&&p===q))continue;
   chosen.push([a,b,[j],0])
 }
 return chosen.sort((a,b)=>a[0]-b[0])
}
// Separate grammar (0), active (positive) and reference-only (negative) targets.
// Multiple links on one surface span are kept together in a chooser.
function display(i){
 const [l,,,,t,ds,,formula,orig]=rows[i],spans=[],shown=new Set();
 if(rows[i].plan){
   for(const [a,b,refs,k,method] of rows[i].plan){
     const codes=refs.map(j=>{if(ds.includes(j)){shown.add(j);return j+1}return -(j+1)});
     assert.equal(k,codes.length?codes.some(x=>x>0)?0:1:3,l);
     spans.push([a,b,codes,method])
   }
   return [spans,ds.filter(j=>!shown.has(j))]
 }
 let at=0;const changed=orig&&!formula&&ds.length&&orig.some(s=>s[2].some(j=>!ds.includes(j)));
 let ts=changed?align(i):orig||align(i);
 if(changed&&rows[i].aux){
   const tags=rows[i].aux;
   ts=[...ts.filter(([a,b])=>!tags.some(([x,y])=>a<y&&b>x)),...tags].sort((a,b)=>a[0]-b[0]);
 }
 for(const [a,b,refs,k] of ts){
   if(a<at||b<=a||b>t.length)continue;
   const targets=[...new Set(refs.filter(j=>rows[j]&&j!==i))];
   if(!targets.length&&k!==3)continue;
   const codes=targets.map(j=>{if(ds.includes(j)){shown.add(j);return j+1}return -(j+1)});
   let source=k===3?3:ts===orig?k:9;
   if(review.get(i)&&targets.includes(review.get(i).target))source=review.get(i).method;
   spans.push([a,b,codes,source]);at=b
 }
 const missing=ds.filter(j=>!shown.has(j));
 if(patches.has(i))assert(!missing.length,l+' '+missing.map(j=>rows[j][0]));
 return [spans,missing]
}
const spellings=[],glosses=[],examples={},annotations={},overrides={},memo=new Map();
const seq=[],groups=[],reading=[],flags=[],num=[],gap=[],width=[],code=[],methods=[],many=[],orphans=[];
let inline=0,linked=0,refs=0,grammar=0;
audit.grammar_added=0;audit.grammar_forms={};
const grammarEntries=new Set;
// A replacement gloss may have lost its original function-word annotations.
// Only fill gaps. Never split a multiword expression or change a word edge.
const functionWord=/(?<![\w'-])(?:a|an|the|and|or|of|in|on|as|to|at|by|from|with|without|that|which|who|whom|whose|what|it|its|their|they|them|this|these|how|when|where|is|are|was|were|be|been|if|than|either|whether|so|into|for|between|each|one another|per|can(?= (?:act|be|have|do|make|move|use)\b))(?![\w'-])/gi;
for(let i=0;i<n;i++){
 const [l,name,pos,g,t,ds,s,f,orig,ex]=rows[i];
 const [spans,missing]=display(i);
 {
   for(const {0:word,index:a} of t.matchAll(functionWord)){
     const b=a+word.length;
     if(word!==word.toLowerCase()&&!['to','of'].includes(word.toLowerCase())&&
         (a!==0||word==='A'&&/^(?:A [A-Z0-9]|A [+-])/.test(t)||word.length>1&&word.toUpperCase()===word))continue;
     if(spans.some(([x,y])=>a<y&&b>x))continue;
     spans.push([a,b,[],3]);audit.grammar_added++;grammarEntries.add(i);
     const key=word.toLowerCase();audit.grammar_forms[key]=(audit.grammar_forms[key]||0)+1
   }
   spans.sort((a,b)=>a[0]-b[0])
 }
 for(const [,,codes,source] of spans)if(codes.length){
   const count=sources[source]??={active:0,lookup:0};
   for(const code of codes)count[code>0?'active':'lookup']++
 }
 
 if(missing.length&&!f)orphans.push([l,t,missing.map(j=>rows[j][0])]);
 if(spans.some(s=>s[2].some(m=>m>0)))linked++;
 if(spans.some(s=>s[2].length))refs++;
 if(!spans.some(s=>s[2].length)&&spans.length)grammar++;
 inline+=ds.length-missing.length;
 const key=JSON.stringify([t,spans,ex]);
 let c=memo.get(key);
 if(c===undefined){
   c=glosses.length;memo.set(key,c);glosses.push(t);
   if(ex)examples[c]=ex;
   num.push(spans.length);let at=0;
   for(const [a,b,targets,method] of spans){
     methods.push(method);
     gap.push(a-at);width.push(b-a);at=b;
     if(targets.length>1){code.push(1);many.push(targets)}
     else{const x=targets[0]||0;code.push(x<0?1-2*x:2*x)}
   }
 }
 if(f)annotations[i]=f;
 const visible=[...new Set(spans.flatMap(x=>x[2].filter(k=>k>0).map(k=>k-1)))];
 // A single printed span may carry both a lookup and an active link.
 // In that case the word list is authoritative, independently of span order.
 const mixed=spans.some(([, ,a])=>a.some(x=>x>0)&&a.some(x=>x<0));
 if(mixed||visible.length!==ds.length||ds.some((j,k)=>visible[k]!==j))overrides[i]=ds;
 spellings.push(name);groups.push(g);reading.push(c);
 seq.push(+l.split('_s').at(-1));
 assert.equal(name.toLowerCase().replaceAll(' ','_')+'_s'+seq.at(-1),l);
 flags.push(['noun','verb','adjective','adverb'].indexOf(pos)+(s?4:0))
}
Object.assign(audit,{grammar_entries:grammarEntries.size,inline_edges:inline,inline_active:linked,inline_any:refs,only_grammar_spans:grammar});
console.log(audit);
fs.writeFileSync(to('audit.json'),JSON.stringify(audit,null,2)+'\n');
fs.writeFileSync(to('unaligned.jsonl'),orphans.map(x=>JSON.stringify(x)).join('\n'));
function packed(v){
 const a=[];for(let x of v){assert(Number.isInteger(x)&&x>=0);while(x>=128){a.push(x&127|128);x>>>=7}a.push(x)}
 return Buffer.from(a)
}
function repeat(v){const seen=new Set();return packed(v.map(x=>{if(seen.has(x))return x+1;assert.equal(seen.size,x);seen.add(x);return 0}))}
const chunks=[];
for(const col of [info,spellings,packed(seq),repeat(groups),repeat(reading),Buffer.from(flags),glosses,examples,packed(num),packed(gap),packed(width),packed(code),many,overrides,annotations,Buffer.from(methods),packed(reuse),packed(familiarity),packed(downstream)]){
 const bytes=Buffer.isBuffer(col)?col:Buffer.from(JSON.stringify(col)),header=Buffer.alloc(4);
 header.writeUInt32LE(bytes.length);chunks.push(header,bytes)
}
fs.writeFileSync(to('data.gz'),zlib.gzipSync(Buffer.concat(chunks),{level:9}));
