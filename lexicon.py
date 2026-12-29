"""Order dictionary senses with explicit assumptions. Python 3.10+, standard library."""
import argparse
from collections import defaultdict, deque
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import re

MODES = {"original": ("original",), "sources": ("original", "alternative"),
         "reviewed": ("original", "alternative", "rewrite")}
TYPES = {"original", "alternative", "rewrite"}
ID = re.compile(r"[a-zA-Z0-9][a-zA-Z0-9._-]*$")


def check(condition, message):
    if not condition:
        raise ValueError(message)


def nonempty(x):
    return isinstance(x, str) and bool(x.strip())


def valid_id(x):
    return isinstance(x, str) and ID.fullmatch(x)


def load(path, grammar_path=None):
    records = {}
    grammar = json.loads(grammar_path.read_bytes()) if grammar_path else {}
    check(isinstance(grammar, dict) and all(valid_id(k) and nonempty(v)
          for k, v in grammar.items()), "grammar must map IDs to descriptions")
    for line, row in enumerate(path.read_text(encoding="utf8").splitlines(), 1):
        entry = json.loads(row)
        check(isinstance(entry, dict), f"invalid record on line {line}")
        sid = entry.get("id")
        check(valid_id(sid) and sid not in records, f"bad or duplicate ID on line {line}")
        check(all(nonempty(entry.get(k)) for k in ("lemma", "pos")), sid + ": missing lemma or pos")
        check(entry.get("role") in ("target", "support"), sid + ": unknown role")
        defs = entry.get("glosses")
        check(isinstance(defs, list) and defs, sid + ": no definitions")
        keys = set()
        originals = 0
        for d in defs:
            check(isinstance(d, dict), sid + ": invalid gloss")
            key = d.get("key")
            check(valid_id(key) and key not in keys, sid + ": bad or duplicate key")
            keys.add(key)
            check(nonempty(d.get("source")) and nonempty(d.get("text")), sid + ": missing source/text")
            check(d.get("kind") in TYPES, sid + ": invalid kind")
            if d["kind"] == "original":
                originals += 1
                check(d.get("status") == "frozen", sid + ": original must be frozen")
            else:
                check(d.get("status") in ("draft", "approved", "rejected"), sid + ": invalid status")
                if d["status"] == "approved":
                    check(nonempty(d.get("review")), sid + ": missing review reference")
            links = d.get("links")
            check(isinstance(links, list) and len(links) == len(d["text"].split())
                  and all(nonempty(x) for x in links), sid + ": require one link per whitespace token")
        check(originals == 1, sid + ": require exactly one original")
        records[sid] = entry
    check(records and any(x["role"] == "target" for x in records.values()), "no target senses")
    return records, grammar


def candidates(records, grammar, mode):
    """Each option requires ALL its linked senses. Any ONE option suffices."""
    options = {}
    for sid in sorted(records):
        choices = {}
        for d in records[sid]["glosses"]:
            if d["kind"] not in MODES[mode] or d["status"] not in ("approved", "frozen"):
                continue
            deps = set()
            for token, ref in zip(d["text"].split(), d["links"]):
                if ref.startswith("@"):
                    check(ref[1:] in grammar, f"{sid}: unknown grammar {ref} at {token}")
                else:
                    check(ref in records, f"{sid}: unresolved link {ref} at {token}")
                    deps.add(ref)
            choices[d["key"]] = frozenset(deps)
        check(choices, sid + ": no eligible gloss")
        options[sid] = choices
    return options


def components(graph):
    """Iterative Kosaraju. Edges point from defined senses to prerequisites."""
    incoming = {v: [] for v in graph}
    for v, edges in graph.items():
        for w in edges:
            incoming[w].append(v)
    visited, finish = set(), []
    for v in graph:
        if v in visited:
            continue
        stack = [(v, False)]
        while stack:
            u, done = stack.pop()
            if done:
                finish.append(u)
            elif u not in visited:
                visited.add(u)
                stack.append((u, True))
                stack.extend((x, False) for x in graph[u] if x not in visited)
    visited.clear()
    groups = []
    for v in reversed(finish):
        if v in visited:
            continue
        group = set()
        stack = [v]
        while stack:
            u = stack.pop()
            if u not in visited:
                visited.add(u)
                group.add(u)
                stack.extend(incoming[u])
        groups.append(sorted(group))
    return sorted(groups, key=lambda g: (-len(g), g))


