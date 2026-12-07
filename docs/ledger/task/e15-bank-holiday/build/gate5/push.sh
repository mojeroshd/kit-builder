#!/bin/bash
# A52 fix round: push ONLY the changed bundles (inputs.zip with the
# surgical data + new record, keystills.tgz with the new E15_06 key
# still) to the box, same raw-parts mechanism as push.sh, hash-verified.
set -u
DVB=~/workspace/studio-work/runtime/boxes-shim/dvb-ns.sh
PROJ=boxes-render-proj3
BOX=boxes-render-proj3-fork-ce64d1bb26b7
RUN=/home/boxes/e15run
LDIR=~/workspace/studio-work/runtime/e15/full-render
PARTS=$LDIR/parts
mkdir -p $PARTS

push_stream () {
  local f=$1 name=$2 mod=$3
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
  push_stream $f $name 0 & push_stream $f $name 1 & push_stream $f $name 2 & wait
  local remote_sha=$($DVB exec --project $PROJ --target $BOX -- bash -c "cat $RUN/parts/$name.part* > $RUN/$name && sha256sum $RUN/$name && stat -c%s $RUN/$name" 2>/dev/null | head -1 | cut -d' ' -f1)
  echo "== $name remote sha256 $remote_sha"
  if [ "$remote_sha" != "$local_sha" ]; then echo "== $name MISMATCH" >&2; return 1; fi
  echo "== $name done (verified)"
}

push_file ~/workspace/studio-work/runtime/e15/inputs.zip inputs.zip
push_file ~/workspace/studio-work/runtime/e15/keystills.tgz keystills.tgz
$DVB exec --project $PROJ --target $BOX -- bash -c "cd $RUN && tar xzf keystills.tgz -C stills && ls stills | wc -l" 2>/dev/null
echo "ALL PUSHED"
