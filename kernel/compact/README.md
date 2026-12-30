# Compact dictionary · Study VI

This exploratory analysis uses the model view of [Structure](../../dictionary/Acyclic-Dictionary-Structure.html) at `4a40da9e796ef6569cdd2929419a8f28e90584ba`. The original English edition, historical model layers and their scores are preserved. The [report](../../results/kernel-6/) describes the tradeoffs.

## Replay

From the repository root, use Node 24 and Python 3.12 with standard libraries. A modern browser can open the [completed reader](../../dictionary/Acyclic-Dictionary-Compact.html) from disk. The programs read the frozen reader as trusted local code. Run this on a machine with several gigabytes of available RAM.

```sh
mkdir -p replay6
s=dictionary/Acyclic-Dictionary-Structure.html
c=kernel/compact
node "$c/extract.cjs" "$s" replay6/input.jsonl
node "$c/extract.cjs" "$s" replay6/english.jsonl --english
python3 "$c/neutral.py" replay6/input.jsonl replay6/neutral
python3 "$c/leverage.py"
python3 -B "$c/solve.py" replay6/input.jsonl replay6/out
python3 "$c/bridges.py" replay6/out
python3 "$c/verify.py" replay6/input.jsonl replay6/out
python3 "$c/prefix.py" replay6/input.jsonl replay6/english.jsonl replay6/out
python3 "$c/package.py" "$s" replay6/out/reader.json replay6/base.html
python3 "$c/cover.py" replay6/base.html replay6/out/coverage.json replay6/input.jsonl replay6/Compact.html replay6/Coverage.html
node "$c/test.cjs" replay6/Compact.html
cmp dictionary/Acyclic-Dictionary-Compact.html replay6/Compact.html
cmp dictionary/Acyclic-Dictionary-Coverage.html replay6/Coverage.html
node "$c/extract.cjs" replay6/Compact.html replay6/recheck.jsonl
cmp replay6/input.jsonl replay6/recheck.jsonl
node "$c/extract.cjs" replay6/Compact.html replay6/recheck-english.jsonl --english
cmp replay6/english.jsonl replay6/recheck-english.jsonl
for f in results/kernel-6/*.tsv results/kernel-6/*.gz results/kernel-6/summary.json
do
    cmp "$f" "replay6/out/${f##*/}"
done
sha256sum -c results/kernel-6/SHA256SUMS
```

The transient reader.json and coverage.json supply the trial readings and cumulative tables embedded in the HTML. Byte comparison of the gzip files assumes the same zlib implementation. The order file itself is UTF-8 TSV after decompression.

## Source and separation

The source is the existing Princeton WordNet 3.0 edition with the project's linked glosses, corrections and formula readings. See the original reader's **Sources & licenses** for the Princeton notices, gloss attribution and sources for the existing material. Study VI adds editorial proposals and computations. The original gloss remains visible beside each change. The extra wording is project work and should not be attributed to Princeton.

The coordinator exported the neutral lexical tables. Six separate fresh editorial contexts received those tables, task instructions and no registered predictions, history or repository links. They were instructed to use only those files and their own work. They shared the host workspace, so this is procedural separation with no access-control guarantee. Focus areas included paths, common starts, repeated patterns, reciprocal pairs, self-references in nouns and idioms. Some target labels were selected after inspecting earlier chains. The proposals were frozen by each editor before joint scoring. The coordinator performed selection, validation, sensitivity analysis and presentation. This adaptive work is exploratory. It supplies no new confirmatory test of earlier predictions.

| Input | SHA-256 |
| --- | --- |
| Structure HTML | `54ef6432947dba857c15171a7dd06357c967f19dc077d45961fe402fc3356cf9` |
| input.jsonl | `c470aa897b9dd1141119765fc51f7cdc6c8d28851e759abfd8d1ab223cee1a28` |
| words.tsv | `27e1b8a16a4dc0f8d8ff05dd65c6707895a60baf2411ca7790bca6bf4c28399f` |
| links.tsv | `d288be49d56a9647aa8efaf1f70e09ca299a4b738fd0722ec9325f97dd11d9ef` |

The [frozen drafts](drafts/) include proposals.tsv files without headers. Columns give the target sense, English alternative, space-separated input labels, reason and status. Identifiers such as `chains/19` indicate a family and a one-based line number. Some families supplied hand-edited tables directly. For generators, copy the family directory alongside the two neutral TSVs and follow its notes. To reproduce the optional selfref inspection list, run `python3 -c 'from scan import N, show; show(N)' > entries` inside that family before sense.py. The frozen TSVs suffice for scoring. The status `ready` means eligible for this experiment. `review` stays out. Model, nonlexical and protected entries cannot receive new wording. A candidate needs at least one known input and cannot use a member of its own synset directly.

## What the graph proves

Every label is a vertex. Its selected definition requires **all** listed inputs. A different definition is an alternative way to derive the same label. English starts are restricted to the original 2,920. The 53 no-input formula entries and 31 other unlinked entries stay fixed. No new placeholders are free. The study keeps `sensation_s1` as an explicit experiential start. The graph counts lexical inputs only. The experiment inherits conventions about implicit grammar, numerals, model assumptions and unresolved words.

