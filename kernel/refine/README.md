# Recheck the starting senses · Study VII

This exploratory extension compares the Study VI **Fewer starts** graph with a new reading. See the [results and limitations](../../results/kernel-7/). The original reading and the earlier experiments stay available.

## Reproduce the run

Run from the repository root with Node 22 or later, Python 3.12, NumPy and SciPy. Reference environment used NumPy 2.3.5 and SciPy 1.17.0. The extractor executes the archived reader locally. Use only the trusted project HTML.

```sh
K=kernel/refine
R=work/seven
mkdir -p "$R"
node "$K/extract.cjs" dictionary/Acyclic-Dictionary-Compact.html "$R/input.jsonl"
python3 "$K/prepare.py" "$R/input.jsonl" "$R/neutral"
python3 "$K/evaluate.py" "$R/input.jsonl" "$R/control" --no-edits
python3 "$K/evaluate.py" "$R/input.jsonl" "$R/unfiltered" --before-review
python3 "$K/evaluate.py" "$R/input.jsonl" "$R/trial" --pre-followup --count-first
python3 "$K/evaluate.py" "$R/input.jsonl" "$R/priority" --pre-followup
python3 "$K/evaluate.py" "$R/input.jsonl" "$R/comparison" --count-first
python3 "$K/evaluate.py" "$R/input.jsonl" "$R/run"
python3 "$K/compare.py" "$R/control" "$R/unfiltered" "$R/trial" "$R/priority" "$R/comparison" "$R/run"
python3 "$K/prefix.py" "$R/input.jsonl" "$R/run"
python3 "$K/verify.py" "$R/input.jsonl" "$R/run"
python3 "$K/package.py" dictionary/Acyclic-Dictionary-Compact.html "$R/run" "$R/input.jsonl" "$R/reader.html" "$R/coverage.html"
node "$K/test.cjs" "$R/reader.html"
```

The two intermediate JSON payloads in the run directory are embedded in the downloadable HTML. Compare the semantic checks and the TSV outputs across platforms. Compression and tied choices can vary with software versions.

## Editorial material

The baseline reader SHA-256 is `2674296c9d9bc9e8e436e6fec0ca3e280226d61d69b2a1ebabf8959a979ffbd5`. The neutral export retains a permanent label, part of speech, concept ID, reading, depth, user count and model note. The links distinguish active inputs from an inactive gloss. The three assignments partition the 2,434 starts. They also identify inputs that can return to the target.

Three fresh editorial contexts received the neutral handoff without the prediction register. The assignments were disjoint. All shared a host, so isolation was procedural. The coordinating analysis, the generality rule, the irritation example and post hoc review were informed by the discussion. This run is ineligible for confirmatory scoring. The frozen input files in [drafts](drafts/) are the reproducibility boundary for the language judgments. Each row contains a target, candidate prose, space-separated labels, a rationale and a disposition. Some rows only document the reason for holding an entry. Candidate IDs use the filename stem and one-based line number. The example is separate from the editorial assignments. The follow-up is a new proposal for progress after we observed a path through a synonym. The earlier drafts are unchanged.

The three editorial passes initially marked 1,867 starts ready for a joint trial. A second reading in the same editorial contexts raised 604 concerns. The coordinator also checked ambiguous sense choices and indirect returns. The [withheld trials](exclude.tsv) specify every veto and its reason, including cases involving polysemy, scope or a path back through an alias. The [inactive originals](hold-original.tsv) document two additional exclusions. These screens are fallible. The cleanest diagnostic of the effect of the preference itself is the final pair of runs in [comparisons](../../results/kernel-7/comparisons.tsv), which use the same approved readings.

A candidate must have a known target and nonempty, recognized inputs. Only ready rows that pass review and the guards can enter the optimization. Direct self-input and same-concept input are disallowed for new readings and restored starts. The fixed model, linked readings left unchanged, 31 other zero-input entries and the experiential start `sensation_s1` are retained. The ranking assumes grammar. The active dependencies are an explicit editorial claim about which concepts the prose requires. Unlinked content, incorrect sense assignments and semantic omissions remain possible. Surface simplicity alone does not license a rewrite.

## Which word should break a cycle?

