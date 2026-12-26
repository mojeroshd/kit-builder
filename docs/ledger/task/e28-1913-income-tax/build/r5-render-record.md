# E28 r5 render record

- Class-wide complete template labels within proven limits (audit:
  build/r5-stills-audit.md; script build/fix_r5_labels.py).
  Narration/claims facts/archival photos unchanged; claim-ledger
  designated-value formats aligned ($28M, 4.4M, $1.128B, 7M/42M).
  No tool edits.
- Preflight core PASS exit 0 (validator/layout/geometry/word_sync/
  assembly/window_gates/stills_pack/face/zoom_framing; endcard +
  spec_parity advisory only, same as r4). Shotlist 1a83e6eb, 255 stills.
- Inputs prerelease e28-r5-inputs-5f46ed6b, asset
  render-inputs-e28-r5.zip verified live before dispatch, inputs
  sha256 693b143377b98d1c530f82bb9ca56de5644492ef471d26a7a72c47bda1d4c4bd.
- Render run 51885768892 head 5f46ed6b: plan + 6 render batches
  success; join FAILED final_gates eye_framing E28_31 start
  (face top 0.041, eye line 0.055; margins 0.04/0.06) — unchanged
  photo shot, same framing as r4. check_render core B/C/F/G/H/I/J
  PASS, K INCOMPLETE (E28_23 node-0 draw at frame 0), 0 blocking.
  Cleanup success; inputs prerelease deleted (404); all 8 run
  artifacts deleted after download, verified count 0.
- Film runtime/e28/render/film-r5/final.mp4 sha256
  5e74b95e2f34c3f61c9cf27af511bb2168f9def9337ce70118f5c059bdc761e5,
  574.314667s, 1920x1080 30fps 17229 frames, 738,219,421 bytes,
  -14.89 LUFS TP -1.43 (join log). Music/narration unchanged.
- Flagged frames extracted runtime/e28/render/frames-r5/ (22,42,80,
  145,161,172,228,246,301,341,351,421,483,531s); labels complete,
  no truncation (stills audit lists every template shot).
- Proxy 480p halves split 287.157s: runtime/e28/render/proxy-r5/
  e28-r5-half1.mp4 sha 8bc521906dbfefb0034d63fce86b0f654a98b7495c5c087e03941d91f0efbc2d (287.167s),
  e28-r5-half2.mp4 sha bf1772a528b8648a5df22675bdb557b382902f772b28591be337a2c77d4662c3 (287.158s).
- Not uploaded, not scheduled, not closed. Parent: 4-account review,
  then private upload. Open: eye_framing E28_31 final_gates FAIL.
