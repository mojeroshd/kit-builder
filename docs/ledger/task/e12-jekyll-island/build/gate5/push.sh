#!/bin/bash
# Push E12 Gate 5 files to the box in raw 3.5MB parts via dvb exec --stdin,
# then assemble on the box and verify sha256 against the local hashes.
set -u
DVB=~/workspace/studio-work/runtime/boxes-shim/dvb-ns.sh
PROJ=boxes-render-proj3
BOX=boxes-render-proj3-fork-ce64d1bb26b7
RUN=/home/boxes/e12run
LDIR=~/workspace/studio-work/runtime/e12/full-render
PARTS=$LDIR/parts
mkdir -p $PARTS

$DVB exec --project $PROJ --target $BOX -- bash -c "mkdir -p $RUN/parts $RUN/logs $RUN/out" 2>/dev/null
echo "remote dirs ready"

push_file () {
  local f=$1 name=$2
  local local_sha=$(sha256sum $f | cut -d' ' -f1)
  echo "== $name local sha256 $local_sha size $(stat -c%s $f)"
  rm -f $PARTS/$name.part*
  split -b 3500000 -d -a 3 $f $PARTS/$name.part
  for p in $PARTS/$name.part*; do
    local pn=$(basename $p)
    $DVB exec --project $PROJ --target $BOX --stdin -- bash -c "cat > $RUN/parts/$pn" < $p 2>/dev/null
    echo "pushed $pn ($(stat -c%s $p))"
  done
  $DVB exec --project $PROJ --target $BOX -- bash -c "cat $RUN/parts/$name.part* > $RUN/$name && sha256sum $RUN/$name && stat -c%s $RUN/$name" 2>/dev/null
  echo "== $name done"
}

push_file $LDIR/inputs.zip inputs.zip
push_file $LDIR/toolchain.tgz toolchain.tgz
push_file $LDIR/mix.wav mix.wav
push_file $LDIR/driver-smoke.sh driver-smoke.sh
push_file $LDIR/driver-full.sh driver-full.sh
echo "ALL PUSHED"
