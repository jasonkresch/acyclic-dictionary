# Definitions, examples and starting senses

[Open the dictionary](https://jasonkresch.github.io/acyclic-dictionary/dictionary/Acyclic-Dictionary-Shared.html#hops_s1) · [Coverage](https://jasonkresch.github.io/acyclic-dictionary/dictionary/Acyclic-Dictionary-Shared.html#coverage) · [Changes](changes.tsv) · [Ranked starts](coverage.tsv) · [Summary](summary.json) · [Packed reader audit](audit.json) · [Reproduce](../../reader/examples/) · [Checksums](SHA256SUMS)

This exploratory run dated 30 December 2026 uses the [audited reader](https://github.com/jasonkresch/acyclic-dictionary/tree/86ae5304997101db21f63515e52ef48cbf227fe8/dictionary). All 206,941 sense labels remain. All sort in prerequisite order. The revised graph takes 500 English senses as given, down from 598. The same 52 model and 31 grammar-only entries remain separate.

## What changed

- [Hops](https://jasonkresch.github.io/acyclic-dictionary/dictionary/Acyclic-Dictionary-Shared.html#hops_s1) has a botanical definition. The bitter flowers and the plant's other identifying features stay in that definition. Using the dried flowers in beer appears below as an example. Both plant labels were checked for indirect paths to beer. [Beer](https://jasonkresch.github.io/acyclic-dictionary/dictionary/Acyclic-Dictionary-Shared.html#beer_s1) now has eight required senses, including hops. An optional click can return to beer.
- [Cement](https://jasonkresch.github.io/acyclic-dictionary/dictionary/Acyclic-Dictionary-Shared.html#cement_s2) gives its composition. Using cement to make concrete illustrates an application. [Concrete](https://jasonkresch.github.io/acyclic-dictionary/dictionary/Acyclic-Dictionary-Shared.html#concrete_s1) can now depend on cement.
- [Aquatic mammal](https://jasonkresch.github.io/acyclic-dictionary/dictionary/Acyclic-Dictionary-Shared.html#aquatic_mammal_s1) requires four senses. The whale, dolphin, walrus and seal remain clickable examples. [Pack animal](https://jasonkresch.github.io/acyclic-dictionary/dictionary/Acyclic-Dictionary-Shared.html#pack_animal_s1) can be learned from carrying loads before learning about mules.

The dedicated usage quotations were already outside the graph. They are preserved. This run separated illustrations embedded in glosses and distinguished context such as historical or taxonomic details. The reader displays 859 additional example fields and 53 context notes. It includes 2,082 optional links across those fields. Some illustrations have only plain text.

## Two effects

1. The [rules](../../reader/examples/split.py) selected 905 labels. A follow-up review [held back 102](../../reader/examples/holds.json). The remaining 803 in 541 synonym groups lost 2,048 prerequisites. In 59 instances a target appeared in both fields and remained required. Applied alone, these cuts leave the number of supplied senses at 598 because the screen only touches already derived entries.
2. The [144 editorial records](../../reader/examples/edits.json) revise 46 existing definitions and give active inputs to 98 previously supplied senses. These records include meaning and link corrections as well as example splits. In the [earlier diagnostic](../loops/returns.tsv), 66 of the 98 had a path back to themselves through at least one optional lookup. The other 32 came from the 53 candidates without such a path. The [remaining 21](../../reader/examples/deferred.tsv) lack enough independent identifying information in this pass. The earlier 545-start simulation used a different selection and was never a release.

Together the changes affect 947 labels. The graph loses 2,244 distinct source-target pairs and gains 656, for a net decrease of 1,588. Mean longest prerequisite depth rises from 349.84 to 361.23 and the maximum rises from 530 to 559. Fewer supplied senses can mean longer chains. These are graph depths, not estimates of human learning time.

## Coverage

Both columns rank each edition by the number of other labels that transitively depend on each start. A sense becomes available when all its recorded prerequisites are available. Every label has equal weight. Both editions supply 83 model and grammar inputs before rank one. These unlock another 1,358 labels, giving 1,441 total at rank zero. **Rank all terminals** instead begins with nothing supplied.

| Known or derived | Previous English starts | Revised English starts |
| --- | ---: | ---: |
| 50% | 202 | 192 |
| 90% | 261 | 236 |
| 95% | 280 | 253 |
| 99% | 370 | 318 |
| 100% | 598 | 500 |

The first 300 ranked senses now cover 204,026 labels (98.59%) with the model and grammar inputs. Comparisons include changes to the rankings themselves.

## Limits and provenance

The source is Princeton WordNet 3.0 and the Princeton WordNet Gloss Corpus, with experimental project edits. See [credits and terms](../../dictionary/SOURCES.md). The rule screen is selective. A marker such as “as in” may qualify a meaning. Some apparently detachable material may still help disambiguate it. An example can contain a questionable inherited annotation. Historical, scientific and other details in the glosses have not had a separate factual audit. Definitions that are too broad and missing or incorrect links can make the measured starting set smaller than a reader would need.

The lexical editors and rule author received neutral lexical data and assignments in fresh contexts without the predictions or inherited chat. They used separate directories in a shared workspace. This was procedural separation for an exploratory follow-up, without full machine isolation. The coordinator packaged and evaluated their submissions. The checks establish acyclicity of required links, consistent occurrence handling and exact coverage of the recorded graph. They do not establish semantic completeness, optimality or a minimum vocabulary.