1. Reactivate the stored gloss inputs of one start at a time. Breadth-first search finds its shortest return, stopping at any other start. Every such cycle is present when all stored inputs are active. Pack loops of length one, use maximum bipartite matching for reciprocal pairs and then find longer loops avoiding all previously used vertices. Each packed cycle requires a distinct cut if stored links are fixed. The independent checker verifies disjointness and every edge. This is a lower bound, with no assumption that the packing is maximum.
2. Include the active definitions, eligible original starting glosses and accepted drafts. Three source readings with clear mismatches are superseded for the trial in all modes. These are physical passage in `happen_s1`, contraceptive withdrawal in `bank_account_s1` and a reserved area in `place_s9`. The last two alternatives also change other inputs. A single-edit test estimates the effect of the entire replacement.
3. For a given start set, enqueue all known labels at depth zero. An alternative becomes available when its last input arrives. First arrival minimizes the maximum prerequisite depth plus one because the queue processes depths in increasing order. For equal depths, prefer the original when available, then the first registered draft in family and file order. The resulting depths strictly decrease on every active edge.
4. Test each starting label's removal simultaneously with one bit per experiment. Initialize with reachability under a known proof. An input failure blocks that rule. A label remains blocked only when all its rules fail and it is unavailable as a start. Iterating downward to stability accounts for circular alternatives. An individual failure even with all other starts granted makes that start compulsory within the trial vocabulary.
5. For optional starts, test batches by forward closure with rollback. Split failed batches and retain an individual only if it cannot be derived with the others then available. Try both orders by direct usage, both by index and 28 shuffled orders from Python's Random(610). Among the smallest sets found, minimize total depth, then maximum depth. Check again that no single retained start can be dropped. Inclusion minimality leaves open the possibility of a better swap.
6. Consider nested alternatives restoring starts above specified direct-use thresholds. Starting at 100 users, also restore batches of high-impact starts. A batch includes derived starts whose one-level improvement affects at least 1,000 entries. If that set is empty, take up to eight highest by effect and usage. Stop after eight rounds or when the depth and walk conditions are met. Balanced chooses the smallest tested list within 10% of the best mean depth and with mean walk no higher than the earlier model, with ties by walk and then depth. These thresholds are exploratory design choices.
7. Average depth weights senses equally and counts longest paths. Mean walk gives equal probability to each distinct direct input at every step. It is computed exactly by dynamic programming up to floating-point precision. Neither quantity estimates actual reading time.
8. For one-level sensitivity, retain every edge to a deepest input. In this critical graph the dominator tree identifies senses lying on **all** longest chains from each entry. The subtree size counts the exact entries shortened by a one-level decrease with all other definitions unchanged. Zero-depth labels have score zero. This counterfactual also ranks frozen models and may have no feasible wording. See leverage.py for an independent perturbation check. For whole-edit replay, take up to 32 selected changes strictly shortening the earlier local depth, prioritizing the three corrected cases then counts along one canonical longest path. Recompute downstream depths with each change alone. Effects can overlap.

## Interpretation

No optimization score establishes semantic equivalence. A revised dependency can retain an erroneous source sense, obscure a distinction or omit necessary information. Surface words may be handled by a phrase or implicit grammatical convention. Synonyms have separate labels, and a valid label order need not survive merging whole synsets. Alternative English readings can also change which concepts a formula indirectly uses, although each formula and its immediate inputs are frozen. Evidence about the size of this graph cannot decide the minimum vocabulary for a human or an unfamiliar reader.

## Cumulative coverage

This follow-up question was posed after the editorial results. It did not enter wording selection. For each of the three trial orders, the earlier model and the original English comparison reader, prefix.py independently builds the reverse index and propagates a bitset of required terminals per label. Sorting is by descending distinct downstream count, excluding the start itself, with ties by ascending sense label. The English comparison uses the revised acyclic English layer in the archived reader. It has 3,403 starts. A rank counts a labeled sense, including separate synonyms, regardless of word frequency.

In the default view, an English start receives its one-based rank. The other terminals have rank zero. A dependent receives the **maximum** rank of its direct inputs, which by induction is exactly the first prefix that supplies every terminal in its dependency closure. The cumulative histogram therefore counts the fully covered entries. The checker separately grants the starts one by one, releases a dependent only when its last prerequisite becomes available and verifies each increment. An optional view reranks all terminal types together, beginning from an empty supply. The model rules and conventions remain in force.

With `N` senses, `B` initially supplied terminals, `K` ranked terminals, and `A(k)` available entries at rank `k`, the number derived is `D(k) = A(k) − B − k`. A prefix may unlock many definitions at once, including ones that other starts also support. The percentages in the two adjacent columns are `100 D(k) / N` and `100 A(k) / N`. The third option uses `100 D(k) / (N − B − K)`. The first crossing uses exact integer counts. The chart reports no crossing when a threshold is impossible for a denominator.

For the upper bound, count all nonterminal entries with at most `k` distinct ranked terminal prerequisites. Add the `B+k` given entries for a bound on total coverage. This is deliberately optimistic because those prerequisite sets may be incompatible. The calculation holds for any choice of `k` starts from the same ranked pool with the same definitions. It does not constrain future alternative wordings.

