#!/bin/sh
set -eu
cd "$(dirname "$0")"
scratch=${1:-$(mktemp -d)}
mkdir -p "$scratch"
printf 'Detailed outputs in %s\n' "$scratch"
export PYTHONDONTWRITEBYTECODE=1 PYTHONHASHSEED=0
python3 solve.py
node --max-old-space-size=4096 extract.cjs ../dictionary/Acyclic-Dictionary-Shared.html "$scratch"
python3 evaluate.py "$scratch" results
python3 sample.py "$scratch"
python3 render.py "$scratch" results
