# How far do the first few hundred senses take us?

**[Download the interactive coverage table](https://github.com/jasonkresch/acyclic-dictionary/raw/refs/heads/mathematical-kernel/dictionary/Acyclic-Dictionary-Coverage.html)** · [Full dictionary with Coverage and Compact tabs](https://github.com/jasonkresch/acyclic-dictionary/raw/refs/heads/mathematical-kernel/dictionary/Acyclic-Dictionary-Compact.html) · [Methods and replay](../../kernel/compact/) · [Checksums](SHA256SUMS)

Study VI, 30 December 2026. This exploratory trial retains all **206,941 WordNet senses**. The most compact tested order supplies **2,434 English starting senses**, down from 2,920. The first 500 cover 37.75% of this inventory. The first 1,000 cover 90.38%. The last 1,000 add only 2.90 percentage points. A long tail coexists with a large shared vocabulary.

## The coverage curve

Order the starting senses by how many distinct other entries depend on each, directly or indirectly. Give the reader the first k. A sense becomes derivable when **all** its prerequisites are available. No branch can be skipped. Ties use the label. Each label counts once, regardless of its frequency in speech or writing. These results describe this dictionary's linked senses. Familiarity with ordinary English or an alien reader's comprehension would require other tests.

| First k English starts | Last sense | Newly derived at this row | Derived / corpus | Supplied or derived / corpus |
| ---: | --- | ---: | ---: | ---: |
| 0 | Initial inputs | 1,439 | 0.70% | 0.74% |
| 1 | `human_being_s1` | 70 | 0.73% | 0.77% |
| 300 | `question_s8` | 27 | 12.37% | 12.56% |
| 500 | `physical_s4` | 587 | 37.47% | 37.75% |
| 562 | `arthropod_s1` | 1,406 | 50.36% | 50.67% |
| 989 | `indochina_s1` | 61 | 89.51% | 90.03% |
| 1,000 | `stuffing_s2` | 96 | 89.86% | 90.38% |
| 1,225 | `spectroscope_s1` | 34 | 94.38% | 95.01% |
| 1,434 | `rub_s5` | 17 | 96.36% | 97.10% |
| 1,825 | `saururaceae_s1` | 6 | 98.08% | 99.00% |
| 2,434 | `wolof_s1` | 0 | 98.78% | 100.00% |

Reach is different from immediate gain. For example, 199,144 entries depend on `human_being_s1`. Supplying it first makes only 70 additional definitions available. At rank 528, `irritation_s1` completes the requirements for 2,237 definitions. A jump belongs to an entire prefix and depends on the ordering.

### First rank to cross each threshold

All columns below count supplied and derived entries together. Model editions have the same 53 formula terminals and 31 other entries without inputs available before the first English start. Original English uses only the 31 other entries at rank zero. The HTML switch **Rank all terminals** charges for these as well, merging them into the ordered list. The formal apparatus itself stays available.

| Reading order and full table | English starts | 50% | 90% | 95% | 99% |
| --- | ---: | ---: | ---: | ---: | ---: |
| [Original English](coverage-english.tsv) | 3,403 | 1,032 | 1,638 | 1,947 | 2,681 |
| [Earlier model](coverage-before.tsv) | 2,920 | 779 | 1,283 | 1,557 | 2,231 |
| [Shortest depth](coverage-fast.tsv) | 2,920 | 749 | 1,281 | 1,556 | 2,231 |
| [Balanced](coverage-window.tsv) | 2,528 | 645 | 1,083 | 1,319 | 1,919 |
| [Fewer starts](coverage-compact.tsv) | 2,434 | 562 | 989 | 1,225 | 1,825 |

For **Fewer starts**, the thresholds shift with the accounting convention.

| Numerator and denominator | 50% | 90% | 95% | 99% |
| --- | ---: | ---: | ---: | ---: |
| Derived definitions / all 206,941 entries | 562 | 1,004 | 1,276 | Unreachable |
| Derived definitions / 204,423 nonterminals | 559 | 969 | 1,184 | 1,732 |
| Supplied or derived / all entries, ranking all 2,518 terminals | 589 | 1,033 | 1,272 | 1,881 |

The derived-only fraction of the whole corpus tops out at 98.78% because the 2,518 given terminals are excluded from its numerator. All nonterminal definitions are available by row 2,355. The remaining 79 starts have no users. See [all crossings](milestones.tsv). The files use `compact`, `window`, `fast`, `before` and `english` for the five orders and omit unreachable targets.

**Can a different ranking reach 90% with 500 starts?** Even if every definition needing at most 500 distinct English starts were available together, the total could reach only 160,213 derived entries plus 500 starts and 84 fixed terminals, or **77.70%**. Actual sets differ, so that is an optimistic ceiling. Any ranking needs at least 532 starts for 90% total coverage in this fixed graph. We have no proof that 532 is sufficient. The [bounds](bounds.tsv) cover every budget. A new definition can change these limits.

## Shortening the chains

| Model reading | English starts | Total terminals | Mean depth | Median | 90th percentile | Maximum | Mean walk |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Earlier | 2,920 | 3,004 | 222.58 | 265 | 334 | 370 | 3.382 |
| Shortest depth | 2,920 | 3,004 | 60.69 | 66 | 92 | 112 | 3.295 |
| Balanced | 2,528 | 2,612 | 64.51 | 69 | 100 | 122 | 3.362 |
| Fewer starts | 2,434 | 2,518 | 143.51 | 152 | 228 | 246 | 3.707 |

Depth follows the longest dependency chain from each entry. A walk chooses one input uniformly at each step. Means include all labels, with zero for a terminal. The smallest inventory found gives some entries much longer chains. **Balanced** is a useful reading choice. Restoring just [24 additional starting senses](bridges.tsv) beyond a rule that keeps starts with at least 100 direct uses cut mean depth from 108.12 to 64.51. One of them, `formality_s2`, had only four direct users. See [all tested tradeoffs](tradeoffs.tsv). These are combined effects of restoring starts and reselecting readings. They are not additive effects of individual words.

| One edit tested alone | Explanation | Senses with shorter deepest chain | Mean links saved over all senses |
| --- | --- | ---: | ---: |
| `place_s9` | Read space as physical extent and portion as part. The earlier space was a reserved area. | 178,497 | 20.78 |
| `originate_s1` | Express temporal onset as “begin to exist.” | 176,920 | 14.23 |
| `happen_s1` | Replace “come to pass” with “become real at some point in time.” Physical passage had entered via the idiom. | 193,621 | 1.94 |
| `bank_account_s1` | Select monetary withdrawal and simplify the clause. The earlier link referred to contraception. | 7,905 | 1.02 |

The [32 single-edit trials](single-edits.tsv) isolate each full alternative in the earlier graph. Effects overlap. The [next 100 targets](priorities.tsv) and [whole-inventory scores](leverage.tsv.gz) instead measure a hypothetical one-level improvement with all ties respected. Some targets are fixed models. A high score justifies inspection. It cannot establish that a sound shortening exists.

## What became of the 2,920 English starts?

- **486 were derived together.** Of those, 455 received different wording, five changed only inputs and 26 recovered their original inputs after other edits broke the return paths. The starts span 2,384 distinct WordNet concepts, previously 2,860.
- **2,123 have no new wording submitted.** Another 244 had only proposals held for review. There is little basis for calling these primitive.
- **38** still led back to themselves with eligible alternatives. **28** could be removed separately but were needed in this combination. **One**, `sensation_s1`, was protected by design.

A common obstacle is the difference between describing a thing and referring back to its name. In `mother_s1` an aside about using the word as a form of address referred back to the target. In `aba_s1` the garment is made from the fabric `aba_s2`. In `cleanable_s1` the wording “capable of being cleaned” can stay. The new link selects the act of removing dirt, replacing the reading “be cleanable.” Even the longest shortest return, 42 links for `various_s1`, was removable. [Inspect all original starts, loops and outcomes.](starts.tsv)

With the stored gloss links fixed, [2,788 mutually vertex-disjoint cycles](cycles.tsv) force at least that many cuts. Merely choosing different starts could save at most 132. Rewording and relinking change that graph. With the new alternatives and starts restricted to the original inventory, 2,406 are individually necessary under the trial rules. The smallest of 32 deletion orders uses 2,434. The remaining gap is 28, and no single retained start can be removed from that choice. Neither bound is a linguistic minimum.

The Fewer starts graph contains 1,128,229 directed lexical links. Of 861 changed entries, the displayed glosses collectively fell from 10,201 to 7,562 whitespace-separated words. Depth decreased for 182,507 entries and increased for 15,421. There are no cycles in the selected label graph. [All selected changes](changes.tsv) · [Balanced changes](window-changes.tsv) · [Shortest-depth changes](fast-changes.tsv) · [Complete ordered graph](order.tsv.gz) · [Depth distribution](depth.tsv) · [Summary](summary.json)

## Limits and provenance

Six separate editorial contexts worked from neutral lexical files without the prediction register. Across 8,461 proposed readings, 2,570 were eligible and 5,891 were held for review. The shared workspace and adaptive target selection make this an exploratory result. [Frozen submissions and selection details](../../kernel/compact/) are available for scrutiny.

The checks validate the declared graph. They cannot promise equivalent wording, fully disambiguated prose or independent descriptions of each concept. One priority for review is `use_s8`. Its new reading goes through “put to work” and eventually employment, an awkward route for the use of a tool. Balanced keeps this as a start. The model retains assumptions, ordinary grammar and the earlier data's unresolved token gaps. The original glosses and linked data come from Princeton WordNet 3.0 and the Princeton WordNet Gloss Corpus. See the readers for notices and attribution. The experimental changes belong to this project.
