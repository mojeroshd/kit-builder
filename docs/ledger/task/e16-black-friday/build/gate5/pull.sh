#!/bin/bash
# E16 Gate 5 — pull out/final.mp4 from the box in base64 slices (786,000 raw
# bytes per dvb exec = the 1 MiB stdout cap), sha256 per slice, reassemble.
# Usage: pull.sh <start_index> <step>   (run 3 instances: 0 3 / 1 3 / 2 3)
set -u
DVB=~/workspace/studio-work/runtime/boxes-shim/dvb-ns.sh
PROJ=boxes-render-proj3
TARGET=boxes-render-proj3-fork-ce64d1bb26b7
LOCAL=~/workspace/studio-work/runtime/e16/full-render/pull
START=${1:-0}; STEP=${2:-1}
mkdir -p "$LOCAL/parts"
# slice hash list must already exist (created serially by the coordinator —
# parallel creation raced and truncated it on the first attempt)
[ -s "$LOCAL/slices.sha256" ] || { echo "slices.sha256 missing/empty"; exit 1; }
total=$(wc -l < "$LOCAL/slices.sha256")
echo "slices total: $total (start=$START step=$STEP)"
i=-1
while read -r hash name; do
  i=$((i+1))
  [ $((i % STEP)) -ne $START ] && continue
  out="$LOCAL/parts/$name"
  if [ -f "$out" ] && [ "$(sha256sum "$out" | cut -d' ' -f1)" = "$hash" ]; then continue; fi
  ok=0
  for attempt in 1 2 3; do
    $DVB exec --project $PROJ --target $TARGET -- bash -c \
      "base64 -w0 /home/boxes/e16run/pull-parts/$name" > "$out.b64" 2>/dev/null
    base64 -d "$out.b64" > "$out" 2>/dev/null
    rm -f "$out.b64"
    if [ "$(sha256sum "$out" | cut -d' ' -f1)" = "$hash" ]; then ok=1; break; fi
    echo "slice $name attempt $attempt bad, retrying"
    sleep 2
  done
  [ $ok -eq 1 ] || { echo "SLICE FAIL $name"; exit 1; }
done < "$LOCAL/slices.sha256"
echo "stream start=$START done"
