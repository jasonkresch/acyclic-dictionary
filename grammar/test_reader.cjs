// Run the shipped script with small DOM stand-ins. This tests logic, not layout.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const html=fs.readFileSync(__dirname+'/results/Grammar.html','utf8');
const guide=fs.readFileSync(__dirname+'/results/Guide.md','utf8');
const data=html.split('id="data">')[1].split('</script>')[0],{rows,models}=JSON.parse(data);
const ids=Object.keys(rows), nodes=new Map();
function get(id){
 if(!nodes.has(id))nodes.set(id,{innerHTML:'',textContent:'',value:'',querySelector:()=>null});
 return nodes.get(id)
}
const handlers={},location={hash:''};
get('data').textContent=data;
const script=html.split('<script>').at(-1).split('</script>')[0];
vm.runInNewContext(script,{document:{getElementById:get},location,window:{addEventListener:(k,v)=>handlers[k]=v}});
assert.match(get('detail').innerHTML,/to_g1/);
get('sense').onchange({target:{value:'to_g2'}});
assert.equal(location.hash,'#matched/to_g2');
handlers.hashchange();
assert.match(get('detail').innerHTML,/to_g2/);
get('find').value='of';get('find').oninput();
assert.match(get('list').innerHTML, /^<a [^>]+#matched\/of_g1"/);
get('find').value='';
const anchors=new Set([...guide.matchAll(/^### ([a-z]+_g\d+)$/gm)].map(m=>m[1]));
assert.equal(anchors.size,ids.length);
for(const m of guide.matchAll(/\]\(#([a-z]+_g\d+)\)/g))assert(anchors.has(m[1]));
for(const [key, model] of Object.entries(models)){
 get('mode').onchange({target:{value:key}});
 handlers.hashchange();
 assert.equal(get('mode').value,key);
 get('kind').value='starts';get('kind').onchange();
 assert.equal(get('list').innerHTML.split('class="item"').length-1,model.starts.length);
 get('kind').value='built';get('kind').onchange();
 assert.equal(get('list').innerHTML.split('class="item"').length-1,ids.length-model.starts.length);
 get('kind').value='all';
 for(const [i,g] of model.order.entries()){
  location.hash='#'+key+'/'+g;handlers.hashchange();
  const body=get('detail').innerHTML;
  assert(body.includes('>'+g+'</p>'),g);
  assert(!body.includes('undefined'));
  assert.equal(get('prev').disabled,i===0);
  assert.equal(get('next').disabled,i===model.order.length-1);
  for(const m of body.matchAll(/href="#(\w+)\/([^"]+)"/g)){
   assert.equal(m[1],key);assert(rows[m[2]]);
  }
  for(const x of model.selected[g])assert(body.includes(rows[x]?'#'+key+'/'+x:'#'+encodeURIComponent(x)+'"'),g);
  if(i){get('prev').onclick();assert.equal(location.hash,'#'+key+'/'+model.order[i-1])}
  if(i+1<model.order.length){get('next').onclick();assert.equal(location.hash,'#'+key+'/'+model.order[i+1])}
 }
 console.log(key,model.order.length,'sense pages checked');
}
