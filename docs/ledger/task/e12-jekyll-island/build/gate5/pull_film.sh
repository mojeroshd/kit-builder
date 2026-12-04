#!/bin/bash
# Pull E12 final.mp4 (772 x 786000-byte slices) + run-record.json (3 slices)
# from the box, base64 via dvb exec, sha256-verified, then assemble.
# Resumable: skips slices whose local raw file already verifies.
# Prints one "f.NNN ok=1|0" line per slice, then "PULL FILM DONE".
set -u
DVB="$HOME/workspace/studio-work/runtime/boxes-shim/dvb-ns.sh"
TGT="--project boxes-render-proj3 --target boxes-render-proj3-fork-ce64d1bb26b7"
L="$HOME/workspace/studio-work/runtime/e12/full-render"
P="$L/parts"
B="$P/f786b64"; R="$P/f786raw"; RB="$P/rrb64"; RR="$P/rrraw"
mkdir -p "$B" "$R" "$RB" "$RR"

# manifests (small: one base64 exec each)
"$DVB" exec $TGT --timeout 60s -- bash -c "cd /home/boxes/e12run && base64 -w0 pull/f786/f786.sha256" > "$P/f786.sha256.b64" 2>/dev/null
base64 -d "$P/f786.sha256.b64" > "$P/f786.sha256" 2>/dev/null || { echo "MANIFEST F786 FAILED"; exit 1; }
"$DVB" exec $TGT --timeout 60s -- bash -c "cd /home/boxes/e12run && base64 -w0 pull/rr/rr.sha256" > "$P/rr.sha256.b64" 2>/dev/null
base64 -d "$P/rr.sha256.b64" > "$P/rr.sha256" 2>/dev/null || { echo "MANIFEST RR FAILED"; exit 1; }

pull_one() { # $1=remote_dir $2=slice_name $3=expected_raw_bytes $4=b64_dir $5=raw_dir $6=manifest
  local n="$2" exp_raw="$3" ok=0
  local exp_b64=$(( (exp_raw + 2) / 3 * 4 ))
  local want
  want=$(awk -v f="$n" '$2==f {print $1}' "$6")
  if [ -f "$5/$n" ]; then
    local got; got=$(sha256sum "$5/$n" | awk '{print $1}')
    if [ "$got" = "$want" ]; then echo "$n ok=1 skip"; return 0; fi
  fi
  for try in 1 2 3; do
    "$DVB" exec $TGT --timeout 60s -- bash -c "cd /home/boxes/e12run && base64 -w0 $1/$n" > "$4/$n.b64" 2>/dev/null
    local sz; sz=$(wc -c < "$4/$n.b64" 2>/dev/null || echo 0)
    [ "$sz" = "$exp_b64" ] || { sleep 5; continue; }
    base64 -d "$4/$n.b64" > "$5/$n" 2>/dev/null || { sleep 5; continue; }
    local got; got=$(sha256sum "$5/$n" | awk '{print $1}')
    if [ "$got" = "$want" ]; then ok=1; break; fi
    sleep 5
  done
  echo "$n ok=$ok"
}

for i in $(seq 0 771); do
  n=$(printf 'f.%03d' "$i")
  exp_raw=786000
  [ "$i" -eq 771 ] && exp_raw=695030
  pull_one "pull/f786" "$n" "$exp_raw" "$B" "$R" "$P/f786.sha256"
done
for i in 0 1 2; do
  n=$(printf 'rr.%03d' "$i")
  exp_raw=786000
  [ "$i" -eq 2 ] && exp_raw=574651
  pull_one "pull/rr" "$n" "$exp_raw" "$RB" "$RR" "$P/rr.sha256"
done

# assemble + verify film
cat "$R"/f.* > "$L/final.mp4"
GOT=$(sha256sum "$L/final.mp4" | awk '{print $1}')
WANT=aa1c600bef31919eaea4d40d6fb7aeb28ae4c8a59c912ae3b20619e3075a95d2
if [ "$GOT" = "$WANT" ]; then echo "FILM sha256 OK"; else echo "FILM sha256 MISMATCH got=$GOT"; fi
cat "$RR"/rr.* > "$L/run-record.json"
echo "PULL FILM DONE"
