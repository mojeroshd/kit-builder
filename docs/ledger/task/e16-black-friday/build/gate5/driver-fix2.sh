#!/bin/bash
# E16 check-fix, second driver: SegB re-rendered uniformly with today's
# encoder (the Gate 5 SegB chunks carry a different x264 core than today's
# fresh E16_29 chunk; the segment join proof requires one contract tuple
# across the segment). SegA/SegC chunks are carried forward unchanged.
set -u
RUN=~/e16run
cd "$RUN" || exit 1
mkdir -p "$RUN/logs"
LOG="$RUN/logs/driver-fix2.log"
exec > "$LOG" 2>&1
echo "driver-fix2 start: $(date -u +%FT%TZ)"

# 1. SegB pass: renders the deleted chunks fresh, joins SegB uniformly
python3 "$RUN/tools/render_chunks.py" \
  --project "$RUN/inputs-fix/project" \
  --out "$RUN/out" \
  --preflight-record "$RUN/inputs-fix/gates/preflight-record.json" \
  --shotlist "$RUN/inputs-fix/gates/shotlist.json" \
  --manifest "$RUN/inputs-fix/gates/manifest.json" \
  --stills-dir "$RUN/stills-fix" \
  --audio-master "$RUN/mix.wav" \
  --segments SegB --jobs 3 --concurrency 1
echo "render SegB rc=$? : $(date -u +%FT%TZ)"

# 2. full pass: verifies every chunk, assembles the film
python3 "$RUN/tools/render_chunks.py" \
  --project "$RUN/inputs-fix/project" \
  --out "$RUN/out" \
  --preflight-record "$RUN/inputs-fix/gates/preflight-record.json" \
  --shotlist "$RUN/inputs-fix/gates/shotlist.json" \
  --manifest "$RUN/inputs-fix/gates/manifest.json" \
  --stills-dir "$RUN/stills-fix" \
  --audio-master "$RUN/mix.wav" \
  --jobs 3 --concurrency 1
echo "render full rc=$? : $(date -u +%FT%TZ)"

# 3. final gates on the corrected film
python3 "$RUN/tools/final_gates.py" \
  --film "$RUN/out/final.mp4" \
  --out-dir "$RUN/out" \
  --plan-frames 18120 \
  --preflight-record "$RUN/inputs-fix/gates/preflight-record.json" \
  --shotlist "$RUN/inputs-fix/gates/shotlist.json" \
  --stills-dir "$RUN/stills-fix"
echo "final_gates rc=$?"

sha256sum "$RUN/out/final.mp4" | awk '{print $1}' > "$RUN/logs/film-sha-fix.txt"
stat -c %s "$RUN/out/final.mp4" > "$RUN/logs/film-size-fix.txt"
echo "driver-fix2 done: $(date -u +%FT%TZ)"
touch "$RUN/logs/driver-fix2.done"
