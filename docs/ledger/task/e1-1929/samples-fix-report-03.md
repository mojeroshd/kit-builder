# E1 samples — fix report, run -03 (2026-11-21)

**Trigger.** The owner reviewed prerelease `test-e1-samples-20261120-02`, sent
three screenshots, and reported four defects: (B1) audio exists only in the
first ~33 seconds, the rest is complete silence; (B2) the three summary cards
shake; (B3) a stray extra line hangs under the margin pyramid; (B4) the two day
cards appear on an empty background with no photo behind them. The coordinator
independently verified B1 with ffprobe before this run started (audio stream
33.5 s vs video 117.9 s).

**Deliverable.** Prerelease `test-e1-samples-20261120-03` on mojeroshd/Studio,
redownload-verified (sha256sum -c OK, decoded frame counts exact on the
downloaded copies):

| file | SHA-256 | frames | plan | loudness |
|---|---|---|---|---|
| e1-samples.mp4 | `440ca834a010e712b37bc60f438d5b69f90a4687dfdd52624d190c5153b8387a` | 3536 | 3536 | −14.44 LUFS, TP −1.65 dBTP |
| e1-proof.mp4 | `8399c5ce23dbdc041ebeba69855bbd2bbbe7a6d8fb30562f4bd17b340e05bb99` | 943 | 943 | −14.18 LUFS |

e1-proof.mp4 is byte-identical to -02's: the proof path never had the B1
defect (single-file mux) and none of its inputs changed in this run.

**Endpoint.** STOP at samples. Autonomy is suspended by the owner's directive
of 2026-11-20: no full render was prepared and nothing was uploaded.

All -02 fixes (A1–A3, V1–V9) were kept intact; the changes below are additive
or narrowly targeted. Working tools: `tools/assemble03.sh` and `tools/qc03.py`
in the front project (`04_REMOTION_SAMPLES`); run evidence in
`runtime/e1/design/release03/` (gate logs, `qc03-results.json`,
`qc03-b3-note.json`, `clipping-audit.json`, 9 contact sheets over 105 frames).

---

## B1 — AUDIO MISSING AFTER SEGMENT 1 (critical) — FIXED, root-caused

**Root cause (proven, not inferred).** The -02 assembly
(`tools/assemble02.sh`) joined the three per-segment WAV mixes with the ffmpeg
**`concat:` protocol**:

```
ffmpeg -i "concat:public/audio/mix-s1.wav|public/audio/mix-s2.wav|public/audio/mix-s3.wav" ...
```

The `concat:` protocol byte-concatenates the input files and hands the result
to the WAV demuxer, which honours the **first** file's RIFF chunk sizes. It
therefore decoded segment 1 alone and silently discarded segments 2 and 3.
Proof, measured on the -02 artifacts:

| stream | duration |
|---|---|
| mix-s1.wav / mix-s2.wav / mix-s3.wav | 33.44 s / 45.24 s / 39.19 s (all correct vs plan 1003/1357/1176 frames ÷ 30) |
| -02 joined `samples-audio.wav` | **33.44 s** |
| -02 final e1-samples.mp4 | video 117.899 s, **audio 33.500 s** |

The mixes themselves were always correct; only the join lost two of them. The
proof file was unaffected because it muxes a single mix.

**Fix.** `tools/assemble03.sh` joins the mixes with the ffmpeg **concat
filter** on decoded PCM (`[0:a][1:a][2:a]concat=n=3:v=0:a=1`) and then
**proves** the join: the joined WAV is compared sample-by-sample against
mix-s1 + mix-s2 + mix-s3 — result **EXACT for all three segments** (117.870 s
vs plan 117.867 s). The final file therefore provably carries the exact mixes
whose per-layer margins `mix-report.json` measured in -02 (A1's measurements
carry over by identity, not by re-estimate).

**Post-mortem — why -02's gates missed it.** Three checks existed and all
three were blind to this failure class:

1. The frame-count gate counted **video frames only** (3536 = plan, PASS).
2. The loudness check measured the final file with BS.1770 loudnorm. BS.1770
   is *gated*: it excludes silence from the measurement, so the 33.5 s of
   audio that existed measured a perfectly normal −14.13 LUFS. Worse, past
   33.5 s there was not even silence — there was **no audio stream at all** —
   and gated loudness has no concept of a missing stream.
3. Nobody probed the final file's **stream durations**, and nobody ran
   **silencedetect** on it.

Lesson in one line: a loudness number is not evidence that audio exists; a
final file must pass duration parity and a silence scan, not just a level
measurement.

