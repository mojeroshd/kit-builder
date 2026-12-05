#!/bin/bash
# E14 Gate 5 FULL render driver — runs detached on the box.
# Reuses the smoke's extracted tree and rendered SegA chunks
# (render_chunks is resumable: it renders only missing chunks),
# joins all segments, runs the render gates (check_render inside
# render_chunks; final_gates on the assembled film), and assembles
# out/final.mp4 with the audio master.
RUN=/home/boxes/e14run
cd $RUN
mkdir -p logs out
exec >> $RUN/logs/driver.log 2>&1
echo "=== driver start $(date -Is) ==="

python3 tools/render_chunks.py --project inputs/project --out out \
  --record out/run-record.json \
  --shotlist inputs/gates/shotlist.json \
  --manifest inputs/gates/manifest.json \
  --preflight-record inputs/gates/preflight-record.json \
  --stills-dir /home/boxes/e14run/stills \
  --audio-master $RUN/mix.wav \
  --jobs 2 --concurrency 2
echo "render_chunks rc=$?"
echo "=== driver end $(date -Is) ==="
touch $RUN/logs/driver.done
