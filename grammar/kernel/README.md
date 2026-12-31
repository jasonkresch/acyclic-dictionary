# The English kernel

[Start with the grammar lessons](results/Strict.md) · [Look up a grammar word](results/Strict.md#word-index) · [Explore the full graph](results/Guide.md) · [Download Kernel.html](https://github.com/jasonkresch/acyclic-dictionary/raw/refs/heads/grammar-senses/grammar/kernel/results/Kernel.html)

**Which meanings can we teach from earlier meanings?** We tested 703 proposed readings of 163 grammar words together with the dictionary’s 93 ordinary starting senses. The graph allows several explanations of one meaning. A learner needs one explanation whose prerequisites are already available. Each supplied English meaning costs one, even when two share a spelling.

## A course with no unresolved grammar tags

**157 English meanings suffice to cover those 796 targets.** In one minimum solution the learner starts with [90 ordinary senses](results/Strict.md#ordinary-starts) and [67 grammar senses](results/Strict.md#grammar-starts) across 43 grammatical spellings. The learner can then acquire the other 636 grammar senses and three of the original 93 ordinary starts. The test also supplies [52 model inputs](results/Guide.md#model-inputs) in every condition, comprising 32 mathematical and 20 physical or conventional meanings. This gives 209 starting meanings in the strict course.

The [course](results/Strict.md#all-lessons) contains 1,988 reachable entries, including supporting concepts and the supplied inputs. Each grammar reading includes an example. Every link leads to a strictly earlier level. The level counts the longest chain of prerequisites.

- **Every.** First teach [some](results/Strict.md#some_g1) through existence. Combine this with [negation](results/Strict.md#not_g1) to teach [no](results/Strict.md#no_g1). With those in hand, [every](results/Strict.md#every_g1) rules out a counterexample. “Every cup is clean” means “There is no cup that is not clean.”
- **Who.** A restrictive [that](results/Strict.md#that_g1) keeps the same individual while adding a condition. Restrict the candidates to humans to obtain [who](results/Strict.md#who_g1) at level 6. This lets [human being](results/Strict.md#human_being_s1) follow at 7 and the ordinary [person](results/Strict.md#person_s1) at 8. The philosophical sense of [person](results/Strict.md#person_s4) remains distinct.
- **Three former starts.** [Thing](results/Strict.md#thing_s8) uses an unspecified particular entity. [Extent](results/Strict.md#extent_s1) uses the distance, duration or degree reached. [Area](results/Strict.md#area_s1) uses extent to describe a region of the Earth whose boundaries are imprecise.

This supplementary test forbids an archived definition if even one of its grammar tags lacks a settled reading. Only the 796 targets can be purchased as English starts. Other entries can help if they themselves can be derived. The same 52 model inputs remain available. The [order](results/strict.tsv) and [proof](results/strict.json) are machine-readable.

**Why 157?** The alternatives contain 157 disjoint groups that each need at least one starting meaning. We tested each group by giving the learner every other target and the 52 model inputs. Even then no member of that group could be reached. Of these groups, 148 are singletons and nine involve multiple meanings. This lower bound matches the course. Many meanings need to be supplied because a suitable explanation is still missing. New analyses can lower the count.

## What happens across the whole dictionary?

The full graph includes **206,954 ordinary senses and 703 grammar readings**. Its exploratory minimum is **45 English starts** when unresolved grammar uses are assumed understood. All 45 in this solution come from the original 93. All 703 grammar readings follow, with no additional grammar starts. Several ordinary meanings already carry grammatical content. For instance [not](results/Guide.md#not_s1) supplies negation.

| Available explanations | Assigned readings only | All readings of ambiguous listed forms |
|---|---:|---:|
| Original analyses | 142 | 246 |
| Revised grammar only | 93 | 110 |
| Revised ordinary definitions only | 98 | 198 |
| Both revisions | 45 | 71 |
| Both, also charging for wholly unresolved definitions | **45** | **71** |

The last row requires a real alternative or an explicit starting entry for any active definition that would otherwise have no prerequisites because every tag was unresolved. All 26 such cases in the first column received alternatives. The second column deliberately requires every reading of a listed spelling when its use is undecided. It selects 52 ordinary and 19 grammar starts. Unlisted forms remain assumptions in both columns. The gap between the two columns measures sensitivity to ambiguity.

[Browse the 45 starts by reach](results/Guide.md#english-starts) · [Coverage by rank](results/coverage.tsv) · [Selected meanings](results/kernel.tsv) · [Full order](results/lessons.tsv.gz) · [Comparisons](results/comparison.json)

Save **Kernel.html** and open it locally in a current browser. It contains the 45-start solution, including all 207,657 meanings and 1,450,781 prerequisite links. The slider contrasts reach with and without open tags on the selected paths. Search by spelling or ID. A dotted word shows an unresolved use. The left panel lists prerequisites, including those of reworded entries, and the right panel shows what follows from the current meaning.

## What we can trust

The [archived classifier](../README.md) assigned a reading to 188,825 of 472,688 occurrences of listed forms. Another 283,863 remained undecided, and 19,013 tags were outside the inventory. These counts refer to stored definitions. Several senses can share one definition.

With the 45 starts, the chosen order has only **1,595 entries, including 399 grammar readings**, with no open tag anywhere on their paths. Searching all permitted alternatives with the same inputs raises this to [1,626 entries, including 424 grammar readings](results/closed.tsv). Requiring all 796 targets without those gaps motivated the separate 157-start test above. It covers a smaller vocabulary under a stronger requirement.

Each minimum applies to its specified vocabulary, eligibility rules and proposed analyses. The English explanations are teaching aids. Their listed prerequisites describe the proposed decomposition. A learner still needs a way to interpret the symbols, bind roles, handle context and combine meanings. Grammar tagging can also be wrong or incomplete. Acyclicity by itself cannot establish that the explanations preserve meaning or teach English from scratch.

The [review list](results/review.tsv) ranks early definitions carrying unresolved tags by the number of grammar readings that depend on them in the 45-start solution. The first three are *present moment* (“at this time”, 233 readings), *include* (175) and *period* (150). Counts overlap. Resolving one entry may still leave other gaps on those paths.

## Evidence and reproduction

The [frozen analysis and method](https://github.com/jasonkresch/acyclic-dictionary/commit/03bc2019b319b2531ec0133125c1dbfab8e44e28) preceded the joint run. The builders worked in separate contexts without the prediction register. The shared workspace lacked enforced isolation. Treat these results as exploratory. The strict course, the review list and the short proof checks are supplementary analyses made after the run.

- [Original readings](../senses.tsv) · [New grammar explanations](meanings.tsv) · [Discarded choices and reasons](exclusions.tsv)
- [Ordinary explanations](ordinary.tsv) · [Review of 93 starts](ordinary-review.tsv) · [Review of 31 entries previously linked only to grammar](ordinary-active-review.tsv)
- [Proof for 45](results/matched.json.gz) · [Proof for 71](results/all_readings.json.gz) · [Short proof checker](check_bounds.py) · [Method and full reproduction](METHOD.md)
- [Princeton WordNet credits and license](../results/NOTICE.txt)

The proof for 45 begins with 44 disjoint groups. If only 44 inputs were available, one would have to go to each group and none could go elsewhere. One group contains *enterprise* and *important*. Two further groups each intersect those 44 groups at just one meaning, one at *enterprise*, the other at *important*. Both would have to be chosen. A 45th input is therefore necessary, and the full order shows that 45 suffice.

Run the short checker from this directory with Python 3.11 or newer. To regenerate the course after the full reproduction in [METHOD.md](METHOD.md), run the second command using the same temporary directory.

```sh
python3 check_bounds.py
python3 paths.py "$work/source"
```

[The strict test](strict.py) computes every minimal set of target prerequisites for supporting entries, then calls the frozen solver. [A separate check](strict_guide.py) tests all 157 required groups against the original, uncompressed alternatives and renders the lessons. The ordinary dictionary and the live site remain unchanged.
