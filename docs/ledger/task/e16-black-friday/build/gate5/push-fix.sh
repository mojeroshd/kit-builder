#!/bin/bash
# E16 check-fix: push inputs-fix.zip to the box in raw parts, sequentially,
# verifying each part's sha256 on the box. Resumable: parts already on the
# box with a matching hash are skipped.
set -uo pipefail
SHIM=~/workspace/studio-work/runtime/boxes-shim/dvb-ns.sh
ZIP=~/workspace/studio-work/runtime/e16/fix-check/inputs-fix.zip
WORK=~/workspace/studio-work/runtime/e16/fix-check/push
LOG=~/workspace/studio-work/runtime/e16/fix-check/push.log
mkdir -p "$WORK"
exec > "$LOG" 2>&1

LOCAL_SHA=$(sha256sum "$ZIP" | awk '{print $1}')
LOCAL_SIZE=$(stat -c %s "$ZIP")
echo "local zip: $LOCAL_SIZE bytes sha=$LOCAL_SHA"

rexec() { "$SHIM" exec --project boxes-render-proj3 --target boxes-render-proj3-fork-ce64d1bb26b7 --timeout "${1:-120s}" -- "${@:2}"; }

if [ ! -f "$WORK/p000" ]; then
  echo "== split =="
  rm -f "$WORK"/p[0-9]*
  split -b 3400000 -d -a 3 "$ZIP" "$WORK/p"
fi
NPARTS=$(ls "$WORK"/p[0-9]* | wc -l)
PART_BYTES=$(du -cb "$WORK"/p[0-9]* | tail -1 | awk '{print $1}')
echo "parts: $NPARTS totalling $PART_BYTES (zip is $LOCAL_SIZE)"
[ "$PART_BYTES" = "$LOCAL_SIZE" ] || { echo "SPLIT INCOMPLETE — aborting"; exit 1; }

rexec 120s bash -c "mkdir -p ~/e16run/fix-parts" 2>/dev/null | tail -1

remote_sha() {
  rexec 120s sha256sum "/home/boxes/e16run/fix-parts/$1" 2>/dev/null | awk '{print $1}' | tail -1
}

OK=0; FAIL=0
for f in "$WORK"/p[0-9]*; do
  name=$(basename "$f")
  want=$(sha256sum "$f" | awk '{print $1}')
  got=$(remote_sha "$name")
  if [ "$got" = "$want" ]; then OK=$((OK+1)); echo "SKIP $name (already verified)"; continue; fi
  done_ok=0
  for attempt in 1 2 3 4; do
    "$SHIM" exec --project boxes-render-proj3 --target boxes-render-proj3-fork-ce64d1bb26b7 \
      --timeout 280s --stdin -- bash -c "cat > ~/e16run/fix-parts/$name" < "$f" 2>/dev/null || true
    got=$(remote_sha "$name")
    if [ "$got" = "$want" ]; then done_ok=1; break; fi
    echo "RETRY $name attempt $attempt"
  done
  if [ $done_ok = 1 ]; then OK=$((OK+1)); echo "OK $name ($OK/$NPARTS)"; else FAIL=$((FAIL+1)); echo "FAILED $name"; fi
done
echo "pushed OK: $OK / $NPARTS (failed: $FAIL)"
[ "$OK" = "$NPARTS" ] || { echo "PUSH INCOMPLETE — aborting (re-run resumes)"; exit 1; }

echo "== assemble + verify =="
REMOTE_SHA=$(rexec 280s bash -c "rm -f ~/e16run/inputs-fix.zip && cat ~/e16run/fix-parts/p* > ~/e16run/inputs-fix.zip && sha256sum ~/e16run/inputs-fix.zip" 2>/dev/null | tail -1 | awk '{print $1}')
echo "remote zip sha: $REMOTE_SHA"
[ "$REMOTE_SHA" = "$LOCAL_SHA" ] || { echo "ZIP SHA MISMATCH — aborting"; exit 1; }
echo "PUSH-DONE zip verified on box"
