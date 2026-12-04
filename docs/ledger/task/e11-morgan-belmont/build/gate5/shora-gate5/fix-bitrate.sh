#!/bin/bash
# E11 Gate 5 — شورا option A route (a): re-encode the assembled film at a
# higher video bitrate, then re-run ALL of final_gates on the new file.
# Run ON THE BOX in /home/boxes/e11run. Do NOT run before the شورا decision.
set -x
cd /home/boxes/e11run || exit 1

# Pass 1 + 2: video target 10000 kbps (floor is 8000 average); audio copied
# bit-exact (the verified master mix stays identical).
ffmpeg -y -v error -i out/final.mp4 -c:v libx264 -preset medium -b:v 10000k \
  -pass 1 -an -f mp4 /dev/null || exit 1
ffmpeg -y -v error -i out/final.mp4 -c:v libx264 -preset medium -b:v 10000k \
  -pass 2 -c:a copy -movflags +faststart out/final-hi.mp4 || exit 1

ls -la out/final-hi.mp4
sha256sum out/final-hi.mp4

# Full final_gates on the EXACT new deliverable.
python3 tools/final_gates.py out/final-hi.mp4 --plan-frames 17966 \
  --audio-master /home/boxes/e11run/mix.wav \
  --spec /home/boxes/e11run/src/deliverable-spec.json
echo "final_gates rc=$?"
