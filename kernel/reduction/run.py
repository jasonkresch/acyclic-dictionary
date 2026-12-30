"""Score frozen readings on the Atlas graph. Python 3.12, stdlib."""
from pathlib import Path
import sys, json, csv, collections
from reach import footprints,include,totals
here=Path(__file__).resolve().parent
work,out=map(Path,sys.argv[1:3])
out.mkdir(parents=True,exist_ok=True)
def dump(p,x):
    p.write_text(json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n')
def table(p,rows):
    with p.open('w') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),delimiter='\t',lineterminator='\n')
        w.writeheader()
        for row in rows:w.writerow({k:(' '.join(map(str,v)) if isinstance(v,list) else v) for k,v in row.items()})
def read(p):return json.loads(p.read_text())
g=read(work/'graph.json')
labels,base,order,concepts,gaps=(g[k] for k in ['labels','edges','order','concepts','gaps'])
ids={l:i for i,l in enumerate(labels)}
n=len(labels)
assert n==len(ids)==206941 and sum(map(len,base))==1126526
prefix=order[:g['first']];given=set(prefix)
assert len(given)==481 and all(set(base[i])<=given for i in prefix)
ref={int(i):v for i,v in g['restore'].items()}
roots=sorted((i for i in ref if not base[i]),key=labels.__getitem__)
assert len(roots)==3366 and sum(not d for d in base)==3401
root_set=set(roots)
bits={v:1<<k for k,v in enumerate(roots)}
ranks={i:k for k,i in enumerate(order)}
prior=footprints(order,base,bits)
before=totals(prior,len(roots))
allowed='math frame time region fields gravity dynamics stats bonds constants si convention context life design signal'.split()
all_packages=set(allowed)
edits=read(here/'review.json')
rows={};all_rows=[]
for domain in ['kinematics','matter','systems']:
    for file in (['defs.tsv','supplement.tsv'] if domain=='systems' else ['defs.tsv']):
     for line in (here/domain/file).read_text().strip().splitlines()[1:]:
        key,level,group,needs,assume,formula,note=line.split('\t')
        k=domain+'/'+key
        edit=edits.get(k,{})
        i=ids[key]
        level=edit.get('level',level)
        needs=edit.get('inputs',needs)
        assume=edit.get('assumptions',assume)
        inp=[ids[l] for l in needs.split()]
        assert level in ['model','partial','hold'] and assume and set(assume.split())<=all_packages,k
        assert len(set(inp))==len(inp) and i not in inp,k
        reason=edit.get('reason','')
        if i in given or any(concepts[i]==concepts[j] for j in inp):
            level='hold';reason=reason or 'Already in the fixed prefix or relies on the same concept.'
        a=dict(i=i,key=k,domain=domain,level=level,group=group,inputs=inp,correction=edit.get('correction',False),local=sorted(set(assume.split())|{'math'}),formula=edit.get('formula',formula),note=edit.get('note',note),review=reason)
        all_rows.append(a)
        if i in rows and rows[i]['level']=='model':
            assert level!='model',k
            continue
        if i not in rows or level=='model' or rows[i]['level']=='hold': rows[i]=a
assert set(edits)<={r['key'] for r in all_rows}
original=rows.copy()
alternative=original.copy()
for line in (here/'kinematics'/'relative.tsv').read_text().strip().splitlines()[1:]:
    key,level,group,needs,assume,formula,note=line.split('\t')
    i=ids[key]
    assert set(assume.split())<=all_packages and level=='model' and i in original and i not in given
    a=original[i].copy()
    a.update(inputs=[ids[x] for x in needs.split()],local=sorted(set(assume.split())|{'math'}),formula=formula,note=note)
    assert all(concepts[j]!=concepts[i] for j in a['inputs'])
    alternative[i]=a
def admit(packages):
    ready=set(given);steps={i:0 for i in ready}
    result=[]
    while True:
        batch=sorted((i for i,a in rows.items() if i not in ready and a['level']=='model' and set(a['local'])<=packages and set(a['inputs'])<=ready),key=labels.__getitem__)
        if not batch:break
        for i in batch:
            steps[i]=1+max([steps[j] for j in rows[i]['inputs']],default=0)
            result.append(i)
        ready.update(batch)
    return result,steps
