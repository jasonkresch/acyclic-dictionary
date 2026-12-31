"""Joint ID-level starts for the archived lexical DAG and grammar inventory.

Run python3 grammar/kernel/combined.py work/ge/measure OUTPUT. Each variant
and tag mode gets a proof.json and a reproducible gzip of the teaching order.
summary.json maps variant -> mode -> counts and start IDs. The proof keeps
all projected conjunctions and parallel original routes, including cycles.
Route suffixes count from 1 within a senses cell, or from the first data
row of an additions file. An empty list of alternatives requires a start.

Baseline preserves the archived inventory. Grammar changes include exclusions
and meanings, ordinary changes add lexical routes, and both applies all three.
The optional guarded variant also applies all three. It blocks an Active
reader route when it would teach an entry with no prerequisites despite
unresolved tags. Such an ID needs either an alternative or a paid start.
The unit of cost is one ID. Every Start and grammar ID is eligible. An extra
lexical head with alternatives or a blocked route is eligible at the same
unit cost. These extra eligible and paid IDs are reported explicitly.
"""
import argparse
from collections import Counter
import csv
import gzip
import hashlib
import io
import json
from pathlib import Path
import sys
from typing import NamedTuple

HERE = Path(__file__).resolve().parent
GRAMMAR = HERE.parent
sys.path.insert(0, str(GRAMMAR))
from evaluate import read_inventory
from solve import solve
from usage import classify

MODES = ('matched', 'all_readings')
VARIANTS = ('baseline', 'grammar', 'ordinary', 'both')


def read_rows(path, header=None):
    with path.open(encoding='utf8', newline='') as source:
        rows = csv.DictReader(source, delimiter='\t')
        if header is not None and rows.fieldnames != header.split():
            raise ValueError(f'{path}: expected {header}, got {rows.fieldnames}')
        for r in rows:
            if None in r or None in r.values():
                raise ValueError(f'{path}:{rows.line_num}: malformed row')
            yield r


