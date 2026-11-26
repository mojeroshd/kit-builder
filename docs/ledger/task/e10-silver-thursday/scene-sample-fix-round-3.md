# E10 — SCENE_SAMPLE fix round 3 (2026-11-26)

Status: **the fix is applied, all gates re-run PASS, sample
re-rendered, published and download-back verified. STOPPED
before the seal** — the coordinator dispatches the Actions
run on the round-3 samples package and reads its join verdict
before the scene_sample seal. No seal was recorded.

## Why this round exists

The fix-2 Actions run **45771727088** failed at the join on
exactly one gate: `check_render [D] D:E10_37:highlight: FAIL —
highlight proof E10_37: band not visible at frame 5351 (warmth
delta 4.2 < 6.0)` (round 1's run failed the same shot/frame at
3.8). All other join checks passed.

## Diagnosis (summary)

Full diagnosis:
`runtime/e10/scenes/e37-highlight-proof-diagnosis.md`.
Verdict: **a checker probe-placement defect, not a band
defect.** check_render section D reconstructs the DocPage
camera from the legacy `doc.zoom` record only and never reads
the `doc.cam` record the renderer actually follows. E10_37 was
the sole banded shot whose `cam.to` ≠ `zoom` (a `pan-h` move
at constant z=2.0 ending at centre (371.48, 556.46), while the
legacy zoom record holds z=1.5, centre (942.81, 604.44)), so
the proof sampled a phantom rectangle shifted ~100 px down,
~500 px right and at 1.5× instead of 2.0× scale, with its
"surround" strips overlapping the real band. Measured at the
true rect, the band reads delta 22.8–23.4 at hold and 13.7 at
the probe frame — in family with every passing shot. The band
itself was never weak, misplaced or pale: it sits on the
quote's own four lines at full template strength (fix round 2).

## The fix (episode-side, library frozen)

