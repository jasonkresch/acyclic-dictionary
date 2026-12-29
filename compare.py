"""Run the same inventory in three modes and preserve paired evidence."""
import argparse
import hashlib
from itertools import combinations
import json
from pathlib import Path
import platform
import statistics
import subprocess
from datetime import datetime, timezone

import lexicon

HERE = Path(__file__).resolve().parent
PREDICTIONS = HERE / "research/prestudy/Predictions-v1.md"
DIGEST = "f872e8505b36d4186f145feabe26cbf12161b730bb4a9b6e45ffd2ae4ef66eee"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def git(*args):
    try:
        return subprocess.check_output(["git", *args], text=True, cwd=HERE,
                                       stderr=subprocess.DEVNULL).strip()
    except (OSError, subprocess.CalledProcessError):
        return None


def save(path, obj):
    with path.open("x", encoding="utf8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2, sort_keys=True)
        f.write("\n")


def compare(data, folder, grammar=None, seeds=30, limit=14):
    lexicon.check(digest(PREDICTIONS) == DIGEST, "prediction record changed")
    lexicon.check(seeds >= 1, "at least one seed required")
    initial = dict(senses_sha256=digest(data), grammar_sha256=digest(grammar) if grammar else None,
                   engine_sha256=digest(HERE / "lexicon.py"))
    state = git("status", "--porcelain")
    summary = dict(purpose="Structural diagnostics only. No semantic or scientific verdict.",
                   started_utc=datetime.now(timezone.utc).isoformat(),
                   predictions_sha256=DIGEST, runner_sha256=digest(Path(__file__)),
                   python=platform.python_version(), git_head=git("rev-parse", "HEAD"),
                   git_dirty=bool(state) if state is not None else None,
                   seeds=seeds, exact_limit=limit, inputs=initial, modes={})
    folder.mkdir(parents=True, exist_ok=False)
    save(folder / "started.json", summary)
    for mode in lexicon.MODES:
        bases = []
        reports = []
        for seed in range(seeds):
            report = lexicon.analyze(data, grammar, mode, seed, limit)
            lexicon.check(report["inputs"] == initial, "inputs changed during run")
            name = f"{mode}-{seed:03d}.json"
            save(folder / name, report)
            reports.append(dict(file=name, sha256=digest(folder / name), **report["bounds"]))
            bases.append(set(report["base"]))
        lower = max(x["lower"] for x in reports)
        upper = min(x["upper"] for x in reports)
        lexicon.check(lower <= upper, "contradictory bounds")
        retained = [b for b in bases if 100*len(b) <= 105*upper]
        overlaps = [len(a & b)/len(a | b) if a or b else 1.0 for a,b in combinations(retained, 2)]
        summary["modes"][mode] = dict(lower=lower, upper=upper, eligible_runs=len(retained),
             distinct_eligible_bases=len({frozenset(b) for b in retained}),
             median_jaccard=statistics.median(overlaps) if overlaps else None, reports=reports)
    a, b = summary["modes"]["original"], summary["modes"]["reviewed"]
    if a["upper"] == 0:
        test = "undefined at zero"
    elif 4*b["upper"] <= 3*a["lower"]:
        test = "at least 25% reduction certified structurally"
    elif 4*b["lower"] > 3*a["upper"]:
        test = "25% reduction excluded structurally"
    else:
        test = "unresolved"
    summary["reduction_bound"] = test
    original = report["original_graph"]
    summary["lemma_merge_delta_senses"] = (original["senses_on_cycles_after_lemma_merge"]
                                           - original["cyclic_senses"])
    summary["inventory"] = report["inventory"]
    summary["finished_utc"] = datetime.now(timezone.utc).isoformat()
    save(folder / "summary.json", summary)
    return summary


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("data", type=Path)
    p.add_argument("folder", type=Path)
    p.add_argument("--grammar", type=Path)
    p.add_argument("--seeds", type=int, default=30)
    p.add_argument("--exact-limit", type=int, default=14)
    args = p.parse_args()
    try:
        result = compare(args.data, args.folder, args.grammar, args.seeds, args.exact_limit)
    except (ValueError, OSError, TypeError, KeyError) as e:
        p.error(str(e))
    print(result["purpose"])
    for mode, item in result["modes"].items():
        print(mode, "base size interval", item["lower"], item["upper"])
    print("Created", args.folder / "summary.json")


if __name__ == "__main__":
    main()