**New mandatory final-file gates (run by assemble03.sh; all PASS on -03):**

| gate | result |
|---|---|
| (a) audio/video duration parity ≤ 0.5 s | samples **0.001 s**; proof 0.067 s |
| (b) full-file silencedetect (noise −50 dB, d = 5) — no silence run ≥ 5 s | samples **none**; proof **none** |
| (c) per-segment loudness measured on the final samples file | s1 −13.89 LUFS / TP −2.36; s2 −13.52 / −2.13; s3 −16.04 / −2.26 (segment TPs from windowed measurement; whole-file TP below) |

Assembly additionally hard-fails (in -02 these were prints only) on: any
per-segment rendered-frame mismatch, any mix duration off plan by > 0.15 s,
and any final frame count off plan.

**True-peak catch during assembly.** The first -03 mux measured **TP −0.49
dBTP** on the encoded file: linear loudnorm had landed the WAV at its −1.5
prediction, but the 192 k AAC encode overshot by ~1 dB (the same AAC
overshoot the E6 fix run hit). Fixed in the mux with a peak limiter after
loudnorm (`alimiter=limit=0.74`, −2.6 dBTP, peaks only); final file:
**−14.44 LUFS, TP −1.65 dBTP**.

## B2 — THE THREE SUMMARY CARDS SHAKE — FIXED, root-caused

**Root cause.** The -02 V8 fix ("no static frames") wrapped whole shots in a
`Drift` component that scaled the **entire layer stack** — text cards
included — continuously from 1 to 1+amt over the shot. A revealed card was
therefore resampled at a slightly different scale on every frame for its
whole hold; edges and glyph strokes shimmer — the shake the owner saw on THE
PRICES COLLAPSED / THE LOANS CALLED HOME / THE CENTER BANKS STAYED OPEN
(B6_C6, PilesPayoff).

**Fix.** Motion now applies to **background plates only** (new `BgZoom`
component: the plate-dark backdrop in PilesPayoff and MarginBuild, the
ledger plate in Pyramid). Every text-bearing layer — chips, cards, counters,
kinetic lines — renders **untransformed**. Background camera motion (the V8
intent) is preserved; text is pixel-stable.

**Verification (consecutive-frame pixel diffs, final files, the three chip
regions over the C6 hold, 113 frame pairs, abs 74.6–78.4 s):**

| chip | max diff −02 | max diff −03 | mean-of-mean diffs −02 | −03 |
|---|---|---|---|---|
| THE PRICES COLLAPSED | 170 | **9** | 0.558 | 0.030 |
| THE LOANS CALLED HOME | 173 | **13** | 0.188 | 0.013 |
| THE CENTER BANKS STAYED OPEN | 175 | **8** | 0.785 | 0.017 |

The -03 residue is codec noise plus the chips' 0.85-alpha plates over the
slowly zooming backdrop; the glyphs themselves do not move.

## B3 — STRAY GOLD LINE UNDER THE MARGIN PYRAMID — FIXED, root-caused

**Root cause.** In the `Pyramid` component (`full` mode, B2_C10) an SVG line
at x=742, y=496→518 hung 22 px below the base bar (the bar ends at y=496). It
was a connector to an internal "CALLABLE ANY HOUR" tag whose opacity compared
the **shot-local** frame against the element's **segment-absolute** reveal
time — a comparison that can never be true — so the tag could never appear
and its connector line hung alone for the whole shot. The design's real
rendering of that line is the segment-level Card "EVERY LOAN COULD BE
CALLED" (box (40,372,400,128)), which was present and correct all along.

**Fix.** The line and the dead tag block are deleted from the component.

**Verification.** Calibrated gold-pixel scan in the band below the base
(y 498–539, x 600–900) on the final files: **-02: 4 / 16 / 202 px** at
110.5 / 113.0 / 116.0 s (the 113.0 s pixels sit exactly at x=743, the
drift-shifted line position) → **-03: 0 / 0 / 0**. Zoomed crops of both files
confirm it visually: tick present in -02, base bar clean in -03. (The strict
detector in qc03.py initially read 0/0 — the grade vignette dims the line to
≈(137,110,67); the calibrated detector and the crops are recorded in
`qc03-b3-note.json`.)

## B4 — DAY CARDS ON AN EMPTY BACKGROUND — FIXED (design fact stated plainly)

**Design fact.** `scene-design.md` specifies B1_C4 as `data · ledger compare
· asset None` — "Two ledger day-cards slam in sequence, muted red." **The
empty backdrop was the design itself, not a render bug**: -01 and -02
faithfully rendered the cards over the plain dark plate. The owner's verdict
stands anyway — bare cards on nothing look unfinished — so the backed
version is implemented.

