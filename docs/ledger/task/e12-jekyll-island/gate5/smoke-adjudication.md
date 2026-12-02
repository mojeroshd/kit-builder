# E12 Gate 5 — smoke adjudication (2026-12-01, coordinator)

Smoke run 2 on the box (SegA only, full gate suite): render + join clean
(7 chunks, 5,904 frames, SegA.mp4 194,542,479 B, sha fbf3d5b3…9240d9;
join-proof gates 5 PASS / 1 NOT_APPLICABLE / 0 FAIL). check_render overall
FAIL with 12 blocking FAILs in 2 classes. Both classes frame-verified by the
coordinator against the rendered film itself:

## Class 1 — highlight oracle (7 FAILs: E12_20, 21, 22, 23, 24, 26, 27) — FALSE

check_render's fade-pair oracle differences the frame at band_to−5 against a
"band-free" reference at band_to+1. For every accused shot the band's lifetime
equals the shot length (e.g. E12_24: band frames 0–124, shot = 124 frames), so
band_to+1 is the NEXT SHOT's first frame — a different page. The measured
"warmth deltas" (0.0–4.5 vs the 6.0 floor) are inter-shot palette differences,
not band visibility. E12_20's "no ink on the reference frame" is the same root
cause (the reference is E12_21's page).
Proof from the checker's own probe frames, pulled off the box and viewed:
- fr5056 (E12_24 @ band_to−5): the gold band is fully painted over the spoken
  lines ("…may they be owned by any corporation other than the subscribing
  bank…"), larger than the text with margin, exactly as designed.
- fr4490 (E12_21 @ band_to−5): the band is fully painted over §35's lines.
Frames kept at runtime/e12/full-render/frames/.
Checker defect (v2.12): the oracle's reference frame must stay inside the
shot (use a pre-draw frame), and a band whose lifetime ends with the shot
must not be judged against the next shot.

## Class 2 — doc_zoom_centre (5 FAILs: E12_14, 37, 45, 69, 73) — FALSE

The test compares _eff_zoom (which prefers doc.cam's `to` state) against the
doc-box centre. All five are pan-v moves: cam.to is the END of the pan (the
page's top region), by design not the centre. The manifest's recorded zoom
centre EQUALS the doc-box centre for all five (verified numerically:
E12_14 zoom (960, 496.8) = bbox centre (960.0, 496.8); E12_69 (960, 540) =
(960, 540); 37/45/73 carry the same (960, 496.8) placement). The test's own
comment scopes it to "the push-in's landing"; a pan-v landing is not a
push-in landing. Validator and still_preflight both passed these shots.
Checker defect (v2.12): scope the centre test to push-in moves; judge pan-v
by its travel rules.

## Also found by the smoke

- driver-smoke.sh passed `--plan-frames SegA=5904`; final_gates wants a
  plain int. Smoke-driver bug only — driver-full.sh does not call
  final_gates separately (render_chunks runs its gates at assembly).
- The bitrate pin (Hark B1: encode target "8M" = the 8000 kbps floor) did
  NOT fire on SegA's join checks; it remains a live risk at the assembled
  film's final_gates.

## Disposition

Full render launched 2026-12-01 16:45:33 UTC on the same box (SegA chunks
reused; render is resumable). The 12 FAILs go to شورا as a formal gate
adjudication (E11 precedent) while the render runs; publication stays
gated on that ruling + the owner's viewing. The two checker defects join
the v2.12 programme alongside the bitrate pin and the waiver path — the
smoke just proved, live, why the waiver path matters (Hark finding B1).
