#!/bin/bash
# Parallel slice pull: pull-par.sh START END — fetches slices [START, END]
# (0-based manifest line indices) into per-slice files, sha-verified.
set -uo pipefail
SHIM=~/workspace/studio-work/runtime/boxes-shim/dvb-ns.sh
DEST=~/workspace/studio-work/runtime/e16/full-render/pull-fix
mkdir -p "$DEST/slices"
START=$1; END=$2
i=-1
while read -r sha name; do
  i=$((i+1))
  [ $i -lt $START ] && continue
  [ $i -gt $END ] && break
  out="$DEST/slices/$name"
  if [ -f "$out" ] && [ "$(sha256sum "$out" | awk '{print $1}')" = "$sha" ]; then continue; fi
  ok=0
  for attempt in 1 2 3 4 5 6 7 8; do
    "$SHIM" exec --project boxes-render-proj3 --target boxes-render-proj3-fork-ce64d1bb26b7 \
      --timeout 280s -- base64 -w 0 "/home/boxes/e16run/pull-fix/$name" > "$out.b64" 2>/dev/null < /dev/null || true
    grep -E '^[A-Za-z0-9+/=]+$' "$out.b64" | tr -d '\n' | base64 -d > "$out.tmp" 2>/dev/null || continue
    if [ "$(sha256sum "$out.tmp" | awk '{print $1}')" = "$sha" ]; then mv "$out.tmp" "$out"; ok=1; break; fi
    sleep 20
  done
  sleep 4
  rm -f "$out.b64" "$out.tmp"
  [ $ok = 1 ] || { echo "SLICE FAILED $name (range $START-$END)"; exit 1; }
  echo "OK $name"
done < "$DEST/manifest.txt"
echo "RANGE $START-$END DONE"
