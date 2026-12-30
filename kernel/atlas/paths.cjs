// Compute shortest existing dependency paths from possible English bridges.
const fs=require('node:fs'),path=require('node:path'),zlib=require('node:zlib');
const unpack=new Function(fs.readFileSync(path.join(__dirname,'../../dictionary/reader/unpack.js'),'utf8')+'\nreturn unpack;')();
const data=unpack(zlib.gunzipSync(Buffer.from(fs.readFileSync(process.argv[2],'utf8').match(/id="dataset">([^<]+)</)[1],'base64')));
const E=data.entries, ids=new Map(E.map(([l],j)=>[l,j]));
const out={};
for (const origin of ['proton_s1','atomic_number_s1','nucleus_s2','atom_s1','meter_s1','speed_of_light_s1',"planck's_constant_s1",'gravitational_constant_s1','caesium_s1','second_s1','kilogram_s1','number_s1','up_s1']) {
 const start=ids.get(origin); if(start==null)continue;
 const todo=[start], via=new Map([[start,null]]),paths={};
 for(let i of todo){
  const [l,,,c,s]=E[i];
  if(s){
    const p=[]; for(let k=i;k!=null;k=via.get(k))p.push(E[k][0]); paths[l]=p.reverse();
  } else for(let token of data.glosses[c][2])for(let j of token[2]){
   if(j>=i)throw Error('Out of order');if(!via.has(j)){via.set(j,i);todo.push(j)}
  }
 }
 out[origin]={english:data.glosses[E[start][3]][0],paths};
}
fs.writeFileSync(process.argv[3],JSON.stringify(out));
