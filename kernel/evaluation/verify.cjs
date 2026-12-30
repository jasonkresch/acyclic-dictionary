// Independent cross-check of the packaged annotation layer and all module subsets.
// Usage: node verify.cjs ENGLISH.html MATH.html starts.jsonl rows.jsonl results
const fs=require('node:fs'),zlib=require('node:zlib'),path=require('node:path');
const assert=require('node:assert/strict');
const [base,html,sourceFile,rowsFile,results]=process.argv.slice(2);
const get=p=>fs.readFileSync(p,'utf8');
const records=p=>get(p).trim().split('\n').map(x=>JSON.parse(x));
function payload(s,k){
  const p=s.split('id="'+k+'">');assert.equal(p.length,2);
  return p[1].split('</script>')[0]
}
const orig=get(base),page=get(html);
assert.equal(payload(page,'dataset'),payload(orig,'dataset'));
const {rows,modules,types,counts}=JSON.parse(zlib.gunzipSync(Buffer.from(payload(page,'kernelData'),'base64')));
const source=new Map(records(sourceFile).map(r=>[r.id,r]));
const annotated=new Map(records(rowsFile).map(r=>[r.id,r]));
const byid=new Map(rows.map(r=>[r.id,r]));
assert.deepEqual([source.size,annotated.size,byid.size,rows.length],[3403,3403,3403,3403]);
for(const [id,r] of byid){
 const a=annotated.get(id),s=source.get(id);
 for(const [k,v] of Object.entries(s))assert.deepEqual(a[k],v);
 for(const k of ['basis','syntax','formula','anchors','review','category','requires','reason'])assert.deepEqual(r[k],a[k]);
 assert.ok(r.direct<=r.reach && r.direct>=0 && r.reach<206941);
 assert.ok(r.bucket==='hold'||r.bucket===r.basis);
 const scope=r.requires.reduce((m,k)=>m|1<<modules.findIndex(x=>x.id===k),0);
 assert.equal(scope,r.mask);
 for(const k of r.requires)assert.ok(modules.some(m=>m.id===k))
}
const tests=get(path.join(results,'subsets.tsv')).trim().split('\n');
const names=tests.shift().split('\t');
assert.equal(tests.length,2**modules.length);
let checks=0;
for(const line of tests){
 const row=Object.fromEntries(line.split('\t').map((v,i)=>[names[i],v]));
 const allowed=new Set(row.modules.split(' ').filter(Boolean));
 const bins=Object.fromEntries(types.map(k=>[k,0]));
 const concepts=new Set;
 let proposed=0;
 for(const r of rows){
  const active=r.requires.every(m=>allowed.has(m));
  const k=active?r.bucket:'disabled';
  bins[k]++;
  if(active && annotated.get(r.id).status==='exact')proposed++;
  if(['derived','primitive'].includes(k))concepts.add(source.get(r.id).concept)
 }
 assert.equal(concepts.size,+row.candidate_concepts);
 assert.equal(proposed,+row.proposed_exact);
 assert.equal(bins.derived+bins.primitive,+row.retained_candidates);
 assert.equal(rows.length-bins.derived,+row.remaining_if_derived_accepted);
 assert.equal(rows.length-bins.derived-bins.primitive,+row.remaining_if_all_retained_accepted);
 for(const k of types)assert.equal(bins[k],+row[k]);
 assert.deepEqual(counts[+row.mask],types.map(k=>bins[k]));
 checks++
}
const v={englishDatasetByteIdentical:true,englishStartsMatched:source.size,annotationsMatched:rows.length,
    allSubsetsVerified:checks,validationScope:"Structural and numerical checks only. Semantic adequacy remains open."};
console.log(JSON.stringify(v,null,2));
