// Independent graph and subset verification. No English records are edited.
const path=require('node:path'),fs=require('node:fs'),zlib=require('node:zlib'),assert=require('node:assert/strict');
const [src,dir,out]=process.argv.slice(2);
const unpack=new Function(fs.readFileSync(path.join(__dirname,'../../dictionary/reader/unpack.js'),'utf8')+'\nreturn unpack;')();
const data=unpack(zlib.gunzipSync(Buffer.from(fs.readFileSync(src,'utf8').match(/id="dataset">([^<]+)</)[1],'base64')));
const E=data.entries, ids=new Map(E.map(([l],j)=>[l,j])), starts=new Set(E.filter(e=>e[4]).map(e=>e[0]));
const A=JSON.parse(fs.readFileSync(path.join(dir,'atlas.json')));
const mods='identity logic predicates sets relations arithmetic order analysis geometry'.split(' '),ref='frame region motion scale context time particle constants si matter law convention'.split(' ');
const entries=A.rows.filter(r=>starts.has(r.label));
const labels=new Set(entries.filter(r=>r.Z).map(r=>r.label));
const bridges=['atom_s1','nucleus_s2','proton_s1'].map(s=>ids.get(s));
const originalDeps=E.map(([l,,,g,s],i)=>s?[]:[...new Set(data.glosses[g][2].flatMap(t=>t[2]))]);
const patch=new Function(fs.readFileSync(path.join(__dirname,'links.js'),'utf8')+';return atlasLinks;')();
const repaired=patch(data,JSON.parse(fs.readFileSync(path.join(__dirname,'manner.json'))));
const deps=E.map(([l,,,g,s],i)=>s?[]:[...new Set(data.glosses[g][2].flatMap(t=>t[2]))]);
for(const i of repaired.order)for(const j of deps[i])assert(repaired.rank[j]<repaired.rank[i]);
assert.deepEqual(deps[ids.get('manner_s1')].map(j=>E[j][0]),['do_s5','happen_s1']);
// Select a deterministic representative of each atomic number among existing labels.
// A preferred start is convenient but not required. Every element label receives a key in the combined runs.
const allElements=new Map(),representative=new Map(),chemical=new Map();
for(const r of A.rows)if(r.Z){
  allElements.set(r.label,r.Z);
  if(!representative.has(r.Z))representative.set(r.Z,r.label)
}
for(const r of A.rows)if(r.source==='molecules'&&r.level==='model'){
 assert(!allElements.has(r.label));
 const refs=Object.keys(r.counts).map(z=>representative.get(+z));
 assert(refs.length&&refs.every(x=>ids.has(x)));
 chemical.set(r.label,refs);
}
const molStarts=[...chemical.keys()].filter(k=>starts.has(k));
const mole=Object.fromEntries([...chemical].map(([l,refs])=>[l,refs.map(k=>ids.get(k))]));
const projections=[];let fieldTests;
const masks=Array.from({length:8},(_,j)=>j);
const study=(j)=>bridges.filter((b,k)=>j & (1<<k));
const scenarios=masks.map(j=>[j===0?'with_molecules_lexical':'with_molecules_external_'+j,bridges,study(j)]);

