#!/bin/bash
# Pull E14 final.mp4 from the box: split on the box into 786,000-byte
# slices, pull each slice as base64 via dvb exec (stdout redirected to
# a local file — the 1 MiB exec cap), decode, verify per-slice sha256
# against the box manifest, then concatenate and verify the whole file.
set -u
DVB=~/workspace/studio-work/runtime/boxes-shim/dvb-ns.sh
PROJ=boxes-render-proj3
BOX=boxes-render-proj3-fork-ce64d1bb26b7
RUN=/home/boxes/e14run
LDIR=~/workspace/studio-work/runtime/e14/full-render
SLICES=$LDIR/slices
mkdir -p $SLICES

# 1. Box-side: split + manifest (idempotent)
$DVB exec --project $PROJ --target $BOX -- bash -c "
cd $RUN && mkdir -p slices &&
if [ ! -f slices/manifest.txt ]; then
  split -b 786000 -d -a 4 out/final.mp4 slices/s
  cd slices && sha256sum s* > manifest.txt && sha256sum ../out/final.mp4 > ../film-sha.txt
fi
wc -l < slices/manifest.txt" 2>/dev/null

# 2. Pull the manifest
$DVB exec --project $PROJ --target $BOX -- bash -c "cat $RUN/slices/manifest.txt" > $SLICES/manifest.txt 2>/dev/null
$DVB exec --project $PROJ --target $BOX -- bash -c "cat $RUN/film-sha.txt" > $LDIR/film-sha.txt 2>/dev/null
echo "manifest slices: $(wc -l < $SLICES/manifest.txt)"; cat $LDIR/film-sha.txt

# 3. Pull slices in 3 parallel streams (indices mod 3)
pull_stream () {
  local mod=$1
  local i=0
  while read -r sha name; do
    if [ $((i % 3)) -eq $mod ]; then
      local out=$SLICES/$name
      if [ -f "$out" ] && [ "$(sha256sum $out | cut -d' ' -f1)" = "$sha" ]; then :; else
        $DVB exec --project $PROJ --target $BOX -- bash -c "base64 -w0 $RUN/slices/$name" > $SLICES/$name.b64 2>/dev/null
        base64 -d $SLICES/$name.b64 > $out.tmp && mv $out.tmp $out
        rm -f $SLICES/$name.b64
        local got=$(sha256sum $out | cut -d' ' -f1)
        [ "$got" = "$sha" ] || echo "SLICE MISMATCH $name got $got want $sha"
      fi
    fi
    i=$((i+1))
  done < $SLICES/manifest.txt
  echo "stream $mod done"
}
pull_stream 0 & pull_stream 1 & pull_stream 2 & wait
echo "all streams done: $(ls $SLICES | grep -c '^s') slices"

# 4. Concatenate in manifest order and verify
cd $SLICES && awk '{print $2}' manifest.txt | while read -r n; do cat $n; done > $LDIR/final.mp4
cd $LDIR && sha256sum final.mp4 && stat -c%s final.mp4
echo "expected: $(cat film-sha.txt)"
