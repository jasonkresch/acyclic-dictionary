# Acyclic Dictionary

[Download the reader](https://github.com/jasonkresch/acyclic-dictionary/raw/refs/heads/mathematical-kernel/dictionary/Acyclic-Dictionary-Shared.html) and open the file in a recent browser. Everything needed for reading is included in the HTML. Use the menu beside the headword to switch senses. The top search accepts a spelling, a sense label or many common inflected forms.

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

This is a packaging and evaluation project. The input is the [archived reader](../dictionary/archive/Acyclic-Dictionary-Shared.html), verified by SHA-256 before executing its export routines. The embedded datasets in that file are used at build time only. `extract.cjs` selects one reading. `pack.cjs` applies the accepted records and recomputes graph order, reach and coverage. `build.py` reuses the archived fonts, credits, tree and subject guides, and assembles them with the current reader code. The archived source spans in the build script are pinned to the verified input bytes.

The [sense-link review](../results/links/) uses the exact [prior distribution](https://github.com/jasonkresch/acyclic-dictionary/tree/9ce8482e7015e6d4e39d431b49695c716597ecbc/dictionary/) as a second input. `snapshot.cjs` verifies its hash before reading the displayed glosses, tags and graph. `screen.py` records possible competing readings without modifying the graph. `plan.py` projects occurrence decisions onto the prior edges. Its optional first pass records paths blocked before the last nine rewrites. `impact.py` compares downstream use, counts changed input sets and recomputes depths.

Run from the repository root with the prior commit in local history. The reference build used Node 24.24 and Python 3.12. The packer invokes `python3` for exact downstream reach. Compression can vary with the Node and zlib versions.

```sh
D=dictionary/Acyclic-Dictionary-Shared.html
A=dictionary/archive/Acyclic-Dictionary-Shared.html
W=work/current
node --max-old-space-size=4700 reader/extract.cjs "$A" "$W"
git show 9ce8482e7015e6d4e39d431b49695c716597ecbc:dictionary/Acyclic-Dictionary-Shared.html > "$W/pre.html"
node --max-old-space-size=4700 reader/snapshot.cjs "$W/pre.html" "$W"
python3 -B reader/screen.py "$W" "$W/review"
python3 -B reader/plan.py "$W" "$W/before" --before-repairs
cmp "$W/before/cycles.tsv" results/links/before-repairs.tsv
python3 -B reader/plan.py "$W" "$W/review"
node --max-old-space-size=4700 reader/pack.cjs "$W"
python3 -B reader/impact.py "$W" "$W/review"
for f in "$W"/review/*; do cmp "$f" "results/links/${f##*/}"; done
python3 reader/build.py "$A" "$W" "$W/$D"
node --max-old-space-size=4700 reader/test.cjs "$W/$D" "$W"
python3 reader/verify.py "$W" "$W/results"
cmp "$W/$D" "$D"
cmp "$W/dictionary/Acyclic-Dictionary-Shared-Coverage.html" dictionary/Acyclic-Dictionary-Shared-Coverage.html
cmp "$W/results/coverage.tsv" results/reader/coverage.tsv
cmp "$W/audit.json" results/reader/audit.json
sha256sum -c results/reader/SHA256SUMS
```

`test.cjs` runs the bundled script using a small DOM fixture. It invokes the handlers emitted by the reader and checks text, links, ordering, sense choices, auxiliary pages and coverage. `verify.py` reconstructs the graph from the edit records, compares every input and direct reuse count with the packed data, counts every terminal's downstream users again by traversal, derives the dictionary incrementally and checks the pair relations on a four-item universe. For a separate desktop and mobile layout check with Playwright and Chromium installed, use `node reader/browser.cjs dictionary/Acyclic-Dictionary-Shared.html`. Set `CHROME_BIN` to use a local Chromium executable.

See the [evaluation record](../results/reader/) for limitations and [source credits](../dictionary/SOURCES.md) for Princeton WordNet 3.0 and the Princeton WordNet Gloss Corpus.