def loops(graph):
    return [g for g in components(graph) if len(g) > 1 or g[0] in graph[g[0]]]


def union_graph(options):
    return {s: frozenset().union(*opts.values()) for s, opts in options.items()}


def disjoint_obstructions(options):
    """Find disjoint sets in which every member needs some other or same member.
    Each such set must meet every feasible base. A packing need not be optimal.
    """
    required = {s: frozenset.intersection(*opts.values()) for s, opts in options.items()}
    # A DFS stack suffix closed by a back edge is a mandatory directed cycle.
    # Discard selected vertices immediately. Rebuild a residual obstruction below.
    used, done, groups = set(), set(), []
    for s in sorted(options):
        if s in required[s]:
            used.add(s)
            groups.append([s])
    for s in sorted(options):
        if s in done or s in used:
            continue
        pos, stack = {s: 0}, [(s, iter(sorted(required[s])))]
        while stack:
            v, it = stack[-1]
            w = next(it, None)
            if w is None:
                done.add(v)
                stack.pop()
                del pos[v]
            elif w in pos:
                start = pos[w]
                group = [node for node, _ in stack[start:]]
                groups.append(group)
                used.update(group)
                del stack[start:]
                for node in group:
                    del pos[node]
            elif w not in used and w not in done:
                pos[w] = len(stack)
                stack.append((w, iter(sorted(required[w]))))
    # Even if no single edge is required, a closed group can still be stuck.
    _, remaining = expand(options, used)
    if remaining:
        graph = {v: frozenset().union(*options[v].values()) & remaining for v in sorted(remaining)}
        for group in components(graph):
            members = set(group)
            if all(all(deps & members for deps in options[v].values()) for v in group):
                groups.append(group)
    return groups


def expand(options, base, priority=None):
    """Forward chaining plus optional greedy seeds only when propagation stalls."""
    pending = {}
    waiting = defaultdict(list)
    ready = deque()
    unseen = set(options)
    for sid, opts in options.items():
        for key, deps in sorted(opts.items()):
            pending[sid, key] = len(deps)
            if not deps:
                ready.append((sid, key))
            for dep in deps:
                waiting[dep].append((sid, key))
    ready.extendleft((s, None) for s in sorted(base, reverse=True))
    order, depth = [], {}
    agenda = iter(priority or ())
    while unseen:
        if not ready:
            if priority is None:
                break
            s = next(x for x in agenda if x in unseen)
            ready.append((s, None))
        sid, key = ready.popleft()
        if sid not in unseen:
            continue
        unseen.remove(sid)
        if key is None:
            depth[sid] = 0
        else:
            depth[sid] = 1 + max((depth[w] for w in options[sid][key]), default=0)
        order.append({"id": sid, "key": key, "depth": depth[sid]})
        for pair in waiting[sid]:
            pending[pair] -= 1
            if pending[pair] == 0:
                ready.append(pair)
    return order, unseen


def solve(options, seed, exact_limit):
    groups = disjoint_obstructions(options)
    # Prioritize senses needed by many distinct other senses. The hash only breaks ties.
    graph = union_graph(options)
    cyclic = {v: i for i, group in enumerate(loops(graph)) for v in group}
    indegree = dict.fromkeys(options, 0)
    for sid, deps in graph.items():
        if sid in cyclic:
            for dep in deps:
                if cyclic.get(dep) == cyclic[sid]:
                    indegree[dep] += 1
    priority = sorted(options, key=lambda s: (-indegree[s], sha256(f"{seed}/{s}".encode()).digest()))
    order, _ = expand(options, (), priority)
    upper = sum(row["key"] is None for row in order)
    if len(options) <= exact_limit:
        for size in range(len(groups), upper):
            for trial in combinations(priority, size):
                if any(not set(trial).intersection(g) for g in groups):
                    continue
                attempt, remaining = expand(options, trial)
                if not remaining:
                    return attempt, groups, size, "exhaustive"
        return order, groups, upper, "exhaustive"
    return order, groups, len(groups), "packing"


