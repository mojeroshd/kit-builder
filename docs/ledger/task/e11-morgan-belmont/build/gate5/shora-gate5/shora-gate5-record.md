# شورا — E11 Gate 5 disposition of 5 gate FAILs (record)

Prompt: shora-gate5-prompt.md (4,506 bytes). Evidence: gates-adjudication.md.
Options: A = seal with adjudication + bitrate re-encode fix; B = redesign +
re-render; C = waivers only (incl. bitrate).

## Votes

### Xingchi Sol — A (2026-11-30, via Codex; shora-gate5-xingchi.md)
Conditions: episode-only expiring waiver for items 1–3 and 5 with shot/time
identifiers, frame evidence, scan results and adjudication in the packet;
raw FAILs preserved alongside the waiver. Item 4 via route (a), then ALL of
final_gates on the exact new deliverable; any leg FAIL → stop and report.
Then bind evidence + deliverable hash into the record, record full_render,
final check, upload private. Reasoning: A corrects the real bitrate miss and
re-proves the deliverable while using the established waiver mechanism for
frame-adjudicated checker failures that show no viewer defect. No basis in
the supplied evidence to reject the adjudications.

### ML.ai Opus 5.5R — UNAVAILABLE (provider outage)
### ML.ai GPT 6.1R Sol — UNAVAILABLE (provider outage)
ML.ai paused its service ~8 h (crypto-mining abuse cleanup) until ~20:30 UTC
2026-11-30; the sign-in browser task was stopped by the owner and the chats
never started (0 credits used). Per the owner's instruction (2026-11-30
12:42 EST: «میتونی از مدل‌های دیگه داک استفاده کنی»), two substitute voices
run on Duck's other models (browser task 8c306a3e; strongest GPT + strongest
non-Opus model, exact names to be reported).
### Duck Opus 5.5 — A (2026-11-30; verbatim in shora-gate5-duck.md)
Conditions: waiver episode-only, named items, expiring, registered like W4,
each item with its frame evidence in the packet; route (a) re-runs EVERY
final_gates leg incl. flash, and the item-5 waiver holds only if the new
file's flash results are identical (frozen hit ~28.4 s; scan shows only the
dissolve windows) — anything new → stop and report; the waiver must NOT
touch the bitrate floor (sealed record must show a measured PASS ≥8,000);
items 1–3 recorded as checker-vs-frame disagreements for a later library
look (library stays frozen).
Its three evidence challenges were settled by measurement the same day
(see gates-adjudication.md, "Duck's evidence challenges"): item 5 holds
with luminance numbers (max whole-frame step 0.0022, no red); item 3's
"mid-move" phrasing was corrected — frame 84 is the landed frame,
checker-exact ink 0.0174, page is faded handwriting (calibration class);
items 1–2 landing frames show the band/passage fully inside the frame.
### Hark — C in substance, as an owner ruling and not a machine seal
(owner-forwarded 2026-11-30; verbatim in shora-gate5-hark.md)
Its five code claims were VERIFIED by the coordinator against kit-wt-e11
@ episode/e11: (1) `_final_gates_binding_errors` requires exactly one
final_gates:final = PASS and refuses ANY blocking sibling outcome; it never
consults exceptions-register.json — no waiver hook reaches run-record
outcomes (W4 worked because D15 is a stage-attestation rule). (2)
final_gates.py header: "fail-closed, no adjudication". (3) "adjudications"
occurs NOWHERE in render_chunks.py — check_render's ADJUDICATED path is
never fed. (4) render_chunks gates only the final.mp4 it assembled itself;
no tooled path gates+signs an external re-encode — hand-writing its PASS
into the record is the F-4 laundering path. (5) B also fails: redesign
leaves item 5, and a higher-bitrate re-render means changing the frozen
pin ENCODE_VIDEO_BITRATE = "8M" (render_chunks.py:800, verified) — a
library change. Item 4 root: pin target (8,000 VBR) EQUALS the floor
(8,000); a document-heavy film undershoots by design → library defect,
v2.12. Conditions: record untouched (no edits, no FAIL→NOT_APPLICABLE
re-runs); full_render recorded as blocked by a frozen-gate limitation,
released by an owner ruling naming the five check ids + measured values,
citing frame evidence, bound to the film's sha256, episode-only, expiring;
the owner's viewing explicitly covers t≈28.4 s and t≈510 s at full speed;
upload private only, exact sha256, hand-checked; v2.12 backlog (bitrate
target=floor; no waiver path for run-record outcomes; --adjudications
never passed).
Hark's two settling tests were RUN by the coordinator (see
gates-adjudication.md): item 3 — motion stops exactly at frame 75 =
land_s, the checker frame 84 is settled (its acceptance condition met);
item 5 — frame-mean traces at 28.4 s and 510.246 s show NO opposing
swings ≥10% (its change-condition not met). Its "to A" condition (a
tooled signed path for external files) does not exist in the pack.

