#!/usr/bin/env bash
# From a checkout containing both the Atlas and this study.
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1
test "$#" = 1 || { echo 'Pass a fresh directory as the only argument' >&2; exit 2; }
mkdir "$1"
out=$(cd "$1" && pwd -P)
cd "$(dirname "$0")/../.."
k=kernel/reduction
file=Acyclic-Dictionary-Reduction.html
(cd "$k" && sha256sum -c handoff.sha256)
node "$k/extract.cjs" . "$out/in" "$out/graph.json"
(cd "$out/in" && sha256sum -c -) < "$k/neutral.sha256"
for d in kinematics matter systems;do (cd "$k/$d" && python3 test.py);done
python3 "$k/run.py" "$out" "$out/results"
python3 "$k/verify.py" "$out" "$out/results"
python3 "$k/package.py" dictionary/Acyclic-Dictionary-Atlas.html "$out/run.json" "$out/$file"
node "$k/reader-test.cjs" "$out/$file" "$out/order.tsv"
for f in results/kernel-3/*.{tsv,json}; do cmp "$f" "$out/results/$(basename "$f")"; done
cmp "dictionary/$file" "$out/$file"
echo 'Study III replay passed, including the offline reader and the complete order.'