// Additional mechanistic tests after finding the path back through water.
// These links express constituent inputs. The physical model supplies the laws.
const species=['up_quark_s1','down_quark_s1','electron_s1','gluon_s1'];
const layers={
 nucleus_s2:['proton_s1','neutron_s1'],
 proton_s1:['up_quark_s1','down_quark_s1','gluon_s1'],
 neutron_s1:['up_quark_s1','down_quark_s1','gluon_s1'],
 atom_s1:['nucleus_s2','proton_s1','electron_s1']
};
const policies=[
 ['nuclear_only',['nucleus_s2'],[]],
 ['nucleons',['nucleus_s2','proton_s1','neutron_s1'],[]],
 ['atomic',Object.keys(layers),[]],
 ['fields',Object.keys(layers),species]
];
const extra=policies.map(([name,use,external])=>['with_molecules_'+name,bridges,external.map(l=>ids.get(l)),Object.fromEntries(use.map(l=>[l,layers[l]]))]);
for(const l of [...Object.keys(layers),...species])assert(A.rows.some(r=>r.source==='particles'&&r.label===l&&r.proposed!=='partial'),l);
const runs=[['english',[]],['inflected_reader',[]],['atom_nucleus_proton',bridges],['atomic_number',[ids.get('atomic_number_s1')]],...scenarios,...extra];
for (const [key,links,external=[],replaced={}] of runs){
 const chain=key.startsWith('with_molecules');
 const d=(key==='english'?originalDeps:deps).map((ds,i)=>{
   const l=E[i][0];
   if(external.includes(i))return [];
   if(Object.hasOwn(replaced,l))return replaced[l].map(x=>ids.get(x));
   if(chain&&chemical.has(l))return mole[l];
   if(chain&&allElements.has(l))return links;
   return links.length&&labels.has(l)?links:ds
 });
 const degree=Int32Array.from(d,ds=>ds.length),consumers=E.map(()=>[]),queue=[];
 d.forEach((ds,i)=>{if(!ds.length)queue.push(i); for(let j of ds)consumers[j].push(i)});
 const zeros=queue.length,order=new Int32Array(E.length);
 let deepest=0;
 for(const i of queue){
   for(const j of consumers[i]){
     deepest=Math.max(deepest,order[j]=Math.max(order[j],order[i]+1));
     if(!--degree[j])queue.push(j)
   }
 }
 const acyclic=queue.length===E.length;
 if(key==='with_molecules_atomic'){
   // All four cut points together leave an acyclic graph (checked separately).
   // Contract paths between consecutive cut points. A cycle survives exactly
   // when it survives in the induced graph on the uncut points.
   const boundary=species.map(l=>ids.get(l)),routes={};
   for(const root of boundary){
     const bag=[root],via=new Map([[root,null]]),arcs=new Map();
     for(const i of bag)for(const j of d[i]){
        if(boundary.includes(j)){
          if(arcs.has(j))continue;
          const path=[E[j][0]];
          for(let k=i;k!=null;k=via.get(k))path.push(E[k][0]);
          arcs.set(j,path.reverse());
        }else if(!via.has(j)){via.set(j,i);bag.push(j)}
     }
     routes[E[root][0]]=Object.fromEntries([...arcs].map(([j,route])=>[E[j][0],route]))
   }
   const tests=[];
   for(let m=0;m<16;m++){
      const external=species.filter((l,j)=>m>>j&1),active=new Set(species.filter(l=>!external.includes(l)));
      let changed=true;
      while(changed){
        changed=false;
        for(const l of active)if(!Object.keys(routes[l]).some(t=>active.has(t))){active.delete(l);changed=true}
      }
      tests.push({external,acyclic:active.size===0})
   }
   assert.equal(tests[0].acyclic,acyclic);assert(tests[15].acyclic);
   const size=Math.min(...tests.filter(r=>r.acyclic).map(r=>r.external.length));
   fieldTests={species,tests,minimum:tests.filter(r=>r.acyclic&&r.external.length===size).map(r=>r.external),routes};
   fs.writeFileSync(path.join(out,'field-subsets.json'),JSON.stringify(fieldTests,null,2)+'\n');
   for(const [j,ls] of fieldTests.minimum.entries())if(ls.length>0&&ls.length<4)
      runs.push(['with_molecules_minimum_'+j,bridges,ls.map(l=>ids.get(l)),layers]);
 }
 if(acyclic){
   const index=Int32Array.from({length:E.length},()=>-1);
   for(const [rank,i] of queue.entries())index[i]=rank;
   for(let i=0;i<d.length;i++)for(const j of d[i])assert(index[j]>=0&&index[j]<index[i]);
 }
 if(key==='with_molecules_fields'){
   assert(acyclic);
   // Move closed layers to the front of a valid topological order. Each layer
   // is checked against all prerequisites and then assigned one-based ranks.
   const take=names=>names.map(l=>ids.get(l));
   const pure=[...new Set(entries.filter(r=>['derived','primitive'].includes(r.level)).map(r=>r.label))].sort();
   const names=[...pure,...species,'proton_s1','neutron_s1','nucleus_s2','atom_s1',
     ...[...allElements.keys()].sort((u,v)=>allElements.get(u)-allElements.get(v)||(u<v?-1:u>v?1:0)),
     ...[...chemical.keys()].sort()];
   const front=take(names),chosen=new Set(front);
   assert.equal(front.length,chosen.size);
   const reading=[...front,...queue.filter(i=>!chosen.has(i))];
   const rank=new Int32Array(reading.length);
   reading.forEach((i,n)=>rank[i]=n+1);
   for(const [i,ds] of d.entries())for(const j of ds)assert(rank[j]<rank[i]);
   const linked={};
   for(const l of names.slice(pure.length))linked[l]=d[ids.get(l)].map(j=>E[j][0]);
   A.route={order:reading,linked,first:names.length,pure:pure.length};
   const tsv=['rank\tlabel\tmodified_links\tdirect_lexical_inputs'];
   names.forEach((l,k)=>tsv.push([k+1,l,+Object.hasOwn(linked,l),d[ids.get(l)].map(i=>E[i][0]).join(' ')].join('\t')));
   fs.writeFileSync(path.join(out,'first-steps.tsv'),tsv.join('\n')+'\n');
   const csv=['rank\tlabel\tinput_rank_list'];
   reading.forEach((i,k)=>csv.push([k+1,E[i][0],d[i].map(j=>rank[j]).join(' ')].join('\t')));
   fs.writeFileSync(path.join(dir,'reading-order.tsv'),csv.join('\n')+'\n');
   const roots=l=>({label:l,formula:A.rows.find(r=>r.source==='particles'&&r.label===l).formula,inputs:replaced[l]??[]});
   fs.writeFileSync(path.join(out,'physical-route.json'),JSON.stringify([...species,...Object.keys(replaced)].map(roots),null,2)+'\n');
 }
 projections.push({key,replaced,external_references:external.map(i=>E[i][0]),acyclic,sorted:queue.length,edges:d.reduce((a,x)=>a+x.length,0),zero_dependencies:zeros,max_depth:acyclic?deepest:null,remaining_supplied_labels:acyclic?starts.size-(chain?labels.size+molStarts.length:links.length?labels.size:0):null});
 if(key==='with_molecules_external_7'){
   assert(acyclic);
   const pos=new Map(queue.map((j,i)=>[j,i]));
   for(const [l,rs] of chemical)for(const r of rs)assert(pos.get(ids.get(r))<pos.get(ids.get(l)));
   fs.writeFileSync(path.join(out,'molecule-projection.tsv'),'label\tstart\telement_inputs\n'+[...chemical].map(([l,rs])=>[l,+starts.has(l),rs.join(' ')].join('\t')).join('\n')+'\n');
 }
 if(key==='atom_nucleus_proton'){
   assert(acyclic);
   let pos=new Map(queue.map((j,i)=>[j,i]));
   for(let i=0;i<d.length;i++)for(const j of d[i])assert(pos.get(j)<pos.get(i));
   fs.writeFileSync(path.join(out,'element-projection.tsv'),'label\tconcept\tZ\tformula\tlexical_inputs\n'+entries.filter(r=>r.Z).map(r=>[r.label,data.concepts[E[ids.get(r.label)][9]],r.Z,r.formula,bridges.map(j=>E[j][0]).join(' ')].join('\t')).join('\n')+'\n');
 }
}
assert.equal(projections[0].edges,1129662);assert.equal(projections.find(r=>r.key==='atomic_number').acyclic,false);
const verify=(group,filename)=>{
 const [head,...lines]=fs.readFileSync(path.join(out,filename+'.tsv'),'utf8').trim().split('\n');
 assert.equal(lines.length,2**group.length);
 const buckets=['derived','primitive','model','key','partial','hold'];
 const typed=entries.map(r=>[r.label,buckets.indexOf(r.level),group.reduce((m,k,i)=>[...r.modules,...r.anchors].includes(k)?m|1<<i:m,0)]);
 for(let [mask,line] of lines.entries()){
   const fields=line.split('\t'),expect=Object.fromEntries(head.split('\t').map((h,i)=>[h,+fields[i]]));
   const seen=new Map();
   for(let [l,b,m] of typed)if((mask&m)===m)seen.set(l,Math.min(b,seen.get(l)??10));
   assert.equal(seen.size,expect.labels);
   const values=[...seen.values()];
   buckets.forEach((b,i)=>assert.equal(expect[b],values.filter(t=>t===i).length));
   assert.equal(expect.with_keys,values.filter(t=>t<4).length)
 }
 return lines.length;
}
const possible=projections.filter(r=>scenarios.some(s=>s[0]===r.key)&&r.acyclic);
const least=Math.min(...possible.map(t=>t.external_references.length));
const minimum=possible.filter(t=>t.external_references.length===least).map(t=>t.external_references);
assert(projections.filter(r=>r.key.startsWith('with_molecules_minimum_')).every(r=>r.acyclic));
const evidence={link_changes:repaired.touched,physical_prefix:A.route.first,verified_order:E.length,minimum_within_four_fields:fieldTests.minimum,minimum_within_three_bridges:minimum,english_entries:E.length,starts:starts.size,element_starts:labels.size,molecular_labels:chemical.size,molecular_starts:molStarts,projections,
 math_masks:verify(mods,'mathematics'),interpretation_masks:verify(ref,'interpretations'),
 note:'Identification experiment only. Each numerical element key still presupposes counting, a set of nuclear protons for each atom and a physical interpretation. The projection can be regenerated from element-projection.tsv. Neither the English graph nor its reading order changes.'};
A.graph={minimum,fieldTests,projections,molStarts,molecularLabels:chemical.size};
fs.writeFileSync(path.join(dir,'verified.json'),JSON.stringify(A));
fs.writeFileSync(path.join(out,'verification.json'),JSON.stringify(evidence,null,2)+'\n');console.log(evidence.minimum_within_three_bridges, evidence.molecular_starts, 'Independent graph and subset checks passed.');
