# E10 — SCENE_SAMPLE fix round 1 (2026-11-25/26)

Status: **both coordinator fixes applied, all gates re-run PASS,
sample re-rendered and verified. STOPPED before the seal** — the
coordinator re-reviews the changed sheets and gives the seal
go-ahead. No seal was recorded.

Provenance: the first fix agent applied the data fixes, regenerated
the manifests, ran the validator + word-sync audits and re-rendered
the two affected chunks, then ended without a report and without
committing. This finishing run verified that state file-by-file
(hashes below), completed the remaining steps (stills pack,
preflight, packaging, Actions dispatch, sample assembly +
verification, this report) and committed. Nothing was redone that
had verifiably been done.

## The two fixes

1. **E10_18 (LineChart) — the JAN 17 $50.00 point is removed.** The
   chart now holds exactly the two points its spoken line covers:
   JUL 1979 $9.00 → JAN 1980 $35.00. The $50 peak belongs to
   E10_40's chart (which still carries it). Shotlist diff is this
   deletion only.
2. **E10_33 (PhotoCard) — backing replaced.** `photo-beaufort`
   (a NASA satellite view captioned "BEAUFORT, SOUTH CAROLINA",
   arbitrary for the line) → **`photo-nyse-facade`**: the New York
   Stock Exchange building (18 Broad Street) — a close view of the
   marble pediment sculpture group above the gold facade lettering
   "…STOCK EXCHANGE". Card title now "NEW YORK STOCK EXCHANGE";
   focal y 0.40 → 0.45; PhotoCard form and the shot's timings
   unchanged. The beaufort asset is used nowhere else and is simply
   no longer referenced; every asset in the film is still used
   exactly once (validator: 57 unique assets).

   Identity/rights of the new asset (pool record): photograph by
   Ryan Schwark (2024), Wikimedia Commons "NYSE facade.jpg",
   **CC0 1.0**; credit on screen: "Ryan Schwark · Wikimedia
   Commons (CC0)". Identity read: no people, no company banner, no
   legible text other than the exchange's own name, which supports
   the line — E.F. Hutton was a New York brokerage extending credit
   inside that market. The coordinator viewed the raw file himself
   and confirmed the read before this run.

## Gate outcomes (verbatim, on the fixed build)

- build_manifest 1080p: `manifest OK: 61 shots, 360 elements`
- build_manifest 540p: `manifest OK: 61 shots, 360 elements`
- validate_shotlist **--narration**: `VALIDATOR PASS: 61 shots, 87
  cues covered exactly once, 57 unique assets, all text within
  limits, all holds satisfy D6` + `text fidelity (v2.7 A3): 33
  statements, 3 quotes checked against the locked narration; 0
  adjudicated differences`
- word_sync_audit: `PASS — every word reveals at its spoken onset;
  no stale elements` (703 words in 32 words-mode shots; 4
  adjudication pairs bound, sha256 da19076334e1…)
- still_preflight **--narration** — ALL LAYERS PASS:
  `validator / layout / layout PASS at 960x540 (v2.10, D3) /
  geometry / word-sync PASS / assembly PASS (33 statement(s)
  re-assembled in narration order) / window-gates PASS
  (plate_lead=pass, text_hold=pass, band_draw=pass,
  count_window=pass, first_reveal=pass) / asset-mix measured
  (text-page flat backing 34.0% of runtime, subject 29.4%) /
  stills pack PASS / band-fit crops verified (5 banded shot(s)) /
  face-overlap PASS (44 photo shot(s), 1 subject face(s), 0
  adjudicated depiction(s))`
  New record: `runtime/e10/scenes/preflight-record.json`
  (record_sha256 aa8486e39c0b…, self-hash verified with
  `--verify-record`), copy in this packet. It binds the FIXED
  shotlist (sha256 04adecaa589938b2d588af0e9c522030fdec5b5d2f96d1c8b1bfc5a3eb0a1dbd)
  and the narration hash is unchanged:
  **narration_sha256
  55323f1f7cd0672c467ef28f25201a527f3b2ce1c7e2c3567ca6d5644d143cf8**
  — identical to the text_lock seal, as required. The face layer
  passed as shipped: the NYSE pediment figures are statues and no
  depiction adjudication row was needed or written.

## Stills pack (rebuilt from the new probes)

New probes were rendered for the shots overlapping the two
re-rendered chunks and merged into `runtime/e10/scenes/stills/`
(183 = 61 × 3; the pre-fix E10_18 probes are kept in
`stills-backup-fix1/`). Pack rebuilt:
`runtime/e10/scenes/stills-pack/` (21 sheets, 61 shots).

- The pack tool's own printed hash: pack_sha256
  d4a231421bf9486f28e277e03b728958442cfd6977bd381d3af61a2dc691a704
  — this is also the pack hash the new preflight record binds
  (its internal pack build is byte-identical).
