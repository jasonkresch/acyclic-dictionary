# Paths reader

An offline companion to [Study III](../../results/kernel-3/). This directory contains display and audit code. Construction, preregistration and the lexical graphs remain frozen.

## Reproduce

From the repository root, with Python 3.10+ and Node 22+ (tested with Node 24), run

```sh
python3 kernel/paths/package.py
node kernel/paths/reader-test.cjs dictionary/Acyclic-Dictionary-Paths.html results/kernel-4/math-paths.tsv
sha256sum -c results/kernel-4/SHA256SUMS
```

To regenerate the audit table separately, use

```sh
node kernel/paths/reader-test.cjs dictionary/Acyclic-Dictionary-Paths.html --export-audit > /tmp/math-paths.tsv
diff -u results/kernel-4/math-paths.tsv /tmp/math-paths.tsv
```

The packager checks the Study III input digest, injects the new reader into the earlier single-file edition and compares all four encoded data blocks. No network or WordNet installation is needed. The study tabs keep their own graphs and totals. Browser fragments include `#pressure_s1`, `#english-pressure_s1`, `#view-math`, `#view-part-logic`, `#view-nand` and `#view-experience`.

## What is computed

- `paths.js` builds reverse edges from each `rDeps` list in the full published model. It uses the original English reverse index in English mode. A named kernel node collects active formulas. Each module is a filter on explicit Atlas tags. Neither the kernel nor any example is assigned a WordNet ID.
- Each sense inherits a set of four possible properties from its inputs. The properties record mathematical notation, outside assumptions, ordinary starts and unlinked entries. A formula adds mathematics and its local outside assumptions. A sense with only the mathematics flag passes the all-path test. Unresolved meanings that were never represented as edges can escape this test.
- Distances to the kernel and to `sensation_s1` use the minimum predecessor distance plus one in published order. A direct formula sits one displayed step from the kernel. Ties follow input order. The sensation count excludes the source itself.
- `view.js` ranks dependents by descending direct lexical degree and then sense ID. Repeated senses can appear on separate branches. Lists of reachable senses deduplicate by ID. The tree previews four neighbors on each side per node and bounds deep expansion. Select any entry to continue from it.
- `examples.js` contains the notation key, working gate evaluator and a separate illustration of measurement. Its named nodes cannot feed into the scored graph.

The Node test uses plain DOM doubles. It checks all stored links in both directions, sorted lists, endpoint counts, diagram coordinates at four canvas widths, sense navigation, source inflections, all eight full-adder input combinations, the exported table and the archived study tabs. It compares reverse reach to forward propagation and cross-checks the all-path count using inherited assumption lists. It does not assess semantic equivalence. The [report](../../results/kernel-4/) describes the separate browser check.
