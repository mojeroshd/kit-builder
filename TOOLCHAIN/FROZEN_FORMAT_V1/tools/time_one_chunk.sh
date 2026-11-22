#!/usr/bin/env bash
# FROZEN FORMAT — one-chunk render timing for a second worker
# machine (render-speed build, 2026-11-22).
#
# The owner runs this ONCE in the نوشن environment (or any overflow
# worker) to time the same chunk the coordinator's machine and the
# GitHub Actions proof timed, so the three-way split of future
# render work rests on one measured number per machine.
#
# ONE-LINE INSTRUCTION: unzip the render-inputs package anywhere,
# then run:
#   bash time_one_chunk.sh /path/to/inputs-dir
# (this script lives in the kit checkout at
# TOOLCHAIN/FROZEN_FORMAT_V1/tools/time_one_chunk.sh; the inputs
# package is the render-inputs.zip the coordinator sends, unzipped).
#
# It renders the FIRST chunk of the FIRST segment with
# tools/render_chunks.py (bundle + one chunk, nothing else) and
# prints the machine facts and the phase timings. Nothing is
# uploaded anywhere.
set -euo pipefail

INPUTS="${1:?usage: time_one_chunk.sh <unzipped-render-inputs-dir> [chunk-frames]}"
CHUNK_FRAMES="${2:-450}"
KIT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)"
PROJECT="$INPUTS/project"
OUT="$(mktemp -d)/one-chunk-out"
mkdir -p "$OUT"

echo "== machine =="
echo "host: $(hostname)  date: $(date -Is)"
echo "cores (nproc): $(nproc)  cores (os): $(python3 -c 'import os; print(os.cpu_count())')"
grep -m1 MemTotal /proc/meminfo || true
node --version; python3 --version; ffmpeg -version 2>/dev/null | head -1 || true

if [ ! -d "$PROJECT/node_modules" ]; then
  echo "== npm ci (first run only) =="
  (cd "$PROJECT" && npm ci --no-audit --no-fund)
fi

echo "== plan =="
PLAN="$(python3 "$KIT/TOOLCHAIN/FROZEN_FORMAT_V1/tools/render_chunks.py" \
  --project "$PROJECT" --out "$OUT" --chunk-frames "$CHUNK_FRAMES" --plan)"
echo "$PLAN" | python3 -c 'import json,sys; d=json.load(sys.stdin); print("chunks:", len(d["chunks"]))'
FIRST="$(echo "$PLAN" | python3 -c 'import json,sys; c=json.load(sys.stdin)["chunks"][0]; print(f"{c[\"segment\"]}:{c[\"start\"]}-{c[\"end\"]}")')"
echo "timing chunk: $FIRST"

echo "== render =="
python3 "$KIT/TOOLCHAIN/FROZEN_FORMAT_V1/tools/render_chunks.py" \
  --project "$PROJECT" --out "$OUT" \
  --chunk "$FIRST" --chunk-out "$OUT/chunk.mp4" \
  --record "$OUT/timing.json"

echo "== timings (seconds) =="
cat "$OUT/timing.json"
echo "Send the block between '== machine ==' and here back to the coordinator."
