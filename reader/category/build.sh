#!/bin/sh
# Invoke from the project root, with the two frozen HTML files already in work/.
set -eu
export LC_ALL=C
node --max-old-space-size=5500 reader/snapshot.cjs work/source.html work --category
python3 reader/category/export.py work
(
  cd work
  python3 ../reader/category/solve.py
  python3 ../reader/category/solve.py ../reader/category/*.jsonl
)
python3 reader/category/stage.py work
node --max-old-space-size=5500 reader/pack.cjs work --audited
python3 reader/category/evaluate.py work results/category
python3 reader/category/render.py work dictionary
node --max-old-space-size=5500 reader/test.cjs dictionary/Acyclic-Dictionary-Shared.html work
node reader/check-coverage.cjs
