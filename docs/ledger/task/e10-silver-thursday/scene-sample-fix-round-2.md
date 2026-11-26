# E10 — SCENE_SAMPLE fix round 2 (2026-11-25/26)

Status: **both fixes applied, all gates re-run PASS, sample
re-rendered, published and download-back verified. STOPPED before
the seal** — the coordinator re-reviews the changed windows and
gives the seal go-ahead. No seal was recorded.

## Fix 1 — E10_31 backing swap (photo-gavel → 1978 NYSE floor)

- `photo-gavel` → **`photo-nyse-floor-1978`**: the NYSE trading
  floor photographed by **Bernard Gotfryd, 1978**, Library of
  Congress item 2020738134 (LC-DIG-gtfy-08593), **public domain**
  ("no known restrictions"). Source: the coordinator-approved
  `runtime/e10/scenes/fix2-candidates/candidate-4.jpg`
  (4914×3341). The LOC transparency scan carries a black film
  border with rounded corners (edge-strip means 2.8–8.5 vs 74.3
  at centre), so the asset was cropped to the true photo area,
  box (100, 200, 4814, 3231) → `photo-nyse-floor-1978.jpg`
  (4714×3031, q95). All four edge strips and all four corners
  were re-verified photographic at full resolution — no border
  survives at any frame edge (the cover crop is full-width, so
  no border can enter the frame).
- On-screen credit, exactly: **"Bernard Gotfryd · Library of
  Congress (public domain)"**. Template (KineticStatement),
  statement, timings and duration unchanged; only the backing
  changed. Focal {x: 0.5, y: 0.45} — keeps the statement plates
  on the crowd/monitor band; the largest detected face in the
  photo sits below the plates, clear of them (face supplement
  below).
- `photo-gavel` is now unreferenced, exactly as `photo-beaufort`
  was in round 1; the film still uses every remaining asset at
  most once (validator: 57 unique assets).
- Identity read (pool record, from viewing the photo): a
  crowded 1978 NYSE floor — period CRT monitors, paper-strewn
  floor, post number "11"; no legible text beyond tiny ticker
  screens and the post number; all faces are small crowd faces.

## Fix 2 — highlight-band containment on all banded DocPage shots

Owner-caught defect (2026-11-25): the yellow band clipped the
letters of the passages it marks. Owner's ruling: the band must
be slightly LARGER than the text — full text inside with a safe
margin on every side, covering only the spoken lines.

**Root cause.** The shipped bands were exactly equal to the
pool `text_block` records, and the band-fit gate (margin
0.02 of page width, capped at half the recorded line pitch)
certified them — but the recorded blocks under-measure the true
ink (the L416 mechanism). On E10_37 the block was not merely
tight: it had been pitch-sliced from a wrong anchor and covered
the lines FOLLOWING the quoted sentence (the L413 pattern — the
gate certified a band sitting ~2.6 lines too low).

**Method.** For each banded shot the passage's printed lines
were identified against the locked narration, then each line's
true ink extent was measured directly on the page image
(speckle-filtered ink at paper−40, the toolchain measurer's own
conventions; columns that are ink in >45% of rows — scan-border
strips — excluded). The pool `text_block` was replaced with the
honest union of those extents (tool strings in the records
disclose the re-measure), and the band was set to the block
expanded per side by min(brief margin, gate cap − ε, neighbour
gap − safety), so no side ever covers a neighbouring line.

Per-shot results (page fractions; margins = band − block):