def topo(edges,front):
    # Display the checked prefix first, then use the old Atlas order to break ties.
    status=bytearray(n);result=list(front)
    for i in front:
        assert not status[i] and all(status[j] for j in edges[i])
        status[i]=1
    # Only restored labels can require a later English prerequisite.
    def add(i):
        if status[i]==1:return
        assert not status[i],labels[i]
        status[i]=2
        for j in edges[i]:add(j)
        status[i]=1;result.append(i)
    for i in order:add(i)
    assert len(result)==n and min(status)==max(status)==1
    return result
sys.setrecursionlimit(50000)
def joint(candidates,f):
    # Eliminate each accepted label from later candidate prerequisite masks.
    masks={i:include(ref[i],f) for i in candidates}
    kept=[]
    for i in candidates:
        if masks[i]&bits[i]:continue
        kept.append(i)
        for j in masks:
            if masks[j]&bits[i]:masks[j]=(masks[j]^bits[i])|masks[i]
    return kept
def screen(edges,ranked,frontier):
    # A gap or an ordinary empty gloss never seeds the physical closure.
    known=bytearray(n)
    for i in ranked:
        if i in frontier or (edges[i] and not gaps[i] and all(known[j] for j in edges[i])):
            known[i]=1
    return known
def baseline():
    return [i for i in roots if i not in given and not include(ref[i],prior)&bits[i]]
