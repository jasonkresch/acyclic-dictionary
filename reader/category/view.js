// The index links to active sense IDs and adds no graph edges.
const CR={tab:'all',query:'',start:0};
// Prefer the everyday reading for an exact spelling. Preserve WordNet order
// in the sense picker, deep links, explicit ID searches and all stored links.
const ordinaryReadings=new Map([
 ['attack','attack_s5'],['fight','fight_s2'],['anxiety','anxiety_s2'],['orderly','orderly_s4'],
 ['object','object_s1'],['find','find_s4'],['art','art_s2'],['lisp','lisp_s1']
]);
// Count spellings, including possessives and hyphenated words. A proposed
// grammatical role is a separate classification that readers can filter by.
const gWordForm=f=>/^[a-z]+(?:[-'’][a-z]+)*['’]?$/.test(f.key);
const gHasRole=f=>!['review','number','notation'].includes(f.kind);
function gInventory(){
 const words=GR.rows.filter(gWordForm).length, roles=GR.rows.filter(gHasRole).length;
 return `<div class="gInventory">
   <label><input type="checkbox" id="gWords" onchange="gFilter(0)"> Word forms only (${fmt(words)})</label>
   <label><input type="checkbox" id="gRoles" onchange="gFilter(0)"> With a suggested grammar role (${fmt(roles)})</label>
   <p>Word forms count each spelling once, ignoring case and including hyphens and apostrophes. Some are names or abbreviations. A spelling can serve several roles.</p>
 </div>`
}
function categoryInit(){
 pRegister('countries','Countries and continents','Geography','Browse places by category.','');
 CR.geo=CR.places.map(([i,name,j])=>({i,name,j}));
 CR.cats=new Set([byLabel.get('country_s1'),byLabel.get('continent_s1')]);
 CR.new=new Set(CR.extras)
}
function categoryFlag(i){
 if(mode===2)return '';
 if(CR.cats.has(i))return '<div class="pNote">'+pLink('countries','Browse countries and continents ↗')+'</div>';
 return CR.new.has(i)?'<div class="pNote">Editorial entry · '+pLink('countries','Countries and continents ↗')+'</div>':''
}
function categoryPage(){
 const tabs=[['all','All places'],['country_s1','Countries'],['continent_s1','Continents']];
 document.title='Countries and continents · Acyclic Dictionary';
 $('page').innerHTML='<article class="panel pPage">'+pBar()+'<div class="maPage"><h1>Countries and continents</h1>'+
 '<p>Open a place to explore its definition or follow its category to see the other senses that depend on it. This index includes the 193 UN members, Palestine, Vatican City and seven continents.</p>'+
 '<nav class="maTabs" aria-label="Place categories">'+tabs.map(([k,v])=>'<button aria-pressed="'+(CR.tab===k)+'" onclick="categorySelect(\''+k+'\')">'+v+'</button>').join('')+'</nav>'+
 '<div class="maTools"><label>Find a place or definition<input type="search" value="'+esc(CR.query)+'" oninput="CR.query=this.value;CR.start=0;categoryRows()"></label></div><div id="categoryResults"></div></div></article>';
 categoryRows()
}
function categorySelect(tab){CR.tab=tab;CR.query='';CR.start=0;categoryPage()}
function categoryMove(k){CR.start+=k;categoryRows();$('categoryResults').scrollIntoView({block:'start'})}
function categoryRows(){
 const needle=CR.query.trim().toLowerCase();
 const list=CR.geo.filter(r=>(CR.tab==='all'||D[r.j].l===CR.tab)&&
   (!needle||[r.name,D[r.i].l,def(r.i)[0]].join(' ').toLowerCase().includes(needle)));
 const first=CR.start,end=Math.min(list.length,first+20);
 const pager='<div class="maPager"><span role="status">'+(list.length?(first+1)+'–'+end+' of '+list.length:'No matches')+'</span><button '+(first?'':'disabled')+' onclick="categoryMove(-20)">← Previous</button><button '+(end<list.length?'':'disabled')+' onclick="categoryMove(20)">Next →</button></div>';
 const rows=list.slice(first,end).map(({i,name,j})=>'<tr><th scope="row">'+esc(name)+' · '+pLink(i,D[i].l+' ↗')+'<span>'+esc(def(i)[0])+'</span></th><td>'+pLink(j,D[j].l+' ↗')+(CR.new.has(i)?'<small>Editorial entry</small>':'')+'</td></tr>').join('');
 $('categoryResults').innerHTML=pager+(rows?'<table class="maTable"><thead><tr><th>Place and definition</th><th>Category</th></tr></thead><tbody>'+rows+'</tbody></table>':'')+(list.length>20?pager:'')
}
