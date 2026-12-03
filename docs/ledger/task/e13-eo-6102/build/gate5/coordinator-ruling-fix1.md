# E13 Gate 5 — coordinator ruling, fix round 1 extension (2026-12-03)

Route: the standing E13 decision — the old شورا-ruling route
(coordinator frame check + ruling), NOT the v2.12 adjudication path.
This ruling EXTENDS build/gate5/coordinator-ruling.md to the
fix-round film. Original film: sha256
7782558ac145b5dd51e69590d38365ed4e1fe3f2c7beb6e6c84d61a561ddfc02
(untouched). New film: runtime/e13/full-render-fix1/final.mp4,
602,343,440 B, 17,713 frames, 590.44 s, sha256
33acd28aaf797cb8348d1fb98b9216cd7db88141a8797b6c6be3e4fbf86c8caf
(sha verified by the coordinator before frame extraction).
All rulings below are episode-scoped to E13 and bound to the NEW
film hash. Fix-round record: build/gate5/fix-round-1.md.

## (a) Fix-round verification — the three accepted cold-review defects, verified IN THE FILM

The coordinator extracted frames from the new film at each fixed
shot's start / middle / end (windows from the sealed shotlist)
at full 1080p and viewed them personally on 2026-12-03. Frames
and the full verification note: runtime/e13/fix1-film-frames/
(verification.md).

- **E13_11 (89.102–99.502 s) — PASS.** The legible subject in all
  three frames is Chapter 48: the `[CHAPTER 48.]` and
  `JOINT RESOLUTION` headings are readable and the Ch. 48
  gold-clause preamble ("Whereas the holding of or dealing in
  gold affect the public interest… payment in gold or a
  particular kind of coin or currency of the United States…")
  is the legible body text, under the credit "Joint Resolution
  of June 5, 1933 · 48 Stat. 112". Ch. 47's closing lines
  (Posheng Yen) remain only at the very top edge of the start
  frame — as already accepted in the fix-round stills — and are
  not the legible subject in any frame. Defect A1 is corrected
  in the film.
- **E13_23 (235.146–243.806 s) — PASS.** The Title III heading
  is framed in full at the top of all three frames: "TITLE
  III—FINANCING—AND EXERCISING POWER CONFERRED BY SECTION 8 OF
  ARTICLE I OF THE CONSTITUTION: TO COIN MONEY AND TO REGULATE
  THE VALUE THEREOF" — no longer cut off at the bottom edge.
  Sec. 43 (Thomas Amendment) is the legible body ("SEC. 43.
  Whenever the President finds, upon investigation, that…").
  The §41 orchard / farm-credit text is not the legible subject
  in any frame. Defect A2 is corrected in the film.
- **E13_33 (323.788–332.988 s) — PASS.** The Y-axis labels
  ($50 / $40 / $30 / $20 / $10 / $0) sit fully inside the dark
  chart plate in all three frames, light text on the dark plate
  with readable contrast against the backdrop throughout the
  draw-on; the final frame holds the complete series
  ($19.39 → $35.00 → $42.22) legibly.
- **E13_45 (438.124–449.744 s) — PASS.** The Y-axis labels
  ($M20,000 / $M15,000 / $M10,000 / $M5,000 / $M0) sit fully
  inside the dark chart plate in all three frames with readable
  contrast (in the original film they sat 57 px outside the
  plate over the bright page); the final frame holds the
  complete series ($4,284M → $8,238M → $12,760M) legibly.
  Defect A3 is corrected in the film.

## (b) check_render / final_gates items — adjudications carry over unchanged

The new film's gate run reproduced the IDENTICAL 9 check_render
items as the original film (same shots, same frames, same
values; build/gate5/check_render-outcomes-fix1.json) plus the
same two final_gates items. Each was already adjudicated in
coordinator-ruling.md; the adjudications carry over to the new
film unchanged:

1. **doc_zoom_centre ×4 (E13_08, E13_25, E13_32, E13_43) —
   REJECTED: checker false positive** (pan-v shots; manifest
   zoom centre equals the doc-box centre numerically).
2. **highlight ×3 (E13_01 f363 §2, E13_04 f1232 §9, E13_18
   f5413 §4) — REJECTED: oracle false positive** (frame-proven
   in the original ruling; band fully painted, passage legible;
   the per-line-strip observation and the v2.12 single-clean-band
   programme note stand as recorded there).
3. **photo_motion E13_07 — resolved by the named ruling in the
   original ruling: the Gate 4 design stands** (face-resolution
   floor forbids push-in; deliberate pure pan 0.200 ≥ its floor).
4. **docpage ink E13_22 (f883, 0.018 < 0.02) — REJECTED as a
   defect on frame evidence** (Gold Reserve Act statutes page,
   dense small type, §2 legible — a marginal metric miss).
5. **determinism spot-check N/A** — the accepted E11/E12 pattern.

## (c) media bitrate — accepted episode-only

final_gates measured an average video bitrate of **7,948 kbps**
against the 8,000 kbps floor. Accepted episode-only for E13,
per the E11/E12 precedent (original E13 film 7,941 kbps accepted
in the original ruling; E12's film 7,901 kbps accepted by the
owner episode-only). The floor mechanism remains item-6-remainder
programme work, not an episode fix.

## (d) flash cluster — listed verbatim, no ruling

flash: 4 non-exempt flashes within 0.300s (edges [17.767,
17.867, 17.967, 18.067]; > 3 in 1s counting only flashes <
366.663 ms from a neighbour).

The owner has closed the F-1 flash topic; no investigation was
performed and no ruling is requested or given.

## Disposition

The fix-round film (sha256 33acd28a…) is ACCEPTED at Gate 5.
The three accepted cold-review defects are verified corrected
in the film itself. The film proceeds on the check-then-show
path: YouTube private upload, owner viewing, then the
publication package. Publication target: Sat 2026-12-05
16:00 ET.
