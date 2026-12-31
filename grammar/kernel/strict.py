"""Supplementary test. Require all 703 grammar and 93 ordinary meanings,
with no unassigned or unlisted tags permitted on any of their paths.
Only these 796 target IDs can be paid for. Additional entries remain helpers.
"""
from itertools import product
import sys
from audit import HERE, save, table, tsv


def check(p, candidates, inputs, gr, close, out):
    sys.path.insert(0, str(HERE.parent))
    from solve import solve
    targets = gr | {r['id'] for r in tsv(HERE/'ordinary-review.tsv')}
    assert len(targets) == 796
    # Giving all target senses for free gives an upper bound on the
    # intermediate meanings that can ever help prove a target.
    possible = close(candidates, inputs, targets)
    # For each auxiliary node list its possible sets of target prerequisites.
    # A productive proof can be chosen without repeating a node on a path.
    # Fixed points with subsumption also handle mutually dependent helpers.
    proof = {k:{frozenset([k])} for k in targets}
    proof.update({k:{frozenset()} for k in inputs})

    def expand(k):
        options=set()
        for _,ds in candidates.get(k,()):
            if all(d in proof for d in ds):
                for choice in product(*(proof[d] for d in ds)):
                    options.add(frozenset().union(*choice))
        return {a for a in options if not any(b<a for b in options)}

    helpers=sorted(possible.keys()-targets-inputs)
    while True:
        changed=False
        for k in helpers:
            options=expand(k)
            if options and options!=proof.get(k):
                proof[k]=options
                changed=True
        if not changed:
            break
    assert proof.keys()==possible.keys()
    rules={k:sorted(sorted(a) for a in expand(k)) for k in sorted(targets)}
    result=solve(rules, {k:k for k in targets})
    paid=set(result['starts'])
    known=close(candidates, inputs, paid)
    assert targets<=known.keys()
    for k,(level,route,ds) in known.items():
        if not ds:
            assert k in inputs|paid
        else:
            assert (route,ds) in candidates[k]
            assert all(known[d][0]<level for d in ds)
    blocks=result['certificate']['disjoint']
    used=set()
    for group in blocks:
        block=set(group)
        assert block and used.isdisjoint(block)
        assert all(not block.isdisjoint(a) for k in group for a in rules[k])
        used.update(group)
    assert len(blocks)<=result['lower']<=len(paid)
    if len(blocks)<len(paid) and result['exact']:
        from check_minima import prove
        prove(rules,{g:g for g in rules},len(paid))
    save(out/'strict.json',dict(targets=len(targets),ordinary=sorted(paid-gr),
         grammar=sorted(paid&gr),model_inputs=sorted(inputs),lower=result['lower'],
         upper=len(paid),disjoint=blocks,rules=rules))
    table(out/'strict.tsv',['id','level','requires','route'],
          ((k,l,' '.join(ds),r) for k,(l,r,ds) in known.items()))
    print('Strict',len(targets),'targets,',len(known),'reachable,',len(paid-gr),'ordinary and',
          len(paid&gr),'grammar starts. Bounds',len(blocks),result['lower'],len(paid))
