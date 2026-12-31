"""Post-run diagnostic of unassigned tags, with fixed inputs and a separate strict test."""
from collections import defaultdict
import gzip
import json
from pathlib import Path
import sys
from audit import HERE, data, table, tsv


def close(candidates, inputs, seeds):
    known = {}
    for k in sorted(inputs|seeds):
        known[k] = (0,'seed' if k in seeds else 'input',[])
    while True:
        new = {}
        for k,alts in candidates.items():
            if k not in known:
                for route,ds in alts:
                    if all(d in known for d in ds):
                        assert ds
                        new[k] = (1+max(known[d][0] for d in ds),route,ds)
                        break
        if not new:
            break
        known.update(new)
    assert all(k in known or all(any(d not in known for d in ds) for _,ds in alts)
               for k,alts in candidates.items())
    return known


def main(source):
    out = HERE/'results'
    labels, status, record, lex, idx, gr, _, _, inputs, tags, _, _ = data(source)
    with gzip.open(out/'matched.json.gz', 'rt', encoding='utf8') as f:
        p=json.load(f)
    seeds = set(p['starts'])
    # Never reinterpret a withheld occurrence as resolved. Remove the
    # entire reader route whenever even one of its tags has no assignment.
    gaps = {k:[f for g,f in tags[record[i]] if not g]
            for i,k in enumerate(labels) if status[i]=='Active'}
    gaps = {k:v for k,v in gaps.items() if v}
    candidates = {}
    for i,k in enumerate(labels):
        if k in inputs or k in seeds or k in p['routes'] or k in gaps:
            continue
        deps = {labels[x] for x in lex[i]}
        if status[i]=='Active':
            deps.update(g for g,f in tags[record[i]])
        assert deps and '' not in deps
        candidates[k] = [('reader', sorted(deps))]
    for k,alts in p['routes'].items():
        candidates[k]=[(a['route'],a['requires']) for a in alts
                       if a['route']!='reader' or k not in gaps]
    known = close(candidates, inputs, seeds)
    table(out/'closed.tsv', ['id','level','requires','route'],
          ((k,l,' '.join(ds),r) for k,(l,r,ds) in known.items()))

    # Find the first open uses above the inputs, on the shipped paths.
    # Count distinct grammar lessons affected, including indirect ones.
    first = {}
    affected = defaultdict(set)
    clean = set()
    for row in tsv(out/'lessons.tsv.gz'):
        k = row['id']
        inherited = frozenset().union(*(first[d] for d in row['requires'].split()))
        if not inherited and (int(row['ambiguous']) or int(row['outside'])):
            inherited=frozenset([k])
        first[k]=inherited
        assert bool(inherited)==bool(int(row['via_ambiguous']) or int(row['via_outside']))
        if k in gr:
            for j in inherited:
                affected[j].add(k)
        if not inherited:
            clean.add(k)
    assert clean <= known.keys()
    table(out/'review.tsv',['id','forms','grammar_readings_affected','readings'],
          ((k,' '.join(gaps[k]),len(a),' '.join(sorted(a)))
           for k,a in sorted(affected.items(),key=lambda t:(-len(t[1]),t[0]))))
    print('Selected order', len(clean), len(clean & gr.keys()), 'grammar')
    print('Any allowed route', len(known), len(known.keys() & gr.keys()), 'grammar')
    print('Early definitions to review', len(affected))
    from strict import check
    check(p, candidates, inputs, set(gr), close, out)
    import strict_guide
    strict_guide.check(candidates, inputs, close)
    strict_guide.guide(source)


if __name__ == '__main__':
    main(Path(sys.argv[1]))
