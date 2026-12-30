# A single reading for each sense

[Current dictionary](../../dictionary/Acyclic-Dictionary-Shared.html) · [Coverage](coverage.tsv) · [Audit](audit.json) · [Code and checks](../../reader/) · [Checksums](SHA256SUMS)

The reader presents one graph of 206,941 WordNet labels and 1,139,140 word links. There are 598 supplied English senses, 52 entries with formulas and no word inputs, and 31 entries with only grammar tags. Among the English starts ranked by reach, the first 300 plus the 83 other terminals make 201,073 labels available, including those supplied.

## Contextual audit

The [full report](../links/) covers screening by depth, early contextual review, rule-based changes, a comparison of downstream counts and unresolved lookups. In `addition_s2` select *act*, *of* and *to* to try a word link followed by two grammar forms. [The previous reader](https://github.com/jasonkresch/acyclic-dictionary/tree/9ce8482e7015e6d4e39d431b49695c716597ecbc/results/reader/) records the focused review below.

## What did *sense* refer to?

The lookup at the end of `have_s2` pointed to awareness. The archived annotation was inferred. The new target, `sense_s2`, is a meaning or interpretation. The project review tracked **268 entries** with a standalone target for *sense* or an inflection. These covered 269 linked occurrences. Compounds such as *common sense* and *sense of touch* have their own labels and were outside this review.

The [decision table](../../reader/sense-review.tsv) changes 193 definitions with active inputs and five optional lookups. Seventy retain their original readings, including three marked uncertain. Synonyms can share text, so these counts describe sense labels. This sample was selected because a reader found an error. Its correction rate cannot estimate the error rate for the whole dictionary.

[Three definitions](../../reader/resolve.json) use more direct language to avoid circular paths. Sight and hearing appear only in an example. `sense_s3` is the capacity to perceive the world through sensation, `sense_s4` is practical judgment, and `sense_s5` concerns a natural ability. The opening *have* in `have_s2` repeats the headword and no longer opens a different sense.

A [list of 605 reviewed locations](../../reader/perfect.tsv) identifies perfect auxiliaries by a witness label, exact text and character offset. Across shared glosses this tags 989 occurrences in 979 entries as grammar and removes 869 lexical edges. In *having a low … temperature … or having been made cold*, the first *having* keeps its lookup and the second receives a grammar tag. Other uses of *have* have not all been adjudicated.

The reader exposes the annotation source. Of 1,175,055 inline target occurrences counted across labels, 348,632 (29.7%) retain an inferred tag. The remaining occurrences include automatic tags and project alignments. None of these counts is an accuracy estimate. In [the audit](audit.json), source codes 0 and 1 denote Princeton manual and automatic tags, 2 inferred, 6 mixed, 9 project alignment, 10 alternate wording, 12 project review, 14 reviewed but uncertain, and 15 automatic context rule. One target can occur several times within a definition. An active edge counts once.

## Downstream selection

See [the ranking methods](../../reader/README.md#inspecting-links-and-choosing-dependents). The four representative direct users of `have_s2` are `good_s5`, `include_s1`, `need_s6` and `high_s9`. The complete list contains 14,150 direct users. For `water_s1` the preview includes ice, blood, rain and acid. The score is an editorial heuristic. It uses the examples within this reader and has not been validated against general English frequency or reader preferences.

## Pairs

Given a collection A of items present and a matching M of disjoint two-element sets, the paired items are the union of pairs in M that are subsets of A. The unpaired items are the complement within A. A narrower reading requires a designated pair whose intersection with A is exactly {x}. For example, an odd sock is the only member present from a particular pair. Matching depends on design, structure or context. Cardinality alone cannot identify the intended partners.

[The revised entries](../../reader/pairs.json) cover two noun readings of *pair*, two adjective groups, and *hosiery* with its synonym. The graph treats the two-member count as a literal. The formulas specify relevant similarity, grouping or matching as contextual inputs. The ordinary English inputs remain active. The broader use of `unpaired_s1` accommodates chromosomes without a homologue in a cell. It extends the narrow remaining-member gloss, while `odd_s5`, `unmatched_s1` and `unmated_s2` retain that restriction. They keep their WordNet IDs.

A sock remains an illustration. It contributes no lexical edge to any of these adjective definitions. `gamete_s1`, `free_radical_s1`, `dorsal_fin_s1`, `pectoral_fin_s1` and `valve_s5` now have no route through the clothing examples tested. There are 73 distinct dependents of `hosiery_s1`. It now has its own prerequisites. Its regional extension is given in a usage note.

## Navigation and data checks

A separate [five-entry repair](../../reader/self.json) addresses glosses with no distinct clickable word because their source annotation referred to the headword itself. Four keep their existing formulas and inputs. `pour_out_s2` now has four earlier prerequisites. None of the 31 labels from the earlier set of replacement definitions returns to a synonym of itself. The graph uses sense labels as vertices. Collapsing synonyms into a single vertex is a different test.

Definitions keep their surface forms. The reader retains source positions when applicable and aligns edited phrases to their declared inputs. An ambiguous span can open a chooser. Optional lookups are separate from lexical requirements, even if they share a printed span, as in `timepiece_s1`. Of the 1,139,140 input links, 1,136,988 can be followed in the text. The rest appear as explicit inputs beside the definition. There are 206,910 definitions with word links or lookups. The other 31 have grammar links.

The graph and coverage checks pass. The DOM fixture exercises the generated links, menus, tree, search and coverage. The Playwright test is included separately. Browser rendering could not be checked in the build environment. Complete semantic fidelity and span alignment remain open. Graph closure does not prove either, or establish a globally minimal vocabulary.

## Scope

The [preceding reader](https://github.com/jasonkresch/acyclic-dictionary/blob/b2241828082939eb789337f41b11a0ba1b847623/results/reader/README.md) remains reproducible. The pair and targeted sense corrections were exploratory. The editor for the sense and auxiliary review received glosses, annotation spans and candidate inputs in a fresh context, without the project predictions. A fresh editor received the lexical inventory and the requested examples in a separate context. Its instructions limited it to the neutral directory in the shared workspace. The editor supplied records and checks separately from packaging and evaluation. These are targeted changes to a [pinned input](../../dictionary/archive/Acyclic-Dictionary-Shared.html). The [earlier study](../kernel-8/) is preserved with its own reader and results.
