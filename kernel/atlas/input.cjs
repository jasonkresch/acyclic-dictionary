const fs=require('node:fs'), path=require('node:path'), zlib=require('node:zlib'),assert=require('node:assert/strict');
const bytes=fs.readFileSync(process.argv[2]);
assert.equal(require("node:crypto").createHash("sha256").update(bytes).digest('hex'),'045e17c7f7de5161c7f417f628b524c2c94368b5d93dfb547e008114ae0e3c70');
const unpack=new Function(fs.readFileSync(path.join(__dirname,'../../dictionary/reader/unpack.js'),'utf8')+'\nreturn unpack;')();
const data=unpack(zlib.gunzipSync(Buffer.from(bytes.toString('utf8').match(/id="dataset">([^<]+)<\/script>/)[1],'base64')));
const e=data.entries.map(([label,spelling,p,g,s,u,ok,id,t,c],i)=>{
const [english,examples]=data.glosses[g];return {id,label,spelling,pos:['noun','verb','adjective','adverb','other'][p],concept:data.concepts[c],start:!!s,english,original:data.changes[i]?.[1]??english,examples};
}).sort((a,b)=>a.id<b.id?-1:1);
assert.equal(e.length,206941);
const out=fs.createWriteStream(process.argv[3]);
for(let r of e)out.write(JSON.stringify(r)+'\n');out.end();
