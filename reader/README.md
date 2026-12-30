# Acyclic Dictionary

[Download the reader](https://github.com/jasonkresch/acyclic-dictionary/raw/refs/heads/mathematical-kernel/dictionary/Acyclic-Dictionary-Shared.html) and open the file in a recent browser. Everything needed for reading is included in the HTML. Use the menu beside the headword to switch senses. The top search accepts a spelling, a sense label or many common inflected forms.

## What the reader follows

- The graph and the text share one set of word inputs. Select *living* under **organism** to visit `alive_s1`. Its two inputs are `have_s2` and `life_s4`. Use **Labeled** to see sense identifiers alongside the prose.
- Underlines mark the words that can be opened. A blue dotted underline is a lookup only. A brown dotted underline opens a grammar annotation. A starting sense can have a readable, clickable gloss even though it has no active word prerequisites. Examples do not create edges.
- The tree shows up to four neighbors per side. Click a node to center it, **+** to grow a branch in place or either heading for the full list. Dependents with more direct prerequisites come first. Drag to pan, use the level controls to expand, or select **Fit** to see all open branches.
- ◆ marks a supplied word sense. ∑ indicates notation somewhere on the path. The **Kernel**, **Grammar** and **Particles** pages are guides, with links to their users. Notation and assumptions appear beside the English definition. A formula can specify a structure while relying on contextual information about the world.
- **Coverage** ranks starting senses by the number of other senses using them directly or indirectly. It recomputes availability only after all requirements have been met. Select a label to inspect it. [The smaller table](https://github.com/jasonkresch/acyclic-dictionary/raw/refs/heads/mathematical-kernel/dictionary/Acyclic-Dictionary-Shared-Coverage.html) uses the same data.

## Rebuilding

This is a packaging and evaluation project. The input is the [archived reader](../dictionary/archive/Acyclic-Dictionary-Shared.html), verified by SHA-256 before executing its export routines. The embedded datasets in that file are used at build time only. `extract.cjs` selects one reading. `pack.cjs` applies the accepted records and recomputes graph order, reach and coverage. `build.py` reuses the archived fonts, credits, tree and subject guides, and assembles them with the current reader code. The archived source spans in the build script are pinned to the verified input bytes.

Run from the repository root. The reference build used Node 24.24 and Python 3.12. Compression can vary with the Node and zlib versions.

```sh
D=dictionary/Acyclic-Dictionary-Shared.html
A=dictionary/archive/Acyclic-Dictionary-Shared.html
W=work/current
node --max-old-space-size=4700 reader/extract.cjs "$A" "$W"
node --max-old-space-size=4700 reader/pack.cjs "$W"
python3 reader/build.py "$A" "$W" "$W/$D"
node --max-old-space-size=4700 reader/test.cjs "$W/$D" "$W"
python3 reader/verify.py "$W" "$W/results"
cmp "$W/results/coverage.tsv" results/reader/coverage.tsv
cmp "$W/audit.json" results/reader/audit.json
sha256sum -c results/reader/SHA256SUMS
```

`test.cjs` runs the bundled script using a small DOM fixture. It invokes the handlers emitted by the reader and checks text, links, ordering, sense choices, auxiliary pages and coverage. `verify.py` counts every terminal's downstream users again by traversal, derives the dictionary incrementally and checks the pair relations on a four-item universe. For a separate desktop and mobile layout check with Playwright and Chromium installed, use `node reader/browser.cjs dictionary/Acyclic-Dictionary-Shared.html`. Set `CHROME_BIN` to use a local Chromium executable.

See the [evaluation record](../results/reader/) for limitations and [source credits](../dictionary/SOURCES.md) for Princeton WordNet 3.0 and the Princeton WordNet Gloss Corpus.
