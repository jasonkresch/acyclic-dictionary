"""Minimum seeds for a finite Horn grammar. Python 3.11+, no dependencies.

solve(rules, forms) solves two problems. A sense seed provides one head,
whereas a word seed provides every head with exactly the same spelling.
Each alternative is a conjunction. No alternatives means compulsory,
one empty conjunction means free. Self-dependent alternatives cannot
establish a new head and are ignored when solving.

The optimization uses necessary hitting-set constraints. For any nonempty
set U of heads, if every alternative for every head in U requires a head
in U, some seed must supply a member of U (consider the first one learned).
Conversely any failed closure leaves exactly such a set. We add constraints
from failed closures and solve the resulting relaxation by bounded exact
search. A feasible closure at the proven lower bound certifies optimality.
A work limit can interrupt the search, never the verification of a solution.

Run python3 solve.py to check against exhaustive enumeration.
"""

from collections import Counter


def _bits(mask):
    while mask:
        bit = mask & -mask
        yield bit
        mask -= bit


def _union(masks):
    result = 0
    for mask in masks:
        result |= mask
    return result


def _clean(head, alternatives):
    """Remove self references and redundant supersets."""
    alts = set(d for d in alternatives if not d & head)
    if len(alts) <= 1:
        return tuple(alts)
    ordered = sorted(alts, key=lambda d: (d.bit_count(), d))
    if not ordered[0]:
        return (0,)
    if ordered[0].bit_count() == ordered[-1].bit_count():
        return tuple(ordered)  # distinct sets of equal size cannot dominate
    result = []
    for d in ordered:
        if not any(e & d == e for e in result):
            result.append(d)
    return tuple(result)


def _components(graph):
    """Kosaraju's algorithm for a bitmask adjacency map, including isolates."""
    reverse = dict.fromkeys(graph, 0)
    for u, edges in graph.items():
        for v in _bits(edges):
            reverse[v] |= u
    seen = 0
    post = []
    for root in graph:
        if root & seen:
            continue
        stack = [(root, graph[root])]
        seen |= root
        while stack:
            u, edges = stack[-1]
            unseen = edges & ~seen
            if unseen:
                v = unseen & -unseen
                seen |= v
                stack.append((v, graph[v]))
            else:
                post.append(u)
                stack.pop()
    for root in reversed(post):
        if not seen & root:
            continue
        component = frontier = root
        seen ^= root
        while frontier:
            frontier = _union(reverse[v] for v in _bits(frontier)) & seen
            component |= frontier
            seen ^= frontier
        yield component


def _residual(rules, unknown, budget=None):
    """Close the complement of unknown. Return heads still unknown."""
    previous = None
    while unknown and unknown != previous:
        previous = unknown
        if budget is not None:
            budget.spend(unknown.bit_count())
        for v in _bits(previous):
            for d in rules[v]:
                if not d & unknown:
                    unknown ^= v
                    break
    return unknown


def _reduce(rules, label):
    """Preserve the optimum and the lift of solutions to original labels.

    A fixed seed selection succeeds iff it succeeds inside each SCC with
    external dependencies free. Process SCCs dependency-first to lift it.
    Inlining a nonseed substitutes its alternatives into each use. When
    its label supplies it alone, we can also dispense with that seed if
    (a) a single other head implies it, or (b) only one head uses it.
    Replace the seed by that predecessor in (a), or its sole user in (b).
    In (b) we can then learn the eliminated head last. These exchanges
    preserve cost or improve it. Forced labels after exchanges need not
    be mandatory in the original problem.
    """
    paid = 0
    rules = rules.copy()
    while rules:
        forced = _union(label[v] for v, ds in rules.items() if not ds)
        paid |= forced
        left = _residual(rules, _union(v for v in rules if not label[v] & paid))
        graph = {v: _union(rules[v]) & left for v in _bits(left)}
        restricted = {}
        for comp in _components(graph):
            if comp.bit_count() > 1:  # self-dependent alternatives already gone
                for v in _bits(comp):
                    restricted[v] = _clean(v, (d & comp for d in rules[v]))
        pruned = rules != restricted
        rules = restricted
        if any(not ds or not ds[0] for ds in rules.values()):
            continue

        changed = False
        while rules:
            seen = many = 0
            for ds in rules.values():
                deps = _union(ds)
                many |= deps & seen
                seen |= deps
            counts = Counter(label[v] for v in rules)
            for v, ds in rules.items():
                if counts[label[v]] != 1:
                    continue
                if len(ds) == 1 and ds[0].bit_count() == 1:
                    break
                if not many & v and len(ds) <= 8:
                    # Bound the size of a distributive expansion.
                    if len(ds) == 1 or all(len(rs) * len(ds) <= 32
                                          for rs in rules.values() if _union(rs) & v):
                        break
            else:
                break
            rules.pop(v)
            changed = True
            stop = False
            for w, rs in rules.items():
                if _union(rs) & v:
                    rules[w] = _clean(w, ((d & ~v) | extra for d in rs
                                          for extra in (ds if d & v else (0,))))
                    if not rules[w] or not rules[w][0]:
                        stop = True
            if stop:
                break
        if not changed and not pruned:
            break
    return paid, rules


