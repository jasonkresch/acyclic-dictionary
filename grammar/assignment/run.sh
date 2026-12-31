#!/bin/sh
set -eu
cd "$(dirname "$0")"
work=${1:-$(mktemp -d)}
export PYTHONDONTWRITEBYTECODE=1 PYTHONHASHSEED=0
mkdir -p "$work" results
echo "Temporary directory $work"
sha256sum -c INPUTS.sha256
python3 ../kernel/prepare.py "$work/source"
python3 assign.py "$work/source" "$work/first"
python3 score.py "$work/source" "$work/first" "$work/sample"
cp "$work/first/agreement.tsv" "$work/first/sample.tsv" results/
python3 assign.py "$work/source" results edits.tsv
for condition in cues proposed
do
  python3 measure.py "$work/source" results "$work/graph" "$condition"
done
python3 course.py "$work/source" results
python3 explore.py "$work/source" results
node test.cjs
