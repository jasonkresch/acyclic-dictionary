function mapShell(){return '<section class="graph" id="graph" aria-label="Definition tree"><div class="mapHead"><h3>'+icon('tree')+'Definition tree</h3><div class="flex maptools"><div class="seg" id="levels">'+[1,2,3].map(l=>'<button onclick="level('+l+')" title="Show '+l+' levels">'+l+(l===1?' level':' levels')+'</button>').join('')+'</div>'+ib('expand','toggleBig()','Expand tree','wide')+'</div></div><div id="canvas" class="canvas"><div id="world" class="world"></div></div><div class="mapfoot flex"><div class="legend"><span class="key">Defined</span><span class="keySeed">Starting sense</span></div><div class="flex maptools"><button class="tool" onclick="outline(cur)">'+icon('list')+'Outline</button><div class="controls">'+ib('minus','zoom(.8)','Zoom out')+ib('plus','zoom(1.25)','Zoom in')+ib('fit','fitTree(true)','Fit all visible branches')+'</div></div></div></section>'}
function noBig(){if(document.body.classList.contains('noflow'))toggleBig()}
function toggleBig(){if(!graph)return;const big=$('graph').classList.toggle('big');document.body.classList.toggle('noflow',big);let btn=q('.wide');btn.innerHTML=icon(big?'shrink':'expand');btn.title=big?'Exit expanded view':'Expand tree';btn.setAttribute('aria-label',btn.title);draw()}
function initGraph(){
 const c=$('canvas');graph={z:1,x:0,y:0,level:0,state:new Map,drag:null};
 c.onpointerdown=e=>{if(e.button!==0)return;graph.drag={sx:e.clientX,sy:e.clientY,x:graph.x,y:graph.y,ptr:e.pointerId,moved:false}};
 c.onpointermove=e=>{let d=graph.drag;if(!d||d.ptr!==e.pointerId)return;
 let dx=e.clientX-d.sx,dy=e.clientY-d.sy;
 if(Math.abs(dx)+Math.abs(dy)>5&&!d.moved){d.moved=true;c.setPointerCapture(e.pointerId);c.style.cursor='grabbing';hideTip()}
 if(d.moved){graph.x=d.x+dx;graph.y=d.y+dy;transformTree()}};
 c.onpointerup=c.onpointercancel=e=>{if(!graph.drag)return;graph.prevent=graph.drag.moved;graph.drag=null;c.style.cursor='grab';setTimeout(()=>{if(graph)graph.prevent=false},100)};
 c.addEventListener('click',e=>{if(graph?.prevent){e.stopPropagation();e.preventDefault()}},true);
 c.addEventListener('wheel',e=>{if(e.ctrlKey){e.preventDefault();zoom(e.deltaY>0?.9:1.1)}},{passive:false});
 level(c.clientWidth<455?1:2)
}
function transformTree(){if(!graph)return;$('world').style.transform='translate('+graph.x+'px,'+graph.y+'px) scale('+graph.z+')'}
function zoom(f){if(!graph)return;const g=graph,c=$('canvas'),z=Math.min(2.6,Math.max(.06,g.z*f)),x=c.clientWidth/2,y=c.clientHeight/2;
 g.x=x-(x-g.x)*z/g.z;g.y=y-(y-g.y)*z/g.z;g.z=z;hideTip();transformTree()}
function fitTree(force=false){if(!graph)return;const g=graph,c=$('canvas'),w=c.clientWidth,h=c.clientHeight;
 let fit=Math.min(1.14,(w-32)/g.w,(h-32)/g.h);g.z=force?fit:Math.max(.73,fit);g.x=Math.max(14,(w-g.w*g.z)/2);g.y=(h-g.h*g.z)/2;transformTree()}
