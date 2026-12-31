// Category review is metadata only. Its links never participate in the graph.
const CR={tab:'tail',query:'',start:0};
function categoryInit(){
 pRegister('categories','Category review','English starts','Definitions by broader category.','');
 pRegister('countries','Countries and continents','Geography','Direct links to country and continent.','');
 CR.starts=CR.review.map(([i,path,reason],k)=>({i,path,reason,rank:k+1}));
 CR.geo=CR.places.map(([i,name,j])=>({i,name,j}));
 CR.cats=new Set([byLabel.get('country_s1'),byLabel.get('continent_s1')]);
 CR.moved=new Set(CR.starts.filter(r=>!D[r.i].s).map(r=>r.i));
 CR.new=new Set(CR.extras)
}
function categoryFlag(i){
 if(mode===2)return '';
 if(CR.cats.has(i))return '<div class="pNote">'+pLink('countries','Browse countries and continents ↗')+'</div>';
 const label=CR.new.has(i)?'Editorial addition · modern state':CR.moved.has(i)?'Former starting sense':'';
 return label?'<div class="pNote">'+esc(label)+' · '+pLink('categories','Category review ↗')+'</div>':''
}
function categoryPage(){
 if(P.id==='countries'&&CR.tab!=='geo'){CR.tab='geo';CR.query='';CR.start=0}
 if(P.id==='categories'&&CR.tab==='geo'){CR.tab='tail';CR.query='';CR.start=0}
 const tabs=[['tail','Ranks 251–500'],['moved','Newly defined'],['retained','Still supplied'],['geo','Countries & continents']];
 document.title='Category review · Acyclic Dictionary';
 const n=CR.starts.slice(250).filter(r=>!D[r.i].s).length;
 $('page').innerHTML='<article class="panel pPage">'+pBar()+'<div class="maPage"><h1>From general to specific</h1>'+
 '<p>Of 500 former English starts, <strong>'+CR.moved.size+' now have definitions with prerequisites</strong>. That includes '+n+' of the 250 with the fewest downstream users. The ranks below refer to the earlier graph.</p>'+
 '<nav class="maTabs" aria-label="Review sections">'+tabs.map(([k,v])=>'<button aria-pressed="'+(CR.tab===k)+'" onclick="categorySelect(\''+k+'\')">'+v+'</button>').join('')+'</nav>'+
 '<p>'+(CR.tab==='geo'?'Each country or continent below has its category as a direct input. The list covers the 193 UN members, Palestine, Vatican City and seven continents. Open a sense to see its synonyms and other meanings.':'A former loop shows what happened when the previous definition was made a prerequisite in full. A retained start is an unresolved reading. Its position does not establish that it is fundamental.')+'</p>'+
 '<div class="maTools"><label>Find a sense or definition<input type="search" value="'+esc(CR.query)+'" oninput="CR.query=this.value;CR.start=0;categoryRows()"></label></div><div id="categoryResults"></div></div></article>';
 categoryRows()
}
function categorySelect(tab){CR.tab=tab;CR.query='';CR.start=0;const next=tab==='geo'?'countries':'categories';if(next!==P.id)pOpen(next);else categoryPage()}
function categoryMove(k){CR.start+=k;categoryRows();$('categoryResults').scrollIntoView({block:'start'})}
function categoryRows(){
 const geo=CR.tab==='geo',needle=CR.query.trim().toLowerCase();
 const list=(geo?CR.geo:CR.starts).filter(r=>(geo||(CR.tab==='tail'?r.rank>250:D[r.i].s===(CR.tab==='retained')))&&
   (!needle||[r.name,D[r.i].l,def(r.i)[0],r.path,r.reason].join(' ').toLowerCase().includes(needle)));
 const first=CR.start,end=Math.min(list.length,first+20);
 const pager='<div class="maPager"><span role="status">'+(list.length?(first+1)+'–'+end+' of '+list.length:'No matches')+'</span><button '+(first?'':'disabled')+' onclick="categoryMove(-20)">← Previous</button><button '+(end<list.length?'':'disabled')+' onclick="categoryMove(20)">Next →</button></div>';
 const rows=list.slice(first,end).map(({i,rank,path,reason,name,j})=>{
   const loop=path&&path!=='-'?path.split(' ').map(l=>byLabel.has(l)?pLink(byLabel.get(l),l):esc(l)).join(' → '):'No closed path recorded';
   const detail=geo?pLink(j,D[j].l+' ↗')+(CR.new.has(i)?'<small>Editorial addition</small>':''):
     '<b>'+(D[i].s?'Still supplied':'Newly defined')+'</b><small>'+loop+'</small>'+(D[i].s&&path!=='-'?'':esc(reason));
   return '<tr><th scope="row">'+(geo?esc(name):'#'+rank)+' · '+pLink(i,D[i].l+' ↗')+'<span>'+esc(def(i)[0])+'</span></th><td>'+detail+'</td></tr>'
 }).join('');
 $('categoryResults').innerHTML=pager+(rows?'<table class="maTable"><thead><tr><th>Sense and reading</th><th>'+(geo?'Category':'Decision and former loop')+'</th></tr></thead><tbody>'+rows+'</tbody></table>':'')+(list.length>20?pager:'')
}
