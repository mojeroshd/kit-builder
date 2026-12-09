#!/bin/bash
# Per-part verified push for ONE file: split locally, diff per-part
# sha256 against the box, re-push only wrong/missing parts
# (sequentially), reassemble on the box, verify the full-file sha256.
# Usage: repair_push.sh <local-file> <remote-name>
set -u
DVB=~/workspace/studio-work/runtime/boxes-shim/dvb-ns.sh
PROJ=boxes-render-proj3
BOX=boxes-render-proj3-fork-ce64d1bb26b7
RUN=/home/boxes/e16run
F=$1; NAME=$2
WORK=~/workspace/studio-work/runtime/tmp/repair-parts
rm -rf $WORK; mkdir -p $WORK
LOCAL_SHA=$(sha256sum $F | cut -d' ' -f1)
echo "== $NAME local sha256 $LOCAL_SHA size $(stat -c%s $F)"
split -b 3500000 -d -a 3 $F $WORK/$NAME.part
( cd $WORK && sha256sum $NAME.part* ) > $WORK/local.sha
$DVB exec --project $PROJ --target $BOX -- bash -c "cd $RUN/parts && sha256sum $NAME.part* 2>/dev/null" 2>/dev/null > $WORK/remote.sha
python3 -B - "$WORK" "$NAME" <<'PYEOF'
import sys, pathlib
work, name = pathlib.Path(sys.argv[1]), sys.argv[2]
def load(p):
    out = {}
    if p.exists():
        for line in p.read_text().splitlines():
            parts = line.split()
            if len(parts) == 2: out[parts[1].lstrip('*')] = parts[0]
    return out
local, remote = load(work/'local.sha'), load(work/'remote.sha')
bad = [fn for fn, h in sorted(local.items()) if remote.get(fn) != h]
(work/'bad.txt').write_text('\n'.join(bad) + ('\n' if bad else ''))
print(f'{name}: {len(local)} parts, {len(bad)} to (re)push')
PYEOF
while IFS= read -r pn; do
  [ -n "$pn" ] || continue
  $DVB exec --project $PROJ --target $BOX --stdin -- bash -c "cat > $RUN/parts/$pn" < $WORK/$pn 2>/dev/null
  echo "pushed $pn"
done < $WORK/bad.txt
REMOTE_SHA=$($DVB exec --project $PROJ --target $BOX -- bash -c "cat $RUN/parts/$NAME.part* > $RUN/$NAME && sha256sum $RUN/$NAME | cut -d' ' -f1" 2>/dev/null | tail -1)
echo "== $NAME remote sha256 $REMOTE_SHA"
rm -rf $WORK
if [ "$REMOTE_SHA" != "$LOCAL_SHA" ]; then echo "== $NAME STILL MISMATCH" >&2; exit 1; fi
echo "== $NAME done (verified)"