class _Limit(Exception):
    pass


class _Budget:
    def __init__(self, limit):
        self.left = limit

    def spend(self, amount):
        self.left -= amount
        if self.left < 0:
            raise _Limit


class _Cover:
    """Hitting set relaxation on seed labels. Pairs use bitset adjacency."""

    def __init__(self, labels, budget):
        self.labels = labels
        self.pairs = dict.fromkeys(_bits(labels), 0)
        self.singles = 0
        self.larger = set()
        self.budget = budget

    def add(self, cut):
        size = cut.bit_count()
        assert size
        if size == 1:
            self.singles |= cut
        elif size == 2:
            u = cut & -cut
            v = cut ^ u
            self.pairs[u] |= v
            self.pairs[v] |= u
        else:
            self.larger.add(cut)

    def _pack(self, remaining, larger):
        """Disjoint cliques need size - 1 hits each, other disjoint cuts one."""
        self.budget.spend(remaining.bit_count() + len(larger))
        vertices = [(degree, v) for v in _bits(remaining)
                    if (degree := (self.pairs[v] & remaining).bit_count())]
        unused = remaining
        bound = 0
        for _, v in sorted(vertices):
            if not unused & v:
                continue
            neighbors = self.pairs[v] & unused
            if neighbors:
                unused ^= v
                while neighbors:
                    w = neighbors & -neighbors
                    unused ^= w
                    neighbors &= self.pairs[w]
                    bound += 1
        for cut in larger:
            if cut & unused == cut:
                unused ^= cut
                bound += 1
        return bound, max(vertices)[1] if vertices else 0

    def _greedy(self, remaining, larger):
        chosen = 0
        while True:
            self.budget.spend(remaining.bit_count() + len(larger))
            scores = {v: (self.pairs[v] & remaining).bit_count()
                      for v in _bits(remaining)}
            for cut in larger:
                self.budget.spend(cut.bit_count())
                for v in _bits(cut):
                    scores[v] += 1
            if not any(scores.values()):
                return chosen
            v = max(scores, key=scores.get)
            chosen |= v
            remaining ^= v
            larger = [cut for cut in larger if not cut & v]

    def _feasible(self, remaining, larger, k):
        """Find any cover of size <= k, or prove there is none."""
        lower, pivot = self._pack(remaining, larger)
        if lower > k:
            return None
        if not lower:
            return 0
        if pivot:
            # Every cover takes the pivot or every one of its neighbors.
            branches = (pivot, self.pairs[pivot] & remaining)
        else:
            # No pairs left. Branch on an unsatisfied shortest clause.
            self.budget.spend(len(larger) * larger[0].bit_count())
            branches = sorted(_bits(larger[0]),
                              key=lambda v: -sum(bool(v & c) for c in larger))
        for take in branches:
            need = take.bit_count()
            if need > k:
                continue
            self.budget.spend(len(larger) + 1)
            rest = [c for c in larger if not c & take]
            result = self._feasible(remaining ^ take, rest, k - need)
            if result is not None:
                return result | take
        return None

    def minimum(self, problem):
        remaining = self.labels & ~self.singles
        larger = sorted((c for c in self.larger if not c & self.singles),
                        key=lambda c: (c.bit_count(), c))
        forced = self.singles.bit_count()
        packed, _ = self._pack(remaining, larger)
        problem.lower = max(problem.lower, forced + packed)
        if problem.done():
            return problem.best
        greedy = self.singles | self._greedy(remaining, larger)
        problem.consider(greedy)
        if problem.done():
            return problem.best
        while problem.lower < greedy.bit_count():
            answer = self._feasible(remaining, larger, problem.lower - forced)
            if answer is not None:
                return self.singles | answer
            # A failed complete search rules out this size for the grammar too.
            problem.lower += 1
            if problem.done():
                return problem.best
        return greedy


