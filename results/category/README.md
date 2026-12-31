# Category review · 30 December 2026

**239 of the 250 lowest-ranked English starts now have definitions with prerequisites.** The first half contributed 53 additional reductions. The reader keeps all 206,941 original labels and adds three modern country senses. It now has 208 English starts and the same 52 model and 31 grammar-only inputs.

[Browse the former starts](https://jasonkresch.github.io/acyclic-dictionary/dictionary/Acyclic-Dictionary-Shared.html#view-categories) · [Check countries and continents](https://jasonkresch.github.io/acyclic-dictionary/dictionary/Acyclic-Dictionary-Shared.html#view-countries) · [Explore coverage](https://jasonkresch.github.io/acyclic-dictionary/dictionary/Acyclic-Dictionary-Shared.html#coverage)

## What changed

The comparison uses the frozen [500-start edition](https://github.com/jasonkresch/acyclic-dictionary/tree/96c96d111985a1cb1d8df70cce9c3b854f5e3d69). The lower half was fixed by its earlier downstream ranking before any changes. A direct two-way loop occurred in 210 of those 250 entries. The revised graph derives 208 of those 210, plus another 31 in that half.

Across both halves, **125 starts keep their original words** and use the complete set of their previously optional sense links. The changes elsewhere in the graph made those readings possible. A further 167 former starts have reworded definitions. No new terminal was added.

- **Sage** formerly needed the genus *Salvia*, whose definition cited sage. The mint family listed sage too. The botanical descriptions now distinguish these groups by growth form and flower structure. Sage appears as an optional example of the genus. The five prerequisite senses of `sage_s3` include plant, *Salvia* and herb. Its longest path now has 450 edges. Rosinweed has 418, down from 435.
- **France** is a country in Western Europe distinguished by its coasts on the English Channel, Atlantic and Mediterranean. Paris already needs France. The author sense of France has separate inputs.
- **Pepsi** illustrates a different obstacle. The source repeated the trademark without identifying it independently. The replacement uses the drink category, a pharmacist in North Carolina and two dates. These are substantive facts, and knowing how to interpret dates remains an assumption.

## Coverage

Coverage counts all senses available after supplying the first *k* English starts in descending downstream reach, plus the 83 other inputs. Every required link must be available recursively. The thresholds are for this ordering. They include the supplied senses and do not measure comprehension of ordinary text.

| Fraction covered | Previous English starts | Revised English starts |
|---|---:|---:|
| 50% | 192 | 178 |
| 90% | 236 | 189 |
| 95% | 253 | 191 |
| 99% | 318 | 195 |
| 100% | 500 | 208 |

At 200 English starts the reader covers 206,928 of 206,944 labels (99.9923%). Counting only the original inventory gives 206,925 of 206,941, compared with 126,016 before. Each edition uses its own ordering. The mean longest path grew from 361.23 to 362.20 edges and the maximum fell from 559 to 552.

The remaining 11 former long-tail starts are now the last 11 in the ranking. Without them the other 197 unlock 206,896 labels. Of the 48 still unavailable, 11 are the starts themselves and 37 depend on at least one of them.

| Unresolved distinction | Former long-tail starts |
|---|---|
| A product and its namesake region need separate readings | `armagnac_s1`, `chianti_s1`, `cognac_s1`, `moselle_s1`, `rioja_s1` |
| A name in the gloss needs a distinct, adequately identified people, language or place | `eskimo_s1`, `kongo_s1`, `pamlico_s1`, `tatahumara_s1` |
| The source organism and the substance produced still refer back to one another | `streptomycin_s1`, `streptomyces_erythreus_s1` |

## Geographic scope

The [index](../../reader/category/countries.tsv) covers 193 UN members plus Palestine and Vatican City. The Holy See holds observer status at the UN and is distinguished from the territorial state. All 521 mapped country labels, including aliases and some former names, directly require `country_s1` (the polity). All seven continents and one alternate label directly require `continent_s1`. A geographic word in the prose may separately refer to territory. Where the category is implicit the reader displays a category link.

The three additions are `serbia_s2`, `south_sudan_s1` and `palestine_s3`. The prior regional and historical labels survive. The reference list is a defined scope for testing. It does not resolve every disputed territory, historical boundary or country name. Some WordNet synonym groups conflate periods or referents. For instance, the mushroom and cactus names grouped under the source reading for mescal button merit separate editorial review. A name's other meanings do not inherit a country link solely from their spelling.

## Evidence and limits

- [All 500 decisions](starts.tsv) show original rank, reach, shortest return if present, final reading, depth, inputs and decision. A missing return can indicate an unlinked name or word.
- [Accepted changes](changes.tsv) cover 1,262 original labels and three additions. [Coverage](coverage.tsv) lists all prefixes. [Grammar sensitivity](grammar.tsv) recomputes 38 scenarios. [Summary](summary.json) records counts and sample paths.
- [Reproduction and sources](../../reader/category/) describe the evaluation and data credits. The reader passed the full check of 206,944 nodes and 1,140,164 prerequisite edges. The distribution SHA-256 is `275b9498affb603fd5b21ea3b01d641e79ce56dbc5666354708c5f14328e0d9c`.

This exploratory revision follows the user's category-first proposal. Editors and the graph-code author received separate contexts and restricted source directories. Their tasks excluded the predictions and repository. This was procedural separation on a shared execution system. The original predictions were left untouched. This targeted intervention cannot establish that these categories would emerge spontaneously.

Acyclicity is a structural result. It does not guarantee unique identification, factual completeness, a minimum vocabulary, or freedom from conceptual circularity across all aliases. WordNet definitions, dates, names, grammatical conventions, and the choice of a model contribute information that a count of starting labels cannot capture. The 208 are provisional starting points.
