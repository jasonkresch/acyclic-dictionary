// Exercise the HTML decoder, data, filtering and navigation without external dependencies.
const assert=require('node:assert/strict'), fs=require('node:fs'),path=require('node:path');
const dir=process.argv[2]||path.join(__dirname,'results');
const get=file=>fs.readFileSync(path.join(dir,file),'utf8');
const html=get('Usage.html'),code=html.split('<script>').at(-1).split('</script>')[0];
const nodes=new Map(),document={getElementById(id){
 if(!nodes.has(id))nodes.set(id,{id,innerHTML:'',textContent:'',value:'',remove(){},scrollIntoView(){}});
 return nodes.get(id)
}};
document.getElementById('data').textContent=html.split('id="data" type="application/octet-stream">')[1].split('</script>')[0];
const run=Object.getPrototypeOf(async()=>{}).constructor;
const verify=new run('document','assert','report',code.replace('\nboot();','\nawait boot();')+String.raw`
assert.equal(Object.keys(db.supplemental).length,107);assert.equal(db.senses.length,704);assert.equal(byForm.size,163);
assert(subset.length>0);assert($('list').innerHTML.includes('moment'));
let observed={},all=0,reads=0,scoped=0;
for(let i=0;i<db.records.length;i++){
 const [keys,txt,a]=db.records[i],letters=Array.from(txt);let end=0;
 assert(a.length%5===0&&keys.length);
 for(let z=0;z<a.length;z+=5){
  const start=a[z],stop=a[z+1],sid=a[z+2],tier=a[z+3],reason=a[z+4],form=letters.slice(start,stop).join('').toLowerCase();
  assert(start>=end&&stop>start&&stop<=letters.length);end=stop;
  if(tier===7||tier===8){const extra=db.supplemental[keys[0]+'#'+start];assert(extra&&extra.length===5&&extra.every(Boolean))}
  assert(db.reasons[reason]&&db.tiers[tier]);all++;
  if(byForm.has(form))scoped++;
  if(sid){assert.equal(db.senses[sid][1],form);assert(tier<3);reads++}
  else assert(tier>=3);
  observed[db.tiers[tier]]=(observed[db.tiers[tier]]||0)+1;
 }
}
assert.deepEqual(observed,report.counts);
assert.equal(all,report.total);assert.equal(scoped,report.listed);assert.equal(reads,report.proposed);
$('query').value='present_moment_s1';search();assert.equal(subset.length,1);
assert($('reading').innerHTML.includes('specified time point'));
const rec=subset[0][0];show(rec,5);assert($('reading').innerHTML.includes('proximal reference'));
$('form').value='of';$('form').onchange();assert(subset.length>10000);
$('next').onclick();assert.equal(offset,limit);$('back').onclick();assert.equal(offset,0);
$('sense').value=byForm.get('of')[0];search();assert(subset.length);
$('form').value='';$('form').onchange();$('tier').value='2';search();
assert.equal(subset.reduce((p,x)=>p+x[1].length,0),observed.tentative);
$('tier').value='open';search();assert.equal(subset.reduce((p,x)=>p+x[1].length,0),all-reads);
$('form').value='';$('tier').value='8';search();assert($('reading').innerHTML.includes('Proposed addition'));
console.log(all,'uses checked,',reads,'mapped, controls passed');
`);
verify(document,assert,JSON.parse(get('summary.json'))).catch(err=>{console.error(err);process.exitCode=1});
