# First WordNet pilot · 29 December 2026

**One of 13 forecasts cleared its numerical threshold in an exploratory measurement. All 13 remain formally unresolved.** None has an established miss. The register is [Predictions v1](../../research/prestudy/Predictions-v1.md). The target is the original pilot with 20,000 frequent spellings, 59,466 target senses and 14,994 supporting senses. Subsequent larger inventories do not count as a replacement for that trial.

## Does ambiguity manufacture cycles?

S3 predicts that merging senses by spelling increases the share of original senses lying on a cycle by at least 10 percentage points. We used the same selected source links for both graphs, **before** removing any links from starting senses. We counted every self-loop, found strongly connected components and projected each merged node's status back to its original sense IDs.

| Original links retained | Senses in comparison | On cycles when disambiguated | On cycles after merging | Change in percentage points |
| --- | ---: | ---: | ---: | ---: |
| All recorded links | 74,460 | 19,657 (26.40%) | 56,229 (75.52%) | +49.12 |
| Exclude eight rows with direct gaps and their incident links | 74,452 | 19,654 | 56,222 | +49.12 |
| Only entries complete in the chosen reading order | 74,378 | 19,613 | 56,096 | +49.05 |
| Only the fully closed subset of the original graph | 81 | 19 | 19 | 0.00 |

The last row is a warning about selection. In the uncut graph, 74,379 senses can reach at least one of the eight entries with a gap, including the affected entries themselves. Removing every affected chain leaves only 81 senses. In the acyclic order the gaps affect 82 senses. Those are different questions.

### How much could filling the missing links change the result?

We derived this sensitivity check after observing the data. Hold the inventory and the recorded edges fixed and allow up to one new destination per missing token, anywhere in the inventory. Even adversarial choices for the 14 tokens leave an increase of **at least 41.38 percentage points**.

A vertex on a newly created cycle must be reachable by existing edges from the destination of an added edge. Take the last added edge before that vertex on the cycle. First count every vertex reachable from any existing cycle, including the cycles themselves. This overcounts at 24,970. The remaining graph is acyclic and every one of its vertices is reachable from a source there. The 14 largest source reach sets in that remainder have summed size 445, even counting overlaps. Thus at most 25,415 original vertices can end up on cycles. Adding edges cannot reduce the 56,229 already cyclic after merging. The difference is at least 30,814 out of 74,460. This bound does not cover corrections to already assigned senses, changes to tokenization or extra vocabulary.

## How widely used are the predicted words?

The five starting labels with the greatest transitive reach are **be_s2** (52,807 target senses), **time_s1** (52,162), **place_s1** (52,109), **have_s2** (52,107) and **number_s1** (51,784). Reach counts each target once, even if multiple paths lead to the same start. A start never counts itself. The precise reading matters. For example, time_s1 denotes an occasion.

Of the 30 previously suggested spellings, 18 have at least one starting sense and six occur in the top 50. The six are not, part, now, move, cause and thing. No spelling-level match validates a predicted sense. See the [exact shortlist](shortlist.tsv), [unfiltered top 50](top-50.tsv) and [complete ranking](reach.tsv).

## Scorecard

| Forecast | What the first pass establishes or still needs |
| --- | --- |
| P1 · Stability | One solution. Needs repeated eligible solutions and independent domain ratings. |
| P2 · Rewriting | 3,756 supplied meanings, with 1,306 source self-loops. No reviewed matched rewrite or qualifying certificate. The separate below-373 milestone was not reached. |
| P3 · Identification by depth | Needs independent lexical alignment and a reader above chance. |
| S1 · Everyday relations in the top 50 | Reach ranking available. Needs two independent raters blind to position, with adjudication. |
| S2 · Mathematics and physics enrichment | Needs those ratings across the full background and base, plus matched controls. |
| S3 · Merging senses | Strong preliminary support. Incomplete source readings and procedural isolation preclude a confirmatory score. |
| S4 · Cycles and learning | Needs paired alignment experiments with and without anchors. |
| S5 · Cost of removing primitives | Needs feasible reviewed budgets in both ranges. |
| S6 · Best ten starting clues | Needs an unseen test set and a fixed reader. |
| S7 · Early learning | Needs matched training runs and held-out usage tests. |
| S8 · Combinators | Needs full representation and interpreter costs on held-out tasks. |
| S9 · Opposing pairs | Needs at least 100 independent pairs and a reader test. |
| S10 · Adaptive teaching | Needs 100 disclosures and a matched fixed strategy. |

## Reproduction and deviations

The dictionary builder started in a fresh conversation with the neutral brief and source files. The coordinator received the frozen output before evaluation. Files and tool permissions shared a runtime, so the stricter [isolation requirements](../../research/amendments/2026-12-29-isolation.md) were not established. No independent blind semantic review occurred. The 63.7% exact-match diagnostic concerns fallback readings in a masked sample only. It is not an estimate of overall dictionary accuracy.

A separate run reproduced all 35 files of the research snapshot and its original manifest. The original manifest SHA-256 is `b43eee78e37e58fd5f9adf11212d00bea6574fe97f932a5bebbdbd5c79c696c1`. The public pilot HTML adds visible source credit and revises distribution notices. Its embedded data are byte-identical to the original.

From this folder with Python 3.12, NumPy and SciPy, supply the frozen pilot JSON Lines file identified by the digest in [diagnostics.json](diagnostics.json).

```sh
python evaluate_pilot.py /path/to/entries.jsonl new-results
python check_bound.py /path/to/entries.jsonl new-results/diagnostics.json
```

Data derive from [Princeton WordNet 3.0](https://wordnet.princeton.edu/) and the [Princeton WordNet Gloss Corpus](https://wordnetcode.princeton.edu/glosstag.shtml). See [notices](../../dictionary/SOURCES.md).

## Bounds on this fixed source graph

A [separate check](bounds/check_cycles.py) verified the cycle for each supplied meaning, then counted [3,285 vertex-disjoint cycles](bounds/dictionary-disjoint.tsv) among those witnesses. Each cycle requires its own cut. Thus the **minimum on the recorded lexical edges lies between 3,285 and 3,756**. At most 471 further starts could be removed by reordering alone. This does not limit what can be achieved by changing the definitions, repairing their readings, or using another inventory.

The [original construction scripts](construction/) include the frozen historical notices and manifest. They describe the handoff at the time of the private trial. The standalone reader was subsequently authorized for public distribution with the [source acknowledgments](../../dictionary/SOURCES.md). Obtain the four [specified inputs](inputs.sha256) from Princeton and PyPI. In a clean working directory with the recorded Python environment, run the following from this folder.

```sh
bash construction/rebuild.sh /path/to/inputs dictionary cache
(cd dictionary && sha256sum -c ../construction/MANIFEST.sha256)
python bounds/check_cycles.py dictionary checked-bounds
```