function level(l){graph.state.clear();graph.level=l;draw()}
function flip(key){const g=graph,v=g.nodes.find(o=>o.key===key);if(!v)return;g.state.set(key,!v.open);draw(key)}
function draw(anchor=null){
 if(!graph)return;hideTip();const g=graph,c=$('canvas'),w=c.clientWidth,h=c.clientHeight;
 qa('#levels button').forEach((b,i)=>{b.classList.toggle('on',!g.state.size&&i+1===g.level);b.setAttribute('aria-pressed',b.classList.contains('on'))});
 const nodes=[],widths=[],limit=340;let leaves=0,clipped=false;
 const ruler=document.createElement('canvas').getContext('2d');
 function make(i,depth,key,parent){
 const n={i,depth,key,parent,children:[]};nodes.push(n);
 const kids=D[i].d;n.open=!!kids.length&&(g.state.get(key)??depth<g.level);n.more=!!kids.length;
 ruler.font=mode?'14px DMMono':depth?'700 16px DMSans':'19px Fraunces';
 const wid=Math.ceil(ruler.measureText(name(i)).width)+(depth?(D[i].s?54:kids.length?61:37):46);
 n.width=Math.min(228,Math.max(76,wid));
 widths[depth]=Math.max(widths[depth]||0,n.width);
 if(n.open)for(const [k,j] of kids.entries()){if(nodes.length>=limit){clipped=true;break}n.children.push(make(j,depth+1,key+'-'+k,n))}
 n.y=n.children.length?(n.children[0].y+n.children[n.children.length-1].y)/2:leaves++;
 return n}
 const root=make(cur,0,'r',null),count=widths.length;
 const sum=widths.reduce((a,x)=>a+x,0),gap=Math.max(w<470?42:53,Math.min(129,(w-sum-70)/Math.max(1,count-1)));
 let x=0;const centers=widths.map(sz=>{x+=sz+gap;return x-gap-sz/2});
 let spacing=Math.min(86,Math.max(54,(h-97)/Math.max(1,leaves-1)));
 g.w=x-gap;g.h=(leaves-1)*spacing+50;g.nodes=nodes;
 let strokes='',html='';
 for(let v of nodes){
 let {i,depth,key,parent}=v,s=D[i].s,ref=tx(i);
 v.x=centers[depth];v.y=v.y*spacing+25;
 if(parent){const x0=parent.x+parent.width/2-4,x1=v.x-v.width/2+3,m=(x0+x1)/2;
 strokes+='<path class="'+(s?'golden':'')+'" d="M'+x0+' '+parent.y+' C'+m+' '+parent.y+' '+m+' '+v.y+' '+x1+' '+v.y+'"/>'}
 html+='<div class="node'+(s?' seed':'')+(!depth?' root':'')+(mode?' tag':'')+'" style="width:'+v.width+'px;left:'+v.x+'px;top:'+v.y+'px"><button data-tip="'+i+'" aria-label="'+(depth?'Explore ':'Inspect ')+ref+'" onclick="'+(depth?'go('+i+')':"drawer('details')")+'">'+ref+'</button>'+(v.more&&depth?'<button class="fold" aria-label="'+(v.open?'Collapse ':'Expand ')+ref+'" aria-expanded="'+v.open+'" onclick="flip(\''+key+'\')">'+icon(v.open?'minus':'plus')+'</button>':'')+'</div>'
 }
 $('world').innerHTML='<svg class="edges" width="'+g.w+'" height="'+g.h+'" aria-hidden="true">'+strokes+'</svg>'+html;
 $('treeHint')?.remove();const hint=!root.more?(D[cur].s?'Starting sense · no prerequisites':'No linked prerequisites'):clipped?'Tree preview limited to '+limit+' nodes. Open the outline for every branch.':'';
 if(hint)c.insertAdjacentHTML('beforeend','<div id="treeHint">'+hint+'</div>');
 fitTree();
 if(g.h*g.z>h&&Math.abs(root.y*g.z+g.y-h/2)>h*.32){g.y=h/2-root.y*g.z;transformTree()}
 if(anchor&&(g.h*g.z>h||g.w*g.z>w)){const v=nodes.find(n=>n.key===anchor);if(v){g.y=h/2-v.y*g.z;if(g.w*g.z>w)g.x=Math.max(w-g.w*g.z-18,Math.min(18,w*.34-v.x*g.z));transformTree()}}
}
let resizeId=0;window.addEventListener('resize',()=>{clearTimeout(resizeId);resizeId=setTimeout(()=>{if(graph)draw()},120)});

