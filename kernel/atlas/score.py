"""Compare frozen releases by label, never by the number of strings or paths."""
import json,csv,hashlib,sys,itertools
from collections import Counter,defaultdict
from pathlib import Path
here=Path(__file__).resolve().parent
tmp,out,prior=map(Path,sys.argv[1:4])
out.mkdir(exist_ok=True,parents=True)
def dump(name,obj):
    (out/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n')
def rows(p):
    return [json.loads(s) for s in p.read_text().splitlines() if s]
def tsv(name,data):
    with (out/name).open('w') as f:
        w=csv.DictWriter(f,delimiter='\t',lineterminator='\n',fieldnames=list(data[0]))
        w.writeheader()
        for row in data:w.writerow({k:' '.join(v) if isinstance(v,list) else json.dumps(v,sort_keys=True,ensure_ascii=False) if isinstance(v,dict) and v else '' if isinstance(v,dict) else v for k,v in row.items()})
def table(p):
    with p.open() as f:return list(csv.DictReader(f,delimiter='\t'))
mods='identity logic predicates sets relations arithmetic order analysis geometry'.split()
refs='frame region motion scale context time particle constants si matter law convention'.split()
valid=mods+refs
levels=['derived','primitive','model','key','partial','hold']
basefile=tmp/'all.jsonl'
assert hashlib.sha256(basefile.read_bytes()).hexdigest()=='2a5e1310ae2cb5c3ddf40dcdcb6e430f2798d552e66642db2a30ede766edfe33'
old=table(prior)
meta={r['label']:r for r in rows(basefile)}
starts={l for l,r in meta.items() if r['start']}
assert len(meta)==206941 and len(starts)==3403
for r in old: assert r['id']==meta[r['label']]['id'] and r['english']==meta[r['label']]['english'] and r['label'] in starts
elements=table(here/'structure/elements.tsv')
assert [int(x['Z']) for x in elements]==list(range(1,119))
assert len({x['symbol'] for x in elements})==len(set(x['name'] for x in elements))==118
emap={int(r['Z']):r['concept'] for r in elements if r['concept']}
assert len(emap)==len(set(emap.values()))
edits=json.loads((here/'review.json').read_text())
variants=[]
def include(raw,source):
    label=raw['label']
    m=meta[label]
    kind=raw['level']
    z=raw.get('Z')
    if z:
        assert emap[z]==m['concept'] and 'particle' in raw['anchors']
        kind='key'
    decision=edits.get(source+'/'+label,{})
    variants.append(dict(label=label,source=source,id=m['id'],concept=m['concept'],start=int(m['start']),pos=m['pos'],english=m['english'],original=m['original'],family=raw['family'],formula=raw['formula'],proposed=raw['level'],level=decision.get('level',kind),modules=raw['modules'],anchors=raw['anchors'],note=raw['note'],audit=decision.get('reason',''),Z=z or '',counts=raw.get('counts',{}),spin=raw.get('spin',''),charge=raw.get('charge',''),mass=raw.get('mass',''),graph=raw.get('graph',{})))
    v=variants[-1]
    assert kind in levels and v['level'] in levels and v['note'] and v['formula'] and v['modules']
    assert set(v['modules'])<=set(mods) and set(v['anchors'])<=set(refs),v
    if v['level'] in ('primitive','derived'):assert not v['anchors'],v
    if v['level']=='model':assert v['anchors'],v
for r in old:
    if r['assessment'] in levels[:2]:
        include(dict(label=r['label'],level=r['assessment'],family=r['category'],formula=r['formula'],modules=r['requires'].split(),anchors=[],note=' '.join([r['reason'],r['audit']]).strip()),'first')
assert len(variants)==21
for source in ('spatial','quantity','structure','molecules','particles'):
    for r in rows(tmp/(source+'.jsonl')):
        include(r,source)
supp=rows(here/'spatial/supplement.jsonl')
for r in supp:
    label=r['label']
    assert label.startswith('prep_') and label not in meta
    meta[label]=dict(id='',concept='',pos='preposition',start=False,english=r['english'],original='',spelling=r['spelling'])
    include(r,'supplement')
assert set(['in','above','below','under','around'])<={r['spelling'] for r in supp}
assert {v['Z'] for v in variants if v['Z']}==set(emap)
keys={v['source']+'/'+v['label'] for v in variants}
assert len(keys)==len(variants) and set(edits)<=keys
variants.sort(key=lambda v:(-v['start'],v['label'],levels.index(v['level']),v['source']))
tsv('proposals.tsv',variants)
core=[r for r in variants if r['id']]
new=[r for r in core if r['source']!='first']
seed=[r for r in core if r['start']]
def choose(items,allowed=valid):
    eligible=set(allowed)
    keep={}
    for v in items:
        if not eligible.issuperset(v['modules']+v['anchors']):continue
        k=v['label']
        if k not in keep or levels.index(v['level'])<levels.index(keep[k]['level']):keep[k]=v
    return keep
def score(items,allowed=valid):
    chosen=choose(items,allowed)
    c=Counter(r['level'] for r in chosen.values())
    return dict(labels=len(chosen),concepts=len(set(r['concept'] for r in chosen.values() if r['concept'])),**{k:c[k] for k in levels},
        math=c['derived']+c['primitive'],with_models=c['derived']+c['primitive']+c['model'],with_keys=c['derived']+c['primitive']+c['model']+c['key'])
result={}
for name,items in [('new',new),('combined',core)]+[(s,[r for r in new if r['source']==s and not r['Z']]) for s in ['quantity','spatial','structure','molecules','particles']]+[('elements',[r for r in new if r['Z']])]:
    result[name]={('starts' if narrow else 'inventory'):score([r for r in items if not narrow or r['start']]) for narrow in [True,False]}
early=[r for r in core if r['source'] not in ('molecules','particles')]
result['before_extension']=dict(starts=score([r for r in early if r['start']]),inventory=score(early))
result['supplement']=score([r for r in variants if not r['id']])
result['change']={'new_math_labels':sorted(k for k,v in choose(seed,mods).items() if v['level'] in levels[:2] and k not in {r['label'] for r in seed if r['source']=='first'})}
# Record overlap against every proposal in the first edition.
recorded=set(r['label'] for r in old if r['formula'])
result['change'].update(previously_without_formula=len(set(choose(seed))-recorded),starts_with_any_formula=len(set(choose(seed))|recorded))
dump('summary.json',result)
best=choose(seed)
tsv('starting-senses.tsv',[dict(label=r['label'],id=r['id'],concept=r['concept'],english=r['english'],prior=r['assessment'],best=best.get(r['label'],{}).get('level','unscored'),source=best.get(r['label'],{}).get('source',''),formula=best.get(r['label'],{}).get('formula',''),audit=best.get(r['label'],{}).get('audit','')) for r in old])
comparisons=[]
def scenario(name,allow):
    s=score(seed,allow)
    comparisons.append(dict(scenario=name,**s,remaining_math=3403-s['math'],remaining_with_models=3403-s['with_models'],remaining_with_keys=3403-s['with_keys'],enabled=allow))
scenario('all',valid)
scenario('pure',mods)
for k in valid:scenario('omit '+k,[i for i in valid if i!=k])
for k in refs:scenario('math plus '+k,mods+[k])
tsv('comparisons.tsv',comparisons)
def subset(group,fixed):
    return [dict(mask=i,**score(seed,fixed+[m for j,m in enumerate(group) if (i>>j)&1])) for i in range(1<<len(group))]
tsv('interpretations.tsv',subset(refs,mods))
tsv('mathematics.tsv',subset(mods,refs))
# Adding edges from starts to the same set of bridges creates a cycle iff a
# bridge already reaches a selected start. Save a concrete witness for each hit.
selected={v['label'] for v in seed if v['Z']}
paths=json.loads((tmp/'paths.json').read_text())
bridges={}
for k,d in paths.items():
    paths0=d['paths']
    hits=sorted(selected & set(paths0))
    bridges[k]=dict(english=d['english'],reachable_starts=len(paths0),element_starts=len(hits),cycles=[paths0[l] for l in hits])
bridges['counting_route']=dict(bridges=['atom_s1','nucleus_s2','proton_s1'])
u=set().union(*(set(paths[b]['paths']) for b in bridges['counting_route']['bridges']))
bridges['counting_route'].update(reachable_starts=len(u),hits=sorted(u&selected),element_starts_tested=len(selected))
ms={r['label']:set(map(int,r['counts'])) for r in seed if r['source']=='molecules' and r['level']=='model'}
rep={}
for r in variants:
    if r['Z']:rep.setdefault(r['Z'],r['label'])
witnesses=[]
for b in bridges['counting_route']['bridges']:
    for l,zs in ms.items():
        if l in paths[b]['paths']:
            witnesses.append([l,rep[min(zs)]]+paths[b]['paths'][l])
bridges['counting_route']['molecular_cycles']=witnesses
dump('bridges.json',bridges)

# Collapse names before testing composition. Keep the full equivalence classes.
molecules=[r for r in new if r['source']=='molecules']
groups=defaultdict(lambda:defaultdict(list))
signatures={}
for r in molecules:
    values=r['counts']
    assert values and all(str(int(k))==k and int(k) in emap and type(n)==int and n>0 for k,n in values.items()),r
    sig=tuple(sorted((int(k),n) for k,n in values.items()))
    assert signatures.setdefault(r['concept'],sig)==sig
    groups[sig][r['concept']].append(r['label'])
assert sum('propanone_s1' in sum(g.values(),[]) and 'propanal_s1' in sum(g.values(),[]) for g in groups.values())==1
collisions=[]
for sig,g in sorted(groups.items()):
    collisions.append(dict(atomic_counts=' '.join(str(z)+'×'+str(n) for z,n in sig),concepts=len(g),concept_ids=sorted(g),labels=sum((g[c] for c in sorted(g)),[])))
tsv('compositions.tsv',collisions)
collision_result=dict(concepts=len(signatures),vectors=len(groups),shared_vectors=sum(len(g)>1 for g in groups.values()),concepts_sharing_a_vector=sum(len(g) for g in groups.values() if len(g)>1),atomic_numbers=sorted({z for sig in groups for z,_ in sig}))
particles=[r for r in core if r['source']=='particles']
tsv('particles.tsv',[{k:r[k] for k in ['label','concept','start','spin','charge','mass','english','formula','level','note','audit']} for r in particles])
result['compositions']=collision_result
dump('summary.json',result)
graphs={}
for r in molecules:
    if r['graph']:
        g=r['graph']
        assert Counter(str(z) for z in g['Z'])==r['counts']
        assert len(g['Z'])==len(g['q']) and not sum(g['q'])
        assert all(1<=i<=len(g['Z']) and 1<=j<=len(g['Z']) and i!=j and n in [1,2,3] for i,j,n in g['bonds'])
        assert graphs.setdefault(r['concept'],g)==g
dump('bond-graphs.json',graphs)
# Preserve alternative proposals. The viewer applies priority only when counting.
compact=[{k:v[k] for k in 'label source family formula level modules anchors note audit Z counts spin charge mass graph proposed'.split()}|({'english':v['english'],'word':meta[v['label']]['spelling']} if not v['id'] else {}) for v in variants]
(tmp/'atlas.json').write_text(json.dumps(dict(rows=compact,elements=elements,bridges=bridges,stats=result),ensure_ascii=False,separators=(',',':')))
print(result['combined'],bridges['counting_route'])