def _shrink(rules, unknown, budget):
    """Shrink a nonempty failed closure to an inclusion-minimal obstruction."""
    active = unknown
    stack = [list(_bits(active))]
    while stack:
        block = stack.pop()
        drop = _union(block) & active
        if not drop:
            continue
        test = _residual(rules, active ^ drop, budget)
        if test:
            active = test
        elif len(block) > 1:
            mid = len(block) // 2
            stack.extend((block[:mid], block[mid:]))
    return active


def _packing(rules, names, labels, starts, work_limit):
    """Try to prove a bound directly with disjoint sets of original heads.

    Remove one start at a time, granting every label from earlier sets for
    free to ensure the new obstruction is disjoint even for word seeds.
    A packing need not reach the full search bound (e.g., a mutual triangle).
    """
    effects = {}
    for v in rules:
        key = labels[v]
        effects[key] = effects.get(key, 0) | v
    found = []
    used = 0
    for v, ds in rules.items():
        if not ds and not used & labels[v]:
            found.append([names[v]])
            used |= labels[v]
    free = _union(effects[s] for s in _bits(starts))
    budget = _Budget(min(work_limit, 500_000))
    for s in _bits(starts & ~used):
        try:
            unknown = _residual(rules, _union(rules) & ~(free ^ effects[s]), budget)
            if unknown:
                obstruction = _shrink(rules, unknown, budget)
                for v in _bits(obstruction):
                    free |= effects[labels[v]]
                found.append([names[v] for v in _bits(obstruction)])
        except _Limit:
            break
    return found


class _Problem:
    """One independent block of cyclic heads coupled by seed spellings."""

    def __init__(self, rules, label, budget):
        self.rules = rules
        self.label = label
        self.all = _union(rules)
        self.effects = {}
        for v in rules:
            key = label[v]
            self.effects[key] = self.effects.get(key, 0) | v
        self.budget = budget
        self.best = _union(self.effects)
        self.lower = 1  # every remaining head needs at least one dependency
        self.cover = _Cover(self.best, budget)

    def done(self):
        return self.lower == self.best.bit_count()

    def left(self, seeds, budget):
        known = _union(self.effects[s] for s in _bits(seeds))
        return _residual(self.rules, self.all ^ known, budget)

    def consider(self, seeds):
        if seeds.bit_count() < self.best.bit_count() and not self.left(seeds, self.budget):
            self.best = seeds

    def initial(self):
        """Get a feasible upper bound, then remove redundant seeds."""
        frequency = Counter(self.label[w] for ds in self.rules.values()
                            for w in _bits(_union(ds)))
        order = sorted(self.effects, key=lambda s: (-frequency[s], s))
        unknown = self.all
        chosen = 0
        for s in order:
            if self.effects[s] & unknown:
                chosen |= s
                unknown = _residual(self.rules, unknown & ~self.effects[s], self.budget)
        assert not unknown
        self.best = chosen
        for s in reversed(order):
            if s & self.best:
                self.consider(self.best ^ s)

    def learn(self, unknown):
        """Discover disjoint obstructions, shrinking each by block deletion."""
        while unknown:
            active = _shrink(self.rules, unknown, self.budget)
            cut = _union(self.label[v] for v in _bits(active))
            self.cover.add(cut)
            known = _union(self.effects[s] for s in _bits(cut))
            unknown = _residual(self.rules, unknown & ~known, self.budget)

    def run(self):
        try:
            if self.done():
                return
            self.initial()
            if self.done():
                return
            mandatory = {}
            for v, ds in self.rules.items():
                common = ds[0]
                for d in ds[1:]:
                    common &= d
                mandatory[v] = common
            for v, deps in mandatory.items():
                self.budget.spend(deps.bit_count())
                for w in _bits(deps & (v - 1)):
                    if mandatory[w] & v:
                        self.cover.add(self.label[v] | self.label[w])
            while not self.done():
                seeds = self.cover.minimum(self)
                if self.done():
                    break
                unknown = self.left(seeds, self.budget)
                if not unknown:
                    self.best = seeds
                    break
                self.learn(unknown)
        except _Limit:
            pass
        assert self.lower <= self.best.bit_count()


