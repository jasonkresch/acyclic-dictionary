#!/bin/bash
# Run only with fresh output and cache paths.
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1 PYTHONHASHSEED=0 OPENBLAS_NUM_THREADS=1 LC_ALL=C.UTF-8
here="$(cd "$(dirname "$0")" && pwd)"
inputs="$(realpath "$1")"
out="$(realpath -m "$2")"
cache="$(realpath -m "$3")"
mkdir "$out" "$cache" "$out/baseline" "$out/revised" "$out/experiments"
(cd "$inputs" && sha256sum --check "$here/inputs.sha256")
cp -r "$here"/{src,BRIEF.md,README.md,NOTICE.md,ATTEMPTS.md,rebuild.sh,cache.sha256,PILOT-METHOD.md} "$out/"
cp "$inputs/WordNet-3.0.tar.gz" "$out/"
python -B "$here/src/extract.py" "$inputs" "$cache" "$out"
python -B "$here/src/readings.py" "$cache"
python -B "$here/src/revise.py" "$cache"
(cd "$cache" && sha256sum --check "$here/cache.sha256")
python -B "$here/src/emit.py" "$cache" "$out/baseline" | tee "$out/baseline/run.log"
python -B "$here/src/verify.py" "$cache" "$out/baseline" >"$out/baseline/verification.json"
python -B "$here/src/prepare.py" "$cache" "$out/experiments" >"$out/experiments/repairs.log"
python -B "$here/src/candidates.py" "$cache" "$out/experiments" >"$out/experiments/candidate.log"
python -B "$here/src/refine.py" "$cache" "$out" >"$out/experiments/refine.log"
python -B "$here/src/emit.py" "$cache" "$out/revised" --revised | tee "$out/revised/run.log"
python -B "$here/src/verify.py" "$cache" "$out/revised" >"$out/revised/verification.json"
python -B "$here/src/compare.py" "$out"
for stage in baseline revised;do
    (cd "$out/$stage" && find . -type f ! -name MANIFEST.sha256 -print0 | sort -z | xargs -0 sha256sum >MANIFEST.sha256)
done
(cd "$out" && find . -type f ! -path ./MANIFEST.sha256 -print0 | sort -z | xargs -0 sha256sum >MANIFEST.sha256)
