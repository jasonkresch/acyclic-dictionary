// Read the two immutable projections from the published English reader.
// Import the checked-in column decoder. No HTML scripts run.
const fs=require('node:fs'), path=require('node:path'), zlib=require('node:zlib');
const {createHash}=require('node:crypto');
const {strict:assert}=require('node:assert');
const [src,out]=process.argv.slice(2);
const bytes=fs.readFileSync(src);
assert.equal(createHash('sha256').update(bytes).digest('hex'),'045e17c7f7de5161c7f417f628b524c2c94368b5d93dfb547e008114ae0e3c70');
const decoder=fs.readFileSync(path.join(__dirname,'../../dictionary/reader/unpack.js'),'utf8');
const unpack=new Function(decoder+'\nreturn unpack;')();
const encoded=bytes.toString('utf8').match(/id="dataset">([^<]+)<\/script>/)[1];
const a=unpack(zlib.gunzipSync(Buffer.from(encoded,'base64')));
const starts=[], deps=[], E=a.entries;
let edges=0, gaps=0;
assert.equal(E.length,206941);
for(let i=0;i<E.length;i++){
  const [label,spelling,p,g,s,u,ok,id,t,c]=E[i];
  const [english,examples,tokens]=a.glosses[g];
  assert.equal(t,1);
  if(!ok)gaps++;
  if(s)starts.push({id,label,spelling,pos:['noun','verb','adjective','adverb','other'][p],concept:a.concepts[c],english,original:a.changes[i]?.[1]??english,examples});
  const d=s?[]:Array.from(new Set(tokens.flatMap(x=>x[2])));
  assert(d.every(j=>j>=0&&j<i));
  deps.push([s?id:null,d]);
  edges+=d.length;
}
assert.deepEqual([starts.length,edges,gaps],[3403,1129662,11]);
fs.mkdirSync(out,{recursive:true});
fs.writeFileSync(path.join(out,'projection.json'),JSON.stringify({starts,deps}));
console.log({senses:E.length,starts:starts.length,edges,gaps});
