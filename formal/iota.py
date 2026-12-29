"""A small Iota interpreter. Input uses only i and prefix application (*).
The internal S and K rules are visible costs of the interpreter.
"""
import argparse
import json


def parse(code):
    """Read one applicative tree without recursion. No library or named inputs."""
    stack = []
    for c in reversed(code):
        if c == "i":
            stack.append("i")
        elif c == "*" and len(stack) >= 2:
            stack.append((stack.pop(), stack.pop()))
        else:
            raise ValueError("expected i or * followed by two expressions")
    if len(stack) != 1:
        raise ValueError("expected exactly one complete expression")
    return stack[0]


def head(term, limit=10000):
    """Leftmost outer spine only. Return (head symbol, pending arguments, contractions).
    Uninterpreted probe atoms can enter through the caller, never through parse().
    """
    args = []
    steps = 0
    while True:
        while isinstance(term, tuple):
            term, x = term
            args.append(x)
        arity = {"i": 1, "S": 3, "K": 2}.get(term)
        if arity is None or len(args) < arity:
            return term, tuple(reversed(args)), steps
        if steps >= limit:
            raise TimeoutError("contraction budget exhausted")
        if term == "i":
            term = args.pop()
            args.extend(["K", "S"])
        elif term == "K":
            term = args.pop()
            args.pop()
        else:
            f, g, x = args.pop(), args.pop(), args.pop()
            term = f
            args.extend([(g, x), x])
        steps += 1


def probe(code, *atoms, limit=10000):
    term = parse(code)
    for atom in atoms:
        term = (term, atom)
    name, pending, count = head(term, limit=limit)
    return {"program": code, "leaves": code.count("i"), "applications": code.count("*"),
            "tree_bits": len(code), "external_probes": atoms, "contractions": count,
            "head": name, "unforced_arguments": len(pending)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("program", nargs="?", help="prefix tree, e.g. '*ii'")
    parser.add_argument("--limit", type=int, default=10000)
    args = parser.parse_args()
    try:
        if args.program is None:
            values = [probe("*ii", "x", limit=args.limit),
                      probe("*i*i*ii", "x", "y", limit=args.limit),
                      probe("*i*i*i*ii", "f", "g", "x", limit=args.limit)]
        else:
            values = [probe(args.program, limit=args.limit)]
        print(json.dumps(values, indent=2))
    except (ValueError, TimeoutError) as e:
        parser.error(str(e))
