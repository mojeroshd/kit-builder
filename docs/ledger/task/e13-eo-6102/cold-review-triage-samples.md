# E13 samples video cold review — Gemini web route (D13) + coordinator triage

Run: 2026-12-03 ~00:01–00:03 EST, gemini.google.com, new chat, standard Auto
mode. File reviewed: e13-samples-review.mp4 (CRF 28 encode of e13-samples.mp4,
sha256 bcd8ea8725a0fe0da0af7735c572e00ea3232cf4f756f5681bd7655e1289527c).
Prompt: the fixed video cold prompt verbatim. Excerpt map was built from the
sealed shotlist BEFORE this review (build/samples-excerpt-map.md).

## Findings and triage (all timestamps checked against the excerpt map)
- 00:00–00:03 E13_05 "pans over unrelated headlines; viewer doesn't know which
  document": the shot IS the publication evidence; the gold headline is
  complete and dominant from the first frame (fix-round framing, verified on
  start/mid/final stills). The "generic title card" is the word-by-word
  statement reveal, the settled grammar. REJECTED.
- 00:04–00:06 "wall of tiny print, no highlight": the following EO-text shot;
  settled DocPage grammar (banded lines are the read target). REJECTED.
- 00:07–00:18 E13_09 counter "scrambles, stock template": frame grabs prove
  the counter counts through real values ($3,550,720 → $723,552,751 →
  $760,000,000) and holds the final. Settled NumberCard design, gold on dark
  is the series palette. REJECTED.
- 00:19–00:31 E13_20 map "jittery drift": the drift is the library's standard
  seed-drift camera (measured PSNR 11.1 dB across the shot, smooth by
  construction; the same camera ran E11/E12). Review-encode softness at 1 fps
  sampling reads as jitter. Noted for the owner's own viewing — his eyes
  govern motion. REJECTED on construction evidence.
- 00:32–00:41 E13_33 chart "animates past the spoken step to 1971/1973":
  BY DESIGN — the chart's job is the full statutory staircase (the owner's
  rule: a chart must add information beyond the spoken words); its later
  steps are claim-bound (C51/C52) and the episode's Echo returns to them.
  "1971/1973 labels stacked": frame-verified on the final still — the two
  year labels sit in two rows, both legible; the two points are distinct.
  "Axis labels faint": legible at full size ($0–$50). REJECTED.
  Noted design point: the 1837 ($20.67) and 1971 ($38.00) points carry dots
  without value labels (the lab's label selection: anchor, revaluation,
  final). Considered and kept; flagged to the owner at delivery.
- 00:42–00:55 E13_35 QuoteCard "attribution late; words on screen don't match
  the speech for several seconds": the shot carries ONE cue (E13_049); the
  quote reveals word-synced as it is spoken (preflight word-sync PASS), and
  the attribution follows the quote in the template's grammar. The lead-in
  seconds over the dust backdrop are the cue's own first half (the statement
  sentence) — mechanics verified; the pacing feel is the owner's call at
  viewing. REJECTED as a defect; flagged at delivery.
- 00:56–01:07 E13_45 chart "continues to $12,760M after the narration's
  figures": same design as E13_33 (full claim-bound series, final held
  3.49 s). Axis labels legible at full size. REJECTED.
- 01:08–01:10 E13_53 Fort Knox "abrupt, ~2 s": the shot's true window is
  2.08 s — flagged at design time and carried honestly; in the episode it
  sits inside its beat. Owner's call at viewing.
- Sound: "no music" — by construction (samples carry the sealed narration
  only; the bed is mixed at full render). "Flat delivery" — the sealed
  single-take voice, settled. "Narration vs visuals out of sync" (general) —
  word-sync passed at preflight (771 words); no frame evidence offered.
  REJECTED.

## Outcome
No accepted defects. The samples file stands as delivered; the scene_sample
stage is recorded on this review + the stills review. Owner viewing follows.
