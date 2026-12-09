#!/bin/bash
# E16 check-fix: pull the corrected film from the box in base64 slices via
# exec stdout (786000 raw bytes per exec), verify each slice's sha256,
# append to the local film and delete the slice. Resumable: slices already
# appended are tracked in pull-state.txt.
set -uo pipefail
SHIM=~/workspace/studio-work/runtime/boxes-shim/dvb-ns.sh
DEST=~/workspace/studio-work/runtime/e16/full-render/pull-fix
LOG=~/workspace/studio-work/runtime/e16/fix-check/pull.log
mkdir -p "$DEST"
exec > "$LOG" 2>&1

rexec() { "$SHIM" exec --project boxes-render-proj3 --target boxes-render-proj3-fork-ce64d1bb26b7 --timeout "${1:-120s}" -- "${@:2}"; }

# remote manifest: slice count + per-slice sha + full-film sha/size
rexec 280s bash -c "cd ~/e16run && rm -rf pull-fix && mkdir pull-fix && split -b 786000 -d -a 4 out/final.mp4 pull-fix/s && cd pull-fix && sha256sum s* > manifest.txt && wc -l manifest.txt" 2>/dev/null | tail -1
NSLICES=0
for attempt in 1 2 3 4 5 6; do
  rexec 120s base64 -w 0 /home/boxes/e16run/pull-fix/manifest.txt 2>/dev/null | grep -E '^[A-Za-z0-9+/=]+$' | tr -d '\n' | base64 -d 2>/dev/null | grep -E '^[0-9a-f]{64}' > "$DEST/manifest.txt"
  NSLICES=$(wc -l < "$DEST/manifest.txt")
  echo "manifest attempt $attempt: $NSLICES slices"
  [ "$NSLICES" -eq 990 ] && break
  sleep 10
done
[ "$NSLICES" -eq 990 ] || { echo "MANIFEST FETCH FAILED"; exit 1; }
echo "slices: $NSLICES"
EXPECTED_SHA=$(cat ~/workspace/studio-work/runtime/e16/fix-check/film-sha-fix.txt 2>/dev/null || true)

STATE="$DEST/pull-state.txt"
touch "$STATE"
FILM="$DEST/final.mp4"
[ -f "$FILM" ] || : > "$FILM"

i=0
while read -r sha name; do
  i=$((i+1))
  if grep -qx "$name" "$STATE"; then continue; fi
  ok=0
  for attempt in 1 2 3 4; do
    "$SHIM" exec --project boxes-render-proj3 --target boxes-render-proj3-fork-ce64d1bb26b7 \
      --timeout 280s -- base64 -w 0 "/home/boxes/e16run/pull-fix/$name" > "$DEST/.slice.b64" 2>/dev/null || true
    # strip any non-base64 noise lines the shim may add
    grep -E '^[A-Za-z0-9+/=]+$' "$DEST/.slice.b64" | tr -d '\n' > "$DEST/.slice.clean"
    base64 -d "$DEST/.slice.clean" > "$DEST/.slice.raw" 2>/dev/null || { echo "RETRY $name (decode) attempt $attempt"; continue; }
    got=$(sha256sum "$DEST/.slice.raw" | awk '{print $1}')
    if [ "$got" = "$sha" ]; then ok=1; break; fi
    echo "RETRY $name attempt $attempt"
  done
  [ $ok = 1 ] || { echo "SLICE FAILED $name — aborting (re-run resumes)"; exit 1; }
  cat "$DEST/.slice.raw" >> "$FILM"
  echo "$name" >> "$STATE"
  rm -f "$DEST/.slice.b64" "$DEST/.slice.clean" "$DEST/.slice.raw"
  echo "OK $name ($i/$NSLICES)"
done < "$DEST/manifest.txt"

LOCAL_SHA=$(sha256sum "$FILM" | awk '{print $1}')
LOCAL_SIZE=$(stat -c %s "$FILM")
echo "film: $LOCAL_SIZE bytes sha=$LOCAL_SHA"
echo "expected sha (box): $EXPECTED_SHA"
[ "$LOCAL_SHA" = "$EXPECTED_SHA" ] || { echo "FILM SHA MISMATCH"; exit 1; }
echo "PULL-DONE film verified"
