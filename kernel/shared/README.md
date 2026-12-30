# Study VIII · Sharing starting senses

We asked how far the starting inventory could shrink if we allowed longer definitions, deeper chains and new starting senses that could take the place of several older ones. See the [results](../../results/kernel-8/) and [ranked coverage table](../../results/kernel-8/coverage-shared.tsv).

This exploratory follow-up adapts to earlier results. It does not independently test a registered prediction. An initial editing pass was interrupted by a workspace reset before preservation. We recovered Study VII from the archive, verified the reader byte for byte, repeated the editing with new submissions, and retained the evidence below. The earlier exercise informed the search for shared senses and particular editorial examples. All reported results refer to the archived inputs.

## Reading choices

1. `prepare.py` rebuilds Refined from the archived Compact reader and Study VII changes. The input retains dormant English links for starting senses. These are tested separately from the active graph.
2. Three editors in fresh contexts received neutral vocabulary records, sense links, and batches of earlier attempts with objections and return paths. They were instructed to preserve distinguishing meaning, include the necessary content senses and withhold uncertain proposals. They did not receive the prediction register or the research repository as editing material. Separation was procedural in a shared workspace. A planned second cross-review could not finish because the editors reached a usage limit. The evaluator checked flagged cases against the supplied lexical inventory, selected alternatives and packaged the results. No outside subject specialists reviewed this edition.
3. `drafts/*.tsv` contains the submissions. The five columns are label, proposed reading, space-separated prerequisite labels, comment and disposition. Keys such as `common/25` use one-based line numbers. Ready rows enter the screen by default. The separate `adjudication.tsv` records each additional approval or corrected sense choice with the source key, label, replacements and rationale. A dash retains the submitted links. No wording changes are made by this step. A final `exclude.tsv` veto overrides any earlier status. Only the resulting ready rows can be used. `prior/` denotes a Study VII candidate previously blocked by circularity. `hold-original.tsv` bars particular dormant readings. Earlier guards and the policy of keeping `sensation_s1` remain in effect.
4. The separate `organism.tsv` experiment relinks `alive_s1` and replaces one zero-input model route with an English explanation. It is active in both main comparisons. The archived formula remains visible. All 52 other zero-input model entries and 31 unlinked entries are fixed. Every supplied lexical sense costs one, including a new input or another label for a concept already supplied.
5. Every declared input to a reading must be available before its target. Any one eligible reading suffices. Wording assumes grammar, literals and some background conventions. This linked graph does not certify every word in the prose, adequacy of every identification, or the precision of every inherited sense link.

## How much can rearrangement do?

`packing.py` reactivates all previous dormant links at once and searches for return paths while penalizing reuse of vertices. Its output is a lower-bound certificate. Each disjoint cycle requires a distinct supplied member. Finding the maximum packing is unnecessary. Changed prerequisites can invalidate this bound.

`fixed-exchanges.tsv` asks another question. Restore one old start with all others fixed. A single replacement capable of breaking every return must lie on an arbitrary first return path. Test each interior sense on that path by repeating reachability with that sense removed. This enumerates the one-for-one alternatives for the frozen graph.

## Same readings, two pools of starting senses

`evaluate.py` contracts stretches with one fixed reading into prerequisite sets over the remaining decision points. For each target the list of alternative readings is a disjunction, and the inputs of each reading are a conjunction. Self-dependent and dominated alternatives can be dropped for feasibility. Repeatedly remove all available targets from the unknown set. Any nonempty remainder is blocked.

For a given pool we find starts forced even if every other candidate is supplied. Any closed blocked subset needs at least one supplied member. Solve a binary hitting-set problem on these constraints, test the proposed set by forward closure, and add valid constraints from any blocked remainder. Once a minimum of the relaxation derives everything, it is a minimum for that particular pool and reading set. Ties favor fewer additions, then evidence of broader scope and reuse. Apply feasible one-for-one moves up the available taxonomy among old starts and bar the narrower terms previously identified in Study VII. Taxonomic evidence is incomplete.

