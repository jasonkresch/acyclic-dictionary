"""Measure a frozen sense inventory against the archived dictionary reader."""
from collections import Counter, defaultdict, deque
import argparse
import csv
import gzip
import hashlib
import json
from pathlib import Path
import sys

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))
from solve import solve
from usage import classify


def write_tsv(path, header, rows):
    with path.open('w', encoding='utf8', newline='') as f:
        out = csv.writer(f, delimiter='\t', lineterminator='\n')
        out.writerow(header)
        out.writerows(rows)


def dump(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2,
                               sort_keys=True) + '\n', encoding='utf8')


def read_inventory(path, labels, options):
    with path.open(encoding='utf8') as source:
        rows = list(csv.DictReader(source, delimiter='\t'))
    info = {r['id']: r for r in rows}
    assert len(info) == len(rows)
    byform, rules = defaultdict(list), {}
    for g, r in info.items():
        assert None not in r and all(r[k] for k in ('id', 'form', 'reading', 'definition', 'example', 'requires'))
        byform[r['form']].append(g)
        rules[g] = [] if r['requires'] == '-' else [alt.split() for alt in r['requires'].split('|')]
        for a in rules[g]:
            assert a and all(k in info or k in labels for k in a), (g, a)
    assert set(byform) == options, set(byform) ^ options
    assert info.keys().isdisjoint(labels)
    return info, dict(byform), rules


def steps(solution, rules, forms):
    """Verify both witnesses independently, including definitions requiring no grammar."""
    def closure(seed):
        seen = set(seed)
        while True:
            new = {g for g in rules if g not in seen and any(a <= seen for a in rules[g])}
            if not new:
                return seen
            seen.update(new)

    picked, order = solution['starts'], solution['order']
    assert len(order) == len(set(order)) == len(rules)
    assert set(order) == rules.keys() and len(set(picked)) == len(picked)
    assert set(picked) <= rules.keys() and solution['lower'] <= len(picked)
    if solution['exact']:
        assert solution['lower'] == len(picked)
    seen = set()
    for g in order:
        if g not in picked:
            need = frozenset(solution['chosen'][g])
            assert need in rules[g] and need <= seen, (g, need, seen)
        seen.add(g)
    w = solution['word_starts']
    assert len(set(w)) == len(w) and set(w) <= set(forms.values())
    assert solution['word_lower'] <= len(w)
    if solution['word_exact']:
        assert solution['word_lower'] == len(w)
    assert closure(g for g in forms if forms[g] in w) == set(rules)
    for p in ('', 'word_'):
        used = set()
        for component in solution[p+'certificate']['disjoint']:
            trap = set(component)
            assert trap and all(trap.intersection(a) for g in trap for a in rules[g])
            charged = {forms[g] for g in trap} if p else trap
            assert used.isdisjoint(charged)
            used.update(charged)
    # A one-at-a-time check is necessary, though not sufficient, for a minimum.
    if solution['exact']:
        assert all(len(closure(set(picked) - {g})) < len(rules) for g in picked)
    if solution['word_exact']:
        assert all(len(closure(g for g in forms if forms[g] in set(w)-{f})) < len(rules) for f in w)


