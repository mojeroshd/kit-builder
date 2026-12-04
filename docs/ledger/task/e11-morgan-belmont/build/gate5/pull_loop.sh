#!/bin/bash
# Pull + verify one range of film slices (786000-byte raw slices, base64 via dvb exec).
# Usage: pull_loop.sh START END   (slice numbers, inclusive; f.000..f.777)
# Resumable: skips slices whose local raw file already verifies against f786.sha256.
# Prints one "f.NNN ok=1|0" line per slice, then "LOOP START-END DONE".
set -u
DVB="$HOME/workspace/studio-work/runtime/boxes-shim/dvb-ns.sh"
P="$HOME/workspace/studio-work/runtime/e11/full-render/parts"
B="$P/f786b64"; R="$P/f786raw"
mkdir -p "$B" "$R"
for i in $(seq "$1" "$2"); do
  n=$(printf 'f.%03d' "$i")
  exp_raw=786000
  [ "$i" -eq 777 ] && exp_raw=300892  # 611022892 - 777*786000 = 300892 (NOT 360892; fixed 2026-11-30 after f.777 false ok=0)
  exp_b64=$(( (exp_raw + 2) / 3 * 4 ))
  want=$(awk -v f="pull/f786/$n" '$2==f {print $1}' "$P/f786.sha256")
  if [ -f "$R/$n" ]; then
    got=$(sha256sum "$R/$n" | awk '{print $1}')
    if [ "$got" = "$want" ]; then echo "$n ok=1 skip"; continue; fi
  fi
  ok=0
  for try in 1 2 3; do
    "$DVB" exec --project boxes-render-proj3 --target boxes-render-proj3-fork-ce64d1bb26b7 --timeout 60s -- bash -c "cd /home/boxes/e11run && base64 -w0 pull/f786/$n" > "$B/$n.b64" 2>/dev/null
    sz=$(wc -c < "$B/$n.b64" 2>/dev/null || echo 0)
    [ "$sz" = "$exp_b64" ] || { sleep 5; continue; }
    base64 -d "$B/$n.b64" > "$R/$n" 2>/dev/null || { sleep 5; continue; }
    got=$(sha256sum "$R/$n" | awk '{print $1}')
    if [ "$got" = "$want" ]; then ok=1; break; fi
    sleep 5
  done
  echo "$n ok=$ok"
done
echo "LOOP $1-$2 DONE"
