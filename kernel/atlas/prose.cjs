// Test the packaged span renderer against every selected gloss without running the UI.
const fs=require('node:fs'),path=require('node:path'),zlib=require('node:zlib'),assert=require('node:assert/strict');
const [src,out]=process.argv.slice(2),body=fs.readFileSync(src,'utf8');
const unpack=new Function(fs.readFileSync(path.join(__dirname,'../../dictionary/reader/unpack.js'),'utf8')+';return unpack;')();
const pack=unpack(zlib.gunzipSync(Buffer.from(body.match(/id="dataset">([^<]+)</)[1],'base64')));
const patch=new Function(fs.readFileSync(path.join(__dirname,'links.js'),'utf8')+';return atlasLinks;')();
const fix=patch(pack,JSON.parse(fs.readFileSync(path.join(__dirname,'manner.json'))));
const D=pack.entries.map(([l,n,p,c,s])=>({l,n,p,c,s}));
const def=i=>pack.glosses[D[i].c],ids=new Map(D.map((r,i)=>[r.l,i]));
const get=(a,b)=>body.slice(body.indexOf(a),body.indexOf(b,body.indexOf(a)));
const esc=x=>String(x).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;').replaceAll("'","&#39;");
const methods=new Array(20).fill('term');
const f=new Function('D','def','code','esc','methodNames',
 get('function displayTokens(i){','function mapShell(')+get('function prose(i){','function section(')+get('function aSenseKey(i){','function aOrderInit()')+
 'let mode; return (i,k)=>{mode=k;return [prose(i),aSenseKey(i)]}')(D,def,j=>esc(D[j].l),esc,methods);
const key=ids.get('manner_s1');
let altered=0;
for(const i of fix.order){
 const [html]=f(i,0),[marked,lookup]=f(i,1);
 assert.equal(html,marked,D[i].l);
 assert.equal(html.replace(/<[^>]*>/g,''),esc(def(i)[0]),D[i].l);
 if(lookup)altered++;
 if(i===key){
  for(const [word,label] of [['done','do_s5'],['happens','happen_s1']]){
   assert(html.includes('onclick="go('+ids.get(label)+')">'+word+'</button>'));
   assert(lookup.includes('<b>'+word+'</b><span>'+label+'</span>'))
  }
 }
}
const result={wording_checked_each_mode:D.length,modes:['Plain','Labeled'],labeled_keys:altered,manner:def(key)[0],sense_ids:['do_s5','happen_s1'],changed_links:fix.touched};
fs.writeFileSync(path.join(out,'wording.json'),JSON.stringify(result,null,2)+'\n');
console.log(result);
