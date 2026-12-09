#!/bin/bash
# Push E16 Gate 5 files to the box in raw 3.5MB parts via dvb exec
# --stdin (3 parallel streams), then assemble on the box and verify
# sha256 against the local hashes. Remote stale parts are deleted
# before each push (a re-push with fewer parts must never glue an
# old tail part into the assembly).
set -u
DVB=~/workspace/studio-work/runtime/boxes-shim/dvb-ns.sh
PROJ=boxes-render-proj3
BOX=boxes-render-proj3-fork-ce64d1bb26b7
RUN=/home/boxes/e16run
LDIR=~/workspace/studio-work/runtime/e16/full-render
PARTS=$LDIR/parts
mkdir -p $PARTS

$DVB exec --project $PROJ --target $BOX -- bash -c "mkdir -p $RUN/parts $RUN/logs $RUN/out $RUN/stills" 2>/dev/null
echo "remote dirs ready"

push_stream () {
  local name=$1 mod=$2
  local i=0
  for p in $PARTS/$name.part*; do
    if [ $((i % 3)) -eq $mod ]; then
      local pn=$(basename $p)
      $DVB exec --project $PROJ --target $BOX --stdin -- bash -c "cat > $RUN/parts/$pn" < $p 2>/dev/null
    fi
    i=$((i+1))
  done
}

push_file () {
  local f=$1 name=$2
  local local_sha=$(sha256sum $f | cut -d' ' -f1)
  echo "== $name local sha256 $local_sha size $(stat -c%s $f)"
  rm -f $PARTS/$name.part*
  $DVB exec --project $PROJ --target $BOX -- bash -c "rm -f $RUN/parts/$name.part*" 2>/dev/null
  split -b 3500000 -d -a 3 $f $PARTS/$name.part
  push_stream $name 0 & push_stream $name 1 & push_stream $name 2 & wait
  local remote_sha=$($DVB exec --project $PROJ --target $BOX -- bash -c "cat $RUN/parts/$name.part* > $RUN/$name && sha256sum $RUN/$name && stat -c%s $RUN/$name" 2>/dev/null | head -1 | cut -d' ' -f1)
  echo "== $name remote sha256 $remote_sha"
  if [ "$remote_sha" != "$local_sha" ]; then echo "== $name MISMATCH — remote $remote_sha != local $local_sha" >&2; return 1; fi
  echo "== $name done (verified)"
}

push_file ~/workspace/studio-work/runtime/e16/inputs.zip inputs.zip
push_file ~/workspace/studio-work/runtime/e16/toolchain.tgz toolchain.tgz
push_file ~/workspace/studio-work/runtime/e16/samples/mix-mastered.wav mix.wav
push_file $LDIR/driver-smoke.sh driver-smoke.sh
push_file $LDIR/driver-full.sh driver-full.sh
push_file ~/workspace/studio-work/runtime/e16/keystills.tgz keystills.tgz
$DVB exec --project $PROJ --target $BOX -- bash -c "cd $RUN && tar xzf keystills.tgz -C stills && ls stills | wc -l" 2>/dev/null
echo "ALL PUSHED"
