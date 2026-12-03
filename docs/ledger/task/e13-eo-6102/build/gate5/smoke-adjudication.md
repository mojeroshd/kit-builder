# E13 Gate 5 — smoke adjudication candidates (2026-12-03, render subagent)

Smoke on the box (SegA only, full-mode path: 7 chunks, 5,742 frames,
joined SegA.mp4 185,689,503 B): packaging, clean package-lock npm ci,
verify-inputs, bundle, chunk render and join all clean. check_render
rc=1 with 8 FAILs in 3 classes. Every class was verified against the
rendered film / packet records by the render subagent; dispositions
below are CANDIDATES for the coordinator — no waiver is asserted here.

## Class 1 — doc_zoom_centre ×4 (E13_08, E13_25, E13_32, E13_43) — FALSE POSITIVE (proven)

All four shots are pan-v moves. The checker's centre test compares
_eff_zoom (which prefers doc.cam's `to` state — the END of the pan)
against the doc-box centre; a pan-v landing is off-centre by design.
Numerical proof from the packet manifest (docs/ledger/task/e13-eo-6102/
manifest.json): the recorded `zoom` centre EQUALS the doc bbox centre
for all four shots —
E13_08 (960, 496.8) = (960.0, 496.8); E13_25 (960, 540) = (960.0, 540.0);
E13_32 (960, 496.8) = (960.0, 496.8); E13_43 (960, 540) = (960.0, 540.0).
Identical mechanism and proof to the E12 smoke adjudication (Class 2,
2026-12-01). Checker defect already on the v2.12 list: scope the centre
test to push-in moves; judge pan-v by its travel rules.

## Class 2 — highlight oracle ×3 (E13_01 §2, E13_04 §9, E13_18 §4) — FALSE POSITIVE (frame-verified)

The oracle reported "band not visible" (delta 0.0) at SegA frames 363,
1232, 5413. The three accused frames were extracted from the box's
rendered SegA.mp4 and viewed by the render subagent (kept at
runtime/e13/full-render/frames/hl-363.jpg, hl-1232.jpg, hl-5413.jpg):
- frame 363 (E13_01): the gold band is fully painted over the Section 2
  passage, larger than the text with margin.
- frame 1232 (E13_04): the band is fully painted over the Section 9
  penalty passage.
- frame 5413 (E13_18): the band is fully painted over the Section 4
  passage.
Same root cause as E12 Class 1: the oracle's reference frame falls
outside the band's lifetime (band spans the shot). Checker defect
already on the v2.12 list: the reference frame must stay inside the
shot (pre-draw frame); the item-6-remainder spec already names the
band-off render of the same shot/frame as the oracle.
Observation for the coordinator (not a FAIL): the frozen band renderer
draws the passage as per-line strips with hairline seams — visible in
all three frames. Pre-existing frozen behaviour, seen in Gate 4 stills;
flagged against the owner's one-clean-band ruling for the final review.

## Class 3 — photo_motion E13_07 — REAL gate/design conflict (adjudication candidate)

"E13_07: camera path 0.200 / scale travel 0.000 below the floor
(0.14 / 0.1) — the shot reads as frozen." E13_07 is the 1933 bank-run
PhotoCard. Its camera is a deliberate pure pan (scale 1.0→1.0,
tx +10→−10) set at Gate 4 because the face gate's resolution floor
(derived face width ≥ 96 px) caps magnification on this plate: the
recorded face's derived width falls below the floor for any scale
above ~1.0, so no push-in is legal on this shot. The path travel
(0.200) clears its floor; only the scale-travel floor fails. The shot
does move (a 20-unit pan across the run crowd); it does not read as
frozen. Root cause: two frozen gates impose contradictory demands on
this plate — face-resolution forbids the zoom that photo-motion
requires. Candidate dispositions for the coordinator: (a) accept as a
named adjudication (the pan satisfies the motion intent; the scale
floor's purpose — avoiding a frozen read — is met by the pan), or
(b) rework the shot (different plate / different treatment) — a Gate 4
change requiring re-preflight. The render subagent recommends (a):
the design intent is documented in the packet and the shot moves.

## Also noted

- gate_outcomes includes one NOT_APPLICABLE: the determinism
  spot-check did not run (no --stills-dir passed to the join) — the
  same accepted pattern as E12's smoke (5 PASS / 1 NOT_APPLICABLE /
  0 FAIL on join-proof gates there).
- final_gates on the smoke SegA (standalone, --plan-frames 5742
  --audio-master mix.wav): FAIL (9) — read with care, most items are
  structural properties of a VIDEO-ONLY segment intermediate, not of
  the assembled film:
  * "no audio stream", av_parity FAIL (a=0.00 vs v=191.40), "loudnorm
    unmeasured", "sync_offset unmeasurable" — SegA.mp4 carries no
    audio by design; the master is muxed at final assembly. Expected
    on a segment; the assembled film is the real subject of these legs.
  * "media: moov not before mdat (faststart)", "media: edit list
    (elst) present" — segment concat intermediates are not
    faststart-packaged; the assembly re-mux is. Re-check on the film.
  * "media: average video bitrate 7759 kbps below floor 8000 kbps" —
    the known bitrate class (Hark B1): document-heavy VBR undershoot.
    E12's film measured 7,901 kbps and was accepted by the owner
    episode-only. The E13 figure that counts is the ASSEMBLED film's;
    if it lands below 8,000 it joins the adjudication list with the
    E12 precedent. (The guaranteed-floor encode mechanism is item-6
    remainder programme work, not an episode fix.)
  * "flash: 4 non-exempt flashes within 0.300s (edges 17.767–18.067s)"
    — SegA 17.767s is episode frame ~533, the first frame of E13_04;
    the four edges span that shot's opening 0.3s. Listed verbatim for
    the coordinator. NOTE: the owner has CLOSED the F-1 flash topic
    (no work, no time, no tokens) — this line is reported as a gate
    outcome on this film only, with no investigation performed or
    recommended by the render subagent.
  * flash leg timing: 1,872s of the smoke's final_gates — the full
    film's final_gates will take roughly 3x that for this leg.

## Smoke disposition (render subagent)

PATH PROVEN end to end on the box: packaging with the clean lock,
npm ci, verify-inputs, bundle serve, chunk renders, join, check_render,
final_gates all execute. No render-path defect found. The full render
was launched on the same driver at 2026-12-03T09:33:54Z with SegA's
chunks carried; the FAIL classes above travel to the coordinator as
adjudication candidates alongside the full film's own gate outcomes.
