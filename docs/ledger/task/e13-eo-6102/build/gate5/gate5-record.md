# E13 Gate 5 — full render record (2026-12-03, render subagent)

Route: Boxes.dev box (project boxes-render-proj3, box
boxes-render-proj3-fork-ce64d1bb26b7), run dir /home/boxes/e13run.
The Actions go-live condition (full past-episode parity re-render)
is unmet, so E13 rendered on the box per the route decision.

## Audio master (built locally, recipe = E12's, fail-closed verified)

mix.wav sha256 4672f7d22fac1262a100d21cabe290aef359b0dd1a540755fde9a2e4c88718c1
(56,681,678 B, 590.433 s): narration = sealed E13 single-take master
padded to the design length; bed = "Density & Time" by EBB at the
settled offset, self-levelled, one constant gain solved closed-loop;
one-bus loudnorm. Verified by the build script's own fail-closed
checks and independently re-measured: LUFS −14.71 (target −14.5
±0.5), true peak −1.79 dBTP (≤ −1.0), bed-to-narration REL −13.51 dB
(approved −13.83 ±1.0; delta +0.32). No SFX, no synthesis, no
follower. Full report: build/audio-report.json.
Process note: the build needed three launches — the first two
collided after a runtime restart made the first look dead when it was
not (post-mortem in the coordinator's hands; the stems were verified
intact before the final clean run, which converged at gain −19.12 dB).

## Inputs

inputs.zip sha256 9ae111735e8ca0c903ec7e1c552fc98eb14673d895c4d81f61128cba44eb4c76
(105,332,238 B): pilot project (91 files, no node_modules) + plan.json
(SegA 5742, SegB 5947, SegC 6024 = 17,713 frames; the shotlist totals
590.41 s = 17,712.3 frames — a 1-frame rounding in prep data,
accepted) + gates (shotlist/manifest/preflight-record, all hash-equal
to the sealed Gate 4 record's bindings). package-lock.json generated
in a clean directory holding only package.json — zero "link": true
entries (the E12 poisoned-lock lesson). toolchain.tgz sha256
52d9019e176821aaf56dd30622fb110b93af637e4b47a25cd8fff966e2b10bb0
(tools/ + src/ from episode/e13's TOOLCHAIN/FROZEN_FORMAT_V1).
All five pushed files were sha256-verified on the box (mix.wav needed
one re-push after a part landed corrupt; the re-push verified).

## Smoke (before the full render, same driver)

SegA only, full-mode path: extract, npm ci rc=0, verify-inputs rc=0,
7 chunks rendered + joined (SegA.mp4 185,689,503 B), check_render and
final_gates both executed. Smoke wall 07:21:33Z → 09:20:01Z
(includes box pauses). Verdict: PATH PROVEN — no render-path defect.
Its gate FAILs are analysed in build/smoke-adjudication.md.

## Full render

Driver launched 2026-12-03T09:33:54Z, ended 14:39:43Z (wall
5h 05m 49s, box pauses included). SegA's 7 chunks carried from the
smoke; 21 chunks total (7 per segment), segments joined, final.mp4
assembled with the audio master at 10:05Z. Guardians: watcher hook e13-render-watch
(5-min poll, dead-state dry-run verified before arming) + keep-alive
cron e13-box-keepalive (5-min box contact, self-removing at
driver.done). No stall or death occurred; no relaunch was needed.

## Film

final.mp4: 601,858,272 B, sha256
7782558ac145b5dd51e69590d38365ed4e1fe3f2c7beb6e6c84d61a561ddfc02
(box-measured; the pulled local copy was verified slice-by-slice
against the box manifest and whole-file against this hash).
17,713 frames, 1920×1080, 30 fps, 590.43 s with audio.

## Gate verdicts on the film (verbatim)

check_render (inside render_chunks): 27 gate outcomes, 9 FAIL —
  - E13_08, E13_25, E13_32, E13_43: doc zoom centre is not the
    document centre (×4)
  - E13_01 (frame 363), E13_04 (frame 1232), E13_18 (frame 5413):
    highlight proof — band not visible (oracle delta 0.0 < 6.0) (×3)
  - E13_07: photo motion gate — camera path 0.200 / scale travel
    0.000 below the floor (0.14 / 0.1)
  - E13_22: docpage content floor — landed page near-blank (ink
    fraction 0.018 < 0.02) at frame 883
final_gates (inside render_chunks, 6,020 s):
  checks: frame_count=PASS av_parity=PASS silence=PASS black=PASS
  loudness=PASS media=FAIL flash=FAIL sync_offset=PASS
  FINAL GATES FAIL (2):
  - media: average video bitrate 7941 kbps below floor 8000 kbps
  - flash: 4 non-exempt flashes within 0.300s (edges [17.767,
    17.867, 17.967, 18.067]; > 3 in 1s counting only flashes <
    366.663 ms from a neighbour)
One NOT_APPLICABLE (determinism spot-check; no --stills-dir at the
join — the same accepted pattern as E11/E12).

## Adjudication candidates (coordinator decides; no waiver asserted)

Full analysis in build/smoke-adjudication.md and
build/full-adjudication-addendum.md. Summary:
- doc_zoom_centre ×4 — PROVEN false positive (all pan-v; manifest
  zoom centre == doc-box centre numerically for all four; E12
  precedent, same checker defect).
- highlight ×3 — PROVEN false positive by frame viewing (bands fully
  painted at the accused frames; frames kept in build/frames/).
  Same oracle defect as E12.
- photo_motion E13_07 — real gate/design conflict: the face gate's
  resolution floor forbids any push-in on this plate; the deliberate
  pure pan (path 0.200, above its floor) was the Gate 4 design. The
  shot moves; only the scale-travel floor fails.
- docpage ink E13_22 — marginal metric miss (0.018 vs 0.02) on a
  frame-verified DENSE statutes page (Gold Reserve Act §2 legible in
  the accused frame; frame kept in build/frames/).
- bitrate 7,941 < 8,000 — the known encode class (Hark B1); E12's
  film measured 7,901 and was accepted by the owner episode-only.
  The floor mechanism is item-6-remainder programme work.
- flash cluster at 17.767–18.067 s (E13_04's opening) — listed
  verbatim only. The owner has closed the F-1 flash topic; no
  investigation was performed or is recommended.

## Run record

out/run-record.json (box copy, UNSIGNED — the box holds no seal key;
sha256 b0e2c1a92e6cd7a404983069af87157355da2d1d856d30a16ee228e5727f0fa5)
is archived at build/run-record.json for the coordinator's
verification/sealing at the full_render stage record. Working layer
(drivers, push/pull scripts, audio build + report, adjudication
files, probe frames) archived under build/ with this record.
