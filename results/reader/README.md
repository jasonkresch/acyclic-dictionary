# A single reading for each sense

[Current dictionary](../../dictionary/Acyclic-Dictionary-Shared.html) · [Coverage](coverage.tsv) · [Audit](audit.json) · [Code and checks](../../reader/) · [Checksums](SHA256SUMS)

The reader presents one graph of 206,941 WordNet labels and 1,140,567 word links. There are 598 supplied English senses, 52 entries with formulas and no word inputs, and 31 entries with only grammar tags. Among the English starts ranked by reach, the first 300 plus the 83 other terminals make 200,903 labels available, including those supplied.

## Pairs

Given a collection A of items present and a matching M of disjoint two-element sets, the paired items are the union of pairs in M that are subsets of A. The unpaired items are the complement within A. A narrower reading requires a designated pair whose intersection with A is exactly {x}. For example, an odd sock is the only member present from a particular pair. Matching depends on design, structure or context. Cardinality alone cannot identify the intended partners.

[The revised entries](../../reader/pairs.json) cover two noun readings of *pair*, two adjective groups, and *hosiery* with its synonym. The graph treats the two-member count as a literal. The formulas specify relevant similarity, grouping or matching as contextual inputs. The ordinary English inputs remain active. The broader use of `unpaired_s1` accommodates chromosomes without a homologue in a cell. It extends the narrow remaining-member gloss, while `odd_s5`, `unmatched_s1` and `unmated_s2` retain that restriction. They keep their WordNet IDs.

A sock remains an illustration. It contributes no lexical edge to any of these adjective definitions. `gamete_s1`, `free_radical_s1`, `dorsal_fin_s1`, `pectoral_fin_s1` and `valve_s5` now have no route through the clothing examples tested. There are 73 distinct dependents of `hosiery_s1`. It now has its own prerequisites. Its regional extension is given in a usage note.

## Navigation and data checks

A separate [five-entry repair](../../reader/self.json) addresses glosses with no distinct clickable word because their source annotation referred to the headword itself. Four keep their existing formulas and inputs. `pour_out_s2` now has four earlier prerequisites. None of the 28 edited labels returns to a synonym of itself. The graph uses sense labels as vertices. Collapsing synonyms into a single vertex is a different test.

Definitions keep their surface forms. The reader retains source positions when applicable and aligns edited phrases to their declared inputs. An ambiguous span can open a chooser. Optional lookups are separate from lexical requirements, even if they share a printed span, as in `timepiece_s1`. Of the 1,140,567 input links, 1,138,408 can be followed in the text. The rest appear as explicit inputs beside the definition. There are 206,910 definitions with word links or lookups. The other 31 have grammar links.

The graph and coverage checks pass. The DOM fixture exercises the generated links, menus, tree, search and coverage. The Playwright test is included separately. Browser rendering could not be checked in the build environment. Complete semantic fidelity and span alignment remain open. Graph closure does not prove either, or establish a globally minimal vocabulary.

## Scope

This was an exploratory correction prompted by a specific example and a reader regression. A fresh editor received the lexical inventory and the requested examples in a separate context. Its instructions limited it to the neutral directory in the shared workspace. The editor supplied records and checks separately from packaging and evaluation. These are targeted changes to a [pinned input](../../dictionary/archive/Acyclic-Dictionary-Shared.html). The [earlier study](../kernel-8/) is preserved with its own reader and results.
