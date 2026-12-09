#!/bin/bash
# E16 Gate 5 cold-review fix render (fresh driver, written for this fix).
# Re-renders only SegB (E16_29 lives there) reusing the sealed out/ chunks
# for SegA/SegC, re-assembles the full film, runs the final gates.
set -u
RUN=~/e16run
cd "$RUN" || exit 1
mkdir -p "$RUN/logs"
LOG="$RUN/logs/driver-fix.log"
exec > "$LOG" 2>&1
echo "driver-fix start: $(date -u +%FT%TZ)"
python3 --version; node --version

# 1. extract the new inputs package
rm -rf "$RUN/inputs-fix"
mkdir -p "$RUN/inputs-fix"
python3 -m zipfile -e "$RUN/inputs-fix.zip" "$RUN/inputs-fix/"
echo "inputs extracted: $(date -u +%FT%TZ)"

# 2. verify the packaged inputs against the sealed preflight record
python3 "$RUN/tools/package_render_inputs.py" --verify-inputs "$RUN/inputs-fix"
echo "verify-inputs rc=$?"

# 3. install project dependencies from the clean lock
cd "$RUN/inputs-fix/project" || exit 1
npm ci --no-audit --no-fund
echo "npm ci rc=$?"
cd "$RUN"

# 4. refresh the determinism key stills from the new package
rm -rf "$RUN/stills-fix"
mkdir -p "$RUN/stills-fix"
cp "$RUN/inputs-fix/gates/stills/"*.png "$RUN/stills-fix/"
ls "$RUN/stills-fix" | wc -l

# 5. re-render SegB only (resumable over the existing out/ chunks)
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

# 6. full pass: verifies every chunk (SegA/SegC reused), assembles the film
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

# 7. final gates on the corrected film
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
echo "driver-fix done: $(date -u +%FT%TZ)"
touch "$RUN/logs/driver-fix.done"
