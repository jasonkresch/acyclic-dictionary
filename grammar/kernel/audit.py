"""Verify a complete lesson order against the original reader and frozen alternatives."""
import argparse
import csv
from collections import Counter, defaultdict
import gzip
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
GRAMMAR = HERE.parent


def read(path):
    return json.loads(path.read_text(encoding='utf8'))


def tsv(path):
    op = gzip.open if path.suffix == '.gz' else open
    with op(path, 'rt', encoding='utf8', newline='') as f:
        yield from csv.DictReader(f, delimiter='\t')


def table(path, fields, rows):
    with path.open('w', encoding='utf8', newline='') as f:
        w = csv.writer(f, delimiter='\t', lineterminator='\n')
        w.writerow(fields)
        w.writerows(rows)


def save(path, value):
    path.write_text(json.dumps(value, sort_keys=True, indent=2, ensure_ascii=False)+'\n', encoding='utf8')


def data(tmp):
    labels, statuses, records, lexical = [], [], [], []
    for line in (tmp/'reader.jsonl').open(encoding='utf8'):
        key, _, rec, _, ds, _, _, status = json.loads(line)
        labels.append(key)
        statuses.append(status)
        lexical.append(ds)
        records.append(rec)
    ixs = {l:i for i,l in enumerate(labels)}
    assert len(ixs) == len(labels) == 206954
    gr = {r['id']:r for r in tsv(GRAMMAR/'senses.tsv')}
    assert len(gr) == 703 and set(gr).isdisjoint(labels)
    form = defaultdict(set)
    for k,r in gr.items():
        assert r['definition'].strip() and r['example'].strip()
        form[r['form']].add(k)
    assert len(form) == 163
    starts = {labels[i] for i,t in enumerate(statuses) if t=='Start'}
    assert len(starts)==93
    inputs = {labels[i] for i,t in enumerate(statuses) if t=='Formula' and not lexical[i]}
    assert len(inputs)==52
    assert starts == {r['id'] for r in tsv(HERE/'ordinary-review.tsv')}
    ledger=tmp/'occurrences.tsv'
    assert hashlib.sha256(ledger.read_bytes()).hexdigest()==read(GRAMMAR/'results/summary.json')['ledger_sha256']
    tags=defaultdict(list)
    for r in tsv(ledger):
        g, f=r['grammar_id'], r['form']
        assert not g or g in form[f]
        tags[int(r['record'])].append((g,f))
    options={}
    excluded = set()
    for r in tsv(HERE/'exclusions.tsv'):
        excluded.add((r['id'], tuple(r['requires'].split())))
        assert r['reason'].strip()
    for k,r in gr.items():
        if r['requires']!='-':
            for j,alt in enumerate(r['requires'].split('|'),1):
                options[k,'senses:'+str(j)] = alt.split()
    assert excluded <= {(k,tuple(v)) for (k,m),v in options.items()}
    for f in ('ordinary','meanings'):
        for n,row in enumerate(tsv(HERE/(f+'.tsv')),1):
            key=row['id']
            assert key in (ixs if f=='ordinary' else gr) and key not in inputs
            assert row['definition'].strip()
            options[key,f+':'+str(n)]=row['requires'].split()
    assert all(a and all(k in gr or k in ixs for k in a) for a in options.values())
    return labels, statuses, records, lexical, ixs, gr, form, starts, inputs, tags, options, excluded