One line in the episode shotlist: **E10_37
`props.camera_move`: `pan-h` → `pan-zoom`.** For pan-zoom the
layout records the move's end framing AS the zoom record, so
`cam.to == zoom` by construction and the checker's
zoom-only reconstruction becomes the true rect. Band, lines,
crop, timings and every other shot are untouched. (The
diagnosis suggested push-in, which satisfies the same
invariant; pan-zoom was chosen because it preserves a lateral
component toward the band's end framing.)

**Assertion on the rebuilt manifest (1080p):** E10_37 doc
element — `zoom {z 1.5, cx 942.81, cy 604.44}`;
`cam.to {z 1.5, cx 942.81, cy 604.44}` — **equal**;
`cam.from {z 2.0, cx 1532.95, cy 556.46}`, move `pan-zoom`,
land_s 2.5. The 540p manifest agrees (zoom = cam.to =
{z 1.5, cx 471.41, cy 302.22}).
**Adjacency:** E10_37's nearest DocPage neighbours are
E10_29 (push-in) before and E10_53 (push-in) after — neither
uses pan-zoom; the immediate shot neighbours are a QuoteCard
(E10_36) and a KineticStatement (E10_38), so no
adjacent-DocPage-move rule is engaged.

## Gate outcomes (verbatim, on the fixed build)

- build_manifest 1080p + 540p: rebuilt; E10_37 assertion
  above read from them.
- validate_shotlist **--narration**: `VALIDATOR PASS: 61
  shots, 87 cues covered exactly once, 57 unique assets, all
  text within limits, all holds satisfy D6` + `text fidelity
  (v2.7 A3): 33 statements, 3 quotes checked against the
  locked narration; 0 adjudicated differences`
  (log: `runtime/e10/scenes/validate-fix3.log`).
- word_sync_audit: `PASS — every word reveals at its spoken
  onset; no stale elements` (703 words in 32 words-mode
  shots; log: `runtime/e10/scenes/word-sync-fix3.log`).
- still_preflight **--narration** — ALL LAYERS PASS:
  `validator / layout / layout PASS at 960x540 (v2.10, D3) /
  geometry / word-sync PASS (703 words in 32 words-mode
  shots) / assembly PASS (33 statement(s) re-assembled in
  narration order) / window-gates PASS (plate_lead=pass,
  text_hold=pass, band_draw=pass, count_window=pass,
  first_reveal=pass) / asset-mix measured (text-page flat
  backing 34.0% of runtime, subject 29.4%) / stills pack PASS
  / band-fit crops verified (5 banded shot(s), edge strips
  content-checked in the pack) / face-overlap PASS (44 photo
  shot(s), 1 subject face(s), 0 adjudicated depiction(s))`
  (log: `runtime/e10/scenes/preflight-fix3.log`).
  New record: `runtime/e10/scenes/preflight-record.json`,
  record_sha256
  **30dba523dfe313a04523fd2459544b38b21cfce98f5ba893603210623adf6016**
  (self-hash verified with `--verify-record`), copy in this
  packet. It binds the FIXED shotlist (sha256
  9a817aebbd02a965d2a6fd003282313e267458e7d8c1e85e5754893ad8adf3cc),
  the unchanged pool
  (6b1a857c5b5ff7addbe9f1ff8ad2769a5086022e7a4eb81e1901e2860bed1c18),
  manifest 9ea69521c7baa2bf029682cbac631ae2f632ad61c5c01c6f472d93b49bc8a5e6
  and manifest_540p
  6056fe3c7080662c7d696ad43d9a09b5c4ef8aa0d24aef83d24ec72d7940c1e8;
  **narration_sha256
  55323f1f7cd0672c467ef28f25201a527f3b2ce1c7e2c3567ca6d5644d143cf8**
  — identical to the text_lock seal, as required.

## Stills + packs

- **Process catch (the round-2 incident, repeated by the
  previous agent and caught here):** the stills re-extracted
  before this session were taken from the OLD chunks —
  `E10_37__final.png` was pixel-identical to the fix-2
  sample's frame, not the new build's. The 11 probe stills
  falling inside the re-rendered chunk (E10_34 final; E10_35,
  E10_36, E10_37 all three; E10_38 start) were re-extracted
  from the NEW chunk `SegB-004500-005399.mp4`, and
  E10_37__final was then verified pixel-identical to the
  shipped sample's frame and different from the fix-2 frame.
  The committed preflight record binds the fresh stills.
- Preflight-bound pack (in
  `runtime/e10/scenes/preflight-work/stills-pack/`):
  pack_sha256
  **e86d3249afbcb40de95c3c3a5db533d47b30f41f7bbad67a0a13f6c567c6c767**
  — the hash the new preflight record binds.
- Standalone review pack (`runtime/e10/scenes/stills-pack/`,
  21 sheets): the disclosed chart-values fill re-applied to
  questions.json exactly as rounds 1–2 (E10_18: `JUL 1979
  $9.00`, `JAN 1980 $35.00`; E10_40: `JAN 17 $50.00`,
  `JAN 22 $34.00`, `MAR 10 $40.55`, `MAR 27 $10.80`) — filled
  questions sha256
  **68ff330f3defce81f73361d1633b3ea014880a6e9b0ef81e1a6f9616a5a11e53**,
  identical to rounds 1–2 (no question-bearing shot changed).
  Final standalone pack_sha256:
  **fe6a33c534093069eb2396eafa6f49ec8999c3c115ca98856e8f679d5bdd2bc1**
  (sheet-12 carries E10_37's new framing).

## Sample file — verification on the shipped file

- Assembly: only the chunk containing E10_37 was re-rendered
  (`SegB-004500-005399.mp4`, 900 frames, rendered from the
  rebuilt manifest). It was spliced frame-exactly (stream
  copy at the 900-frame keyframe boundaries) into the round-2
  segment joins; segment frame counts re-verified:
  5629 + 5699 + 5545 = **16,873**. The round-1 audio stream
  was carried over bit-identical — stream MD5
  **916456f61b09f5279f58ebccb0d98c8c**, same as rounds 1–2 —
  so the audio measurements hold unchanged (−14.88 LUFS,
  true peak −1.57 dBTP, REL −13.61 dB).
- **`e10-sample.mp4`, sha256
  196be1e0015f0f9af9dbcea854ae2a622c4a8e3c0c4a0df364b718b1bc7063be,
  497,806,925 bytes, 562.433 s, 1920×1080 + AAC, 16,873
  frames.**
- Pixel verification against the fix-2 sample (accurate-seek
  frame extracts): frames in SegA, SegC, SegB head and the
  unchanged chunks are **bit-identical**; differences are
  confined to E10_37's own frames and to E10_38's
  transition-in window inside the re-rendered chunk (its
  frames from SegB-local 5400 on are bit-identical again).
  (An early select-filter comparison appeared to flag the
  first tail frame; accurate-seek extraction showed it
  identical — the select filter's frame counting drifted on
  one file. The −ss results govern.)
- **Download-back verification:** the shipped asset was
  downloaded back from the prerelease; sha256 and size match
  the local assembly exactly.

## Packages + prerelease

- Samples package: `package_render_inputs --samples`,
  sha256
  **b16017c547c0e324fb64bd65ccf808fd662f74dceedc4cf5d9a377d65903d22d**
  (194,905,563 bytes). Its samples-record binds the fixed
  shotlist (9a817aeb…), pool (6b1a857c…), manifest
  (9ea69521…) and pack (e86d3249…), with
  `preflight_record: true`; plan frames SegA 5629 / SegB
  5699 / SegC 5545.
- Published as prerelease **e10-samples-fix3-20261126**:
  https://github.com/mojeroshd/kit-builder/releases/tag/e10-samples-fix3-20261126
  (assets: render-inputs-samples.zip + e10-sample.mp4;
  created, populated and published through the REST API, as
  in round 2 — the `gh release` CLI route still fails
  against this repo). Sample download:
  https://github.com/mojeroshd/kit-builder/releases/download/e10-samples-fix3-20261126/e10-sample.mp4
- **Full-render package rebuilt** from the fixed inputs on
  the normal (non-samples) path:
  `runtime/e10/scenes/package-full/render-inputs-full.zip`,
  sha256
  **1c07f543a478cf81abc49066a770b6db7927acbfa7a797cd57b2021a8164d302**.
  Verified: its `gates/` contains the NEW preflight-record
  (record_sha256 30dba523…) and **no** samples-record.json.
  This supersedes the round-2-staged full package
  (0bcc7967…) — the coordinator dispatches the full render
  with THIS hash after the seal.

## v2.11 root-fix note (library round, not this episode)

check_render section D must reconstruct the DocPage camera
from `doc.cam` when present (cam.from → cam.to over the same
spring/land window the renderer uses), falling back to the
legacy zoom path only when no cam record exists; add negative
fixtures with pan-h and pan-v shots whose zoom ≠ cam.to
proving the proof samples the cam rect (and a pan-zoom
mid-move probe case). Optionally move the late probe out of
the band's 5-frame fade-out (probe at min(frames.to − 6,
draw.to + 0.25)) as calibration hardening — the fade-out
scales the delta by the band opacity (~×0.6) on every shot.
Until that lands, any future episode shot using pan-h/pan-v
can false-fail — or false-pass — this proof; the episode-side
guard until then is: banded DocPage shots use push-in or
pan-zoom only.

## Housekeeping notes

- `TOOLCHAIN/FROZEN_FORMAT_V1/src/limits.mjs`: the
  whitespace-only tool edit recurred again this round; it was
  verified whitespace-only and restored. Git status at commit
  time shows only the packet files (shotlist.json,
  preflight-record.json, this report). No frozen library file
  was edited by this round.
- A service restart interrupted the first mux attempt; the
  truncated output was detected by duration (194.97 s) and
  the mux re-run from the intact joined video — the shipped
  file is the verified re-run, per the verify-the-shipped-
  file rule.
- The chunk re-render itself was completed by the previous
  agent (chunk written 05:25 EST, after the 05:22 manifest
  rebuild, 900 frames); this session verified its provenance
  by content (E10_37's new framing present, all other probed
  frames bit-identical to round 2) rather than trusting the
  log.