- **Disclosed post-build fill:** the tool's chart extractor reads
  no values for LineChart (the same gap the ShareDonut precedent
  fills from shotlist props), so questions.json left both charts'
  expected values empty. Per the coordinator's brief, the values
  were filled from the shotlist props verbatim (label + valueText)
  — E10_18: `JUL 1979 $9.00`, `JAN 1980 $35.00`; E10_40:
  `JAN 17 $50.00`, `JAN 22 $34.00`, `MAR 10 $40.55`,
  `MAR 27 $10.80` — and pack.json's questions_sha256 was updated
  to match (68ff330f3defce81f73361d1633b3ea014880a6e9b0ef81e1a6f9616a5a11e53).
  Final standalone pack_sha256:
  **e0224d570ebc02f8b327f04075ad5e86aac78b3efdd110d12ed0f0f6fdcbc6ca**.
  No sheet image changed in the fill; only the two expected-value
  lists differ from the preflight-bound pack.

## Face-overlay supplement

`runtime/e10/scenes/face-overlay/face-overlay-fix1.json` (the
first fix agent's file, renamed from `-supplement` to the briefed
name): E10_33 only, same shape as face-overlay.json — raw backing
at native resolution (`face-overlay/raw/photo-nyse-facade.jpg`)
plus the shot's plate boxes in 1920×1080 frame coordinates. The
original face-overlay.json is untouched.

## Samples package + Actions render

- Package: `package_render_inputs --samples`, sha256
  **d5846a10cca34c5b5dcd235fa8f5cd012ee7124cb121d48da59c6e49ec9d3e8c**
  (190.8 MB). Its samples-record binds the fixed shotlist
  (04adecaa…) and the fixed manifest
  (779edb70f169ff63807ed0a76b3a62c6bc16b6894a01b5f46aabe49aa48f8ebd);
  the packaged data.json carries exactly one "JAN 17" (E10_40's
  point) and the NYSE asset.
- Published as prerelease **e10-samples-fix1-20261125**:
  https://github.com/mojeroshd/kit-builder/releases/tag/e10-samples-fix1-20261125
  (assets: render-inputs-samples.zip + e10-sample.mp4).
  Sample download:
  https://github.com/mojeroshd/kit-builder/releases/download/e10-samples-fix1-20261125/e10-sample.mp4
- Actions run **45751941223** (dispatched 2026-11-26T03:55Z,
  inputs_sha256 = the package hash above): the plan job and
  **all 21 chunk jobs are success, 0 failed**; the join job was
  still in progress when this report was finalized (its verdict
  is read by the coordinator before the seal). (The original
  build's run 45740295465 is still in progress separately; it
  renders the pre-fix package and its verdict does not bear on
  this round.)

## Sample file — verification on the shipped file

- **`e10-sample.mp4`, sha256
  bf9dea3c71d2639d6d9062ba833b384f512500a42c869d876f63821bb607438a,
  490,363,425 bytes, 562.433 s, 1920×1080 + AAC, 16,873 frames.**
  Assembly: the two re-rendered chunks (SegA frames 4500–5399,
  SegB frames 3600–4499) were spliced frame-exactly into the
  local segment joins (segment frame counts re-verified:
  5629 + 5699 + 5545 = 16,873) and the original sample's audio
  stream was carried over — the fixes touch picture only.
  **Assembly incident, disclosed:** the splice was assembled
  twice (a first attempt backgrounded by the environment
  finished after the verified foreground assembly and
  overwrote the local path); the file actually uploaded to the
  prerelease is the second assembly (490,363,425 bytes, the
  sha above), not the first (481,729,339 bytes). The
  coordinator therefore downloaded the shipped asset back and
  re-verified IT directly: its sha matches the second assembly;
  the frames pulled from it at 168.5 s and 329.5 s are
  byte-identical to the verified check frames; and its audio
  stream is bit-identical to the original shipped sample
  (stream MD5 916456f61b09f5279f58ebccb0d98c8c, both files), so
  the audio measurements below hold for the shipped file.
- Audio (loudnorm analysis; the shipped file's audio stream is
  bit-identical, see above): integrated
  **−14.88 LUFS** (−14.5 ± 0.5 ✓), true peak **−1.57 dBTP**
  (≤ −1.0 ✓). The bed/narration ratio for this identical audio
  stream was measured in the original build as **REL −13.61 dB**
  (approved −13.83 ± 1.0 ✓).
- Content checks (the two changed windows re-pulled from the
  shipped file itself; byte-identical to the first assembly's
  check frames):
  - **168.5 s** (E10_18): "SILVER — THE CLIMB" completes at
    **$35.00** (JAN 1980) from $9.00 (JUL 1979) — no $50 point. ✓
  - **329.5 s** (E10_33): NYSE facade PhotoCard, title plate
    "NEW YORK STOCK EXCHANGE", CC0 credit bottom-left. ✓
  - **150.5 s** (first splice point, checked on the first
    assembly): the E10_15 document page reads clean and
    continuous — no splice glitch. ✓

## Housekeeping notes

- `TOOLCHAIN/FROZEN_FORMAT_V1/src/limits.mjs`: the whitespace-only
  tool edit the coordinator restored before this run did **not**
  recur; git status at commit time shows only the packet files
  (shotlist.json, pool.json, preflight-record.json, this report).
  No frozen library file was edited by either fix agent.
- During the local splice, ffmpeg hit the VM disk quota:
  `runtime/tmp` had grown to ~45 GB of disposable Remotion
  webpack-bundle temp dirs from the render runs. ~36 GB of those
  temp bundles were deleted (named work dirs left untouched) and
  the splice then completed; this is also the likely shape of the
  first fix agent's two failed commands, though that cannot be
  proven from what it left behind.
