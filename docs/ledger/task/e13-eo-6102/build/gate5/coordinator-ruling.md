# E13 Gate 5 — coordinator ruling (2026-12-03)

Route: the standing E13 decision — the old شورا-ruling route
(coordinator frame check + ruling), NOT the v2.12 adjudication path.
Film: final.mp4, 601,858,272 B, sha256
7782558ac145b5dd51e69590d38365ed4e1fe3f2c7beb6e6c84d61a561ddfc02.
All rulings below are episode-scoped to E13 and bound to this film
hash. The coordinator viewed the accused frames personally on
2026-12-03 (frames kept in build/gate5/frames/).

## check_render FAILs

1. **doc_zoom_centre ×4 (E13_08, E13_25, E13_32, E13_43) —
   REJECTED: checker false positive.** All four shots are pan-v;
   the manifest zoom centre equals the doc-box centre numerically
   for all four. Same checker defect class adjudicated at E12 (the
   test must scope to push-ins; fix already on the v2.12 list).

2. **highlight ×3 (E13_01 f363 §2, E13_04 f1232 §9, E13_18 f5413
   §4) — REJECTED: oracle false positive.** Coordinator frame
   evidence: at all three accused frames the gold band is fully
   painted over the exact passage, the text sits inside the band
   with margin on every side, and the passage is fully legible.
   The oracle's delta 0.0 is the known oracle defect (E12
   precedent). Observation recorded, not a blocker: the frozen
   renderer draws the band as per-line strips with hairline seams;
   the colour is uniform with no overlapping-colour stacking (the
   E12 §60 defect), and the passage reads as one highlighted block
   — the same renderer the owner approved on E11 and E12. A
   single-clean-band renderer is v2.12 programme work.

3. **photo_motion E13_07 — REAL conflict, resolved by this named
   ruling: the Gate 4 design stands.** The face gate's resolution
   floor forbids any push-in on this plate (derived face width
   <96 px above scale ~1.0); the deliberate pure pan (path 0.200,
   above its 0.14 floor) was the documented Gate 4 design intent.
   The shot moves; only the scale-travel floor fails. No rework.

4. **docpage ink E13_22 (f883, 0.018 < 0.02) — REJECTED as a
   defect on frame evidence.** Coordinator viewed frames 700 and
   883 personally: frame 883 is the Gold Reserve Act statutes page
   (48 Stat. 337), dense small type with §2 legible — not blank,
   not washed out, not a wrong crop. A marginal metric miss on a
   small-type page.

## final_gates FAILs

5. **media bitrate 7,941 kbps < 8,000 floor — episode-only ruling,
   film accepted.** The known encode class (Hark B1); E12's film
   measured 7,901 kbps and was accepted by the owner episode-only.
   The floor mechanism is item-6-remainder programme work, not an
   episode fix.

6. **flash cluster 17.767–18.067 s (E13_04's opening) — listed
   verbatim only.** The owner has closed the F-1 flash topic; no
   investigation was performed and no ruling is requested or given.

## NOT_APPLICABLE

7. **determinism spot-check N/A** (no --stills-dir at the join) —
   the accepted E11/E12 pattern.

## Disposition

The film is ACCEPTED at Gate 5 and proceeds to the final cold
review (fixed-dimension scores) and the check-then-show path:
YouTube private upload, owner viewing, then the publication
package. Publication target: Sat 2026-12-05 16:00 ET.
