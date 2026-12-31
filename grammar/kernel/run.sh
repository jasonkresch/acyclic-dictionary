#!/bin/sh
set -eu
cd "$(dirname "$0")"
work=${1:-$(mktemp -d)}
mkdir -p "$work"
export PYTHONDONTWRITEBYTECODE=1 PYTHONHASHSEED=0
echo "Working directory $work"
python3 prepare.py "$work/source"
python3 combined.py "$work/source" "$work/run" --variants baseline grammar ordinary both guarded
python3 audit.py "$work/source" "$work/run"
python3 publish.py "$work/source" "$work/run"
node test.cjs
