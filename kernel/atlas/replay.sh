#!/usr/bin/env bash
# Rebuild in a new directory outside the checkout.
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1
test "$#" = 1 || { echo 'Usage: bash kernel/atlas/replay.sh NEW_DIRECTORY' >&2; exit 2; }
mkdir "$1"
out=$(cd "$1" && pwd -P)
cd "$(dirname "$0")/../.."
k=kernel/atlas
base=dictionary/Acyclic-Dictionary-WordNet.html
first=dictionary/Acyclic-Dictionary-Kernel.html
html=Acyclic-Dictionary-Atlas.html
(cd "$k" && sha256sum -c handoff.sha256)
node "$k/input.cjs" "$base" "$out/all.jsonl"
node "$k/paths.cjs" "$base" "$out/paths.json"
for source in structure spatial quantity molecules particles; do
  python3 "$k/$source/build.py" "$out/all.jsonl" "$out/$source.jsonl"
  python3 "$k/$source/test_build.py" "$out/all.jsonl"
done
python3 "$k/spatial/build.py" --supplement "$out/supplement.jsonl"
cmp "$k/spatial/supplement.jsonl" "$out/supplement.jsonl"
python3 "$k/score.py" "$out" "$out/results" results/kernel-1/senses.tsv
node --max-old-space-size=4096 "$k/check.cjs" "$base" "$out" "$out/results"
python3 "$k/package.py" "$first" "$out/verified.json" "$out/$html"
node "$k/prose.cjs" "$out/$html" "$out/results"
node "$k/reader-test.cjs" "$out/$html" "$out/reading-order.tsv"
for f in results/kernel-2/*.{tsv,json};do cmp "$f" "$out/results/$(basename "$f")";done
cmp "dictionary/$html" "$out/$html"
echo 'The regenerated tables, graph checks and standalone HTML match the archived versions.'
