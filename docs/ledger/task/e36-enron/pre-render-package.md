# E36 Enron — pre-render package (STOP: no render, no upload)

Title: **Enron's Bosses Sold. Workers Were Locked In.** Thumbnail text: **LOCKED IN**.
EndCard NEXT: **MADOFF** (unproduced; catalogue queue after Enron).
Branch: `episode/e36-enron`. Catalogue: `in_production` = Enron collapse.

## Narration + mix
- Voice: `gemini-3.8-flash-tts`, Charon, style "Investigative, conversational", two parts (cues 1–48 / 49–96), seam chapter "The Bosses Sell".
- Master: 585.95 s, last spoken word ends 584.265 s, seam silence 279.17–280.59 s.
  - master wav sha256 `9666b322d87d9a1a7e08457f9386981326a5a589bba8923dbc6d21789eba88c0`
  - master mp3 sha256 `4aa4a8543225e3efda4d642bab5b52d4e4e41c20fc1108454c1eb65d47e1c65e`
- ASR (Groq whisper-large-v3, word timestamps): 96/96 cues matched, ratio 0.951. Numbers verified in the word stream ($90.75, 20,000, $60B, $30M). Accepted ASR spelling variants only: Sherron→"Sharon", Andersen→"Anderson", Fastow→"Fasto", Chewco→"Chuko", Dynegy→"Dynagy".
- Mix: 590.95 s (master + 5 s EndCard), sha256 `c50eeb743a0da587b70437af355eae466569d0cbac8d771f769950dcbb767f92`.
  Track LITE BRITE – Density & Time (music-bank rotation E36, 1077.08 s, no next track needed).
  REL −14.29 dB (target −13.83 ±1.0), LUFS −14.71 (target −14.5), TP −1.59. Record: `build/mix-record.json`.

## Shotlist
- 46 narration shots + EndCard (E36_47, NEXT MADOFF), 96 cues covered exactly once.
  sha256 `5cad713ce1734c95895f6c40deda7304e558b9b38c1f646d7899cd38edac936d`.
- Templates: PhotoCard 17, PhotoFull 1 (flat 18/46 = 39.1% ≤ 55%), NumberCard2 7, QuoteCard 7,
  AreaCompare 6, KineticStatement 3, WaterfallChart2 2, UnitGrid2 1, SlopeChart2 1, DocPage 1.
- Cinematic Floor: 5 non-cut transitions on asset shots, parallax on E36_04 (Dabhol backdrop,
  2 layers), camera_path on E36_02 and E36_22, DocPage E36_31 with measured passage band on the
  worker-retirement hearing title excerpt, 7 QuoteCards.
- 24 unique assets, no repeats. Unused pool items: Andersen revenue chart (no unit) and two flat
  stock-chart jpgs (rejected as presented charts/backings).
- Charts exact with units: share price waterfall $90.75 → −$90.49 → $0.26; revenue $100B vs worth
  OVER $60B; loss $618M vs equity cut $1,200M; Lay bargain $27 vs mid-November UNDER $10;
  Chewco required 3% vs UNDER 1.5%; Fastow AT LEAST $30M vs Kopper AT LEAST $10M; UnitGrid 3%
  outside equity; Skilling sales $15.5M vs OVER $70M; Lay 2001 sales OVER $70M + OVER $20M =
  OVER $90M; sentences Skilling 24→14 years, Fastow 6 years.
- Honest captions on modern/substitute photos (HQ skybridge 2009, Houston skyline 2009, NYSE floor
  as Kinetic backdrop, Moss Landing 2012, SEC building 2009, Dabhol Enron-built photo 2010,
  Watkins 2004, Lay/Skilling 2004 mugshots, hearing covers 2002 with band_none declarations).
- Stills: 141 (3 per shot) in `runtime/e36/scenes/stills/`, contact sheets in `runtime/e36/sheets/`,
  all viewed; defects fixed class-wide (Kinetic nodes off faces, portrait framing, plate overlap).

## Gates
- Validator: **PASS** — 47 shots, 96 cues exactly once, 24 unique assets, 7 quotes checked against
  locked narration (`build/validator-verdicts.json`).
- still_preflight (`--source production`): **PASS exit 0**, all core layers PASS
  (asr-binding, validator, layout ×2, geometry, word-sync, assembly, chart-plate-margin,
  photo-motion, spec-parity, stills pack, band-fit, face-overlap, zoom-framing, endcard,
  audio-denylist). Only advisory: window_gates first_reveal (7 findings, non-blocking, six-gate rule).
  Record: `build/preflight-record.json`, output: `build/preflight-output.txt`.
- Claims C01–C34 in `claim-ledger.csv`; banned claims enforced (`banned-claims.json`): blackout was
  pre-scheduled (Northern Trust→Hewitt, freeze from close 26 Oct 2001), ~89% of 401(k) stock was
  employee-purchased, match restricted until age 50, no single hidden-debt total, Lay died before
  sentencing (conviction vacated), Andersen conviction reversed 2005, Skilling final sentence
  14 years, mark-to-market not illegal per se, ~4,000 jobs immediately.

## Packaging caveat
- Interim thumbnail `publication/thumbnail.jpg` 1280×720 "LOCKED IN" over Enron HQ night photo,
  sha256 `182b81ff608181b0a81f747740abae2096df66e6b3bac443a2c9c01cba626c6e`, with 320×180/160×90
  previews. This is NOT the Flow thumbnail: Google Flow Nano Banana 3 ×4 still to produce before
  publishing (browser work).

## STOP
No render dispatched (Hark hotfix not merged), no upload. Next steps are the parent's call:
Neon (Google 1, Deeper analysis→Neon, Thinking High) pre-render review, Flow thumbnail,
then Render #1 when cleared.
