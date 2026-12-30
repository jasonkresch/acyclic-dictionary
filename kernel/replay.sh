#!/usr/bin/env bash
# Run from a checkout of the mathematical-kernel branch with a new output path.
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1
test "$#" = 1 || { echo 'Usage: bash kernel/replay.sh NEW_DIRECTORY' >&2; exit 2; }
mkdir "$1"
out=$(cd "$1" && pwd -P)
cd "$(dirname "$0")/.."
english=dictionary/Acyclic-Dictionary-WordNet.html
result="$out/results"
math="$out/Acyclic-Dictionary-Kernel.html"
mkdir "$result"
node --max-old-space-size=4096 kernel/evaluation/extract.cjs "$english" "$out"
python3 kernel/evaluation/prepare.py "$out"
cp -R kernel/construction "$out/"
python3 "$out/construction/build.py" "$out/starts.jsonl" > "$out/rebuilt.json"
(cd "$out/construction" && sha256sum --check "$OLDPWD/kernel/handoff.sha256")
python3 "$out/construction/test_edition.py" "$out/starts.jsonl"
python3 kernel/evaluation/coverage.py "$out" "$out/construction" "$result" kernel/evaluation/audit.json
python3 kernel/evaluation/sample.py "$out/construction/rows.jsonl" "$result/sample.tsv"
python3 kernel/evaluation/catalogue.py "$result"
python3 kernel/evaluation/reading.py "$out/projection.json" "$result/display.json" "$result/reading.json"
node --max-old-space-size=4096 kernel/evaluation/endpoints.cjs "$english" "$result"
python3 kernel/reader/package.py "$english" "$result/display.json" "$math"
node kernel/evaluation/verify.cjs "$english" "$math" "$out/starts.jsonl" "$out/construction/rows.jsonl" "$result" > "$result/verification.json"
for file in "$result"/*.tsv "$result"/{summary.json,reading.json,verification.json,catalogue.md}; do
    cmp "results/kernel-1/$(basename "$file")" "$file"
done
echo 'All reference tables and annotation checks passed.'
if cmp -s dictionary/Acyclic-Dictionary-Kernel.html "$math"; then
    echo 'HTML files match byte for byte.'
else
    echo 'HTML bytes differ. Inspect compression and runtime versions. The English data and decoded annotations passed the comparison.'
fi