def main(tmp, out):
    out.mkdir(exist_ok=True, parents=True)
    source = tmp / 'reader.jsonl'
    tags = json.loads((tmp / 'forms.json').read_text(encoding='utf8'))
    role = {f for f, kind, total, marked in tags if marked}
    labels, pos, heights, lex, active, statuses = [], [], [], [], [], []
    for line in source.open(encoding='utf8'):
        name, p, _, _, ds, h, _, status = json.loads(line)
        labels.append(name)
        pos.append(p)
        heights.append(h)
        lex.append(ds)
        active.append(status == 'Active')
        statuses.append(status)
    index = {v: k for k, v in enumerate(labels)}
    N = len(labels)
    assert len(index) == N == 206954 and len(role) == 163
    assert all(heights[i] == max((heights[j]+1 for j in d), default=0) for i, d in enumerate(lex))
    info, inventory, raw_rules = read_inventory(BASE/'senses.tsv', index, role)
    ids = list(info)
    forms = {g: r['form'] for g, r in info.items()}
    assert len(set(forms.values())) == len(inventory)
    gid = {g: k for k, g in enumerate(ids)}
    bits = {g: 1 << k for g, k in gid.items()}

    def members(mask):
        while mask:
            bit = mask & -mask
            yield ids[bit.bit_length()-1]
            mask ^= bit

    aliases = {f: sum(bits[g] for g in group) for f, group in inventory.items()}
    stored, counts, reasons, use_count = {}, Counter(), Counter(), Counter()
    example, miss, tokens, active_use, unresolved = {}, Counter(), Counter(), Counter(), Counter()
    known, cautious, uncertain, outside = [0]*N, [0]*N, [0]*N, [0]*N
    ledger = tmp / 'occurrences.tsv'
    with ledger.open('w', encoding='utf8', newline='') as stream:
        report = csv.writer(stream, delimiter='\t', lineterminator='\n')
        report.writerow(['record', 'first_label', 'start', 'end', 'form', 'grammar_id', 'rule'])
        for i, line in enumerate(source.open(encoding='utf8')):
            name, _, record, t, _, _, spans, _ = json.loads(line)
            if record not in stored:
                direct = union = 0
                unclear = other = 0
                matched = []
                for j, (a, b, refs, k, _) in enumerate(spans):
                    if k != 3:
                        continue
                    assert not refs and 0 <= a < b <= len(t)
                    f = t[a:b].lower()
                    counts[f] += 1
                    if f in role:
                        g, how = classify(t, spans, j, labels, pos, inventory)
                        assert g == '' or g in inventory[f], (name, f, g, how)
                        assert how
                        if g:
                            direct |= bits[g]
                            union |= bits[g]
                            use_count[g] += 1
                            matched.append(g)
                            tokens['single' if len(inventory[f]) == 1 else 'context'] += 1
                            sample = (len(t) < 24, abs(len(t)-62), name, a, b, t)
                            if g not in example or sample < example[g]:
                                example[g] = sample
                        else:
                            union |= aliases[f]
                            unclear += 1
                            miss[f] += 1
                            tokens['ambiguous'] += 1
                        reasons[how] += 1
                    else:
                        g, how = '', 'outside'
                        other += 1
                        tokens['outside'] += 1
                    report.writerow([record, name, a, b, f, g, how])
                stored[record] = (direct, union, unclear, other, matched)
            if active[i]:
                known[i], cautious[i], uncertain[i], outside[i], matched = stored[record]
                active_use.update(matched)
                if uncertain[i]:
                    unresolved['ambiguous'] += 1
                if outside[i]:
                    unresolved['outside'] += 1
                if uncertain[i] or outside[i]:
                    unresolved['either'] += 1
    assert counts == {f: n for f, _, n, _ in tags}
    assert sum(use_count.values()) + sum(miss.values()) == sum(counts[f] for f in role)
    assert sum(tokens.values()) == sum(counts.values()) == 491701
    with (out/'occurrences.tsv.gz').open('wb') as raw:
        with gzip.GzipFile(filename='', fileobj=raw, mode='wb', mtime=0, compresslevel=6) as archive:
            archive.write(ledger.read_bytes())
    print('Occurrences', dict(tokens), flush=True)
    write_tsv(out/'spellings.tsv', ['form','group','senses','tagged','assigned','unresolved'],
              [(f, k, len(inventory[f]), n, n-miss[f], miss[f]) for f,k,n,marked in tags if marked])
    write_tsv(tmp/'unlisted.tsv', ['form','group','tagged'], [(f,k,n) for f,k,n,m in tags if not m])
    write_tsv(out/'examples.tsv', ['grammar_id','sense','start','end','definition'],
              [(g, *example[g][2:]) for g in ids if g in example])
    stats = dict(lexical_senses=N, lexical_edges=sum(map(len,lex)), stored_definitions=len(stored),
                 statuses=dict(Counter(statuses)), tagged=sum(counts.values()),
                 grammar_forms=len(role), supporting_forms=sorted(set(inventory)-role), grammar_senses=len(ids),
                 split_forms=sum(len(v)>1 for v in inventory.values()),
                 tokens=dict(tokens), methods=dict(reasons), active_with_open_tags=dict(unresolved),
                 matched_senses=len(example), active_matches=sum(active_use.values()),
                 terminals=dict(Counter(statuses[i] for i,d in enumerate(lex) if not d)),
                 ledger_sha256=hashlib.sha256(ledger.read_bytes()).hexdigest())
    lexorder = sorted(range(N), key=heights.__getitem__)
    # Collapse each fixed lexical DAG into the grammar it would require.
    def expand(direct):
        result = direct.copy()
        for i in lexorder:
            for j in lex[i]:
                result[i] |= result[j]
        return result

    def project(masks):
        return {g: [frozenset().union(*({k} if k in gid else set(members(masks[index[k]]))
                                        for k in alt)) for alt in alts]
                for g, alts in raw_rules.items()}

    def check_combined(selected, direct):
        # Rebuild *unprojected* edges and check all 206,954 entries together
        # with the grammar. Resolve ties by ID via stable FIFO insertion.
        edges = [[*ds, *(N+gid[g] for g in members(direct[i]))] for i,ds in enumerate(lex)]
        for g in ids:
            edges.append([index[k] if k in index else N+gid[k] for k in selected[g]])
        consumers = [[] for _ in edges]
        remaining = []
        for i, row in enumerate(edges):
            remaining.append(len(row))
            for j in row:
                consumers[j].append(i)
        queue = deque(i for i,n in enumerate(remaining) if not n)
        depth = [0]*len(edges)
        blocked = [bool(a or b) for a,b in zip(uncertain, outside)] + [False]*len(ids)
        while queue:
            j = queue.popleft()
            for i in consumers[j]:
                depth[i] = max(depth[i], depth[j]+1)
                blocked[i] |= blocked[j]
                remaining[i] -= 1
                if not remaining[i]:
                    queue.append(i)
        assert not any(remaining), 'Cycle detected in combined graph'
        assert all(depth[j] < depth[i] for i,row in enumerate(edges) for j in row)
        return dict(verified_nodes=len(edges), edges=sum(map(len,edges)), maximum_depth=max(depth),
                    grammar_depth=depth[N:], no_open_tags=N-sum(blocked[:N]),
                    grammar_no_open_tags=len(ids)-sum(blocked[N:]))

    results, sample = {}, {}
    for mode, direct in [('separate',None),('given',None),('matched',known),('all_readings',cautious)]:
        masks = expand(direct) if direct is not None else [0]*N
        rules = project(masks)
        if mode == 'separate':
            # Only analyses using grammar IDs are licensed in this condition.
            rules = {g: [frozenset(a) for a in alts if all(k in gid for k in a)]
                     for g,alts in raw_rules.items()}
        dump(tmp/(mode+'-alternatives.json'), {g:[sorted(a) for a in alts] for g,alts in rules.items()})
        solution = solve(rules, forms)
        steps(solution, rules, forms)
        starts = set(solution['starts'])
        chosen, depth, required = {}, {}, {}
        for g in solution['order']:
            if g in starts:
                chosen[g] = []
                depth[g] = 0
                required[g] = bits[g]
            else:
                gs = frozenset(solution['chosen'][g])
                if mode == 'separate':
                    chosen[g] = next(a for a in raw_rules[g] if frozenset(a) == gs)
                else:
                    chosen[g] = raw_rules[g][rules[g].index(gs)]
                depth[g] = max((depth[j] for j in gs), default=0) + 1
                required[g] = 0
                for j in gs:
                    required[g] |= required[j]
        for g in ids:
            sample[g] = (use_count[g], active_use[g])
        if direct is not None:
            solution['combined'] = check_combined(chosen, direct)
        solution['selected'] = chosen
        solution['levels'] = depth
        solution['needs'] = {g: sorted(members(v)) for g,v in required.items()}
        solution['input_labels'] = sorted(set(k for a in chosen.values() for k in a if k in index))
        solution['spelling_count'] = len(set(forms[g] for g in starts))
        solution['mandatory'] = sorted(g for g,v in rules.items() if not v or all(g in a for a in v))
        solution['direct_starts'] = sorted(g for g in ids if not raw_rules[g])
        # Give one checkable reason for each analysis that directly returns
        # through a lexical entry to the very same grammar sense.
        returns = {}
        if direct is not None:
            for g,alts in raw_rules.items():
                witness = []
                for a in alts:
                    if g in a:
                        witness.append([g,g])
                        continue
                    todo = [index[k] for k in a if k in index and masks[index[k]] & bits[g]]
                    prev = dict.fromkeys(todo)
                    for x in todo:
                        if direct[x] & bits[g]:
                            path = []
                            while x is not None:
                                path.append(labels[x])
                                x = prev[x]
                            witness.append([g, *reversed(path), g])
                            break
                        for y in lex[x]:
                            if y not in prev and masks[y] & bits[g]:
                                todo.append(y)
                                prev[y] = x
                if witness:
                    returns[g] = witness
        solution['returns'] = returns
        print(mode, len(starts), solution['exact'], len(solution['word_starts']),
              solution['word_exact'], len(solution['cycles']), len(returns), flush=True)
        results[mode] = solution
        dump(tmp/(mode+'.json'),solution)
    stats['models'] = {m: {**{k:s[k] for k in ('exact','lower','word_exact','word_lower','spelling_count')},
                     'senses':len(s['starts']), 'words':len(s['word_starts']),
                     'mandatory':len(s['mandatory']), 'cycles':len(s['cycles']),
                     'direct_starts':len(s['direct_starts']), 'lexical_inputs':len(s['input_labels']),
                     'returning':len(s['returns']),
                     **{k:v for k,v in s.get('combined',{}).items() if k!='grammar_depth'}}
                     for m,s in results.items()}
    write_tsv(out/'teaching-order.tsv',
              ['scenario','step','id','form','reading','level','status','requires','stored_occurrences','active_occurrences'],
              [(mode, rank, g, forms[g], info[g]['reading'], result['levels'][g],
                ('given' if not raw_rules[g] else 'forced' if g in result['mandatory'] else 'cycle')
                if g in result['starts'] else 'derived',
                ' '.join(result['selected'][g]), *sample[g])
               for mode,result in results.items() for rank,g in enumerate(result['order'],1)])
    dump(out/'summary.json',stats)
    dump(out/'witnesses.json',{m:{k:s[k] for k in ('starts','word_starts','mandatory','cycles','returns','input_labels','certificate','word_certificate')}
                                for m,s in results.items()})
    dump(tmp/'counts.json',sample)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit("Run Python without -O to verify all checks.")
    parser = argparse.ArgumentParser()
    parser.add_argument('scratch',type=Path)
    parser.add_argument('output',type=Path)
    args = parser.parse_args()
    main(args.scratch,args.output)
