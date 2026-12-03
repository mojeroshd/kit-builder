# E13 Gate 5 — fix round 1 record (2026-12-03)

Scope: the three ACCEPTED defects from the final cold review
(runtime/e13/cold-review/cold-review-triage.md, items A1–A3),
plus the geometry correction the first fix build required.
Fix build commit: a63cf18. Geometry correction commit: cb7dd29.
Original film (untouched, runtime/e13/full-render/final.mp4):
sha256 7782558ac145b5dd51e69590d38365ed4e1fe3f2c7beb6e6c84d61a561ddfc02.

## The three fixes (a63cf18)

- A1 — E13_11 (89.102–99.502 s): the backing page showed Ch. 47
  (Posheng Yen) behind the peacetime question. spec.py focal for
  doc-res-preamble → (0.50, 0.96) with the S9b camera override
  scaleFrom 1.24 → 1.38, framing Ch. 48 (H.J.Res. 192).
- A2 — E13_23: doc-thomas focal → (0.50, 0.82), framing Title III
  + Sec. 43 (the Thomas Amendment); the AAA §41 orchard page no
  longer sits behind the gold-ownership line and the Title III
  heading is no longer cut at the bottom edge.
- A3 — AnimatedLineChart (episode-branch builder): the plot's
  left edge is inset by the widest y-tick label, so Chart B's
  Y-axis labels render inside the plate (E13_45's labels were
  57 px outside the plate at 1080p; E13_33's by 3 px).
  FLAGGED for the chart re-landing on main, with the friction-258
  band_none fix.

## Geometry correction (cb7dd29)

The a63cf18 build passed the validator but still_preflight FAILED
at geometry on E13_11 and wrote no record (the render route
refuses to start without one):

  preflight-fix1.log: E13_11: focal (0.5, 0.96) lands outside the
  image at some camera scale (lands (0.49, 1.07) at scaleFrom
  1.24; a focal must stay inside the frame at both ends of its
  camera move — E7_29 class).

Correction, focal only (camera and all other shots untouched):
doc-res-preamble focal (0.50, 0.96) → (0.50, 0.862), chosen with
the toolchain's geometry_check.mjs run standalone against
candidate values for E13_11 (asset doc-res-preamble.jpg,
2273×3479). The binding end is the final scale (scaleTo 1.38):
vv = 0.5 + scale·(fy − 0.5) must stay ≤ 1.0, so fy ≤ 0.86232.

  y=0.90  FAIL (lands 1.05 at scaleTo 1.38)
  y=0.87  FAIL (lands 1.01)
  y=0.865 FAIL (lands 1.00)
  y=0.863 FAIL (lands 1.00)
  y=0.862 PASS — the closest passing value to 0.96; the full
          62-shot geometry check passes with it.

Windows at 0.862: start ≈ [0.58, 0.88], final ≈ [0.60, 0.86] in
page coordinates; Ch. 48 (page y ≈ 0.66–0.84) stays fully inside
at both ends. E13_11's three stills were deleted, re-rendered
and viewed: Ch. 48's heading and gold-clause preamble are the
legible subject in the start, mid and final frames (Ch. 47's
closing lines remain only at the top edge of the start frame).

## Validator + preflight verdicts

Frozen validator on the rebuilt shotlist (verbatim):
"VALIDATOR PASS: 62 shots, 75 cues covered exactly once, 60
unique assets, all text within limits, all holds satisfy D6 —
text fidelity (v2.7 A3): 34 statements, 1 quotes checked against
the locked narration; 0 adjudicated differences".

still_preflight on the clean tree at cb7dd29 — every layer PASS:
validator, layout (1080p and 960×540), geometry, word-sync
(771 words in 31 words-mode shots), assembly (34 statements),
window-gates (plate_lead/text_hold/band_draw/count_window/
first_reveal all pass), asset-mix (text-page flat backing 29.4%),
stills pack, band-fit (3 banded shots), face-overlap (61 backed
shots, 43 protected faces, 8 adjudicated). Record written:
build/gate5/preflight-record-fix1.json (file sha256
98c8a4ee10facaccde26fbe2173f6b0489e6e19de90d15a394006c451b5f8e26;
record self-hash eb444b6032d5…, verified with --verify-record).

## Re-render (box boxes-render-proj3-fork-ce64d1bb26b7)

Changed inputs pushed into the extracted tree and sha256-verified
on the box: project/src/data.json, project/src/frozen/SYNC.json,
project/src/frozen/animated-line-chart.mjs, gates/shotlist.json,
gates/manifest.json, gates/preflight-record.json.
package_render_inputs.py --verify-inputs: PASS ("preflight record
verified (self-hash + shotlist binding; package derives FULL)").
The 6 affected chunks and their .evidence.json/.pkthashes were
deleted (SegA-001800-002699, SegA-002700-003599, SegB-000900-001799,
SegB-003600-004499, SegC-000900-001799, SegC-001800-002699); the
driver then re-rendered all 21 chunks — chunk evidence binds the
changed manifest, so kept chunks failed verification and were
re-derived (fail-closed by design). Driver unchanged, no smoke.
Driver start 2026-12-03T17:50:32Z, film written 18:22Z, driver
end 2026-12-03T22:13:25Z. Watcher hook e13-render-watch armed
after a dead-state dry run (death branch verified).

## New film

runtime/e13/full-render-fix1/final.mp4 (the original film was
NOT overwritten):
  sha256 33acd28aaf797cb8348d1fb98b9216cd7db88141a8797b6c6be3e4fbf86c8caf
  602,343,440 B; 17,713 frames; 1920×1080; 30 fps; 590.44 s.
Pulled in 786,000-byte base64 slices; the assembled local copy
is byte-identical to the box file (whole-file sha256 match) and
ffprobe-verified locally (17,713 frames counted).

## Gate verdicts on the new film (verbatim, inside render_chunks)

join_proof: 17/17 PASS. Determinism spot-check: NOT_APPLICABLE
(the accepted E11/E12 pattern).

check_render: overall FAIL — 9 failures, the identical set the
coordinator ruling already adjudicated for the original film
(same shots, same frames, same values):
  - E13_08, E13_25, E13_32, E13_43: doc zoom centre is not the
    document centre (×4)
  - E13_01 (frame 363), E13_04 (frame 1232), E13_18 (frame
    5413): highlight proof — band not visible (oracle delta
    0.0 < 6.0) (×3)
  - E13_07: photo motion gate — camera path 0.200 / scale
    travel 0.000 below the floor (0.14 / 0.1)
  - E13_22: docpage content floor — landed page near-blank
    (ink fraction 0.018 < 0.02) at frame 883
Full summary: build/gate5/check_render-outcomes-fix1.json.

final_gates: checks: frame_count=PASS av_parity=PASS
silence=PASS black=PASS loudness=PASS media=FAIL flash=FAIL
sync_offset=PASS. FINAL GATES FAIL (2):
  - media: average video bitrate 7948 kbps below floor
    8000 kbps
  - flash: 4 non-exempt flashes within 0.300s (edges [17.767,
    17.867, 17.967, 18.067]; > 3 in 1s counting only flashes <
    366.663 ms from a neighbour)
Measured: frames=17713/17713, vdur=590.43, adur=590.44,
silence_events=0, black_events=0, LUFS=-14.71, TP=-1.61,
vbitrate=7947.5kbps. Full record: build/gate5/run-record-fix1.json
(run record unsigned — the box holds no seal key; same condition
as the original render).

## What this record does NOT decide

No failure touches the three fixed shots (E13_11, E13_23,
E13_33, E13_45). Every FAIL above repeats an item already
adjudicated in build/gate5/coordinator-ruling.md for the
original film. Extending that ruling to the new film sha
(33acd28a…) and the publication steps that follow are the
coordinator's.
