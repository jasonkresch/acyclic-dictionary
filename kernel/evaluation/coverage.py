"""Count only the fixed, handed-off formulas. Never edit or search for a definition."""
from collections import Counter, defaultdict
from pathlib import Path
from hashlib import sha256
import csv,json,sys,itertools

def read(path):return json.loads(path.read_text(encoding='utf8'))
def records(path):return [json.loads(x) for x in path.read_text(encoding='utf8').splitlines()]
def dump(p,data):p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
def table(p,rows):
    with p.open('w',encoding='utf8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),delimiter='\t',lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
def run(input_dir,build,out,audit_path):
    out.mkdir(parents=True,exist_ok=True)
    src=records(input_dir/'starts.jsonl')
    assert sha256((input_dir/'starts.jsonl').read_bytes()).hexdigest()=='dbec5f724ff010b3f3c548e3ee0be8416117454c9b75a6e98dfa1378317724ca'
    byid={r['id']:r for r in src}
    reach=read(input_dir/'reach.json')
    raw=records(build/'rows.jsonl')
    modules=read(build/'kernel.json')
    names=[m['id'] for m in modules]
    assert len(set(names))==len(names) and 1<=len(names)<=15
    mask={n:1<<i for i,n in enumerate(names)}
    assert len(raw)==len(byid)==len(src)==3403 and {r['id'] for r in raw}==set(byid)==set(reach)
    assert len(set(r['concept'] for r in raw))==3329
    audit=read(audit_path)
    allowed={'derived':'exact','primitive':'exact','anchored':'conditional','partial':'partial','none':'none'}
    labels={r['label'] for r in raw}
    assert len(labels)==len(raw) and set(audit)<=labels
    rows=[]
    # Audit contains concerns and dispositions, never replacement formulas.
    for r in raw:
        k=r['id']
        assert all(v==r[f] for f,v in byid[k].items()),r['label']
        assert allowed[r['basis']]==r['status']
        assert len(set(r['requires']))==len(r['requires']) and set(r['requires'])<=set(names)
        assert bool(r['formula'])==bool(r['syntax'])==(r['status']!='none')
        if r['status']=='exact':assert not r['anchors'] and r['requires']
        if r['status']=='conditional':assert r['anchors']
        assert r['reason'] and r['category']
        a=audit.get(r['label'],{})
        if r['status']=='exact':
            assert a.get('decision') in ('hold','retain') and a['note'],r['label']
        basis='hold' if a.get('decision')=='hold' else r['basis']
        rows.append(dict(r,bucket=basis,mask=sum(mask[n] for n in r['requires']),note=a.get('note',''),reach=reach[k][0],direct=reach[k][1]))
    rows.sort(key=lambda r:(-r['reach'],r['id']))
    allbits=(1<<len(names))-1
    types=['derived','primitive','anchored','partial','hold','none','disabled']
    def count(x):
        enabled=[r for r in rows if r['mask'] & ~x==0]
        c=Counter(r['bucket'] for r in enabled)
        c['disabled']=len(rows)-len(enabled)
        groups={t:{r['concept'] for r in enabled if r['bucket']==t} for t in ['derived','primitive','anchored']}
        candidates=c['derived']+c['primitive']
        assert sum(c[t] for t in types)==len(rows)
        return dict(mask=x,modules=' '.join(n for n in names if mask[n]&x),module_count=x.bit_count(),
            proposed_exact=sum(r['status']=='exact' for r in enabled),
            retained_candidates=candidates,**{key:c[key] for key in types},
            candidate_concepts=len(groups['derived']|groups['primitive']),derived_concepts=len(groups['derived']),
            conditional_concepts=len(groups['anchored']),
            remaining_if_derived_accepted=len(rows)-c['derived'],remaining_if_all_retained_accepted=len(rows)-candidates)
    allsets=[count(x) for x in range(allbits+1)]
    for x,a in enumerate(allsets):
        for flag in mask.values():
            b=allsets[x|flag]
            for metric in ['retained_candidates','proposed_exact','derived','primitive','anchored','partial','candidate_concepts','derived_concepts']:
                assert a[metric]<=b[metric]
    table(out/'subsets.tsv',allsets)
    singles=[]
    for m,bit in mask.items():
        fewer=allsets[allbits^bit]
        lost=[r for r in rows if r['mask']&bit and r['bucket'] in ('derived','primitive')]
        assert len(lost)==allsets[-1]['retained_candidates']-fewer['retained_candidates']
        row=dict(omitted=m)
        for k in ['retained_candidates','derived','primitive','anchored','partial']:
            row['lost_'+k]=allsets[-1][k]-fewer[k]
        row['candidate_labels']=' '.join(sorted(r['label'] for r in lost))
        singles.append(row)
    table(out/'omissions.tsv',singles)
    cumulative=[allsets[(1<<i)-1] for i in range(len(names)+1)]
    table(out/'ladder.tsv',cumulative)
    envelope=[]
    for n in range(len(names)+1):
        options=[s for s in allsets if s['module_count']==n]
        best=max(s['derived'] for s in options)
        tied=[s for s in options if s['derived']==best]
        envelope.append(dict(modules_active=n,combinations=len(options),minimum_derived=min(s['derived'] for s in options),
           maximum_derived=best,best_ties=len(tied),first_best_mask=tied[0]['mask'],one_best_set=tied[0]['modules'],
           maximum_self_contained=max(s['retained_candidates'] for s in options)))
    table(out/'envelope.tsv',envelope)
    data=defaultdict(Counter)
    for r in rows:data[r['category']][r['bucket']]+=1
    table(out/'categories.tsv',[dict(category=k,total=sum(v.values()),**{t:v[t] for t in types[:-1]}) for k,v in sorted(data.items())])
    entries=[dict(label=r['label'],id=r['id'],concept=r['concept'],english=r['english'],original=r['original'],
          formula=r['formula'],builder=r['basis'],assessment=r['bucket'],requires=' '.join(r['requires']),anchors=' · '.join(r['anchors']),
          category=r['category'],review=r['review'],reason=r['reason'],audit=r['note'],reach=r['reach'],direct=r['direct']) for r in rows]
    table(out/'senses.tsv',entries)
    display=[{k:r[k] for k in ['id','formula','requires','anchors','reason','review','category','syntax','basis','bucket','mask','note','reach','direct']} for r in rows]
    model=dict(modules=modules,rows=display,counts=[[s[k] for k in types] for s in allsets],types=types)
    (out/'display.json').write_text(json.dumps(model,ensure_ascii=False,separators=(',',':')),encoding='utf8')
    summary=dict(starts=len(rows),concepts=len({r['concept'] for r in rows}),subsets=len(allsets),review=dict(Counter(r['review'] for r in rows)),
            supplied=allsets[-1],empty=allsets[0],candidates=[r['label'] for r in rows if r['bucket'] in ('derived','primitive')],
            audit_sha256=sha256(audit_path.read_bytes()).hexdigest(),input_sha256=sha256((build/'rows.jsonl').read_bytes()).hexdigest())
    dump(out/'summary.json',summary)
    print(json.dumps(summary,indent=2))
if __name__=='__main__':run(*map(Path,sys.argv[1:5]))