| shot | old block → new block | band margins L/T/R/B | neighbour clearance |
|---|---|---|---|
| E10_08 | x0 0.1765→**0.1399** (the "1/" marker was excluded), y 0.8198–0.8916 kept, x1 0.7945 kept | .0098/.0046/.0098/.0046 | above .0113, below .0359 |
| E10_12 | [0.1059, 0.6665, 0.798, 0.7599] → **[0.1055, 0.6659, 0.7992, 0.7554]** (all four sides had sliced ink; "necessary"'s final "y" verified at full res) | .0096/.0032/.0096/.0009 | above .0013, below .0012 |
| E10_15 | [0.1278, 0.7531, 0.8231, 0.8146] → **[0.1274, 0.7528, 0.8369, 0.8113]** ("July"'s "y" and line 4's descenders were cut) | .0096/.0046/.0096/.0015 | above .0110, below .0012 |
| E10_29 | [0.1661, 0.4448, 0.8423, 0.5739] → **[0.1653, 0.4445, 0.8665, 0.5820]** (right edge under-measured by .0242 — cut "in"/"an" line endings; bottom sliced line 9) | .0099/.0047/.0099/.0003 | above .0134, below .0012 |
| E10_37 | [0.1335, 0.4632, 0.8806, 0.6879] → **[0.1335, 0.3034, 0.8813, 0.5422]** — moved UP to the quote's own four lines | .0109/.0042/.0109/.0042 | above .0012, below .0012 |

**Deviations from the brief's margin targets, disclosed:**

1. **Horizontal margin ≈1.0% of page width, not 1.5%.** The
   band-fit gate caps band−block at min(0.02, ½·line_pitch_x);
   on these pitch-recorded pages the cap is ≈0.0101–0.0113, so
   1.5% is unrepresentable without failing the gate. Achieved:
   0.0096–0.0109 per side. Containment — the owner's hard
   requirement — is fully met.
2. **Vertical margins are neighbour-gap-limited on the
   tight-leaded pages.** The brief's 0.3× line height is
   achieved wherever a paragraph gap exists (E10_08 both sides;
   the tops of E10_12/15/29). Between body lines the blank gap
   is only ~0.002–0.005 of page height, so the bottom margins
   of E10_12 (0.0009), E10_15 (0.0015), E10_29 (0.0003) and both
   E10_37 margins (0.0042 vs a 0.0188 target) are the maximum
   that touches no neighbouring ink. Every margin is positive
   and every neighbour clearance is positive (table above).
3. **Recorded line counts corrected** where the original tool
   records were wrong: E10_12's passage is 6 printed lines
   (record said 7), E10_15's is 4 (record said 5 — the 5th line
   is the next sentence and is NOT banded).