1. For each Study VI start, reactivate only its own stored links. Find a shortest path back. A replacement must lie on that path, since any vertex outside it leaves the path intact. For each intermediate lexical sense, block it and test for *any* surviving return. This enumerates every single lexical exchange allowed under the old graph, including alternatives on longer loops. Formula and fixed zero-input entries are outside this test.
2. Prefer an established superclass over a subtype. For a relational adjective or other compositional construction, the concept presupposed by the modifier can be prior without being a superclass. [Direction notes](direction.tsv) record these additional judgments. Incomparable cases stay open. Popularity, short spelling and direct reference counts alone cannot establish conceptual priority.
3. Allow the verified broader replacement senses alongside the former starts. First compare a count-minimizing control with the same rules. Then prohibit each of the earlier specific starts with a verified broader exchange when that start can be removed in the expanded pool. Check that these exclusions are feasible **together**. In the selected reading every such specific start can be defined. In many cases its broader alternative is also derivable. This order of priorities can cost additional starts elsewhere.
4. After optimizing, check all ordered preference pairs in the eligible pool against the full set of permitted definitions. Exchange a retained specific sense for an eligible prior term whenever that one-for-one substitution still closes the dictionary. Repeat to a fixed point. The wider check is local to a chosen solution. A coordinated trade requiring several simultaneous substitutions is a separate question.

The first-stage survey covers single replacements, with all other wording held fixed. It cannot identify every possible conceptual reorganization. The crosswalk for the comparisons is limited to original starts and their tested replacements.

## Graph calculation

A reading needs **all** of its listed inputs. Multiple readings of one target are alternatives. Contract fixed acyclic portions of Study VI to bit sets of possible starts and targets with several rules. Remove rules that need their own target through fixed links. A second rule requiring a superset of an existing input set adds nothing to the closure test. Keep the full rules for choosing the final reading.

For each possible start, test whether it can be derived given every other eligible start. A failed test forces that start in the specified pool. For unresolved nodes, iteratively remove anything derivable. A nonempty remainder is closed under failure. Every rule for every member requires at least one member. A feasible set must supply at least one eligible node from that remainder. A binary optimization selects starts subject to these constraints, beginning with mandatory mutual dependencies. If the selection leaves a blocked remainder, shrink that set, add the resulting constraint and solve again. Each constraint is necessary. Once a selected set derives everything, the feasible count matches the relaxation's minimum integer count for the allowed rules and pool. A tie term totaling less than one start favors the broader candidates, then larger classes and direct reuse. The final pairwise check enforces the explicit preference even when a tie would go the other way.

A multi-source breadth-first traversal picks the earliest available reading at each target, with stable rule order breaking ties. Every dependency must have strictly lower depth. The independent replay checks all 206,941 rows, all earlier cycle witnesses, all changes and every ranked coverage prefix. The minimum is conditional on this candidate set and the stated direction constraints, the fixed links and the 84 nonlexical or unlinked terminals. Future wording, different sense inventories or further allowed exchanges can change it.

## Source and crosswalk

The underlying entries come from Princeton WordNet 3.0 and the Princeton WordNet Gloss Corpus. See [source credits](../../dictionary/SOURCES.md). Direction comparisons add Princeton WordNet 3.1 [noun and verb data](https://github.com/moos/wordnet-db/tree/master/dict) under [this notice](WORDNET-3.1.txt). Only unambiguous matches by part of speech, lemma and whitespace-normalized, case-folded gloss before example quotations are used. Traverse ordinary hypernym pointers (`@`), excluding instance pointers. The two source Git blob IDs are `d637227c0ca9326c1ab6acb06a856c1be9b18e9d` for data.noun and `21b63fcf89c1880700cf5390334dff9a0ca27e5d` for data.verb. No external download is required for replay.

The checked-in [classes](classes.tsv) list label, 3.1 synset, descendant count and ancestor IDs. To regenerate the full optional crosswalk, place the data files as `db.noun` and `db.verb` in a directory, then run `hierarchy.py DIRECTORY work/seven/neutral ALL.tsv`. Keep the rows whose first field is in the union of the baseline starts and the first two fields of the exchanges table. New definitions inherit no extra taxonomy edges from this step.
