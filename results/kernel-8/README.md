# Study VIII · Can several starts share one prerequisite?

**600 English starting senses suffice for this particular graph of 206,941 WordNet sense labels.** The previous edition supplied 1,233. We derived 640 of those, kept 593, and introduced seven other starts. That is a net reduction of 633, or 51.3%. One additional model stop, `organism_s1`, now has an English derivation.

[Download the offline dictionary](https://github.com/jasonkresch/acyclic-dictionary/raw/refs/heads/mathematical-kernel/dictionary/archive/Acyclic-Dictionary-Shared.html) · [Open the downloaded coverage table](https://github.com/jasonkresch/acyclic-dictionary/raw/refs/heads/mathematical-kernel/dictionary/archive/Acyclic-Dictionary-Shared-Coverage.html) · [All decisions](audit.tsv) · [Changed entries](changes.tsv) · [Methods and replay](../../kernel/shared/)

This is a minimum for the particular admitted readings, eligible starts and constraints used in the optimization. The pool was chosen adaptively. No upper bound of 600 on the number of concepts needed to understand English follows from this experiment. Sense selection, completeness and fidelity require further review.

## How quickly does the dictionary open up?

Rank the English starts by distinct downstream senses. Supply the first k, plus the fixed model and unlinked stops. A definition becomes available only after **every** linked prerequisite is available.

| Fraction of all labels available | Study VII | Study VIII |
|---|---:|---:|
| 50% | 331 | 209 |
| 90% | 498 | 263 |
| 95% | 586 | 283 |
| 99% | 847 | 371 |
| 99.9% | 1,126 | 526 |
| 100% | 1,233 | 600 |

At 300 English starts, availability rose from **37.45% to 97.03%**. The new total of 200,801 includes those 300 starts, 52 model stops and 31 unlinked entries. The other **200,418** are actually derived, or 96.85% of the corpus. At 500, known coverage reaches 99.845%. These are fractions of the dictionary inventory, with every sense weighted equally. They are not measures of comprehension of ordinary prose. Each edition has its own ranking.

[New ranked table](coverage-shared.tsv) · [Prior ranked table](coverage-refined.tsv) · [All coverage conventions](milestones.tsv) · [Bounds from terminal counts](bounds.tsv)

## What did new starting senses buy?

The same rewrites, with starts restricted to the previous pool, needed **608**. Allowing additional candidates reduced this to **600**. The seven additions together replaced fifteen inputs compared with the original-pool solution. Most improvement came from rewording and relinking.

| Additional starting sense | One minimum set of prior starts needed if it is withdrawn |
|---|---|
| `establish_s3`, show to be valid | `evidence_s3`, `identify_s1` |
| `previous_s1` | `predecessor_s1`, `purpose_s1`, `comment_s2` |
| `effort_s2`, expenditure of energy | `factor_s1`, `hard_s1` |
| `opposed_s1` | `contrary_s1`, `dislike_s2` |
| `leg_s1` | `ankle_s1`, `knee_s1` |
| `taste_s3`, aesthetic discernment | `aesthetically_s1`, `delicate_s1` |
| `stone_s6`, fruit pit | `cherry_s3`, `plum_s2` |

For instance, *foot* becomes the bottom part of the human leg on which a person stands. The ankle is the joint connecting foot and leg. The knee is located between hip and ankle. The earlier foot reading already mentioned the ankle joint. Changing the neighboring definition mattered as much as choosing the broader start. Both the ankle and ankle-joint labels are now derived.

The table gives **withdrawal tests** that hold other selected starts fixed. Some chains are indirect. *Comment* reaches *previous* through meaning, intention, purpose and outcome. This is evidence about the particular links, with much weaker semantic force than two fruits directly relying on a pit. The joint difference is authoritative when effects overlap.

[Payments](payments.tsv) · [Exact paths](shared-paths.tsv) · [Membership of both solutions](baseline-selection.tsv) · [All 556 shared candidates tested](shared-tests.tsv) · [Search witnesses](obstructions.tsv) · [Eligibility decisions](../../kernel/shared/pool.tsv)

## Organism and the phrase “a living thing”

The earlier reader counted `organism_s1` among 53 zero-input model entries. That classification put it outside the English-start search. The inherited compound `living_thing_s1` includes things that were once living, and its adjective link is specific to persons. Using the general adjective `alive_s1` still gave a return.

**organism → alive → possess → attribute → individual → organism**

The noun `individual_s2` already means a single organism. We changed *alive* to “having life” using `have_s2` and `life_s4`. This makes “a living thing” possible. The fuller entry reads **“a living entity that can act as an independent whole either now or as it develops.”** This preserves the distinction between a whole organism and a living part, including the possibility that the capacity develops later. It is a lexical approximation with open boundary cases.

With the rest of Study VII frozen, the shortcut to *alive* reduces its depth from 51 to 1. The short reading for *organism* then takes two levels, the expanded one 42. After the wider reoptimization the expanded reading takes 29. The two fully optimized graphs with and without these changes use exactly the same 600 English starts. The change saves one model stop. *Life* remains supplied. This makes the residual assumption easy to see.

[Isolated tests](isolated.tsv) · [Candidate loops](living.tsv) · [Active steps](organism-paths.tsv) · [Control preserving the model](model/)

We checked the dormant source links of all 84 earlier nonlexical stops. Fourteen model entries returned directly to the same concept, 38 indirectly, and one had no detected return. That last case, *thread* on a screw, still relied on *screw*, whose wording already presupposed “threaded.” All 31 unlinked entries lacked a complete set of usable inputs. [Before](stops-before.tsv) and [after](stops-after.tsv) refer to the graph in which the **source** links were individually tried. Only the selected-input column describes the active solution.

## Why the ranking still needs a semantic audit

The 209th start is *hosiery*. The old example in *unpaired* mentions socks. The entry for *gamete* refers to unpaired chromosomes, attaching a large family of biological definitions to socks. A single-link diagnostic reduced the number of other senses reaching *hosiery* from **79,275 to 189** by ignoring only `unpaired_s1 → sock_s1`. All other choices were held fixed. We preserved the link in the released edition and recorded the [diagnostic separately](example.tsv). This gives a concrete reason to distinguish illustrative examples from necessary prerequisites in a subsequent trial. It also cautions against treating downstream reach as a direct measure of conceptual importance.

## What changed and what is still uncertain?

| Measure | Study VII | Study VIII |
|---|---:|---:|
| Supplied English labels | 1,233 | 600 |
| Distinct concepts among those labels | 1,208 | 589 |
| All zero-input labels | 1,317 | 683 |
| Active links | 1,135,934 | 1,140,566 |
| Mean longest chain | 296.53 | 339.65 |
| Maximum chain | 445 | 519 |
| Mean random walk to a stop | 4.13 | 4.66 |

- **Fixed links.** Reactivating the previous readings produced [1,228 vertex-disjoint cycles](fixed-cycles.tsv). Every one requires a different break. Even a globally optimal rearrangement could have removed at most five starts under that constraint. All [752 viable one-for-one replacements](fixed-exchanges.tsv) were distinct. There was no single replacement doing double duty with the former links frozen.
- **Wording.** Of the 640 prior starts now derived, 639 received different wording and 275 received longer glosses. The revised text for the 639 totals 8,447 whitespace-separated words, down from 9,584. Fewer examples and omitted ancillary details can also cost nuance. The [length control](length/) forbids shorter optional readings and still reaches 929 English starts. Length alone cannot verify meaning.
- **Earlier alternatives.** With only the older blocked candidates reopened, [three additional starts](earlier/payments.tsv) replaced six, leaving 1,230. The much larger gains in this run needed new editorial work.
- **Remaining work.** Among the 600 there are 301 old starts with a candidate that still encounters circularity, 291 awaiting a sufficiently good replacement, one deliberately preserved experiential start, and seven new shared inputs. These categories describe current editorial and graph decisions. None establishes irreducibility.
- **Audit.** We checked all 206,941 labels in order, every active link, all ranked prefixes, the disjoint cycle certificate and 1,897 selected or previously rescued entries for paths back through another label of the same concept. No such return was detected in that set. Links elsewhere and the meanings of the words themselves remain open to review. The separate editorial cross-check was interrupted by a usage limit. A targeted review of the submissions is recorded in [sense decisions](../../kernel/shared/adjudication.tsv) and [exclusions](../../kernel/shared/exclude.tsv).

[Summary](summary.json) · [Full order with all direct inputs](order.tsv.gz) · [Checksums](SHA256SUMS) · [Princeton WordNet and Gloss Corpus credits](../../dictionary/SOURCES.md)
