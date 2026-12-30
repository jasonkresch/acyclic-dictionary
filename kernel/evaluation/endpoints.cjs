// Identify nonstarting entries whose nonempty sets of reachable starts
// are contained in the provisional candidates. Cross-check by set propagation.
const {strict:assert}=require('node:assert');
const fs=require('node:fs'), path=require('node:path'), zlib=require('node:zlib');
const [base,report]=process.argv.slice(2);
const unpack=new Function(fs.readFileSync(path.join(__dirname,'../../dictionary/reader/unpack.js'),'utf8')+'\nreturn unpack;')();
const b=fs.readFileSync(base,'utf8').match(/id="dataset">([^<]+)<\/script>/)[1];
const dict=unpack(zlib.gunzipSync(Buffer.from(b,'base64')));
const summary=JSON.parse(fs.readFileSync(path.join(report,'summary.json')));
const expected=JSON.parse(fs.readFileSync(path.join(report,'reading.json')));
const selected=new Set(summary.candidates),proof=new Map;
const results=[['label','definition','reachable_starts','active_references','unlinked_spans_and_methods']];
const methods=['manual','automatic','inferred','grammar','punctuation','unresolved','mixed','other','inline','rewrite','alternative','repair'];
for(const [i,e] of dict.entries.entries()){
 const [label,,,gloss,start]=e;
 if(start){if(selected.has(label))proof.set(i,[label]);continue}
 const [text,,tokens]=dict.glosses[gloss];
 const deps=Array.from(new Set(tokens.flatMap(t=>t[2])));
 if(!deps.every(j=>proof.has(j)))continue;
 const labels=Array.from(new Set(deps.flatMap(j=>proof.get(j)))).sort();
 proof.set(i,labels);
 if(!labels.length)continue;
 const skipped=tokens.filter(t=>!t[2].length&&t[3]!==4).map(([a,b,,k])=>text.slice(a,b)+' ['+methods[k]+']');
 results.push([label,text,labels.join(' '),deps.map(j=>dict.entries[j][0]).join(' '),skipped.join(' · ')])
}
assert.equal(results.length-1,expected.self_contained.only_selected_starts);
assert.equal(proof.size,results.length-1+expected.self_contained.already_no_starts+selected.size);
fs.writeFileSync(path.join(report,'endpoints.tsv'),results.map(t=>t.join('\t')).join('\n')+'\n');