def verify(options, order, groups):
    """Check the displayed ordering, the claimed depths and the packing independently."""
    seen = {}
    seeds = set()
    for row in order:
        sid, key = row["id"], row["key"]
        check(sid in options and sid not in seen, f"bad or repeated sense {sid}")
        if key is None:
            depth = 0
            seeds.add(sid)
        else:
            check(key in options[sid], f"{sid}: ineligible definition")
            deps = options[sid][key]
            check(all(w in seen for w in deps), f"{sid}: missing prerequisite")
            depth = 1 + max((seen[w] for w in deps), default=0)
        check(row["depth"] == depth, sid + ": incorrect depth")
        seen[sid] = depth
    check(len(seen) == len(options), "incomplete order")
    packed = set()
    for group in groups:
        members = set(group)
        check(members <= options.keys() and not packed & members and members & seeds,
              "invalid or overlapping obstruction")
        check(all(all(deps & members for deps in options[v].values()) for v in members),
              "an obstruction can be entered")
        packed.update(members)
    return sorted(seeds)


def analyze(path, grammar_path=None, mode="original", seed=0, exact_limit=14):
    check(0 <= exact_limit <= 18, "exact limit must be between 0 and 18")
    records, grammar = load(path, grammar_path)
    original = candidates(records, grammar, "original")
    options = candidates(records, grammar, mode)
    graph = union_graph(original)
    cyclic = loops(graph)
    by_lemma = defaultdict(set)
    lemmas = {s: r["lemma"].casefold() for s, r in records.items()}
    for sid, deps in graph.items():
        by_lemma[lemmas[sid]].update(lemmas[w] for w in deps)
    collapsed = {w for group in loops(by_lemma) for w in group}
    order, groups, lower, method = solve(options, seed, exact_limit)
    base = verify(options, order, groups)
    target = [s for s in options if records[s]["role"] == "target"]
    selected = {(r["id"], r["key"]) for r in order if r["key"] is not None}
    glosses = [d for s, v in records.items() for d in v["glosses"] if (s, d["key"]) in selected]
    digest = lambda f: sha256(f.read_bytes()).hexdigest()
    return {
        "version": 1, "mode": mode, "seed": seed, "exact_limit": exact_limit,
        "inputs": {"senses_sha256": digest(path), "grammar_sha256": digest(grammar_path) if grammar_path else None,
                   "engine_sha256": digest(Path(__file__))},
        "inventory": {"target_lemmas": len({lemmas[s] for s in target}), "target_senses": len(target),
                      "support_senses": len(records) - len(target), "grammar_assumptions": grammar},
        "original_graph": {"cyclic_components": cyclic,
                           "cyclic_senses": sum(map(len, cyclic)),
                           "senses_on_cycles_after_lemma_merge": sum(x in collapsed for x in lemmas.values())},
        "bounds": {"lower": lower, "upper": len(base), "method": method, "optimal": lower == len(base)},
        "base": base, "disjoint_obstructions": groups, "order": order,
        "max_depth": max(r["depth"] for r in order),
        "selected_tokens": sum(len(d["links"]) for d in glosses),
        "used_grammar": sorted({x for d in glosses for x in d["links"] if x.startswith("@")}),
        "status": "Structural check only. Sense assignments, equivalent meaning and coverage need independent review."
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("data", type=Path)
    p.add_argument("--grammar", type=Path)
    p.add_argument("--mode", choices=MODES, default="original")
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--exact-limit", type=int, default=14)
    p.add_argument("--out", type=Path, help="Create a new JSON report. Defaults to stdout.")
    args = p.parse_args()
    try:
        report = analyze(args.data, args.grammar, args.mode, args.seed, args.exact_limit)
        output = json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True)
        if args.out:
            with args.out.open("x", encoding="utf8") as f:
                print(output, file=f)
        else:
            print(output)
    except (OSError, ValueError, TypeError, KeyError) as e:
        p.error(str(e))


if __name__ == "__main__":
    main()
