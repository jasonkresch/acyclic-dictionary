#!/bin/bash
# Run in a freshly extracted project. The approved inputs use their original filenames.
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1
export PYTHONHASHSEED=0
export OPENBLAS_NUM_THREADS=1
export LC_ALL=C.UTF-8
src="$(cd "$(dirname "$0")" && pwd)"
inputs="$(realpath "$1")"
out="$(realpath -m "$2")"
cache="$(realpath -m "$3")"
mkdir "$out" "$cache"
(cd "$inputs" && sha256sum --check "$src/inputs.sha256")
cp -r "$src/src" "$src/BRIEF.md" "$src/README.md" "$src/ATTEMPTS.md" "$src/NOTICE.md" "$src/rebuild.sh" "$out/"
cp "$inputs/WordNet-3.0.tar.gz" "$out/"
python -B "$src/src/extract.py" "$inputs" "$cache" "$out"
python -B "$src/src/readings.py" "$cache"
python -B "$src/src/revise.py" "$cache"
python -B "$src/src/emit.py" "$cache" "$out"
python -B "$src/src/verify.py" "$cache" "$out" >"$out/verification.json"
python -B "$src/src/check_readings.py" "$cache" "$out" >"$out/reading_check.json"
(cd "$out" && find . -type f ! -name MANIFEST.sha256 -print0 | sort -z | xargs -0 sha256sum >MANIFEST.sha256)