**Fix.** B1_C4 now sits on the audited pool photograph **crowd-outside**
(pool candidate cand/crowd-outside-2.jpg: Broad Street outside the NYSE,
October 1929 — the crash crowd itself; era verdict PASS, identity PASS —
dense period crowd, no legible text beyond one small illegible sign). The
photo is bound to B4_C1 in the full-episode design; inside the samples reel
it appears only here, so the no-repeat rule holds within the deliverable.
The slam cards keep their near-opaque plates (rgba(43,26,21,0.95), red
border) and slam timing.

**Verification.** Backdrop texture (luminance std-dev in the card-free area
above the cards): **2.06 (−02, flat plate) → 64.93 / 64.69 (−03)** at 21.5 /
24.5 s. Frames at both card holds reviewed: both cards readable on their
plates over the crowd. Glyph insets inside the plates, measured on the final
file: MONDAY ≥ 16 px on every side; TUESDAY ≥ 15 px — no clipping over the
busier backing.

## Escalations closed by the owner's own downloads (2026-11-21)

Both files were fetched by the owner after the agent's downloads were
blocked (Wikimedia 429), and identity-verified by reading the images.

**CB&Q certificate — CLOSED, now in the samples.** `certificate-cbq-1887.jpg`
(2168×1499, SHA-256 `2e098d1a…`): text as read — "Chicago, Burlington and
Quincy Railroad Company", "United States of America / State of Illinois",
certificate No 60310 for 6 shares, "SHARES $100 EACH" overprint, dated
17 March 1887, cancelled (registrar stamp 1901), locomotive vignette.
Verdict **PASS**. B2_C7 in -03 shows the **real photograph** in place of the
-02 drawn-certificate treatment (the drawn graphic remains only as the
MarginBuild diagram object — a labelled $100 diagram, not a document
likeness). It is a generic share-ownership object and is never captioned as
a 1929-issued document. Recorded in pool-selection.json as `certificate-cbq`.

**Allentown passbook — CLOSED, recorded for the full render.**
`passbook-allentown-1921.jpg` (1552×1147, SHA-256 `25d6a424…`): text as read
— "Savings Department / Allentown National Bank, Allentown, Pa." envelope +
"Savings Deposit Book No 15248, Allentown National Bank" cover with a
handwritten account name. Verdict **PASS** as the B8_C1 passbook image (B8
is not in the sample segments; record only). **Honest limit, recorded in the
manifest:** the photo shows the book's cover and envelope, **not**
handwritten entry pages; the earlier coin-macro fallback escalation is
closed on that basis.

## Carry-over checks

- **Clipping audit:** the raw pixel scan on -03 reproduces -02's pattern
  exactly — same element set, same 10/23 pass, **zero elements differ** — so
  this run introduced no clipping regression. Photo-backed elements keep the
  -02 adjudication (native-resolution crops); the two newly photo-backed
  slam cards were verified by crop (B4 above).
- **Dense frame QC:** 105 frames (every element's peak + mid-hold + a 2 s
  grid) in 9 contact sheets, all reviewed: no collisions, every text plated
  and readable, succession and clamp behaviour as audited in -02, pyramid
  shots clean, C4/C7 verified in situ.
- **Audio margins:** unchanged by construction — the final file's audio is
  sample-exact the -02 mixes (B1 proof above), so `mix-report.json`'s
  per-layer margins (impacts 14.6–15.3 LU under narration momentary, stem
  margins ≥ 31 LU, peaks ≥ 13.9 dB under) hold on this file; the documented
  -02 exceptions (ticker 1–4 kHz band, three band near-misses, one 6.42 s
  cue gap in s2) are unchanged.
- **Timings:** unchanged (corrected master e35b5e5c; `src/data.ts` untouched
  by this run — all -03 changes are in `src/Samples.tsx` rendering,
  `tools/assemble03.sh`, `tools/qc03.py`, and two prepped pool images).

## Records

- This report and the updated `pool-selection.json` are committed on branch
  `task/e1-1929-samples-fix03` (not merged by this run).
- `scene-sample-record.json` carries a `fix_run_03` addendum; the
  scene_sample stage was re-recorded through `episode_state.py` and
  `check` passes (chain valid through scene_sample; full_render and
  final_package remain unrecorded, as they should be under the suspension).
- Gemini: no pass was run in -03 (E1 budget 3/4 used; the owner's own Gemini
  review follows delivery, as in -02).