def _optimize(rules, labels, work_limit):
    paid, rules = _reduce(rules, labels)
    groups = {}
    for v in rules:
        g = labels[v]
        groups[g] = groups.get(g, 0) | v
    graph = {v: _union(ds) | groups[labels[v]] for v, ds in rules.items()}
    lower = paid.bit_count()
    best = paid
    blocks = []
    budget = _Budget(work_limit)
    for comp in sorted(_components(graph), key=lambda c: (c.bit_count(), c)):
        block = {v: rules[v] for v in _bits(comp)}
        p = _Problem(block, labels, budget)
        p.run()
        best |= p.best
        lower += p.lower
        blocks.append([len(block), p.lower, p.best.bit_count()])
    assert lower <= best.bit_count()
    return best, lower, {"fixed_after_reductions": paid.bit_count(),
                         "blocks_heads_lower_upper": blocks,
                         "limit_reached": budget.left < 0}


def _witness(rules, names, starts):
    """Reconstruct using only the supplied alternatives, before reductions."""
    order = [names[v] for v in _bits(starts)]
    chosen = {v: [] for v in order}
    unknown = _union(rules) ^ starts
    while unknown:
        before = unknown
        for v in _bits(before):
            for d in rules[v]:
                if not d & unknown:
                    order.append(names[v])
                    chosen[names[v]] = [names[w] for w in _bits(d)]
                    unknown ^= v
                    break
        if before == unknown:
            raise AssertionError("Seed set failed verification on original rules")
    return order, chosen


def solve(rules, forms, *, work_limit=3_000_000):
    """Return verified witnesses and bounds, with a deterministic search budget.

    IDs should be strings or integers, and spellings strings. Grouping is
    by exact equality. The budget applies separately to each optimization.
    'cycles' reports cyclic SCCs of the original union of alternatives,
    including self-loops. It does not imply each SCC requires a start.
    In each certificate, 'disjoint' lists original head sets whose every
    definition intersects the same set. These sets share no seed options.
    Their count is a direct lower bound, sometimes weaker than the search
    bound. A separate pass of at most min(work_limit, 500000) budget units
    per objective tries to construct this human-checkable certificate.
    """
    ids = sorted(rules, key=lambda x: (type(x).__name__, str(x)))
    bits = {name: 1 << i for i, name in enumerate(ids)}
    names = {b: name for name, b in bits.items()}
    raw = {bits[v]: [_union(bits[w] for w in alt) for alt in rules[v]] for v in ids}
    graph = {v: _union(ds) for v, ds in raw.items()}
    cycles = [[names[v] for v in _bits(c)] for c in _components(graph)
              if c.bit_count() > 1 or graph[c] & c]
    clean = {v: _clean(v, ds) for v, ds in raw.items()}
    unavoidable = [names[v] for v, ds in clean.items() if not ds]
    starts, lower, record = _optimize(clean, {v: v for v in names}, work_limit)
    order, chosen = _witness(clean, names, starts)
    record["disjoint"] = _packing(clean, names, {v: v for v in names}, starts, work_limit)
    lower = max(lower, len(record["disjoint"]))

    word_bits = {}
    labels = {}
    for v, name in names.items():
        spelling = forms[name]
        labels[v] = word_bits.setdefault(spelling, v)
    if len(word_bits) == len(names):
        words, word_lower, word_record = starts, lower, record.copy()
    else:
        words, word_lower, word_record = _optimize(clean, labels, work_limit)
        # The sense witness also supplies an upper bound on the word problem.
        alternative = _union(labels[v] for v in _bits(starts))
        if alternative.bit_count() < words.bit_count():
            words = alternative
        word_record["disjoint"] = _packing(clean, names, labels, words, work_limit)
        word_lower = max(word_lower, len(word_record["disjoint"]))
    word_starts = sorted(w for w, b in word_bits.items() if b & words)
    granted = _union(v for v, g in labels.items() if g & words)
    _witness(clean, names, granted)
    assert word_lower <= len(word_starts) <= starts.bit_count()
    return {"starts": [names[v] for v in _bits(starts)], "order": order,
            "chosen": chosen, "lower": lower, "exact": lower == starts.bit_count(),
            "cycles": cycles, "unavoidable": unavoidable, "certificate": record,
            "word_starts": word_starts, "word_lower": word_lower,
            "word_exact": word_lower == len(word_starts), "word_certificate": word_record}


