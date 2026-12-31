"""Post-run proof of both guarded optima using the two published projections.

Standalone Python 3. No optimization library or downloaded dictionary needed.
Use audit.py to check that each projection corresponds to the underlying data.
"""
import gzip
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent / 'results'


def check(mode, key_pair, extra_blocks):
    with gzip.open(ROOT / (mode + '.json.gz'), 'rt', encoding='utf8') as f:
        proof = json.load(f)
    rules = proof['rules']
    starts = set(proof['starts'])
    # Upper bound. Rebuild the full set from this proposed starting set.
    known = starts.copy()
    assert known <= rules.keys()
    for k in proof['order']:
        assert k in known or any(known.issuperset(a) for a in rules[k]), k
        known.add(k)
    assert known == rules.keys()

    # In each block every available explanation for each member requires
    # some member of that block. A first member must therefore be supplied.
    def closed(block):
        assert block and all(not block.isdisjoint(a) for k in block for a in rules[k]), block

    blocks = list(map(set, proof['certificate']['disjoint']))
    pair = set(key_pair.split())
    assert pair in blocks and len(pair) == 2
    used = set()
    for block in blocks:
        closed(block)
        assert used.isdisjoint(block)
        used.update(block)
    # Suppose we had just one input per block. No input could lie outside
    # their union. Each of the next two blocks would force a DIFFERENT
    # member of the same pair. Hence an extra input is necessary.
    for name, extra in zip(key_pair.split(), extra_blocks, strict=True):
        block = set(extra.split())
        closed(block)
        assert used & block == {name}
    assert len(blocks) + 1 == len(starts) == proof['lower']
    print(mode, len(blocks), 'disjoint blocks plus one, matching', len(starts), 'supplied meanings')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Assertions must be enabled')
    check('matched', 'enterprise_s1 important_s1',
          ['enterprise_s1 require_s1', 'important_s1 require_s1 rule_s1 worthy_s2'])
    check('all_readings', 'goal_s1 come_into_s1',
          ['goal_s1 for_g16', 'come_into_s1 perceive_s2'])
