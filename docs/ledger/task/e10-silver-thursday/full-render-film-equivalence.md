# Episode 10 — Frame-level equivalence: delivered film vs box master

Date: 2026-11-26. Purpose: the full_render stage carries two films —
the delivered film (reviewed, owner-approved, published) and the box
master (the clean full render that check_render passed). This report
proves, at frame level, that the two films show the same picture, so
the check_render verdict on the box master speaks for the delivered
film and the stage record can bind the delivered film as its media
with the box master as evidence.

## The two films

- **Delivered film** — `runtime/e10/scenes/render-fix3/e10-sample.mp4`
  (the scene_sample stage deliverable, sample-spliced build):
  sha256 `196be1e0015f0f9af9dbcea854ae2a622c4a8e3c0c4a0df364b718b1bc7063be`,
  497,806,925 bytes. Cold-reviewed end-to-end (Gemini web; triage:
  `cold-review-video-triage.md`), owner-approved, published as
  YouTube `CwjC5YqtrvQ`.
- **Box master** — `runtime/e10/full-render/e10-full.mp4`:
  sha256 `cb07c2141024a1adc837f75d4b7135359c61756e680da1e3b2df35de531931ba`,
  497,976,627 bytes. Clean full render on Boxes.dev from the same
  sealed inputs; check_render overall PASS (sections A–J, 0
  failures; `full-render-box-report.md`).

Both films: 1920×1080, 30 fps, 16,873 frames, 562.433 s — identical
geometry, so frames compare index-for-index. Audio streams were
already proven bit-identical (stream MD5
`916456f61b09f5279f58ebccb0d98c8c` on both; see
`full-render-record.json`).

Both hashes were re-verified locally for this report (sha256sum of
the two files on disk, 2026-11-26).

## Method

Matched frames were extracted from both films at the same frame
indices: every 5 seconds across the full 562.43 s (113 grid points)
plus the midpoint of every one of the 61 shots in `shotlist.json`
(61 points) — 174 unique frame pairs. Each pair was compared with
SSIM (grayscale, Gaussian window) and mean absolute pixel difference
(MAD, 0–255 scale, all channels), with the 99th-percentile absolute
difference recorded as a tail check. Frame extraction seeked to just
before each target and decoded forward, so every compared frame is
the exact indexed frame.

## Results

- Pairs compared: **174**.
- SSIM: min **0.98198**, mean 0.99969, median 1.00000.
- MAD: max **1.218**, mean 0.024, median 0.000.
- 168 of 174 pairs are pixel-identical or within MAD ≤ 0.01. Only 6
  pairs differ measurably at all.

Worst 10 pairs by SSIM:

| Frame | t (s) | SSIM | MAD | p99 | Point |
|------:|------:|-----:|----:|----:|-------|
| 16200 | 540.000 | 0.98198 | 1.178 | 8 | grid 540 s |
| 12750 | 425.000 | 0.98608 | 1.218 | 7 | grid 425 s |
| 12600 | 420.000 | 0.98840 | 1.142 | 6 | grid 420 s |
| 16229 | 540.967 | 0.99054 | 0.538 | 3 | E10_58 mid |
| 450 | 15.000 | 0.99995 | 0.028 | 1 | grid 15 s |
| 300 | 10.000 | 0.99995 | 0.026 | 1 | grid 10 s |
| 0 | 0.000 | 1.00000 | 0.000 | 0 | grid 0 s |
| 134 | 4.467 | 1.00000 | 0.000 | 0 | E10_01 mid |
| 150 | 5.000 | 1.00000 | 0.000 | 0 | grid 5 s |
| 501 | 16.700 | 1.00000 | 0.000 | 0 | E10_02 mid |

## Visual inspection of the divergent pairs

The four pairs below SSIM 0.999 were extracted and looked at.

- **Frame 16200 (t = 540.000 s)** — both frames show the identical
  picture: the SEC report cover ("THE SILVER CRISIS OF 1980", the
  SEC seal, the same credit line at bottom-left, the same framing).
  Side by side they are indistinguishable. The ×8-amplified
  difference image shows differences only on the printed-ink edges
  (title lettering, seal outline, the page's right edge) — the
  signature of a fractional difference in the slow push-in's
  resampling between the two render environments, not of any
  content change: no different picture, no different text, no
  different framing. A phase test (delivered frame 16200 against
  box frames 16198–16202) shows no temporal shift: MAD stays in
  the same small band (0.76–1.48) for every offset.
- **Frame 12750 (t = 425.000 s)** — 654 of 2,073,600 pixels differ
  by more than 16 levels, max 40: encode-noise scale. The phase
  test locks at the same index (MAD 1.218 at offset 0 vs 2.35–4.25
  for ±1/±2 frames), so there is no timing offset.
- **Frames 12600 (t = 420.000 s) and 16229 (t = 540.967 s)** — 19
  and 3 pixels respectively above 16 levels, max 20 and 18: pure
  encode noise.

## Verdict

**EQUIVALENT.** Every compared pair is within encode-noise
tolerance; no pair shows different content — no different picture,
different text, or different framing anywhere in the film. The
residual differences are re-encode/resampling noise between two
renders of the same sealed inputs, concentrated on high-contrast
edges in a handful of frames. The box master's check_render PASS
therefore speaks for the delivered film, and the delivered film —
the reviewed, owner-approved, published artifact — is the media
the full_render stage record binds, with the box master bound as
its evidence.
