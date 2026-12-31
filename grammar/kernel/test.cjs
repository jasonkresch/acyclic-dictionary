// Exercise the shipped decoder and controls offline. No browser or npm modules required.
const fs=require('node:fs'), path=require('node:path'), assert=require('node:assert/strict');
const z=require('node:zlib');
const folder=process.argv[2]||path.join(__dirname,'results');
const html=fs.readFileSync(path.join(folder,'Kernel.html'),'utf8');
const source=html.split('<script>').at(-1).split('</script>')[0];
const el=new Map(),handlers={},fake=k=>{
 if(!el.has(k))el.set(k,{textContent:'',innerHTML:'',value:'',disabled:true,setAttribute(){},removeAttribute(){},remove(){}});
 return el.get(k)
};
fake('packed').textContent=html.split('id="packed">')[1].split('</script>')[0];
const document={getElementById:fake,addEventListener:(k,f)=>handlers[k]=f};
const window={addEventListener:(k,f)=>handlers[k]=f,scrollTo(){}};
const location={hash:''};
const run = Object.getPrototypeOf(async()=>{}).constructor;
const lessonRows=z.gunzipSync(fs.readFileSync(path.join(folder,'lessons.tsv.gz'))).toString().trimEnd().split('\n').slice(1);
const verify = new run('document','window','location','assert','records',source.replace('\nboot();','\nawait boot();') + String.raw`
assert.equal(O.length,records.length);
assert.equal(O.length,207657);
assert.equal(gram.length,703);
assert.equal(D.ordinary.length,93);
assert.equal(D.given.length,52);
assert.equal(D.clean.at(-1),O.filter(i=>!gap(i)).length);
assert.equal(D.totals.at(-1),O.length);
assert.equal(D.start.length,O.filter(i=>F[i]&4).length);
assert($('content').innerHTML.includes('The English kernel'));
for(let n=0;n<O.length;n++){
 const i=O[n],[step,id,kind,level,route,needs,am,out,ga,go]=records[n].split('\t');
 assert.equal(+step,n+1);
 assert.equal(id,D.labels[i]);
 assert.equal(+level,H[i]);
 assert.equal(!!(F[i]&4),route==='seed');
 assert.equal(!!(F[i]&8),route==='input');
 assert.equal(gap(i),+ga+2*(+go));
 assert.deepEqual(A[i].map(d=>D.labels[d]).sort(),needs?needs.split(' ').sort():[],id);
 assert(D.gloss[L[i]].trim(),id);
 let unknown=0,other=0,prev=0;
 const s=D.spans[L[i]];
 const text=Array.from(D.gloss[L[i]]);
 for(let p=0;p<s.length;p+=3){
  let [a,b,t]=[s[p],s[p+1],s[p+2]];
  assert(a>=prev && b>a && b<=text.length,id);prev=b;
  if(t>=2)assert(A[i].includes(t-2),id);
  else if(t===1){unknown++;assert(gapPanel(i,p).includes('<a '),id)}
  else other++;
 }
 assert.equal(unknown,+am,id);assert.equal(other,+out,id);
}
for(const id of ['to_g1','every_g1','person_s1','person_s4','face_s1','head_s1','lisp_s1','object_s1','find_s4','have_s2','sage_s1','water_s1','one_s3','do_g1','is_g1']){
 assert(idx.has(id),id);location.hash='#'+id;render();
 assert($('content').innerHTML.includes(id),id);
 assert($('content').innerHTML.includes('Learn first'));
 assert($('content').innerHTML.includes('Learn next'));
 const a=search(id);assert.equal(a[0],idx.get(id));
}
assert.equal(variants(idx.get('to_g1')).filter(gramId).length,16);
for (const i of gram.concat(D.ordinary)) {
 assert(gloss(i).length);
 assert(variants(i).includes(i));
 for(const j of A[i])assert(H[j]<H[i]);
}
location.hash='#lessons';render();
$('content').onchange({target:{id:'study',value:'grammar'}});
assert($('content').innerHTML.includes('of 703'));
location.hash='#kernel';render();
$('content').oninput({target:{id:'scale',value:0}});
assert($('figures').innerHTML.includes(fmt(D.totals[0])));
for (const k of ['given','plain','grammar','all']){
 $('content').onchange({target:{id:'filter',value:k}});
 assert($('content').innerHTML.includes('meanings'));
}
$('search').oninput({target:{value:'to_g3'}});
$('form').onsubmit({preventDefault(){}});
assert.equal(location.hash,'#to_g3');
console.log('Verified',O.length,'lessons,',D.edges,'edges, all tag flags, sense choices, search, start filters and coverage controls');
`);
verify(document,window,location,assert,lessonRows).catch(e=>{console.error(e);process.exitCode=1});