def sha256(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def dump(path, data):
    with path.open('w', encoding='utf8') as f:
        json.dump(data, f, ensure_ascii=False, sort_keys=True, separators=(',', ':'))
        f.write('\n')


class Tags(NamedTuple):
    matched: tuple
    all_readings: tuple
    ambiguous: int
    outside: int


EMPTY = Tags((), (), 0, 0)


class Route(NamedTuple):
    route: str
    requires: tuple


class Archive:
    def __init__(self, scratch, category, senses):
        source = scratch / 'reader.jsonl'
        ledger = scratch / 'occurrences.tsv'
        forms = scratch / 'forms.json'
        starts = category / 'starts.tsv'
        inputs = category / 'inputs.tsv'
        self.hashes = {p.name: sha256(p) for p in
                       (source, ledger, forms, starts, inputs, senses, Path(__file__),
                        GRAMMAR/'evaluate.py', GRAMMAR/'usage.py', GRAMMAR/'solve.py')}
        self.names, self.kind, self.lex = [], [], []
        heights, pos = [], []
        with source.open(encoding='utf8') as f:
            for line in f:
                name, p, _, _, deps, h, _, status = json.loads(line)
                assert status in ('Start', 'Formula', 'Active'), (name, status)
                assert name.split() == [name] and len(set(deps)) == len(deps)
                self.names.append(name)
                pos.append(p)
                self.lex.append(tuple(deps))
                heights.append(h)
                self.kind.append(status)
        self.n = len(self.names)
        self.lex_order = sorted(range(self.n), key=heights.__getitem__)
        for i, deps in enumerate(self.lex):
            assert all(0 <= j < self.n for j in deps)
            assert heights[i] == max((1 + heights[j] for j in deps), default=0)
        self.starts = {i for i, k in enumerate(self.kind) if k == 'Start'}
        assert not any(self.lex[i] for i in self.starts)
        self.inputs = {i for i, d in enumerate(self.lex) if not d} - self.starts
        for path, group in ((starts, self.starts), (inputs, self.inputs)):
            archived = [r['label'] for r in read_rows(path)]
            assert len(archived) == len(group) and set(archived) == {self.names[i] for i in group}

        tagged = json.loads(forms.read_text(encoding='utf8'))
        listed = {f for f, _, _, enabled in tagged if enabled}
        info, inventory, analyses = read_inventory(senses, set(self.names), listed)
        self.names.extend(info)
        self.kind.extend(['Grammar'] * len(info))
        self.index = {x: i for i, x in enumerate(self.names)}
        assert len(self.names) == len(self.index)
        self.grammar = {self.index[x]: [Route(f'senses:{j}', tuple(map(self.index.__getitem__, d)))
                                       for j, d in enumerate(alts, 1)]
                        for x, alts in analyses.items()}

        # The ledger was made once per stored definition in first-record order.
        # Check every offset and reproduce the classifier decision, then use
        # the ledger ID for all Active lexical entries sharing that record.
        records, counts = {}, Counter()
        self.tags = []
        with source.open(encoding='utf8') as f, ledger.open(encoding='utf8', newline='') as g:
            rows = csv.reader(g, delimiter='\t')
            assert next(rows) == 'record first_label start end form grammar_id rule'.split()
            for i, line in enumerate(f):
                name, _, record, text, _, _, spans, status = json.loads(line)
                assert self.names[i] == name and self.kind[i] == status
                if record not in records:
                    known, possible = set(), set()
                    ambiguous = outside = 0
                    for j, (a, b, refs, k, _) in enumerate(spans):
                        if k != 3:
                            continue
                        assert not refs and 0 <= a < b <= len(text)
                        form = text[a:b].lower()
                        counts[form] += 1
                        row = next(rows)
                        assert row[:5] == [str(record), name, str(a), str(b), form], (row, name, a)
                        sid, reason = row[5:]
                        if form in listed:
                            assert (sid, reason) == classify(text, spans, j, self.names, pos, inventory), row
                            if sid:
                                assert sid in inventory[form]
                                known.add(self.index[sid])
                            else:
                                ambiguous += 1
                                possible.update(self.index[x] for x in inventory[form])
                        else:
                            assert (sid, reason) == ('', 'outside')
                            outside += 1
                    records[record] = Tags(tuple(sorted(known)), tuple(sorted(known | possible)),
                                           ambiguous, outside)
                self.tags.append(records[record] if status == 'Active' else EMPTY)
            assert next(rows, None) is None
        assert counts == {f: n for f, _, n, _ in tagged}
        assert len(self.tags) == self.n

    def changes(self, directory, variant):
        """Only open files relevant to this arm. Preserve source order and IDs."""
        routes = {i: alts.copy() for i, alts in self.grammar.items()}
        routes.update((v, []) for v in sorted(self.starts))
        hashes = self.hashes.copy()
        excluded = []
        additions = []
        if variant in ('grammar', 'both', 'guarded'):
            path = directory/'exclusions.tsv'
            hashes[path.name] = sha256(path)
            for r in read_rows(path, 'id requires reason'):
                v = self.index[r['id']]
                deps = tuple(self.index[x] for x in r['requires'].split())
                assert v in self.grammar and r['reason'].strip(), r
                matches = [a for a in routes[v] if a.requires == deps]
                assert len(matches) == 1, r
                routes[v].remove(matches[0])
                excluded.append({**r, 'route': matches[0].route})
            additions.append('meanings')
        if variant in ('ordinary', 'both', 'guarded'):
            additions.append('ordinary')
        for stem in additions:
            path = directory / f'{stem}.tsv'
            hashes[path.name] = sha256(path)
            for n, r in enumerate(read_rows(path, 'id definition requires note'), 1):
                v = self.index[r['id']]
                assert (v < self.n) == (stem == 'ordinary'), r
                # Formula terminals are exogenous. Active terminals retain
                # their reader tags and may have additional lexical routes.
                assert v not in self.inputs or self.kind[v] == 'Active', r
                deps = tuple(self.index[x] for x in r['requires'].split())
                assert deps and r['definition'].strip(), r
                routes.setdefault(v, []).append(Route(f'{stem}:{n}', deps))
        return routes, excluded, hashes

    def reader(self, mode):
        """All original lexical links plus the mode-specific grammar charges."""
        return [deps + getattr(t, mode) for deps, t in zip(self.lex, self.tags)]


def project(archive, base, changes, blocked=()):
    """Eliminate fixed conjunctions, stopping at every variable ID.

    A fixed node's mask is exactly the set of variable ancestors needed
    before it can be taught. Necessity follows along the fixed edges and
    sufficiency by induction on the archived lexical height. No choice or
    cyclic variable route is discarded here. Reintroduce fixed nodes after
    solving and verify strict level increase on the full selected graph.
    """
    names = archive.names
    routes = {v: alts.copy() for v, alts in changes.items()}
    for v in sorted(blocked):
        routes.setdefault(v, [])
    for v, alts in routes.items():
        if v < archive.n and v not in archive.starts and v not in blocked:
            alts.insert(0, Route('reader', base[v]))
    ids = sorted(routes, key=names.__getitem__)
    masks = [0] * len(names)
    for i, v in enumerate(ids):
        masks[v] = 1 << i
    for v in archive.lex_order:
        if v not in routes:
            mask = 0
            for w in base[v]:
                mask |= masks[w]
            masks[v] = mask

    def expand(alt):
        mask = 0
        for w in alt.requires:
            mask |= masks[w]
        result = []
        while mask:
            bit = mask & -mask
            result.append(names[ids[bit.bit_length()-1]])
            mask ^= bit
        return result

    rules = {names[v]: [expand(a) for a in routes[v]] for v in ids}
    return rules, routes


def optimize(archive, rules, routes, limit):
    """Exactly one seed label per ID, even for equal spellings."""
    proof = solve(rules, {x: x for x in rules}, work_limit=limit)
    for field in list(proof):
        if field.startswith('word_'):
            del proof[field]
    starts = set(proof['starts'])
    assert len(starts) == len(proof['starts']) and starts <= rules.keys()
    assert proof['lower'] <= len(starts) and proof['exact'] == (proof['lower'] == len(starts))
    assert len(proof['order']) == len(rules) and set(proof['order']) == rules.keys()
    seen, selected = set(), {}
    for name in proof['order']:
        v = archive.index[name]
        need = proof['chosen'][name]
        if name in starts:
            assert not need
            selected[v] = Route('seed', ())
        else:
            assert set(need) <= seen
            # The first matching original route breaks ties deterministically.
            selected[v] = routes[v][rules[name].index(need)]
        seen.add(name)
    packed = set()
    for group in proof['certificate']['disjoint']:
        block = set(group)
        assert block and packed.isdisjoint(block)
        assert all(block.intersection(a) for x in block for a in rules[x])
        packed.update(block)
    assert len(proof['certificate']['disjoint']) <= proof['lower']
    proof['work_limit'] = limit
    proof['rules'] = rules
    proof['routes'] = {archive.names[v]: [{'route': a.route, 'requires': [archive.names[w] for w in a.requires]}
                                         for a in alts] for v, alts in routes.items()}
    proof['selected'] = {archive.names[v]: a.route for v, a in selected.items()}
    return proof, selected


def recompose(archive, base, selected):
    """Schedule each fixed lexical entry just after its latest variable ancestor.

    selected is ordered by the solver's verified ID witness. Fixed entries
    in the same bucket follow archived height. Recheck every direct dependency
    from scratch in this schedule, then output a stable level-sorted order.
    """
    size = len(archive.names)
    rank = [0] * size
    buckets = [[] for _ in range(len(selected) + 1)]
    for j, v in enumerate(selected, 1):
        rank[v] = j
    for v in archive.lex_order:
        if v not in selected:
            rank[v] = max((rank[w] for w in base[v]), default=0)
            buckets[rank[v]].append(v)

    def schedule():
        yield from buckets[0]
        for j, v in enumerate(selected, 1):
            yield v
            yield from buckets[j]

    levels, flags = [-1] * size, bytearray(size)
    edges = []
    routes = []
    for v in range(size):
        if v in selected:
            a = selected[v]
        else:
            a = Route('input' if v in archive.inputs and archive.kind[v] == 'Formula'
                      else 'reader', base[v])
        routes.append(a.route)
        edges.append(a.requires)
    for v in schedule():
        assert levels[v] == -1
        if routes[v] == 'reader':
            t = archive.tags[v]
            flags[v] = int(bool(t.ambiguous)) | (2 if t.outside else 0)
        depth = 0
        for w in edges[v]:
            assert levels[w] >= 0, (archive.names[v], archive.names[w])
            if depth <= levels[w]:
                depth = levels[w] + 1
            flags[v] |= flags[w]
        levels[v] = depth
    assert min(levels) >= 0
    assert all(levels[w] < levels[v] for v, ds in enumerate(edges) for w in ds)
    return edges, routes, levels, flags


def write_order(path, archive, edges, routes, levels, flags):
    with path.open('wb') as stream, gzip.GzipFile(
            filename='', fileobj=stream, mode='wb', mtime=0, compresslevel=4) as gz, \
            io.TextIOWrapper(gz, encoding='utf8', newline='') as f:
        out = csv.writer(f, delimiter='\t', lineterminator='\n')
        out.writerow('step id kind level route requires ambiguous outside via_ambiguous via_outside'.split())
        for step, v in enumerate(sorted(range(len(levels)), key=levels.__getitem__), 1):
            t = archive.tags[v] if routes[v] == 'reader' else EMPTY
            out.writerow([step, archive.names[v], archive.kind[v], levels[v], routes[v],
                          ' '.join(map(archive.names.__getitem__, edges[v])), t.ambiguous,
                          t.outside, flags[v] & 1, flags[v] >> 1])


def exposure(flags):
    """Inclusive exposure follows the chosen routes, never unchosen glosses."""
    c = Counter(flags)
    return dict(nodes=len(flags), via_ambiguous=c[1]+c[3], via_outside=c[2]+c[3],
                via_both=c[3], via_either=len(flags)-c[0], no_open_tags=c[0],
                without_outside=c[0]+c[1])


def run(archive, base, changes, variant, mode, directory, limit):
    directory.mkdir(parents=True, exist_ok=True)
    raw, excluded, hashes = changes
    blocked = set()
    if variant == 'guarded':
        # Inspect the actual mode's edges. An ambiguous listed tag may
        # supply prerequisites under all_readings but none under matched.
        blocked = {v for v, t in enumerate(archive.tags)
                   if archive.kind[v] == 'Active' and not base[v] and (t.ambiguous or t.outside)}
    rules, routes = project(archive, base, raw, blocked)
    proof, selected = optimize(archive, rules, routes, limit)
    extra = sorted(archive.names[v] for v in routes if v < archive.n and v not in archive.starts)
    proof.update(variant=variant, mode=mode, extra_eligible=extra, exclusions=excluded,
                 source_sha256=hashes)
    guard = {}
    if variant == 'guarded':
        assert all(selected[v].route != 'reader' for v in blocked)
        guard = dict(blocked_readers=sorted(archive.names[v] for v in blocked),
                     blocked_starts=sorted(archive.names[v] for v in blocked if selected[v].route == 'seed'),
                     blocked_derived=sorted(archive.names[v] for v in blocked if selected[v].route != 'seed'))
        proof.update(guard)
        proof['blocked_tags'] = {
            archive.names[v]: dict(ambiguous=archive.tags[v].ambiguous, outside=archive.tags[v].outside)
            for v in blocked}
    edges, chosen, levels, flags = recompose(archive, base, selected)
    order_path = directory/'order.tsv.gz'
    write_order(order_path, archive, edges, chosen, levels, flags)
    proof['order_sha256'] = sha256(order_path)
    dump(directory/'proof.json', proof)
    starts = proof['starts']
    ordinary = [x for x in starts if archive.index[x] < archive.n]
    grammar = [x for x in starts if archive.index[x] >= archive.n]
    gaps = dict(lexical=exposure(flags[:archive.n]), grammar=exposure(flags[archive.n:]),
                total=exposure(flags))
    return dict(lower=proof['lower'], upper=len(starts), exact=proof['exact'], starts=starts,
                ordinary_starts=ordinary, grammar_starts=grammar, extra_eligible=extra,
                extra_starts=sorted(set(extra).intersection(starts)),
                variables=len(rules), alternatives=sum(map(len, rules.values())),
                excluded=len(excluded), verified_nodes=len(levels), edges=sum(map(len, edges)),
                maximum_depth=max(levels), exposure=gaps,
                no_open_tags=gaps['lexical']['no_open_tags'],
                grammar_no_open_tags=gaps['grammar']['no_open_tags'],
                selected=dict(Counter(r.partition(':')[0] for r in chosen)),
                disjoint=len(proof['certificate']['disjoint']),
                limit_reached=proof['certificate']['limit_reached'], **guard)


def main():
    if not __debug__:
        raise SystemExit('Run without -O to verify all checks.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('scratch', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--modes', choices=MODES, nargs='+', default=MODES)
    parser.add_argument('--variants', choices=VARIANTS + ('guarded',), nargs='+', default=VARIANTS)
    parser.add_argument('--work-limit', type=int, default=3_000_000)
    parser.add_argument('--changes', type=Path, default=HERE)
    parser.add_argument('--category', type=Path, default=GRAMMAR.parent/'results'/'category')
    parser.add_argument('--senses', type=Path, default=GRAMMAR/'senses.tsv')
    args = parser.parse_args()
    if args.work_limit < 0:
        parser.error('work limit must be nonnegative')
    archive = Archive(args.scratch, args.category, args.senses)
    changes = {v: archive.changes(args.changes, v) for v in args.variants}
    summary = {v: {} for v in changes}
    for mode in args.modes:
        base = archive.reader(mode)
        for variant, change in changes.items():
            result = run(archive, base, change, variant, mode,
                         args.output/variant/mode, args.work_limit)
            summary[variant][mode] = result
            print(variant, mode, result['lower'], result['upper'],
                  'extra paid IDs', result['extra_starts'], flush=True)
    dump(args.output/'summary.json', summary)


if __name__ == '__main__':
    main()
