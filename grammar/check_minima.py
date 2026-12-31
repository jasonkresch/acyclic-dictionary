"""Independent lower bounds via sets that cannot be learned without a seed.

Optional verification with SciPy / HiGHS. Never selects a dictionary reading.
"""
import json
from pathlib import Path
import csv
import sys
import numpy as np
from scipy.optimize import milp, Bounds, LinearConstraint
from scipy.sparse import csc_matrix


def prove(rules, group, target):
    # If every analysis of every member of S needs a member of S, no
    # member can be the first learned. Consequently S must contain a seed.
    # A set of such necessary constraints suffices to prove a lower bound.
    words = sorted(set(group.values()))
    position = {w: i for i, w in enumerate(words)}
    cuts = {}
    def residual(candidates):
        old = set(candidates)
        while True:
            subset = {g for g in old if all(old.intersection(a) for a in rules[g])}
            if subset == old:
                return subset
            old = subset

    def add(trap):
        assert trap and residual(trap) == trap
        key = tuple(sorted({position[group[g]] for g in trap}))
        cuts[key] = sorted(trap)

    for g, alts in rules.items():
        if all(g in a for a in alts):
            add({g})
    for g, alts in rules.items():
        if not alts or all(g in a for a in alts):
            continue
        for j in set().union(*alts):
            if j < g and rules[j] and all(j in a or g in a for a in alts+rules[j]):
                add({g,j})
    n = len(words)
    for iteration in range(300):
        # Can even these necessary conditions be met on one less seed?
        indexes = [(i,j) for i,row in enumerate(cuts) for j in row]
        A = csc_matrix((np.ones(len(indexes)),tuple(zip(*indexes)) if indexes else ([],[])),
                       shape=(len(cuts),n))
        check = milp(np.ones(n), integrality=1, bounds=Bounds(0,1),
                     constraints=[LinearConstraint(A,1,np.inf),
                                  LinearConstraint(np.ones((1,n)),0,target-1)],
                     options={'time_limit':40,'mip_rel_gap':0})
        if check.status == 2:
            return len(cuts), iteration
        if not check.success:
            raise RuntimeError(check.message)
        blocked = residual({g for g in rules if check.x[position[group[g]]] < 0.5})
        assert blocked, 'Smaller set satisfies the complete graph'
        size = len(cuts)
        while blocked:
            trap = blocked.copy()
            for g in sorted(blocked):
                if g in trap:
                    trap = residual(trap-{g}) or trap
            add(trap)
            blocked = residual(blocked-trap)
        assert len(cuts) > size
    raise RuntimeError('Bound remains open')


if __name__ == '__main__':
    tmp = Path(sys.argv[1])
    with Path(__file__).with_name('senses.tsv').open(encoding='utf8') as f:
        words = {r['id']:r['form'] for r in csv.DictReader(f, delimiter='\t')}
    for mode in ('separate','given','matched','all_readings'):
        rules = json.loads((tmp/(mode+'-alternatives.json')).read_text())
        result = json.loads((tmp/(mode+'.json')).read_text())
        for key, cost in [('starts',{g:g for g in rules}),('word_starts',words)]:
            target = len(result[key])
            print(mode, key, target, prove(rules, cost, target), flush=True)
