// Run in Node.js to check the compact reader against the standard export.
const fs = require('node:fs'), zlib=require('node:zlib'),assert=require('node:assert/strict');
const unpacker=fs.readFileSync(__dirname+'/unpack.js','utf8');
const unpack=Function(unpacker+'\nreturn unpack;')();
function read(path){const html=fs.readFileSync(path,'utf8');const encoded=html.match(/id="dataset">([^<]+)<\/script>/)[1];return {html:html.replace(encoded,''),raw:zlib.gunzipSync(Buffer.from(encoded,'base64'))}}
const std=read(process.argv[2]),small=read(process.argv[3]);
assert.equal(std.html.replace('async function boot(){',unpacker+'\nasync function boot(){').replace('const pack=await new Response(bytes).json();','const pack=unpack(new Uint8Array(await new Response(bytes).arrayBuffer()));'),small.html);
const a=JSON.parse(std.raw.toString()),b=unpack(small.raw);
assert.deepEqual(Object.keys(a).sort(),Object.keys(b).sort());
for(const k of Object.keys(a)){
 if(Array.isArray(a[k])){
   assert.equal(a[k].length,b[k].length);
   for(let n=0;n<a[k].length;n++)assert.equal(JSON.stringify(a[k][n]),JSON.stringify(b[k][n]),k+' '+n);
 } else assert.equal(JSON.stringify(a[k]),JSON.stringify(b[k]),k);
 console.log(k,Object.keys(b[k]).length,'match')
}
console.log('PASS. All six data collections match the standard export.');
