# Post-mortem — Gate 5 box render attempt 2 hang (2026-11-30)

## What happened
Attempt 2 (launched 2026-11-30 02:28 UTC) rendered 20 of 21 chunks.
The last missing chunk, SegB-000900-001799, never landed. Its
Remotion worker (node 1970512, child of render_chunks 1879630)
started ~08:19 UTC; its chrome-headless sat at ~0% CPU and its
compositor ffmpeg at ~4% for 26+ minutes. Healthy chunks took
~90 s each. No file anywhere on the box was modified in the last
35 minutes (checked with find -newermt); the Remotion temp dirs
were empty (4 KB). Verdict: the worker was hung, not slow.

Background: this chunk was also the ordering anomaly of the run —
during the accidental second-driver interlude (~08:08 UTC) every
later SegB chunk landed while SegB-000900 did not. A first attempt
at it was very likely disrupted by the two-writer period or by
the box pause/thaw; the retry inherited a dead chrome.

## Evidence
- ps: chrome group ETIME 25:01 at 0.0–0.2% CPU; ffmpeg 4.0–4.3%.
- find: zero files modified in 35 min outside out/chunks.
- No SegB-000900 files exist at all (no mp4, no evidence, no
  pkthashes) — a clean slate for the re-render.
- driver-attempt2.log ends: "render failed:
  SegB-000900-001799.mp4 / render_chunks rc=1 / driver end
  2026-11-30T08:45:19+00:00" — the failure is on record.
- out/run-record.json still parses after the kill.

## Fix applied
Killed the hung worker subtree only (TERM chrome 1984137 — died;
SIGKILL ffmpeg 1971009 + node 1970512). render_chunks exited
rc=1 rather than retrying in-process. Recovery is the designed
path: relaunch the identical driver invocation (attempt 4);
the 20 finished chunks carry by input-hash evidence and only
SegB-000900 re-renders, then joins + gates + assembly run.

## Lesson
A chunk worker at ~0% CPU with zero file growth for >10 minutes
is hung, not slow — kill the worker subtree, let the driver fail
loudly, and relaunch the same invocation; never wait it out.
