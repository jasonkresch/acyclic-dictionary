# Full WordNet 3.0 · Exploratory edition 2

[Download the standalone reader](../../dictionary/Acyclic-Dictionary-WordNet.html) using **Download raw file** on GitHub. Open it locally in a current browser with JavaScript enabled. Choose **Revisions** and then **How the count fell** for a walkthrough.

The two full editions use the same 206,941 sense IDs, 147,306 indexed spellings and expressions, and 117,659 WordNet synsets. The coordinator checked every label, ID, sense key and synset against the first registry. The project preserved the original gloss for every entry.

| Stage | Starting senses | Withheld | Direct gaps | All incomplete |
| --- | ---: | ---: | ---: | ---: |
| Full inventory under the pilot procedure | 5,041 | 21 | 156 | 491 |
| Repair readings and alignment | 4,198 | 0 | 26 | 262 |
| Improve the ordering | 4,094 | 0 | 26 | 173,681 |
| Select alternative source explanations | 4,055 | 0 | 23 | 42 |
| Rephrase | 3,936 | 0 | 9 | 11 |
| Expand in place and review | 3,403 | 0 | 9 | 11 |

The decline of 1,638 starts (32.49%) is the net of 2,980 removed and 1,342 added. Of the decline, 843 came at the reading repair stage, 104 at the ordering stage and 691 across the remaining editorial stages. These are sequential differences. They depend on the order in which the methods ran. For instance, the ordering pass spread some unresolved readings to 173,681 entries even though only 26 had direct gaps. A smaller starting set alone would have concealed this problem.

The final order has **3,403 starting senses across 3,208 spellings**. Another 31 definitions require no lexical links under the stated grammar and notation conventions. There are 3,434 zero-dependency senses across 3,237 spellings. All 1,129,662 active links point backward. The longest path is 402 links. Among the 206,930 entries without gaps in their active chain, sense assignments and rewrites may still be wrong. See [the 11 incomplete senses](revised-gaps.tsv).

## Testing the forecast

The [first-pass scorecard](../wordnet-pilot-1/README.md) is separate. P2 asks whether reviewed equivalent definitions can achieve at most 75% of the original minimum under fixed conditions.

On the full original graph we verified [4,584 disjoint cycles](baseline-disjoint.tsv). Any assignment that breaks all those recorded cycles must supply at least that many meanings if deleting outgoing links is the only allowed intervention. The original procedure made 5,062 cuts, 5,041 supplied starts plus 21 withheld cases. The revised graph has [3,201 disjoint cycles](revised-disjoint.tsv) and a verified order with 3,403 starts. These counts refer only to the chosen lexical edges. On the revised graph at most 202 more starts could be removed by ordering alone.

The full result clears the numerical bar because 3,403 is below 0.75 × 4,584 = 3,438. **P2 remains unresolved.** The calculation permits changed readings, revised treatment of mentions and local explanations, and unresolved text. Independent raters have not validated equivalence. Starting instead from the repaired and reordered 4,094 baseline, the 691 subsequent reductions amount to 16.88%. This comparison cannot establish what rewriting alone achieves against a certified minimum.

## How to audit a change

There were 3,876 affected lexical senses. Of these, 2,169 had a reading repair, 144 selected alternative wording and 1,563 were rewritten. Local expansions account for 1,308 of those rewritten lexical entries across 643 shared concepts. Count the content of the inserted explanation and its references, without assuming a second independent external meaning for the word explained in place. That convention needs review. The number of non-punctuation tokens across selected definitions, including reference glosses of starts and repeated lexical entries for shared concepts, rose by 21,770.

- **centare_s1** removes a self-mention from an equation, retaining the ratio.
- **a._conan_doyle_s1** introduces the detective in place, using a local reference to the author. The previous external dependency on the detective is gone.
- **pitching_s1** illustrates a weak expansion. Describing a pitcher as the person who plays the position does little to identify what that player does. A structural pass does not settle that question.

[All changed readings and wordings](edits.tsv) · [Independent audit](independent-check.json) · [Reader verification](reader-verification.json) · [Masked-key check](calibration.json)

The masked fallback selected the exact key in 9,846 of 15,348 lexical predictions (64.2%). This only tests a specific sample with known answers hidden. No human-level accuracy estimate is claimed.

## Provenance and reproduction

This is an exploratory continuation by the original construction agent with the neutral brief. The expanded assignment specified complete WordNet coverage and minimizing assumed starting meanings through faithful definition changes. No forecasts, domain targets, scores, prior results from evaluation or public links were supplied to the builder. The runtime and tool permissions were shared. The [stricter independence conditions](../../research/amendments/2026-12-29-isolation.md) remain unmet. The coordinator evaluated the outputs after the handoff. The SHA-256 of the frozen 88-file manifest is `2e60595fe5a62c8e293544b6d0f7615ef1b574c067f166c93e87ed6b685d8c74`. The prediction register remains unchanged.

**Source clarification.** The construction snapshot retains its original documentation. The project's decision to redistribute the derived research edition with attribution is the project owner's instruction. It is not a representation that Princeton issued separate permission. The original XML annotation archive is not bundled. See [source credits and notices](../../dictionary/SOURCES.md), including the **Princeton WordNet Gloss Corpus**, Princeton WordNet 3.0 and wordfreq.

The [construction directory](construction/) contains the frozen scripts, instructions and input hashes. Supply the four pinned files from Princeton and PyPI in a separate input directory. Use Python 3.12 with the recorded NumPy, SciPy and msgpack versions. Run the following commands from this report directory in a clean checkout, writing to fresh output directories outside the repository.

```sh
bash construction/rebuild.sh /path/to/inputs /path/to/full /path/to/cache
(cd /path/to/full && sha256sum --check MANIFEST.sha256)
python compare_full.py /path/to/full /path/to/audit
python check_cycles.py /path/to/full/baseline /path/to/audit
python check_cycles.py /path/to/full/revised /path/to/audit
python ../../dictionary/reader/package_reader.py /path/to/full/revised/entries.jsonl /path/to/reader.html
python ../../dictionary/reader/verify_reader.py /path/to/full/revised/entries.jsonl /path/to/reader.html
```

Pass the pilot registry TSV as the third argument of compare_full.py for the additional cross-edition ID check. The same scripts can inspect an already extracted research snapshot. To cross-check the published pilot directly, run `python crosscheck.py ../../dictionary/Acyclic-Dictionary-Pilot.html ../wordnet-pilot-1/bounds/dictionary-disjoint.tsv`.

## Reader formats

The private hosted edition and the standalone standard edition use compressed JSON. To fit the GitHub transfer limit, the public download uses a compact, lossless representation of the same data. Both are self-contained. All six decoded collections matched in the [compact format check](compact-verification.txt). The packaged public reader can be reproduced with these commands after building the standard reader.

```sh
python ../../dictionary/reader/compact.py /path/to/reader.html /path/to/compact.html
node --max-old-space-size=3750 ../../dictionary/reader/verify_compact.cjs /path/to/reader.html /path/to/compact.html
```

The standard HTML has SHA-256 `00753889f3ea561c808eb7c2a3083afb033c180f219c616fac416aecafde6300`. The compact HTML has SHA-256 `045e17c7f7de5161c7f417f628b524c2c94368b5d93dfb547e008114ae0e3c70`.