def verify(case, mode, folder, common, prove=False):
    (labels, statuses, records, lexical, ixs, gr, form, starts, inputs, tags, options, excluded)=common
    joint=case in ('grammar','both','guarded')
    guarded=case=='guarded'
    refused=set()
    solver=read(folder/'proof.json')
    paid=set(solver['starts'])
    rules=solver['rules']
    variable=set(rules)
    assert not (paid & inputs)
    assert variable >= set(gr)|starts
    assert set(solver['selected'])==variable
    seen={}
    covered=set()
    unresolved, outside = Counter(),Counter()
    route_counts=Counter()
    levels, layer_gram=Counter(), Counter()
    untyped=set()
    active_edges=0
    declared={k:set() for k in rules}
    for (g,name),alt in options.items():
        if name.startswith('senses:') and joint and (g,tuple(alt)) in excluded:
            continue
        if name.startswith('ordinary:') and case not in ('ordinary','both','guarded'):
            continue
        if name.startswith('meanings:') and not joint:
            continue
        declared[g].add((name, frozenset(alt)))
    # Each row must follow its actual prerequisites. Keep the closure of
    # variable nodes only for an independent check of the projected proof.
    bits = {k:1<<j for j,k in enumerate(sorted(variable))}
    collapsed={}
    paid_kind=Counter()
    for rank,row in enumerate(tsv(folder/'order.tsv.gz')):
        key,route=row['id'],row['route']
        assert key not in seen and (key in ixs or key in gr)
        if key in variable:
            assert solver['selected'][key]==route
        ds=row['requires'].split()
        assert len(ds)==len(set(ds)),key
        required=set(ds)
        missing={j for j in ds if j not in seen}
        assert not missing,(key,missing)
        active_edges+=len(ds)
        orig=set()
        a=b=0
        original_a=[]
        original_b=[]
        if key in ixs:
            i=ixs[key]
            orig={labels[x] for x in lexical[i]}
            if statuses[i]=='Active':
                for g,f in tags.get(records[i],()):
                    if g:
                        orig.add(g)
                    elif f in form:
                        original_a.append(f)
                        if mode=='all_readings':
                            orig.update(form[f])
                    else:
                        original_b.append(f)
            if guarded and statuses[i]=='Active' and not orig and (original_a or original_b):
                refused.add(key)
                assert key in variable and route!='reader'
            elif key in variable and statuses[i]!='Start':
                declared[key].add(('reader',frozenset(orig)))
        if route=='seed':
            assert key in paid and not ds
            paid_kind['grammar' if key in gr else 'ordinary' if key in starts else 'added']+=1
        elif route=='input':
            assert key in inputs and not ds
        elif route=='reader':
            assert key in ixs and statuses[i]!='Start' and key not in inputs
            assert required==orig,(key,required^orig)
            a,b=len(original_a),len(original_b)
            unresolved.update(original_a)
            outside.update(original_b)
            if not ds:
                assert a or b, key
                untyped.add(key)
        else:
            assert key in variable and (route,frozenset(required)) in declared[key],(key,route)
        assert (int(row['ambiguous']),int(row['outside']))==(a,b),(key,row)
        assert (route=='seed')==(key in paid)
        level=max((seen[k][0]+1 for k in ds),default=0)
        inherited_a=bool(a) or any(seen[k][1] for k in ds)
        inherited_b=bool(b) or any(seen[k][2] for k in ds)
        assert int(row['level'])==level,(key,row['level'],level)
        assert tuple(int(row[f]) for f in ('via_ambiguous','via_outside'))==(inherited_a,inherited_b)
        seen[key]=(level,inherited_a,inherited_b)
        if not (inherited_a or inherited_b):
            covered.add(key)
        if key in variable:
            collapsed[key]=bits[key]
        else:
            mask=0
            for dep in ds:
                mask |= collapsed[dep]
            collapsed[key]=mask
        route_counts[route.split(':')[0]]+=1
        levels[level]+=1
        if key in gr:
            layer_gram[level]+=1
    assert seen.keys()==ixs.keys()|gr.keys()
    if guarded:
        assert not untyped and refused==set(solver['blocked_readers'])
    assert all(declared[g] for g in gr) if joint else True
    assert len(paid)==sum(paid_kind.values())
    # Every licensed alternative must be in the supplied proof, even when it
    # is cyclic or dominated. Check its projection without using the solver.
    for g,alts in rules.items():
        routes=solver['routes'][g]
        assert len(alts)==len(routes)
        got={(r['route'],frozenset(r['requires'])) for r in routes}
        assert got==declared[g],(g,got^declared[g])
        for req,r in zip(alts,routes):
            mask=0
            for k in r['requires']:
                mask |= collapsed[k]
            assert sum(bits[k] for k in set(req))==mask,(g,r)
    # Each packed block requires a distinct seed by the first-member argument.
    used=set()
    cert=solver['certificate']['disjoint']
    for trap in cert:
        u=set(trap)
        assert u and used.isdisjoint(u)
        assert all(u.intersection(a) for k in u for a in rules[k])
        used.update(u)
    assert len(cert)<=solver['lower']<=len(paid)
    assert not solver['exact'] or solver['lower']==len(paid)
    if prove and len(cert)!=len(paid) and solver['exact']:
        sys.path.insert(0,str(GRAMMAR))
        from check_minima import prove as check_lower
        check_lower(rules,{g:g for g in rules},len(paid))
    strict_gram=len(covered.intersection(gr))
    return dict(nodes=len(seen),edges=active_edges,starts=len(paid),lexical=len(paid-set(gr)),
                grammar=len(paid.intersection(gr)),other_starts=sorted(paid-starts-set(gr)),model_inputs=len(inputs),
                unknown_only=sorted(untyped),charged_open=sorted(refused&paid),no_open_tags_lexical=len(covered)-strict_gram,
                no_open_tags_grammar=strict_gram,certified_disjoint=len(cert),lower=solver['lower'],exact=solver['exact'],
                routes=dict(route_counts),depth=max(levels),direct_unresolved=sum(unresolved.values()),
                direct_outside=sum(outside.values()),unlisted_forms=len(outside),ambiguous_forms=len(unresolved),
                changes_ordinary_starts=sorted(starts-paid),
                spelling_count=len({gr[k]['form'] if k in gr else k.rsplit('_s',1)[0] for k in paid}),
                no_outside=sum(not gaps[2] for gaps in seen.values()))


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Assertions must be enabled')
    p=argparse.ArgumentParser()
    p.add_argument('scratch',type=Path)
    p.add_argument('build',type=Path)
    p.add_argument('--check-lower',action='store_true')
    arg=p.parse_args()
    common=data(arg.scratch)
    out={}
    for case,modes in read(arg.build/'summary.json').items():
        out[case]={}
        for mode,r in modes.items():
            stats=verify(case,mode,arg.build/case/mode,common,arg.check_lower)
            print(case, mode,stats['starts'],stats['certified_disjoint'],stats['unknown_only'],flush=True)
            assert r['edges']==stats['edges'] and r['upper']==stats['starts']
            out[case][mode]=stats
    save(arg.build/'checked.json',out)
