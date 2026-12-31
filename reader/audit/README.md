# Reproducing the mathematical audit

This is an evaluation of [one pinned reader](https://github.com/jasonkresch/acyclic-dictionary/tree/1027fc28cd87bcb8544777a43c78771ca275d42a). [Results and interpretation](../../results/formal-audit/) include the three inventories and coverage test. The offline reader exposes the same tables via the kernel and grammar pages. A review panel on each audited entry identifies the assumptions. Its formula has no effect on ordering, the definition tree or coverage.

## Review records

Inputs to these scripts are the unmodified reader and four review files. The judgments are the data of this editorial exercise. Rebuilding uses those records as submitted. It does not ask a model to reproduce them from scratch.

- [senses.tsv](senses.tsv) combines two disjoint batches. Reviewers received label, part of speech, English gloss and the nine allowed modules. The 500 starts in published order and 31 grammar-only entries in reader order were shuffled together with Python seed 20261230 and split into alternating rows. The task was to characterize full, externally anchored, partial and unavailable readings of each entire gloss, while avoiding circular predicates. Where possible, reviewers supplied a formula and its interpretation.
- [checks.tsv](checks.tsv) contains a fresh screen of 89 labels using the same input fields. Selection included all initial full candidates, all repeated glosses and grammar-only inputs, the logic, number and order domains and a small number of additional contrasts. A full candidate requires both reviews to accept the complete reading. A disagreement on that question receives a separate flag. Other grades follow the first review. This targeted check cannot estimate agreement for the entire inventory.
- [forms.tsv](forms.tsv) covers 980 tagged forms outside the mechanical parser. Examples came from the first four distinct glosses available per form in the reader's traversal, giving 1,736 windows before any duplicate snippets were collapsed. The reviewer saw each bracketed occurrence with up to 58 characters before and 53 after it, plus the form ID, variants and modules. Rows were assigned cyclically to three batches. A proposed formula may model a phrase involving the tag. The attached reason specifies what it assumes.
- [literals.py](literals.py) checks the other 1,515 forms mechanically. The parser supports signed integers, grouping separators, decimals, percentages, fractions, powers and selected ordinals. It checks arithmetic with exact rational values. Its classifications distinguish 1,494 simple numeral readings, 15 ordinal forms, four paired measurements or proportions and two referential exceptions. The displayed value of a numeral never establishes its referent. Unmatched tokens are included in the editorial batches.
- [scope.tsv](scope.tsv) contains a separate screen of the 100 most frequent forms. The review asked whether the bracketed word itself contributed one mathematical operation throughout the sample. [contexts.py](contexts.py) samples 12 distinct gloss texts for each form using reservoir sampling with seed 401 and the first occurrence per text. The sample uses up to 39 characters on each side. The regenerated JSONL has SHA-256 `5330152b155699bf192da5d6546a5dd4a71fdcf0dc31668952e0eb26bd6f9354`.

Contexts were separated procedurally. Reviewers had no inherited conversation or research materials in their task inputs. They worked in the same underlying environment, and some handled more than one batch. The results are exploratory judgments. The original study record is unchanged.

## Graph calculation

[scan.cjs](scan.cjs) verifies the source file and reads the graph through the offline reader. It checks the original case of every recorded grammar tag. [impact.py](impact.py) propagates sets of required English and grammar-only inputs through the acyclic graph. A sense becomes available at the largest rank among its required English starts, provided no grammar-only requirement was withheld. The same 52 model entries are always supplied.

[validate.py](validate.py) independently propagates availability thresholds through all 206,941 labels under each of the 38 scenarios. The two calculations must agree at all 19,038 points. It also tests small finite examples of the proposed mathematical relations. The tests in [the reader](../test.cjs) compare the embedded dataset to the input byte for byte, check the audit for every sense and form and exercise the controls, examples and earlier supplementary readings.

## Run from the repository root

Use Python 3.12 and Node 24 with the standard libraries. Gzip output may differ across compression libraries. Run with assertions enabled.

```sh
set -e
W=work/audit
D=dictionary/Acyclic-Dictionary-Shared.html
A=reader/audit
mkdir -p "$W/results"
git show "1027fc28cd87bcb8544777a43c78771ca275d42a:$D" > "$W/source.html"
cp "$W/source.html" "$W/prior.html"
cp results/examples/audit.json "$W/audit.json"
node --max-old-space-size=4700 "$A/scan.cjs" "$W/source.html" "$W"
python3 -B "$A/contexts.py" "$W"
sha256sum "$W/sample.jsonl"
python3 -B "$A/impact.py" "$W"
python3 -B "$A/compile.py" "$W" "$W/results"
python3 -B "$A/validate.py" "$W" "$W/results"
python3 -B "$A/render.py" "$W" "$W/audited.html"
node --max-old-space-size=4700 reader/test.cjs "$W/audited.html" "$W"
for f in "$W"/results/*; do cmp "$f" "results/formal-audit/$(basename "$f")"; done
cmp "$W/audited.html" "$D"
```

The [UI](view.js) and [styles](view.css) are embedded with compressed review data by [render.py](render.py). URLs remain compatible with all previous sense labels.