def _selftest(trials=600):
    """Use plain sets and exhaustive seed enumeration as an independent oracle."""
    import itertools
    import json
    import random

    def closed(rules, seeds):
        known = set(seeds)
        while True:
            more = {v for v, ds in rules.items() if v not in known
                    and any(d <= known for d in ds)}
            if not more:
                return known == rules.keys()
            known.update(more)

    def optimum(rules, labels):
        choices = sorted(set(labels.values()))
        for size in range(len(choices) + 1):
            for subset in itertools.combinations(choices, size):
                if closed(rules, {v for v in rules if labels[v] in subset}):
                    return size
        raise AssertionError("All starts must suffice")

    def check(rules, forms):
        sense = optimum(rules, {v: v for v in rules})
        word = optimum(rules, forms)
        for limit in (0, 3_000_000):
            result = solve(rules, forms, work_limit=limit)
            json.dumps(result)
            assert len(result["order"]) == len(rules)
            assert result["order"][:len(result["starts"])] == result["starts"]
            known = set()
            for v in result["order"]:
                d = frozenset(result["chosen"][v])
                if v in result["starts"]:
                    assert not d
                else:
                    assert d in rules[v] and d <= known
                known.add(v)
            assert known == rules.keys()
            assert closed(rules, {v for v in rules if forms[v] in result["word_starts"]})
            for prefix, expected in (("", sense), ("word_", word)):
                seen = set()
                for group in result[prefix + "certificate"]["disjoint"]:
                    assert group
                    for v in group:
                        assert all(set(group) & d for d in rules[v])
                    options = {forms[v] if prefix else v for v in group}
                    assert not seen & options
                    seen.update(options)
                lo = result[prefix + "lower"]
                hi = len(result[prefix + "starts"])
                assert lo <= expected <= hi, (rules, forms, result, expected)
                assert result[prefix + "exact"] == (lo == hi)
                if limit:
                    assert lo == hi, (rules, forms, result, expected)

    check({}, {})
    check({"a": [], "b": [set()], "c": [{"c"}], "d": [{"a", "d"}, {"b"}]},
          {"a": "x", "b": "y", "c": "x", "d": "z"})
    check({0: [{1}], 1: [{0}], 2: [{3}], 3: [{2}]}, {0: "z", 1: "x", 2: "z", 3: "y"})
    check({i: [{j} for j in range(5) if i != j] for i in range(5)},
          {i: str(i // 2) for i in range(5)})
    check({i: [set(range(6)) - {i}] for i in range(6)},
          {i: str(i // 2) for i in range(6)})

    # Exhaust all 6^3 distinct monotone rules on three heads without self
    # references, paired with all five equivalence relations on spellings.
    choices = []
    for v in range(3):
        a, b = sorted(set(range(3)) - {v})
        choices.append([[], [set()], [{a}], [{b}], [{a, b}], [{a}, {b}]])
    for alternatives in itertools.product(*choices):
        for spelling in ("abc", "abb", "aba", "aab", "aaa"):
            check(dict(enumerate(alternatives)), dict(enumerate(spelling)))

    rng = random.Random(371)
    for trial in range(trials):
        cyclic = trial % 2
        n = rng.randint(2 if cyclic else 1, 9)
        groups = rng.randint(1, n)
        forms = {v: str(rng.randrange(groups)) for v in range(n)}
        rules = {}
        for v in range(n):
            choices = list(range(n))
            if cyclic or rng.random() < .85:
                choices.remove(v)
            sizes = [1, 1, 2, 2, 2, 3, 3, 4] if cyclic else [0, 1, 1, 2, 3]
            count = rng.choice([1, 1, 1, 2, 2, 3] if cyclic else [0, 1, 1, 2, 3])
            rules[v] = [frozenset(rng.sample(choices, min(len(choices), rng.choice(sizes))))
                        for _ in range(count)]
        check(rules, forms)

    # Dense bipartite dependency graph: disjoint mutual pairs force 20 starts.
    n = 500
    rules = {v: [set(range(20, n)) if v < 20 else set(range(20))] for v in range(n)}
    result = solve(rules, {v: str(v) for v in rules})
    assert result["exact"] and result["lower"] == 20


if __name__ == "__main__":
    _selftest()
    print("Grammar solver self-tests passed.")
