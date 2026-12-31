const fs=require('node:fs'),assert=require('node:assert/strict'),zlib=require('node:zlib');
const doc=fs.readFileSync('dictionary/Acyclic-Dictionary-Shared.html','utf8');
assert(!/Former starting sense|Ranks 251|view-categories|500 English starts|Review former starts/i.test(doc));
const data=zlib.gunzipSync(Buffer.from(doc.split('id="dataset">')[1].split('</script>')[0],'base64'));
const info=JSON.parse(data.subarray(4,4+data.readUInt32LE(0)));
const off=4+data.readUInt32LE(0),names=JSON.parse(data.subarray(off+4,off+4+data.readUInt32LE(off)));
assert.doesNotMatch(doc,/Mathematical audit|12-context check|candidate for review|Save audit TSV|review only|Audit all \d/i);
const audit=JSON.parse(zlib.gunzipSync(Buffer.from(doc.split('const encodedAudit=[')[1].split('].join')[0].replaceAll(/[^A-Za-z0-9=+/]/g,''),'base64')));
assert.doesNotMatch(JSON.stringify(audit),/second review|needs review/i);
assert(!Object.hasOwn(audit,'review'));const summary=JSON.parse(fs.readFileSync('results/category/summary.json'));assert.equal(audit.senses.length,summary.starts+summary.unlinked);assert.equal(audit.forms.length,summary.grammar_forms);
const source=fs.readFileSync('dictionary/Acyclic-Dictionary-Shared-Coverage.html','utf8').split('<script>')[1].split('</script>')[0];
const nodes=new Map(),noop=()=>{};function element(id){if(!nodes.has(id))nodes.set(id,{innerHTML:'',value:'',classList:{add:noop,remove:noop},setAttribute:noop,click:noop});return nodes.get(id)}
const document={getElementById:element,querySelector:element,querySelectorAll:()=>[],createElement:()=>element('anchor')};
let exported;const link={createObjectURL:b=>{exported=b;return 'fake'},revokeObjectURL:noop};
const api=new Function('document','URL','setTimeout',source+';return {CV,cvSave,cvMove,cvSet,cvFind,cvRate,cvLabel,cvName,cvWord,cvExpand,cvRowClick,esc}')(document,link,noop);
assert.deepEqual(api.CV.all.current,info.coverage);
(async()=>{
for(const den of ['lexical','all']){
 api.cvSet('den',den);
 const body0=element('cvBody').innerHTML;
 assert(element('page').innerHTML.includes('href="Acyclic-Dictionary-Shared.html#view-grammar"'));
 assert(element('page').innerHTML.includes(summary.grammar_word_forms.toLocaleString('en-US')+' word forms'));
 assert(element('page').innerHTML.includes(summary.grammar_forms.toLocaleString('en-US')+' total entries'));
 if(den==='lexical'){
  const supplied=info.coverage.terms.filter(r=>r[3]);
  assert.equal(supplied.length,83);
  assert(body0.includes('id="cvInputs" hidden')&&body0.includes('aria-expanded="false"'));
  assert.equal((body0.match(/<li id="cvInput-/g)||[]).length,supplied.length);
  for(const [i,reach] of supplied){
   assert(body0.includes('<li id="cvInput-'+i+'">'+api.cvWord(i)));
   assert(body0.includes('>'+reach.toLocaleString('en-US')+'</span></li>'));
   api.cvFind(api.cvLabel(i));assert.equal(api.CV.k,0);assert.equal(element('cvInputs').hidden,false);
  }
  api.cvRowClick(0);assert.equal(element('cvInputs').hidden,true);
  api.cvExpand(true);api.cvSet('measure','derived');assert(element('cvBody').innerHTML.includes('aria-expanded="true"'));
  api.cvExpand(false)
 }else{
  assert(!body0.includes('id="cvToggle"')&&!body0.includes('id="cvInputs"'));assert.equal(api.CV.free,0)
 }
 for(const m of ['known','derived','nonterminal']){
  api.cvSet('measure',m);
  for(let k=0;k<=api.CV.max;k++){
   api.cvMove(k,true);assert.equal(element('cvRank').value,k);
   const x=info.coverage[den][k],known=m==='known',n=info.coverage[den].at(-1);
   assert.equal(api.cvRate(k),100*(known?x:x-k-api.CV.free)/(m==='nonterminal'?n-info.coverage.terms.length:n));
  }
 }
 const body=element('cvBody').innerHTML;
 for(const [i] of api.CV.rows){
   const name=names[i],id=api.cvLabel(i),word=api.cvWord(i);
   assert.equal(api.cvName(i),name);assert(word.includes('>'+api.esc(name)+'</a>'));
   assert(word.includes('href="Acyclic-Dictionary-Shared.html#'+encodeURIComponent(id)+'"'));
   assert(body.includes(word));api.cvFind(id);assert.equal(api.CV.rows[api.CV.k-1][0],i);assert(element('cvNow').innerHTML.includes(word))
 }
 for(const name of ['have in mind','form','human']){
   api.cvFind(name);assert.equal(names[api.CV.rows[api.CV.k-1][0]],name)
 }
 api.cvSave();const t=(await exported.text()).trimEnd().split('\n');assert.equal(t.length,api.CV.max+2);
 assert.deepEqual(t.slice(2).map(l=>l.split('\t')[1]),api.CV.rows.map(([i])=>api.cvLabel(i)));
 assert.deepEqual(t.slice(1).map(l=>Number(l.split('\t')[7])),info.coverage[den])
}
console.log('Full and standalone coverage match. Both exported tables and all ranks at all three measures passed. Plain spellings, exact links and export IDs passed.')
})()
