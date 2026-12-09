#!/bin/bash
# Watcher: poll the box until a done-marker appears (arg1 = marker
# path relative to the run dir, arg2 = cap in polls). Each poll
# touches the box (keeps it awake) and prints one status line.
DVB=~/workspace/studio-work/runtime/boxes-shim/dvb-ns.sh
RUN=/home/boxes/e16run
MARKER=$1; CAP=${2:-40}
for i in $(seq 1 $CAP); do
  OUT=$($DVB exec --project boxes-render-proj3 --target boxes-render-proj3-fork-ce64d1bb26b7 -- bash -c "
    cd $RUN
    if [ -f $MARKER ]; then echo DONE; fi
    du -sm out 2>/dev/null | cut -f1
    ps -eo times,comm,args | grep -E 'render_chunks|final_gates|chrome' | grep -v grep | awk '{s+=\$1} END {print s+0}'
  " 2>/dev/null)
  echo "poll $i: $(echo $OUT | tr '\n' ' ')"
  echo "$OUT" | grep -q DONE && exit 0
  sleep 240
done
echo "watcher cap reached"
exit 1
