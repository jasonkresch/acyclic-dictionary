# Separating definitions from examples

The input is the audited single-file dictionary at commit `86ae5304997101db21f63515e52ef48cbf227fe8`. Its dedicated quotation field already contributes no edges. The new fields contain examples and contextual notes separated from explanatory prose. The [report](../../results/examples/) distinguishes cuts from newly linked definitions.

## Files

- [Candidate rules](split.py) and [screening notes](notes.md) describe the first pass. The [hold list](holds.json) excludes weak or ambiguous results. A cut is a half-open slice of the original gloss. Its exact wording appears in the evidence column of the change table.
- [Editorial records](edits.json) give the core, its ordered surface forms and sense targets, any optional text with selective links, and the rationale. The [deferred list](deferred.tsv) explains which of the earlier 53 candidates with no recorded return were left supplied.
- [Evaluation](edition.py) applies those records. A target in the original input set disappears during an automatic split only when it has at least one linked occurrence and every occurrence lies inside the cut. An unaligned input stays in place. Model readings and the remaining supplied entries are preserved. A direct return to the edited entry's own synonym group invalidates an editorial record. The full graph must sort.
- [Packing](../pack.cjs) recalculates the prerequisite order, longest paths, direct and transitive usage, and both coverage curves. The familiarity score still uses exactly the same usage quotations. Illustrations reside outside the input list. [Rendering](render.py) assembles the offline reader and companion table from the same packed data.
- [Audit](audit.py) checks the cuts against the original occurrences and tests both plant labels. The independent [verifier](../verify.py) reconstructs dependencies, checks the packed examples and old quotations, traverses downstream users and derives every coverage prefix again. The [reader test](../test.cjs) exercises generated HTML and click handlers.

## Reproduce this edition

Use Node 24 and Python 3.12 or later from the repository root with the previous release in local history. A packaging run consumes no remote data and does not rerun editorial judgment. The source files are checked by SHA-256. Compressed bytes can vary with zlib versions.

```sh
set -e
BASE=86ae5304997101db21f63515e52ef48cbf227fe8
W=work/examples
mkdir -p "$W/dictionary" "$W/results"
D=Acyclic-Dictionary-Shared
git show "$BASE:dictionary/$D.html" > "$W/prior.html"
git show "$BASE:dictionary/$D-Coverage.html" > "$W/prior-table.html"
node --max-old-space-size=4700 reader/snapshot.cjs "$W/prior.html" "$W" --audited
cp "$W/live.jsonl" "$W/input.jsonl"
python3 -B reader/examples/test_partition.py
python3 -B reader/examples/split.py "$W/input.jsonl" "$W/splits.json"
python3 -B reader/examples/edition.py "$W" "$W/results"
node --max-old-space-size=4700 reader/pack.cjs "$W" --audited
python3 -B reader/examples/render.py "$W" "$W/dictionary"
python3 -B reader/examples/audit.py "$W" "$W/results"
python3 -B reader/verify.py "$W" "$W/results" --audited
node --max-old-space-size=4700 reader/test.cjs "$W/dictionary/$D.html" "$W"
for file in "$W"/dictionary/*; do cmp "$file" "dictionary/${file##*/}"; done
for file in "$W"/results/*; do cmp "$file" "results/examples/${file##*/}"; done
cmp "$W/audit.json" results/examples/audit.json
sha256sum -c results/examples/SHA256SUMS
```

With Playwright and Chromium installed, run `node reader/browser.cjs "$W/dictionary/$D.html"` for additional desktop and mobile checks.
