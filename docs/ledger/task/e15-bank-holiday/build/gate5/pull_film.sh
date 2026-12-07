#!/bin/bash
# Pull the A52 film from the box in 786,000-byte slices (dvb exec 1 MiB
# stdout cap), base64 via stdout redirected to local files, per-slice
# sha256 verified against the box-computed manifest, then reassemble
# and verify the whole-film sha256.
set -u
DVB=~/workspace/studio-work/runtime/boxes-shim/dvb-ns.sh
PROJ=boxes-render-proj3
BOX=boxes-render-proj3-fork-ce64d1bb26b7
RUN=/home/boxes/e15run
LDIR=~/workspace/studio-work/runtime/e15/full-render/pull-a52
SLICE=786000
mkdir -p $LDIR/slices

# 1) slice on the box + hash manifest
$DVB exec --project $PROJ --target $BOX -- bash -c "cd $RUN && rm -rf pull-a52 && mkdir pull-a52 && split -b $SLICE -d -a 4 out/final.mp4 pull-a52/s && cd pull-a52 && sha256sum s* > manifest.txt && wc -l manifest.txt && sha256sum ../out/final.mp4" 2>/dev/null | tee $LDIR/box-manifest-head.txt
$DVB exec --project $PROJ --target $BOX -- bash -c "cat $RUN/pull-a52/manifest.txt" 2>/dev/null > $LDIR/box-manifest.txt
wc -l $LDIR/box-manifest.txt

# 2) pull each slice (skip ones already verified locally)
pull_slice () {
  local name=$1 want=$2
  local f=$LDIR/slices/$name
  if [ -f $f ] && [ "$(sha256sum $f | cut -d' ' -f1)" = "$want" ]; then return 0; fi
  $DVB exec --project $PROJ --target $BOX -- bash -c "base64 -w0 $RUN/pull-a52/$name" 2>/dev/null > $f.b64
  base64 -d $f.b64 > $f 2>/dev/null
  local got=$(sha256sum $f | cut -d' ' -f1)
  if [ "$got" != "$want" ]; then echo "SLICE $name MISMATCH got $got want $want" >&2; return 1; fi
}
n=0
while read -r want name; do
  pull_slice $name $want || exit 1
  n=$((n+1))
  if [ $((n % 100)) -eq 0 ]; then echo "pulled $n slices"; fi
done < $LDIR/box-manifest.txt
echo "all $n slices pulled + verified"

# 3) reassemble + whole-film verify
cat $(awk '{print "'$LDIR'/slices/"$2}' $LDIR/box-manifest.txt) > $LDIR/final.mp4
sha256sum $LDIR/final.mp4
stat -c%s $LDIR/final.mp4
