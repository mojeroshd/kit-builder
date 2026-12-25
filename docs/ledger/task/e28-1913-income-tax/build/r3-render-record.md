# E28 r3 targeted rebuild — render record (2026-12-25)

Owner order: replace all static d*.jpg text cards/bar charts with real
animated Remotion templates; keep locked narration/claims/photos.
No schedule/close; parent runs 4-reviewer, then private upload.

## Templates (85 shots, d-assets left: none)
PhotoCard 37, KineticStatement 20, TimelineChart2 17, NumberCard2 6,
DocPage 3 (16th Amendment, Form 1040 1913, Liberty poster),
QuoteCard 1 (Cordell Hull), EndCard 1 (NEXT: BONUS ARMY 1932).
Chart titles carry exact figures with units (SURTAX: 6% OVER $500,000;
RETURNS: 357,598 TO 4.4M; REVENUE: $28M TO $1.128B; TAXPAYERS: 7M TO 42M).
First 30s: House chamber photo, kinetic legend-vs-record, gate timeline,
kinetic deliberate machine. Neon r2 content defects fixed: portrait seam
crops (30 assets), poster titles, raw scan borders, matte-padded portraits.

## Renders
- r3 run 51828251730 head ac96130c: core check_render + determinism PASS;
  blocking eye_framing E28_16 + E28_69 only. Film sha256
  7b217cf81c4e5745460d5b3fe2b835e13bf2389d4c63b9dff94da7530d7e7f61.
- r3b run 51839675322 head 13e585f9 (framing only those 2 shots):
  one residual eye_framing E28_69 start face top 0.037. Film sha256
  12b4c98473bc2292c5ccf94db2360bb3cd31f30b73a9f579ed8d0b9a8de5c193.
- r3c run 51849539205 head 04996eff: **completed success** (all gates).
  Inputs prerelease e28-r3c-inputs-04996ef, asset render-inputs-e28-r3c.zip
  verified live before dispatch; inputs sha256
  28075b13dd687cbb3231e85da0f3554f01aa950acc158bae17d39aacd960c1de.
  Inputs prerelease auto-deleted (verified not found); run artifacts
  deleted, count verified 0.

## Final film (r3c, verified on file)
- Path: runtime/e28/render/film-r3c/final.mp4 (737,848,851 bytes)
- sha256: 5a9ed8a7834f9cf1bfaea16d193d5099660b8c6842c2a72d0add9fbbd912c8de
- Duration 574.314667s, 1920x1080, 30fps, 17229 frames
- Loudness input_i -14.89 LUFS, true peak -1.43 dB (mix unchanged:
  EBB–Density & Time cleared music-bank-v1, REL -13.71 dB, no SFX/horn)
- Narration master unchanged sha 2a8ecd60…, 569.29s
- Frames viewed: hook 9.96, E28_16 113.37, amendment DocPage 157.83,
  surtax chart 231.98, Hull QuoteCard 258.66, Form 1040 DocPage 268.18,
  returns chart 346.17, revenue chart 356.51, taxpayers chart 428.20,
  E28_69 poster 457.05, Bonus Army teaser 568.79 — all clean.
- Preflight core PASS (validator/layout/geometry/word-sync/face-overlap/
  zoom-framing/photo-motion PASS; endcard + window first_reveal advisory
  only, same as r2).

## 480p proxy halves (split 287.157s, lineage: r3c final above)
- runtime/e28/render/proxy-r3c/e28-r3c-half1.mp4 287.167s 8,063,341 B
  sha256 69901e99725f284607ee54b05873de066a031b8c7bddca3a17d60ac95ade04e0
- runtime/e28/render/proxy-r3c/e28-r3c-half2.mp4 287.158s 7,466,542 B
  sha256 a5b7df09c28bb2e7c93a3712032407424a7b9b2655a39a2e883e467e7550c79a
  (half2 global timestamps = local + 287.157s)

Not uploaded, not scheduled, not closed. Next: parent 4-reviewer
(Neon/Hydrogen/Helium/Qwen) on proxy halves, then private upload.
