// Apply a reversible reading of two spans to a working copy of the English index.
function atlasLinks(pack,decision){
 const E=pack.entries,C=pack.glosses,ids=new Map(E.map((e,i)=>[e[0],i]));
 const m=ids.get(decision.label),verb=ids.get(decision.proposed.done),target=ids.get(decision.resolution.target);
 if(E[verb][9]!==E[target][9]||!E[target][4]||E[verb][4])throw Error('Synonym mismatch');
 const before=new Map,order=E.map((_,i)=>i),touched=[];
 const change=(i,tokens)=>{
   const old=C[E[i][3]];before.set(i,old);E[i][3]=C.push([old[0],old[1],tokens])-1;touched.push(E[i][0])
 };
 const [action,,a]=C[E[verb][3]];
 if(action.slice(a[0][0],a[1][1])!==decision.resolution.span)throw Error('Phrase mismatch');
 change(verb,[[a[0][0],a[1][1],[target],10],...a.slice(2)]);
 const same=E.map((e,i)=>i).filter(i=>E[i][3]===E[m][3]&&E[i][9]===E[m][9]&&!E[i][4]);
 for(const i of same){
  const [g,,spans]=C[E[i][3]];
  const t=spans.map(r=>g.slice(r[0],r[1])==='done'?[r[0],r[1],[verb],10]:r);
  if(!t.some(r=>r[2].includes(verb))||!t.some(r=>r[2].includes(ids.get(decision.proposed.happens))))throw Error('Sense link mismatch');
  change(i,t)
 }
 order.splice(verb,1);order.splice(Math.min(...same),0,verb);
 const rank=new Int32Array(E.length);
 order.forEach((i,j)=>rank[i]=j);
 return {before,order,rank,touched};
}
