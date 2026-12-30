# Which sense should we keep? · Study VII

**The dictionary now starts from 1,233 English senses, down from 2,434.** Supplying the first 500 by downstream reach covers 90.15% of all 206,941 senses. The earlier reading covered 37.75% at that budget. Each calculation ranks the starts in its own graph.

[Open the offline reader](https://github.com/jasonkresch/acyclic-dictionary/raw/refs/heads/mathematical-kernel/dictionary/Acyclic-Dictionary-Refined.html) · [Download the smaller coverage table](https://github.com/jasonkresch/acyclic-dictionary/raw/refs/heads/mathematical-kernel/dictionary/Acyclic-Dictionary-Refined-Coverage.html) · [Replay the study](../../kernel/refine/)

Save either HTML file and open it locally in a recent browser. **Refined** opens on irritation. Choose wheat to see a change of direction, gorilla for a pair that now needs neither starting sense, or **Coverage** for the cumulative table. **Fewer starts** is the earlier Study VI comparison. The historical views are preserved.

## Why irritation was there

Reactivating just the earlier gloss for `irritation_s1` reaches `irritate_s1` and `annoy_s1`. Each leads directly back to irritation. Switching the break to one of those verbs leaves the other path intact. The two verbs even share a WordNet concept, though the graph keeps their labels distinct.

Our experimental reading is *a feeling of mild anger at something that bothers you*. Its explicit inputs are `feeling_s1`, `mild_s1`, `anger_s1` and `bother_s5`. Feeling and anger remain starts. The old gloss and the separately submitted wording remain visible for comparison. Whether mild anger captures every instance of irritation is an open semantic question.

## What changed

All 2,434 earlier English starts received an editorial disposition. We replaced 1,198 readings and could reactivate the stored wording for another 56. That made **1,254** earlier starts derivable. We added **53** broader or conceptually prior starts. The net reduction is **1,201** labels, or **49.34%**. The 1,233 labels represent 1,208 distinct WordNet concept IDs. The 53 zero-input formula entries and 31 other unlinked entries remain fixed. Counting those gives **1,317** zero-input entries in all.

The graph check covers 1,135,934 directed links. Every listed prerequisite precedes the sense that uses it. Among the earlier starts we derived, 318 originally referred directly to themselves and 752 had a two-edge shortest return. No newly derived start reaches another label for its own WordNet concept in the selected graph. This last check is scoped to these starts. Collapsing all synonymous labels across the dictionary would require another analysis.

### Generality before count

Of the old starts, 1,307 admitted at least one single lexical replacement with all other definitions frozen. There were 1,682 such exchanges. Of these, 64 had a broader alternative in the matched noun or verb hierarchy, 50 had the broader term already supplied and 27 more had an explicit reason to prefer the underlying concept. We left 1,541 comparisons unranked. A pair can involve parts of a whole, two proper names, a cause and an effect or an uncertain sense assignment. A frequency comparison cannot resolve those relations.

The 91 preferred exchanges involved 89 distinct earlier starts. **All 89 are now defined.** In 56 pairs the broader alternative is supplied. In 35 both are derivable. A single broad term may serve multiple pairs. The study also checked the direction of 4,785 comparable pairs across the expanded pool of eligible starts, subject to the exclusions described in the [methods](../../kernel/refine/).

| Example | Result |
| --- | --- |
| Wheat and maize | One cereal grass start supports both. Wheat reaches it through the cereal sense of grain. |
| Cake and pastry | Both use baked goods, directly or through other senses. |
| Commercial | Commerce is supplied. Commercial is derived. |
| Gorilla and anthropoid ape | Both now have definitions. |
| Progress | A return through advancement prompted a follow-up using improvement, development and change by degrees. |

### How much did the preference cost?

With the approved readings and the same expanded set of possible starts, minimizing the count first gave 1,231. Imposing the broader choices first cost two starts. It also removed the observed synonym return through progress. The more general reading can change the results far away from the original loop. The [controlled comparisons](comparisons.tsv) distinguish this tradeoff from the effects of new wording.

With no new wording, broader exchanges alone brought the count down by six. With all initially eligible proposals admitted before the second editorial review, the calculation reached 695. We rejected that reading for publication as the selected dictionary. Some formulations dropped important conditions or used the wrong meaning of a word. For example, a proposed definition of flow linked movement to a sense explicitly limited to motion without a change of location. A second editorial pass raised 604 concerns. The [619 exclusions](../../kernel/refine/exclude.tsv) include additional checks on links and indirect synonym returns.

## How quickly does the new graph close?

| Fraction of all senses | Earlier starts | Refined starts | Refined, counting derived senses only |
| --- | ---: | ---: | ---: |
| 50% | 562 | 331 | 332 |
| 90% | 989 | 498 | 502 |
| 95% | 1,225 | 586 | 596 |
| 99% | 1,825 | 847 | 954 |

Ranking uses the distinct number of other senses that depend transitively on each start. Ties are broken by label. Coverage requires **every** input, recursively. The first two columns count supplied senses as known, with the same 84 fixed entries available at rank zero. The last column excludes all supplied entries from the numerator while retaining all 206,941 in the denominator. At 498 starts the first convention counts 186,278 entries, of which 185,696 are actually derived. The reach ranking is a reproducible heuristic. Other subsets of the same size might do better.

The cost is longer chains. The average longest route per entry rose from 143.51 to 296.53 links and the maximum from 246 to 445. A walk that randomly follows one direct input at each step rose from 3.71 to 4.13 links on average. Large improvements in the size of the initial vocabulary can coexist with a substantial increase in the depth required to build everything from it.

## What is still unresolved?

Of the remaining 1,233 starts, 1,129 earlier entries await a satisfactory alternative, 50 earlier entries have a trial reading that still returns under the selected choices, one is the deliberately retained experiential starting point `sensation_s1`, and 53 are broader replacements. A natural next test is to edit the immediate neighbors on the return paths for those 50, then check whether a few more general supplied meanings can shorten many long paths.

These are exploratory editorial proposals. No forecasts are rescored. The proof applies to the listed graph, typed senses and admitted choices. It cannot establish that every link is correct, that every piece of content in the prose is represented or that a person could learn these meanings from text alone. The initial vocabulary is conditional on grammar, the retained models, the sense inventory and the wording considered so far.

## Audit files

- [Full audit](audit.tsv) includes the 2,434 old starts and the 53 additions, with old and new reach, old cycles, alternative breaks and reasons for review.
- [Changed entries](changes.tsv) gives the original and selected wording, active links and sources. [Frozen drafts](../../kernel/refine/drafts/) retain the editorial record.
- [Single replacements](exchanges.tsv), [pair direction checks](directions.tsv) and [unchanged-wording control](control.tsv) record the alternatives.
- [Earlier ranking](coverage-compact.tsv), [new ranking](coverage-refined.tsv), [milestones](milestones.tsv) and [bounds](bounds.tsv) give the exact counts.
- [Complete topological order](order.tsv.gz), [summary](summary.json) and [file digests](SHA256SUMS) support replay.
- [Princeton WordNet and Gloss Corpus credits](../../dictionary/SOURCES.md) and [supplementary WordNet 3.1 notice](../../kernel/refine/WORDNET-3.1.txt) apply to these data.
