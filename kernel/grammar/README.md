# Rebuild the grammar and physics reader

This directory supplies an exploratory reader and audit of existing data. The input is the [Paths edition](../../dictionary/Acyclic-Dictionary-Paths.html) from commit `d9266c5a3b8b42a5ad8fd1b0fa266b255a6f20b0`. The [report](../../results/kernel-5/) explains the units and limitations.

Run these commands from the repository root with Python 3.10+ and Node 22+ (tested with Node 24). No additional packages, network requests or source corpus downloads are required.

```sh
python3 kernel/grammar/package.py
node kernel/grammar/reader-test.cjs dictionary/Acyclic-Dictionary-Structure.html results/kernel-5
sha256sum -c results/kernel-5/SHA256SUMS
```

To regenerate the tabular results in a fresh directory, run

```sh
mkdir -p /tmp/grammar-check
node kernel/grammar/reader-test.cjs dictionary/Acyclic-Dictionary-Structure.html /tmp/grammar-check --export
for table in /tmp/grammar-check/*.tsv
do
  diff -u "results/kernel-5/$(basename "$table")" "$table"
done
```

## Implementation

- `package.py` checks the SHA-256 of the complete input. It injects display code, then compares all four embedded data blocks with the originals. The original lexical input lists, English definitions, study scores and orders are unchanged.
- `grammar.js` reads every span with method 3 in the reader’s referenced gloss records. It groups the original text by lowercase spelling, preserving the observed case variants. Its role index is a spelling-based suggestion. Some entries have a specific symbolic reading, and sequences of decimal digits receive a separate literal rule. The table also includes forms with no proposed reading.
- `directory.js` supplies the searchable concordance, highlighted examples, status switches, the finite quantifier demonstration and the review of the 31 entries entirely composed of grammar spans. Form pages act as filters on the Grammar category, like the module filters on the mathematical kernel. The model uses a gloss when it has no active formula and either the sense is a nonstarter or its links were restored. The English layer uses all nonstarter glosses. Inactive glosses are available as references.
- `particles.js` keys each note by an explicitly selected WordNet synset. The tree links its member senses to a supplementary category in model view. Notes add no earlier lexical edges. The two-observer experiment uses the one-dimensional Lorentz transformation with natural units and displays three decimals.
- `reader-test.cjs` adapts the archived Paths harness. It reruns its graph, navigation and arithmetic checks, separately recounts the source spans, tests both directions of category membership, verifies propagated reach with a traversal in the reverse direction, checks every observer setting and reproduces the audit tables. Its DOM doubles do not evaluate visual layout.

Useful fragments include `#electron_s1`, `#view-fields`, `#view-grammar`, `#view-grammar-en`, `#lack_s2` and `#144_s1`. Form numbers identify filters in this edition alone. They carry no permanent sense identity.

The TSVs are UTF-8. Import spelling columns as text to preserve strings such as `+2/3`, `-OH` and `007`. Equation cells in `field-notes.tsv` retain HTML subscripts and superscripts for reuse by a reader.