With only prior starts eligible, withdraw each selected start individually. For each unavailable target follow one unavailable prerequisite of **every** possible reading. The resulting closed set contains only that withdrawn start among the selected starts. A successful substitute must belong to this set. `obstructions.tsv` gives one such set for each withdrawal. Test every outside lexical candidate occurring in at least two of these sets, first for each withdrawal individually, then for each viable pair together. `shared-tests.tsv` records both results. The search covers adding one new lexical start and dropping a pair from this specific control selection. Bundles requiring several changes together may escape it.

`pool.tsv` records editorial choices including candidates from preliminary comparisons. The final optimization uses the allowed pool. For each new start, remove just that input, retain every other selected start and minimize the number of old starts needed to restore closure. `payments.tsv` gives one minimum replacement set. These effects can overlap. Use the difference between joint solutions for the net benefit.

Once the starts are fixed a forward traversal chooses the earliest available reading for each entry. Depth is the longest chain of prerequisites. Walk length is the expected number of steps to a stop when each direct prerequisite is chosen with equal probability. Both means weight all labels equally and count stops as zero. Coverage ranks each edition afresh by distinct transitive users, breaking ties by label. Known totals include the prefix and the fixed stops. Derived totals exclude both.

## Replay

Run from the repository root with Node 24, Python 3.12 and SciPy 1.17.0. The working directory below keeps generated files separate from the published data.

```sh
K=kernel/shared
R=work/eight
mkdir -p "$R"
node kernel/refine/extract.cjs dictionary/Acyclic-Dictionary-Compact.html "$R/compact.jsonl"
python3 "$K/prepare.py" "$R/compact.jsonl" results/kernel-7 "$R/neutral" "$R/input.jsonl" kernel/refine
node "$K/stops.cjs" dictionary/Acyclic-Dictionary-Refined.html "$R/stops.jsonl"
python3 "$K/packing.py" "$R/input.jsonl" "$R/run"
python3 "$K/evaluate.py" "$R/input.jsonl" "$R/run" kernel/refine results/kernel-7
python3 "$K/audit_stops.py" "$R/input.jsonl" "$R/stops.jsonl" "$R/run"
python3 "$K/isolated.py" "$R/input.jsonl" "$R/run"
python3 "$K/witness.py" "$R/input.jsonl" "$R/run"
python3 "$K/example.py" "$R/run"
python3 "$K/prefix.py" "$R/input.jsonl" "$R/run"
python3 "$K/verify.py" "$R/input.jsonl" "$R/run" results/kernel-7
python3 "$K/package.py" dictionary/Acyclic-Dictionary-Refined.html "$R/run" "$R/input.jsonl" "$R/reader.html" "$R/coverage.html"
node "$K/test.cjs" "$R/reader.html"
node "$K/coverage.cjs" "$R/coverage.html" "$R/run/summary.json"
sha256sum -c results/kernel-8/SHA256SUMS
```

For comparisons, use different output directories in the evaluation command.

```sh
python3 "$K/evaluate.py" "$R/input.jsonl" "$R/earlier" kernel/refine results/kernel-7 --old-only
python3 "$K/evaluate.py" "$R/input.jsonl" "$R/length" kernel/refine results/kernel-7 --no-shorter --quick
python3 "$K/evaluate.py" "$R/input.jsonl" "$R/model" kernel/refine results/kernel-7 --model-control --quick
```

`--old-only` tests only the remaining older alternatives, without the organism change. `--no-shorter` bars new optional readings with fewer whitespace-separated words than the earlier English gloss. The two compulsory organism experiment rows remain in place. Both readings have at least as many words as the earlier glosses. `--model-control` holds the original model and alive links fixed. `--quick` skips discovery of candidates and runs both optimizations with the same allowed pool. These comparisons measure sensitivity to assumptions. They are not additional editions.

`verify.py` independently replays every edge of the topological order, recomputes every cumulative prefix, checks the cycle certificate and tests for a path through another label of the same concept among revised and previously rescued senses. The JavaScript tests exercise the reader and both coverage modes with a minimal DOM. These tests cannot establish semantic equivalence. Solver versions can affect ties, and compression versions can change output bytes.

## Credits

See [source credits and terms](../../dictionary/SOURCES.md) for Princeton WordNet 3.0 and the Princeton WordNet Gloss Corpus. Comparisons reuse the [Study VII class table](../refine/classes.tsv) and its [WordNet 3.1 license](../refine/WORDNET-3.1.txt). The selections and revised glosses are experimental project work.
