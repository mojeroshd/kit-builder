#!/bin/bash
# E14 Gate 5 SMOKE driver — runs detached on the box.
# Extract, verify inputs, render SegA only through the full-mode path
# (check_render runs inside render_chunks), then final_gates on the
# joined SegA file. Stops there: the full render starts only after
# the coordinator reads the smoke verdict.
RUN=/home/boxes/e14run
cd $RUN
mkdir -p logs out
exec >> $RUN/logs/smoke.log 2>&1
echo "=== smoke start $(date -Is) ==="

python3 -c 'import numpy, PIL' 2>/dev/null || pip3 install --user numpy pillow >> $RUN/logs/pip.log 2>&1
python3 -c 'import numpy, PIL; print("gate deps ok")' || { echo "GATE DEPS FAILED"; touch $RUN/logs/smoke.done; exit 1; }

mkdir -p inputs
cd $RUN/inputs && (unzip -q -o ../inputs.zip || python3 -m zipfile -e ../inputs.zip .) && cd $RUN
tar xzf toolchain.tgz
echo "extract ok: tools=$(ls tools | wc -l) src=$(ls src | wc -l)"

# inputs.zip carries the clean package-lock (generated in a clean dir
# holding only package.json, zero "link": true entries — verified
# locally before packaging).
rm -rf $RUN/inputs/project/node_modules
cd $RUN/inputs/project && npm ci >> $RUN/logs/npm-ci.log 2>&1
echo "npm ci rc=$?"
cd $RUN

python3 tools/package_render_inputs.py --verify-inputs inputs > logs/verify-inputs.log 2>&1
echo "verify-inputs rc=$?"

python3 tools/render_chunks.py --project inputs/project --out out \
  --record out/run-record.json \
  --shotlist inputs/gates/shotlist.json \
  --manifest inputs/gates/manifest.json \
  --preflight-record inputs/gates/preflight-record.json \
  --segments SegA --jobs 2 --concurrency 2 > logs/smoke-render.log 2>&1
echo "smoke render_chunks rc=$?"

SEGFILE=$(ls out/*.mp4 2>/dev/null | grep -i sega | head -1)
echo "segfile: $SEGFILE"
if [ -n "$SEGFILE" ]; then
  python3 tools/final_gates.py --plan-frames 6517 --audio-master $RUN/mix.wav "$SEGFILE" > logs/smoke-final-gates.log 2>&1
  echo "smoke final_gates rc=$?"
fi
echo "=== smoke end $(date -Is) ==="
touch $RUN/logs/smoke.done
