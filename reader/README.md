# Acyclic Dictionary

[Download the reader](https://github.com/jasonkresch/acyclic-dictionary/raw/refs/heads/mathematical-kernel/dictionary/Acyclic-Dictionary-Shared.html) and open the file in a recent browser. Everything needed for reading is included in the HTML. Use the menu beside the headword to switch senses. The top search accepts a spelling, a sense label or many common inflected forms.

## Mathematical audit

[Search the 500 English starts](https://jasonkresch.github.io/acyclic-dictionary/dictionary/Acyclic-Dictionary-Shared.html#view-audit) by spelling, symbol, domain or assessment. [Grammar forms](https://jasonkresch.github.io/acyclic-dictionary/dictionary/Acyclic-Dictionary-Shared.html#view-audit-grammar) covers all 2,495 tagged forms. [Grammar-only inputs](https://jasonkresch.github.io/acyclic-dictionary/dictionary/Acyclic-Dictionary-Shared.html#view-audit-inputs) lets you measure coverage with a different selection of the 31 sense inputs. The comparison leaves the dictionary unchanged. See the [results and limits](../results/formal-audit/).

## Mathematical notation

Try [not](https://jasonkresch.github.io/acyclic-dictionary/dictionary/Acyclic-Dictionary-Shared.html#not_s1), [one](https://jasonkresch.github.io/acyclic-dictionary/dictionary/Acyclic-Dictionary-Shared.html#one_s1), and [whole](https://jasonkresch.github.io/acyclic-dictionary/dictionary/Acyclic-Dictionary-Shared.html#whole_s2). A dotted link on *one* in *whole* opens the sense for parts considered as a single entity. Select **1 · the number** for the arithmetic sense. The kernel lists supplementary readings separately because they leave the dependency graph unchanged.

## Definitions and examples

Try [hops](https://jasonkresch.github.io/acyclic-dictionary/dictionary/Acyclic-Dictionary-Shared.html#hops_s1), [cement](https://jasonkresch.github.io/acyclic-dictionary/dictionary/Acyclic-Dictionary-Shared.html#cement_s2) and [aquatic mammal](https://jasonkresch.github.io/acyclic-dictionary/dictionary/Acyclic-Dictionary-Shared.html#aquatic_mammal_s1). The indented **Example** and **Context** sections are optional. Follow a dotted link there to see a related sense. Even if a term occurs in both fields, only a required use within the definition can add it to the tree. **Inspect sense links** reports each role separately. See the [edit table](../results/examples/changes.tsv) and [coverage](../results/examples/coverage.tsv).

## What the reader follows

- The graph and the text share one set of word inputs. Select *living* under **organism** to visit `alive_s1`. Its two inputs are `have_s2` and `life_s4`. Use **Labeled** to see sense identifiers alongside the prose.
- Underlines mark the words that can be opened. A blue dotted underline is a lookup only. A brown dotted underline opens a grammar annotation. A starting sense can have a readable, clickable gloss even though it has no active word prerequisites. Examples do not create edges.
- In `addition_s2` try the brown dotted *of* and *to*. In a multiword term the whole phrase can have one link. A grammar link opens examples and an explanation of that form.
- The tree shows up to four neighbors per side. Click a node to center it, **+** to grow a branch in place or either heading for the full list. The **Dependents** menu changes the order in the tree and the lists. A direct user's gloss highlights the selected sense wherever it has a matching word span. Drag to pan, use the level controls to expand, or select **Fit** to see all open branches.
- ◆ marks a supplied word sense. ∑ indicates notation somewhere on the path. The **Kernel**, **Grammar** and **Particles** pages are guides, with links to their users. Notation and assumptions appear beside the English definition. A formula can specify a structure while relying on contextual information about the world.
- **Coverage** ranks starting senses by the number of other senses using them directly or indirectly. It recomputes availability only after all requirements have been met. Select a label to inspect it. [The smaller table](https://github.com/jasonkresch/acyclic-dictionary/raw/refs/heads/mathematical-kernel/dictionary/Acyclic-Dictionary-Shared-Coverage.html) uses the same data.

## Inspecting links and choosing dependents

In `have_s2` select *sense* to reach `sense_s2`. The link is an optional lookup because `have_s2` is a supplied starting sense. In `hold_s13` the same correction changes the graph. Select **Inspect sense links** to see the target, its gloss, whether it is required and the origin of its annotation. Hovering a single linked word also shows the origin. The label refers to that occurrence, not the complete entry. Inferred choices can be wrong.

The tree takes up to four direct users with different spellings and WordNet synonym groups. It skips repetitions of the parent when alternatives exist. A nonempty branch with only repetitions keeps one user. All labels remain searchable in the full lists.

- **Representative** combines three signals. For each candidate, let `U` count different WordNet synonym groups using that exact sense directly, `E` count distinct examples containing its spelling, and `K` count its direct word prerequisites. The score is `ln(2+U) × ln(3+E) / √(2+K)`. Multiply by 1.5 for a direct user whose first active in-text target is the selected sense. This last adjustment applies only in the direct list and the tree. It favors definitions such as *include*, “have as a part.” The weights are editorial choices.
- **Most reused** sorts by `U`. **Widest reach** counts every distinct downstream label, direct and indirect, once. The numbers can differ greatly for a word used by just one major branch.
- **Example frequency** sorts by `E`. The input is the 32,533 distinct nonempty examples in this edition after lowercasing and trimming. Exact spellings, including token sequences, count at most once per example. The sample combines meanings and can miss inflected forms. Treat it as a guide to familiarity within this dictionary. **A–Z** sorts by spelling and sense number.
- Remaining ties use direct reuse, example frequency, downstream reach and spelling. These choices leave the prerequisites, starting senses and coverage untouched.

## Rebuilding

Follow the [audit instructions](audit/README.md) to reproduce the current reader. The [notation instructions](https://github.com/jasonkresch/acyclic-dictionary/tree/1027fc28cd87bcb8544777a43c78771ca275d42a/reader/notation) reproduce the input to this audit. The [example separation instructions](https://github.com/jasonkresch/acyclic-dictionary/tree/94696e6a0f8de3f089d1cac54660490c46d4bfe2/reader/examples) reproduce its input. The [earlier instructions](https://github.com/jasonkresch/acyclic-dictionary/tree/86ae5304997101db21f63515e52ef48cbf227fe8/reader) reproduce the input at that revision.

See the [evaluation record](../results/examples/) for limitations and [source credits](../dictionary/SOURCES.md) for Princeton WordNet 3.0 and the Princeton WordNet Gloss Corpus.
