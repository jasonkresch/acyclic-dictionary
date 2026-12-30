// Pack only the selected gloss, word links, examples and notation for each sense.
const fs=require('node:fs'),path=require('node:path'),zlib=require('node:zlib'),assert=require('node:assert/strict');
const dir=process.argv[2],to=f=>path.join(dir,f);
const rows=fs.readFileSync(to('input.jsonl'),'utf8').trimEnd().split('\n').map(s=>JSON.parse(s));
const index=new Map(rows.map((r,i)=>[r[0],i])),info=JSON.parse(fs.readFileSync(to('info.json')));
const id=l=>{assert(index.has(l),l);return index.get(l)};
const n=rows.length;assert.equal(index.size,n);
const changes=['pairs.json','self.json'].flatMap(file=>JSON.parse(fs.readFileSync(path.join(__dirname,file))));
const patches=new Map();info.usage={};
for(const edit of changes)for(const label of edit.labels){
 const i=id(label),r=rows[i];
 assert(!patches.has(i));patches.set(i,edit);
 r[4]=edit.text;r[5]=[...new Set(edit.spans.map(t=>id(t[1])))];r[6]=false;
 if(r[7])assert.equal(edit.formula,r[7].formula);
 r[7]=edit.formula?{formula:edit.formula,note:edit.note,modules:edit.modules,anchors:r[7]?.anchors||[],contextual:true}:null;
 if(!r[7]&&edit.note)info.usage[i]=edit.note;
 r[8]=null;r[9]=edit.example||'';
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
const upstream=i=>{
 const s=new Set(rows[i][5]);for(const j of s)for(const k of rows[j][5])s.add(k);return s
};
for(const [i] of patches){
 const s=upstream(i);for(const j of s)assert(rows[i][3]!==rows[j][3],rows[i][0]+' returns to '+rows[j][0]);
}
for(const [i] of terms)assert(!patches.has(i),'no new stops');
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
 thresholds:[50,90,95,99].map(p=>[p,info.coverage.lexical.findIndex(x=>100*x>=p*n)]),changed:[...patches.keys()].map(i=>rows[i][0]),checks:{}};
for(const l of ['unpaired_s1','paired_s1','pair_s1','sock_s1','hosiery_s1','gamete_s1','organism_s1','pour_out_s2']){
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
 let at=0;const changed=orig&&!formula&&ds.length&&orig.some(s=>s[2].some(j=>!ds.includes(j)));
 const ts=changed?align(i):orig||align(i);
 for(const [a,b,refs,k] of ts){
   if(a<at||b<=a||b>t.length)continue;
   const targets=[...new Set(refs.filter(j=>rows[j]&&j!==i))];
   if(!targets.length&&k!==3)continue;
   const codes=targets.map(j=>{if(ds.includes(j)){shown.add(j);return j+1}return -(j+1)});
   spans.push([a,b,codes]);at=b
 }
 const missing=ds.filter(j=>!shown.has(j));
 if(patches.has(i))assert(!missing.length,l+' '+missing.map(j=>rows[j][0]));
 return [spans,missing]
}
const spellings=[],glosses=[],examples={},annotations={},overrides={},memo=new Map();
const seq=[],groups=[],reading=[],flags=[],num=[],gap=[],width=[],code=[],many=[],orphans=[];
let inline=0,linked=0,refs=0,grammar=0;
for(let i=0;i<n;i++){
 const [l,name,pos,g,t,ds,s,f,orig,ex]=rows[i];
 const [spans,missing]=display(i);
 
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
   for(const [a,b,targets] of spans){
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
Object.assign(audit,{inline_edges:inline,inline_active:linked,inline_any:refs,only_grammar_spans:grammar});
console.log(audit);
fs.writeFileSync(to('audit.json'),JSON.stringify(audit,null,2)+'\n');
fs.writeFileSync(to('unaligned.jsonl'),orphans.map(x=>JSON.stringify(x)).join('\n'));
function packed(v){
 const a=[];for(let x of v){assert(Number.isInteger(x)&&x>=0);while(x>=128){a.push(x&127|128);x>>>=7}a.push(x)}
 return Buffer.from(a)
}
function repeat(v){const seen=new Set();return packed(v.map(x=>{if(seen.has(x))return x+1;assert.equal(seen.size,x);seen.add(x);return 0}))}
const chunks=[];
for(const col of [info,spellings,packed(seq),repeat(groups),repeat(reading),Buffer.from(flags),glosses,examples,packed(num),packed(gap),packed(width),packed(code),many,overrides,annotations]){
 const bytes=Buffer.isBuffer(col)?col:Buffer.from(JSON.stringify(col)),header=Buffer.alloc(4);
 header.writeUInt32LE(bytes.length);chunks.push(header,bytes)
}
fs.writeFileSync(to('data.gz'),zlib.gzipSync(Buffer.concat(chunks),{level:9}));