### Owner-forwarded votes ×2 — A (other AIs, not Hark — owner clarified
2026-11-30 12:50 EST: his forwards for a "Hark prompt" come from several
AIs he runs it on; only the last of the three was Hark's. Hark is
connected to the project GitHub, which is why its vote carried checkable
code citations; verbatim in shora-gate5-fwd-a1.md and shora-gate5-fwd-a2.md)
Both: waiver for 1–3 and 5 + route (a) re-encode + full final_gates
re-run; stop if any leg fails. Neither addresses the seal mechanics.

### Duck substitute voices — both A (2026-11-30, Duck.ai; owner's
instruction after the ML.ai outage)
- GPT-6 Luna — A: waiver for 1–3 and 5 with frame evidence; re-encode +
  full final_gates re-run; stop if any gate fails.
- Claude Sonnet 5.5 — A with conditions: route (a) on the new file, old
  master's hash kept in the packet; narrow W4-pattern waiver naming each
  item; item 5 needs frame-level verification of the OTHER TWO scan
  windows before sealing + the 28.4 s window viewed frame by frame
  (done: luminance trace, max step 0.0022); item-3 wording pinned (done:
  correction recorded). Its change-conditions (band clipping on landing
  frames; a real large-area swing at 28.4 s; a non-dissolve scan window)
  are all answered by the measurements except the two pending windows.
FINAL COUNT: A ×6 (Xingchi, Duck Opus, fwd-A1, fwd-A2, Luna, Sonnet),
C-substance ×1 (Hark). Synthesis below stands: the A premise is
mechanically false in the frozen code; Sonnet's open condition (verify
windows 2–3) is adopted into the C execution — upload waits for those
traces, and the decision reopens if either shows real flashing.

## SYNTHESIS + DECISION (coordinator, 2026-11-30): C in substance (Hark's route)
Count: A ×4 (Xingchi, Duck Opus, fwd-A1, fwd-A2), C-substance ×1 (Hark).
The A majority shares one factual premise — that a registered waiver can
reach these FAILs and that a re-encode's PASS can be honestly recorded.
Hark checked the frozen code and the premise is false on all three points
(verified by the coordinator, citations above). A preference cannot
outvote a mechanism: A as written is not executable without either
breaking the freeze or fabricating the record (F-4). B is likewise
unexecutable (leaves item 5; bitrate fix = frozen-pin change). The only
honest executable disposition is Hark's, and it preserves the A voters'
core intent: no redesign of viewer-clean shots, no fabricated green,
the one real miss (bitrate) fixed at its root in v2.12 instead of
papered over on this episode.
EXECUTION: (1) run record untouched; (2) an owner-ruling document in the
E11 packet names the five check ids + measured values, cites the frame
evidence + this record, binds sha256 1618b198e2c1cc29e2a86c2e534c9398d0e10e3bed8a9724d84992b7bb175e6f, episode-only, expires 2027-02-28;
full_render stands as blocked-by-frozen-gate-limitation released by
that ruling; (3) the film uploads PRIVATE as-is (exact sha, hand-checked
by the coordinator — F-8) and the owner's viewing is flagged to cover
t≈28.4 s and t≈510 s at full speed; (4) v2.12 backlog gains the three
items; (5) the pre-staged fix-bitrate.sh is NOT run (superseded).
Pending scan windows 2–3: traces to be appended when the exact recompute
finishes; if any shows real flashing by Hark's test, this decision
reopens before upload.

## EXECUTION COMPLETE (2026-11-30)
- Windows 2–3 traced (521.33, 562.07): single shot transitions, zero
  opposing swings — decision stands, no reopening.
- Owner ruling written to the packet and committed (8ad35d8):
  docs/ledger/task/e11-morgan-belmont/gate5-owner-ruling.md.
- Final frame check PASSED: 152 frames (2 per shot × 76) from the
  delivered film viewed by the coordinator, no defects
  (runtime/e11/full-render/final-check/final-check.md).
- Publication package committed (0d2bae6).
- Film SHA-256 re-verified by hand immediately before upload:
  1618b198e2c1cc29e2a86c2e534c9398d0e10e3bed8a9724d84992b7bb175e6f.
- VIEWING UPLOAD DONE: video id 7QME_fMHDCY, channel verified
  UC60bHFNe0g4hlUEC1dyTdog, privacyStatus private, UPLOAD_RECORD binds
  the same sha256, approved: false. Captions attach at final_package
  (the tool binds them to the sealed record — Batch 16 Class U).
- Render box slept (boxes-render-proj3-fork-ce64d1bb26b7).
- Awaiting the owner's viewing + verdict. On approval: final_package
  (captions + tags read-back, thumbnail from his renders, schedule
  16:00 America/New_York next free slot) and his two manual Studio
  steps flagged once (A/B Test & compare, location).