free=baseline()
assert len(free)==8 and sum(i in ref[i] for i in roots)==896
frontier=set(prefix)
oldclosed=screen(base,order,frontier)
summaries=[]
for scenario,scope in [('Atlas',set()),('Physical',set(allowed[:10])),('Ratios',set(allowed[:10])),('With units',set(allowed[:12])),('With context',set(allowed[:13])),('No repairs',all_packages),('Full',all_packages)]:
    rows=alternative if scenario=='Ratios' else {i:a for i,a in original.items() if not a['correction']} if scenario=='No repairs' else original
    used,steps=admit(scope)
    frontier=set(prefix+used)
    edges=base.copy()
    for i in used:edges[i]=rows[i]['inputs']
    initial=prefix+used+[i for i in order if i not in frontier]
    f=footprints(initial,edges,bits)
    eligible=[i for i in roots if i not in frontier and not include(ref[i],f)&bits[i]]
    kept=joint(eligible,f);back=joint(eligible[::-1],f)
    for i in kept:edges[i]=ref[i]
    ranked=topo(edges,prefix+used)
    final=footprints(ranked,edges,bits)
    assert all(include(ref[i],final)&bits[i] for i in roots if i not in frontier and i not in kept)
    closed=screen(edges,ranked,frontier)
    count=lambda pred:sum(bool(pred(i)) for i in used)
    displaced=[i for i in used if i in root_set and edges[i]]
    new=[i for i in used if not edges[i] and base[i]]
    zeros=sum(not e for e in edges)
    assert zeros==3401-len(kept)-len(displaced)+len(new)
    summary=dict(scenario=scenario,admitted=len(used),concepts=len({concepts[i] for i in used}),rounds=max(steps.values()),
      root_notation=count(root_set.__contains__),roots_linked=len(displaced),concepts_linked=len({concepts[i] for i in displaced}),new_terminals=len(new),restorable=len(eligible),restored=len(kept),reverse_order=len(back),
      retained_from_eight=len(set(free)&set(kept)),additional_restored=len(set(kept)-set(free)),remaining= zeros-31,zero_links=zeros,net=3401-zeros,edges=sum(map(len,edges)),closed=sum(closed),indirect_closure=sum(closed)-len(frontier))
    print(summary,flush=True)
    summaries.append(summary)
    if scenario=='Physical':physical=set(used)
    if scenario=='Ratios':
        variants=[dict(i=i,formula=a['formula'],note=a['note'],inputs=a['inputs'],local=a['local']) for i,a in alternative.items() if a is not original[i]]
        relativeUsed=used.copy()
        gain=set(used)-physical
        shift=dict(gained=sorted(labels[i] for i in gain),lost=sorted(labels[i] for i in physical-set(used)),starts=sorted(labels[i] for i in gain&root_set))
        dump(out/'ratios.json',shift)
    if scenario!='Full':continue
    scores=totals(final,len(roots))
    idx={i:k+1 for k,i in enumerate(ranked)}
    changed=set(used+kept)
    assert len(idx)==n and all(idx[j]<idx[i] for i,e in enumerate(edges) for j in e)
    assert all(edges[i]==base[i] for i in range(n) if i not in changed)
    result=[]
    for k,i in enumerate(roots):
        status=('math' if i in given else 'modeled' if i in frontier and edges[i] else 'input' if i in frontier else 'restored' if i in kept else 'self' if i in ref[i] else 'cycle')
        result.append(dict(i=i,status=status,old=before[k]-1,reach=scores[k]-1,baseline=i in free,direct=i in ref[i]))
    for a in all_rows:
        i=a['i']
        a['active']=i in frontier and rows[i] is a and i not in given
        a['round']=steps[i] if a['active'] else 0
        a['missing']=[j for j in a['inputs'] if j not in frontier]
    inherited={i:set() for i in prefix}
    for i in used:
        inherited[i]=set(rows[i]['local']).union(*(inherited[j] for j in edges[i]))
        rows[i]['requires']=sorted(inherited[i])
    def flag(i):
        if i in given:return 'Atlas'
        if i in frontier:return 'formula'
        if i in kept:return 'restored'
        return 'English'
    with (work/'order.tsv').open('w') as fp:
        fp.write('rank\tlabel\troute\tinput_ranks\n')
        for i in ranked:fp.write(f"{idx[i]}\t{labels[i]}\t{flag(i)}\t"+' '.join(str(idx[j]) for j in edges[i])+'\n')
    extras=[i for i in ranked if closed[i] and i not in frontier]
    status=collections.Counter(r['status'] for r in result)
    screen_rows=[dict(label=labels[r['i']],concept=concepts[r['i']],outcome=r['status'],reach_atlas=r['old'],reach_final=r['reach'],original_self=int(r['direct']),free_in_atlas=int(r['baseline']),rank=idx[r['i']],inputs=[labels[j] for j in edges[r['i']]]) for r in result]
    table(out/'foundations.tsv',sorted(screen_rows,key=lambda r:(-r['reach_final'],r['label'])))
    table(out/'definitions.tsv',[dict(label=labels[a['i']],concept=concepts[a['i']],starting=int(a['i'] in root_set),domain=a['domain'],group=a['group'],level=a['level'],correction=int(a['correction']),used=int(a['active']),round=a['round'],inputs=[labels[j] for j in a['inputs']],missing=[labels[j] for j in a['missing']],direct=a['local'],inherited_and_direct=a.get('requires',[]),formula=a['formula'],note=a['note'],review=a['review']) for a in all_rows])
    table(out/'changes.tsv',[dict(rank=idx[i],label=labels[i],reading=flag(i),old_label_supplied=int(i in root_set),new_terminal=int(i in new),inputs=[labels[j] for j in edges[i]]) for i in used+kept])
    table(out/'scenarios.tsv',summaries)
    table(out/'assumptions.tsv',[dict(omitted=k,available=len(admit(all_packages-{k})[0]),lost=len(used)-len(admit(all_packages-{k})[0]),lost_starting=sum(i in root_set and k in inherited[i] for i in used)) for k in allowed])
    prior_cases=[dict(label=labels[i],earlier=i in free,now='model' if i in frontier else 'restored' if i in kept else 'blocked',original_inputs=[labels[j] for j in ref[i]]) for i in sorted(set(free+kept),key=labels.__getitem__)]
    table(out/'english.tsv',prior_cases)
    table(out/'rounds.tsv',[dict(step=k,labels=steps_v,starts=sum(i in root_set for i in used if steps[i]==k),examples=sorted(labels[i] for i in used if steps[i]==k)[:4]) for k,steps_v in sorted(collections.Counter(steps[i] for i in used).items())])
    stats=dict(scenarios=summaries,proposals=len(all_rows),distinct=len(rows),outcomes=dict(status),oldClosed=sum(oldclosed),tested=n,oldFree=[labels[i] for i in free],newFree=[labels[i] for i in kept if i not in free],reverse=[labels[i] for i in back],paid=[labels[i] for i in new],rounds=dict(collections.Counter(steps[i] for i in used)),oldSelf=896)
    dump(out/'summary.json',stats)
    payload=dict(stats=stats,ratios=variants,relative=relativeUsed,order=ranked,extra=extras,rows=all_rows,roots=result,restored=kept,packages=allowed)
    dump(work/'run.json',payload)
