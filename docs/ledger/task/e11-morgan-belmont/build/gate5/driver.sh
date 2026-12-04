#!/bin/bash
# E11 full render driver — runs detached on the box.
# Single render_chunks invocation (Batch 15/17 assembly path):
# renders missing chunks, joins segments, runs the render gates,
# assembles out/final.mp4 with the audio master (identity proven).
RUN=/home/boxes/e11run
cd $RUN
mkdir -p logs out
exec >> $RUN/logs/driver.log 2>&1
echo "=== driver start $(date -Is) ==="

python3 -c 'import numpy, PIL' 2>/dev/null || pip3 install --user numpy pillow >> $RUN/logs/pip.log 2>&1
python3 -c 'import numpy, PIL; print("gate deps ok")' || { echo "GATE DEPS FAILED"; touch $RUN/logs/driver.done; exit 1; }

mkdir -p inputs
cd $RUN/inputs && (unzip -q -o ../inputs.zip || python3 -m zipfile -e ../inputs.zip .) && cd $RUN
tar xzf toolchain.tgz
echo "extract ok: $(ls inputs) / tools=$(ls tools | wc -l)"

cd $RUN/inputs/project && npm ci >> $RUN/logs/npm-ci.log 2>&1
echo "npm ci rc=$?"
cd $RUN

python3 tools/package_render_inputs.py --verify-inputs inputs > logs/verify-inputs.log 2>&1
echo "verify-inputs rc=$? (log: logs/verify-inputs.log)"

python3 tools/render_chunks.py --project inputs/project --out out \
  --record out/run-record.json \
  --shotlist inputs/gates/shotlist.json \
  --manifest inputs/gates/manifest.json \
  --preflight-record inputs/gates/preflight-record.json \
  --audio-master $RUN/mix.wav \
  --jobs 2 --concurrency 2
echo "render_chunks rc=$?"
echo "=== driver end $(date -Is) ==="
touch $RUN/logs/driver.done