4. `doc-brokers-018.png` carries an 8 px solid-black scan
   border at its right edge (columns 2552–2559, 100% ink);
   excluded from the measurement (the measurer's BORDER case).

**Acceptance — per-shot band containment verdicts** (on the
rendered 1080p probes, stills re-extracted from the re-rendered
chunks; each verdict read visually on a band crop AND computed
arithmetically through the layout's own page→frame transform —
check frames + numbers in `runtime/e10/scenes/fix2-checks/`):

- **E10_08 — PASS.** All 5 footnote lines inside with margin
  (frame px L/R 6.2, T/B 3.8); the "1/" marker now inside; the
  separator rule above and the "- 5 -" folio below stay outside.
- **E10_12 — PASS.** All 6 lines inside (L/R 6.3, T 2.8, B 0.8
  frame px); first letters and "necessary"'s "y" no longer
  sliced; lines above/below outside (clearance ~1 px).
- **E10_15 — PASS.** All 4 lines inside (L/R 6.3, T 4.0, B 1.3
  frame px); the next sentence's line stays outside.
- **E10_29 — PASS.** All 9 lines inside (L/R 6.5, T 4.1, B 0.3
  frame px — the bottom margin is a hairline: line 9's
  descenders and line 10's ascenders leave only ~1.3 frame px
  of blank between them, and the band takes the top of it
  without touching line 10).
- **E10_37 — PASS.** The band now sits on the quote's own four
  lines ("…The Hunts told Bache Group representatives they /
  had nine million ounces of unencumbered bullion stored in /
  London and offered three million ounces to Bache Group in /
  lieu of margin, which Bache Group accepted."), all ink inside
  (L/R 16.9, T/B 2.3 frame px); the lines above and below stay
  outside (clearance 0.7 frame px).

## Gate outcomes (verbatim, on the fixed build)

- build_manifest 1080p: `manifest OK: 61 shots, 360 elements`
- build_manifest 540p: `manifest OK: 61 shots, 360 elements`
- validate_shotlist **--narration**: `VALIDATOR PASS: 61 shots,
  87 cues covered exactly once, 57 unique assets, all text
  within limits, all holds satisfy D6` + `text fidelity (v2.7
  A3): 33 statements, 3 quotes checked against the locked
  narration; 0 adjudicated differences`
- word_sync_audit: `PASS — every word reveals at its spoken
  onset; no stale elements` (703 words in 32 words-mode shots;
  4 adjudication pairs bound, sha256 da19076334e1…)
- still_preflight **--narration** — ALL LAYERS PASS:
  `validator / layout / layout PASS at 960x540 (v2.10, D3) /
  geometry / word-sync PASS (703 words in 32 words-mode shots)
  / assembly PASS (33 statement(s) re-assembled in narration
  order) / window-gates PASS (plate_lead=pass, text_hold=pass,
  band_draw=pass, count_window=pass, first_reveal=pass) /
  asset-mix measured (text-page flat backing 34.0% of runtime,
  subject 29.4%) / stills pack PASS / band-fit crops verified
  (5 banded shot(s), edge strips content-checked in the pack) /
  face-overlap PASS (44 photo shot(s), 1 subject face(s), 0
  adjudicated depiction(s))`
  New record: `runtime/e10/scenes/preflight-record.json`
  (record_sha256 **da696928be2a4c51c2d71b3233aa69885879a164a98d29e6aaa002272ea917f1**,
  self-hash verified with `--verify-record`), copy in this
  packet. It binds the FIXED shotlist (sha256
  bf004c4ac474315cf7753a97de77c14adda31d4bdc7dad95c0c8fa902cc955ad)
  and pool (6b1a857c5b5ff7addbe9f1ff8ad2769a5086022e7a4eb81e1901e2860bed1c18);
  **narration_sha256
  55323f1f7cd0672c467ef28f25201a527f3b2ce1c7e2c3567ca6d5644d143cf8**
  — identical to the text_lock seal, as required.
- Process note: still_preflight consumes existing probe stills
  (it does not render them). The first run of this round
  therefore bound the pre-fix stills for the changed shots; the
  stills were re-extracted from the newly rendered chunks
  (73 stills) and the preflight re-run — the record above binds
  the fresh stills. The preflight also needs the runtime
  Python 3.13 + `runtime/kitdeps313` on PYTHONPATH (the system
  Python 3.12 has no cv2; the face layer fails closed without
  it, as designed).

## Face-overlay supplement

`runtime/e10/scenes/face-overlay/face-overlay-fix2.json`:
E10_31 only, same shape as face-overlay.json (which is NOT
overwritten) — raw backing at native resolution
(`face-overlay/raw/photo-nyse-floor-1978.jpg`), the shot's
plate boxes in 1920×1080 frame coordinates, plus a
`raw_face_check` block: YuNet (yunet-2023mar, threshold 0.6)
on the raw backing at 4714×3031, detections mapped to frame
coordinates through the cover crop, plate + eye-band coverage
measured per face. **30 faces detected; the largest (28.7×36.8
frame px) sits at frame y 770, clear of all plates. 7 small
crowd faces (largest 23.2 frame px wide, ~1.2% of frame width)
intersect the statement plates** — a focal sweep (0.30–0.70)
shows the two largest of them sit in the photo's vertical
middle and intersect the stacked plates at EVERY focal
position; they are blurred background crowd texture under a
frosted plate, not subject faces. The shipped face gate
passes: 0 subject faces on this shot.

## Stills pack (rebuilt from the new probes)

Probes for the shots overlapping the eight re-rendered chunks
were re-extracted into `runtime/e10/scenes/stills/`. Pack
rebuilt at `runtime/e10/scenes/stills-pack/` (21 sheets, 61
shots):

- The pack tool's printed hash: pack_sha256
  21c031a886e2dd53cf64ce13c073ff708c21ed6cf84a13fdb6094548a5969936
  — identical to the pack hash the new preflight record binds
  (its internal pack build is byte-identical).
- **Disclosed post-build fill (same as round 1):** the tool's
  chart extractor reads no values for LineChart, so the values
  were filled from the shotlist props verbatim — E10_18:
  `JUL 1979 $9.00`, `JAN 1980 $35.00`; E10_40: `JAN 17 $50.00`,
  `JAN 22 $34.00`, `MAR 10 $40.55`, `MAR 27 $10.80` — and
  pack.json's questions_sha256 updated to match
  (68ff330f3defce81f73361d1633b3ea014880a6e9b0ef81e1a6f9616a5a11e53
  — the same filled-questions hash as round 1; no
  question-bearing shot changed this round). Final standalone
  pack_sha256:
  **88f05d5de81273653d9abb114c2a59f103ee62440419e2a65fdf50a74e4a7571**.
  No sheet image changed in the fill.

## Samples package + Actions render

- Package: `package_render_inputs --samples`, sha256
  **3479014b16b4369a345f7ea7454083ee4703ac31c91e80a0fd294bd8508263da**
  (194.9 MB). Its samples-record binds the fixed shotlist
  (bf004c4a…), pool (6b1a857c…) and manifest
  (0700c671ada0e862d55a62f705cfc69200d413d069a10ac99d2273f8f6c008e4);
  the packaged data.json carries the NYSE-floor asset and the
  corrected E10_37 band, and no `photo-gavel`.
- Published as prerelease **e10-samples-fix2-20261125**:
  https://github.com/mojeroshd/kit-builder/releases/tag/e10-samples-fix2-20261125
  (assets: render-inputs-samples.zip + e10-sample.mp4).
  Sample download:
  https://github.com/mojeroshd/kit-builder/releases/download/e10-samples-fix2-20261125/e10-sample.mp4
  **Publish-route note:** `gh release create`/`upload` failed
  against this repo (404 / "release not found" on the CLI's
  lookup path) although the same token reads the repo and its
  releases fine; the release was therefore created, populated
  and published through the REST API directly (draft → asset
  uploads → PATCH publish). Asset sizes on the release match
  the local files byte-for-byte (zip 194,892,533; mp4
  497,061,334), and the sample was download-back verified
  (below).
- Actions run **45771727088** (dispatched 2026-11-26T06:56:50Z
  via the API, inputs_sha256 = the package hash above): in
  progress at report time — plan + 11 of 22 jobs success, 0
  failed at last check; its join verdict is read by the
  coordinator before the seal.
- **Round-1 run verdict, read this round (it was still open
  when round 1's report was finalized):** run **45751941223**
  completed with conclusion **failure** — plan and all 21 chunk
  jobs success; the **join job failed** on exactly one gate:
  `check_render [D] D:E10_37:highlight: FAIL — highlight proof
  E10_37: band not visible at frame 5351 (warmth delta 3.8 <
  6.0)` — the misplaced E10_37 band this round corrects. The
  round-2 run's join re-tests the same gate on the fixed data.

## Sample file — verification on the shipped file

- **`e10-sample.mp4`, sha256
  4bfcd0652b845b59777d1d128a9045b1cde161f8c0a6c7fa24ce56a519afb131,
  497,061,334 bytes, 562.433 s, 1920×1080 + AAC, 16,873
  frames.** Assembly: the eight re-rendered chunks (SegA and
  SegB frames 1800–5399 each) were spliced frame-exactly
  (stream copy at the segments' 900-frame keyframe boundaries)
  into the round-1 segment joins; segment frame counts
  re-verified: 5629 + 5699 + 5545 = 16,873. The round-1
  sample's audio stream was carried over bit-identical —
  stream MD5 **916456f61b09f5279f58ebccb0d98c8c** in both
  files — so round 1's audio measurements hold unchanged
  (−14.88 LUFS, true peak −1.57 dBTP, REL −13.61 dB).
- **Download-back verification:** the shipped asset was
  downloaded back from the prerelease; its sha256 and size
  match the local assembly exactly (the round-1 double-
  assembly lesson applied: the SHIPPED file was verified, not
  a local path).
- Content checks (frames pulled from the final file itself;
  each is pixel-identical to the preflight probe still it is
  compared against, so the still-based verdicts above hold on
  the shipped file):
  - **E10_31 midpoint (frame 9397, ~313.2 s):** the 1978 NYSE
    floor fills the frame edge-to-edge — no film border at any
    edge or corner; statement plates over the crowd; credit
    bottom-left reads "Bernard Gotfryd · Library of Congress
    (public domain)". ✓
  - **Fully-drawn band frames** for E10_08 / E10_12 / E10_15 /
    E10_29 / E10_37 (each shot's final probe frame): all
    pixel-identical to the verified stills. ✓
  - **Splice points** (frames 1799→1800 and 11028→11029
    viewed): continuous camera motion across both joins — no
    glitch, no duplicated or dropped frame. ✓

## Skill sync

The kit repo's canonical channel-taste copy
(`skills/channel-taste/SKILL.md`) was identical to the local
custom-skills copy except for one missing checklist line; the
highlight-containment line added locally tonight ("Is the band
slightly larger than the text it marks…", owner ruling
2026-11-25) was applied to the repo copy verbatim and is part
of this commit.

## Housekeeping notes

- `TOOLCHAIN/FROZEN_FORMAT_V1/src/limits.mjs`: the
  whitespace-only tool edit **did** recur this round (the
  `band_fit_margin_frac` line's indentation, of all lines —
  a node tool in the manifest/measure chain re-emits the
  file). It was whitespace-only (verified with `git diff -w`)
  and restored; git status at commit time shows only the
  packet files and the skill. No frozen library file was
  edited by this run.
- `runtime/tmp`: 9.2 GB at this run's start; two stale
  tempfile dirs were deleted before rendering and the renders
  completed without disk pressure. (One of the deleted dirs
  held disposable E7-era temp plate PNGs — scratch, not
  records.)
- Measurement scripts and diagnostics for Fix 2 live at
  `runtime/e10/scenes/fix2-*.py` / `fix2-*.json`, check frames
  at `runtime/e10/scenes/fix2-checks/` (band crops, final-file
  frames, `containment-verdicts.json`).
