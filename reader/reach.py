"""Count distinct downstream sense labels on the acyclic lexical graph.

A Python integer holds the union of the users known so far. Propagating the
bitsets in reverse topological order lets us discard each one after its last
use. A shared descendant reached along two paths contributes only one bit.
"""
import json
import sys

def reach(deps, order):
    n = len(deps)
    masks = [0] * n
    counts = [None] * n
    for bit, i in enumerate(reversed(order)):
        assert counts[i] is None
        counts[i] = masks[i].bit_count()
        users = masks[i] | (1 << bit)
        masks[i] = 0
        for j in deps[i]:
            assert counts[j] is None
            masks[j] |= users
    assert None not in counts
    return counts

if __name__ == "__main__":
    json.dump(reach(*json.load(sys.stdin)), sys.stdout)
