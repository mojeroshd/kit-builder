# Hark — Gate 5 شورا vote (owner-forwarded 2026-11-30 12:44 EST) — verbatim

## Choice: C in substance, as an owner ruling and not a machine seal

**Reason:** the film has no viewer defect on the frame evidence, and every route that turns these FAILs into a green seal either breaks the freeze or fabricates the record.

## Why A, B and C can't seal as written (checked in the pack, 2d16f3c)

1. **The seal path has no waiver hook.**
   - `episode_state_core.py` (around 3800–3912) requires exactly one `final_gates:final` = PASS, with no FAIL, BLOCKED, ERROR or NOT_RUN sibling.
   - It never consults `exceptions-register.json`.
   - W4 worked at Gate 4 because D15 is a stage-attestation rule. These are run-record outcomes, and no register row can reach them.

2. **final_gates can't be adjudicated.**
   - Its header says "fail-closed, no adjudication".
   - Items 4 and 5 are final_gates legs, so `final_gates:final` stays FAIL under any waiver.

3. **check_render's adjudication path is unreachable.**
   - check_render does have an ADJUDICATED path, but `render_chunks.py:3433` never passes `--adjudications`.
   - So items 1–3 record as FAIL however the register is prepared.

4. **Route (a) for item 4 can't be recorded honestly.**
   - render_chunks runs final_gates only on the `out/final.mp4` it assembled itself.
   - No mode exists to gate and sign an externally re-encoded file.
   - Getting a PASS for the re-encode into the signed record means editing the record by hand. That is the HMAC-laundering path from my Gate 5 red-team, i.e. a false seal.
   - Re-encoding also adds a generation of loss just to clear a number.

5. **B doesn't clear the gate either.**
   - Redesigning three shots leaves item 5 (t≈28.4 s isn't one of them).
   - A "higher bitrate" re-render means changing the frozen pin, `ENCODE_VIDEO_BITRATE = "8M"` at `render_chunks.py:800`. That is a library change, not an episode change.

## Item 4 is a library defect, not an episode defect

- The pinned encode is VBR with a target of 8,000 kbps.
- The spec floor is also 8,000 kbps.
- A document-heavy film with many static frames undershoots the target by design.
- So 7,944 kbps is the expected outcome of the pin, not an E11 fault. Record it for v2.12.

## Conditions

1. **No one edits the run record.**
   - It is kept exactly as the box wrote it, FAILs included.
   - No re-run on the same record to swap FAILs for NOT_APPLICABLE (for example, omitting `--stills-dir`).

2. **full_render is recorded as blocked by a frozen-gate limitation, released by owner ruling.**
   - The ruling names the five check ids and their measured values: offsets, ink 0.017 at frame 84, 7,944 kbps, the flash at t≈28.4 s, and the scan windows from t=510.23 s.
   - It cites the frame evidence and is bound to the final.mp4 sha256.
   - It is episode-only and expiring.

3. **The owner's own viewing explicitly covers t≈28.4 s and t≈510 s at full speed.**
   - This answers the one-person-cover gap: the coordinator both wrote the scan and adjudicated its flags.

4. **Upload private only, and only the exact sha256 named in the ruling.**
   - The final_package rules don't check that link, so the person who uploads checks it by hand.

5. **v2.12 backlog items:**
   - the bitrate target equals the floor;
   - no waiver path exists for run-record outcomes;
   - `--adjudications` is never passed to check_render.

## Adjudications I'd question

**Item 3 (ink at frame 84).**
- The check calls frame 84 the "landed" frame, but the coordinator says it is mid-move.
- If the manifest says the page has landed while the camera is still moving, the issue is a timing mismatch, not ink. Text or highlight cues may then lead the settle, and that could be viewer-visible.
- **What would settle it:** the frame at the manifest's landing time and the frame where motion actually stops. If they match within a few frames, I accept the adjudication.

**Items 1–2:** accepted. The zoom deliberately targets the narrated row, not the page centre.

**Item 5 and the scan windows:** accepted on the description.
- **What would change it:** the per-frame mean-luminance trace across each flagged window. More than about three opposing swings of 10% or more within one second over a large area would be real flashing, whatever the frames look like as stills.

## What would change my vote

- **To A:** a tooled, signed path that gates and records an externally re-encoded file, if one exists outside this pack. Item 4 could then be fixed for real.
- **To B:** the item 3 timing check showing the camera visibly still moving after cues land.
