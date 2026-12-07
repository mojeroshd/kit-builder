#!/bin/bash
# E15 Gate 5 FULL render driver — runs detached on the box.
# Reuses the smoke's extracted tree and rendered SegA chunks
# (render_chunks is resumable), joins all segments, assembles
# out/final.mp4 with the audio master (render_chunks --audio-master),
# then runs final_gates standalone on the assembled film.
RUN=/home/boxes/e15run
cd $RUN
mkdir -p logs out
exec >> $RUN/logs/driver.log 2>&1
echo "=== driver start $(date -Is) ==="

# verify every key still against the preflight record before launch
python3 - << 'PYEOF' > logs/stills-verify.log 2>&1
import json, hashlib, pathlib, sys
rec = json.load(open('inputs/gates/preflight-record.json'))
bad = 0
for p in rec['probes']:
    f = pathlib.Path('stills') / p['key_still']
    if not f.exists():
        print('MISSING', p['key_still']); bad += 1; continue
    h = hashlib.sha256(f.read_bytes()).hexdigest()
    if h != p['key_still_sha256']:
        print('MISMATCH', p['key_still'], h, p['key_still_sha256']); bad += 1
print('key stills verified:', len(rec['probes']) - bad, '/', len(rec['probes']))
sys.exit(1 if bad else 0)
PYEOF
echo "stills verify rc=$?"
[ -s logs/stills-verify.log ] && tail -1 logs/stills-verify.log

python3 tools/render_chunks.py --project inputs/project --out out \
  --record out/run-record.json \
  --shotlist inputs/gates/shotlist.json \
  --manifest inputs/gates/manifest.json \
  --preflight-record inputs/gates/preflight-record.json \
  --stills-dir /home/boxes/e15run/stills \
  --audio-master $RUN/mix.wav \
  --jobs 2 --concurrency 2
echo "render_chunks rc=$?"

if [ -f out/final.mp4 ]; then
  python3 tools/final_gates.py --plan-frames 17801 --audio-master $RUN/mix.wav out/final.mp4 > logs/final-gates.log 2>&1
  echo "final_gates rc=$?"
  sha256sum out/final.mp4 > logs/film-sha.txt
  stat -c%s out/final.mp4 >> logs/film-sha.txt
fi
echo "=== driver end $(date -Is) ==="
touch $RUN/logs/driver.done
