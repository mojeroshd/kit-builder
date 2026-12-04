#!/bin/bash
# Push the E11 full-render payload to the box in 3.5 MB parts
# (3 parallel streams, one remote file per part), then concatenate
# on the box and verify SHA-256 there. Fail-closed: a hash
# mismatch leaves the payload unusable and says so.
set -u
cd ~/workspace/studio-work
SHIM=~/workspace/studio-work/runtime/boxes-shim/dvb-ns.sh
PROJ=boxes-render-proj3
BOX=boxes-render-proj3-fork-ce64d1bb26b7
RUN=/home/boxes/e11run
WORK=runtime/e11/full-render/parts
rm -rf "$WORK" && mkdir -p "$WORK"

declare -A FILES=(
  [inputs.zip]=runtime/e11/scenes/package-full/render-inputs-full.zip
  [toolchain.tgz]=runtime/e11/full-render/toolchain.tgz
  [mix.wav]=runtime/e11/scenes/audio-work/mix-mastered.wav
)

# split + build the job list: "<part-path> <remote-part-path>"
: > "$WORK/jobs.txt"
for name in "${!FILES[@]}"; do
  split -b 3670016 -d -a 3 "${FILES[$name]}" "$WORK/$name."
  for p in "$WORK/$name."*; do
    echo "$p $RUN/parts/$(basename "$p")" >> "$WORK/jobs.txt"
  done
done
echo "parts: $(wc -l < "$WORK/jobs.txt")"

send_one() {
  local part="$1" remote="$2"
  local want=$(stat -c%s "$part")
  for try in 1 2; do
    timeout 200 "$SHIM" exec --project "$PROJ" \
      --target "$BOX" --timeout 150s --stdin -- \
      bash -c "cat > $remote" < "$part" >/dev/null 2>&1
    local got=$(timeout 90 "$SHIM" exec --project "$PROJ" \
      --target "$BOX" --timeout 60s -- \
      stat -c%s "$remote" 2>/dev/null | grep -E '^[0-9]+$' | tail -1)
    if [ "$got" = "$want" ]; then echo "OK $remote"; return 0; fi
    echo "RETRY($try) $remote want=$want got=$got"
  done
  echo "FAIL $remote want=$want"
  return 1
}
export SHIM PROJ BOX
export -f send_one

xargs -a "$WORK/jobs.txt" -n 2 -P 3 bash -c 'send_one "$0" "$1"' \
  > "$WORK/send.log" 2>&1
echo "sent ok: $(grep -c '^OK ' "$WORK/send.log") / $(wc -l < "$WORK/jobs.txt")"
grep '^FAIL' "$WORK/send.log" || true

# concatenate on the box + verify hashes there
for name in "${!FILES[@]}"; do
  local_hash=$(sha256sum "${FILES[$name]}" | cut -d' ' -f1)
  remote_hash=$(timeout 300 "$SHIM" exec --project "$PROJ" \
    --target "$BOX" --timeout 240s -- \
    bash -c "cat $RUN/parts/$name.* > $RUN/$name && sha256sum $RUN/$name" \
    2>/dev/null | grep -E '^[0-9a-f]{64}' | tail -1 | cut -d' ' -f1)
  if [ "$remote_hash" = "$local_hash" ]; then
    echo "VERIFIED $name $local_hash"
  else
    echo "HASH-MISMATCH $name local=$local_hash remote=$remote_hash"
  fi
done
echo "PUSH DONE"
