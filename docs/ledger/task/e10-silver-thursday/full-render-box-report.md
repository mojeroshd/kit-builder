# E10 — full render on Boxes.dev (stage report, 2026-11-26)

Route: boxes.dev account 3 (baharkhan88880@gmail.com), project
boxes-render-proj3, devbox boxes-render-proj3-fork-ce64d1bb26b7
(4 vCPU / ~7 GB RAM, Node v22.23.5, ffmpeg 6.1.1, Python 3.12.3,
libEGL present), per the 2026-11-24 DECISIONS route + lesson L386.
The box was woken with a plain `dvb wake` (no checkpoint bypass
needed), and slept again at the end. No GitHub Actions were used.
No episode-state seal is recorded by this report.

## Inputs

- `render-inputs-full.zip` sha256
  **41ddbb5fd0e54917263e0ad9a7e8264f736e01589f36e364237bdb64fdf92813**
  — verified locally before transfer and re-verified on the box
  after the chunked `dvb exec --stdin` transfer (58 parts).
- gates/: preflight-record.json (record b218f048…), shotlist.json,
  manifest.json. plan: SegA 5629 / SegB 5699 / SegC 5545 frames,
  21 chunks of 900 frames at 1920×1080, 30 fps.
- Toolchain on the box: git archive of kit-builder c04a8b9
  (TOOLCHAIN/FROZEN_FORMAT_V1 tools/src/assets/vendor; goldens
  pruned), transferred the same way and sha-verified. Gate deps
  numpy 2.5.5 + PIL 13.0.0 installed via pip --user (the workflow's
  join job installs the same pair). `npm ci` in inputs/project: 10 s.

## Chunk renders — 21/21, each verified by decoded frame count

Render commands mirror the workflow's render job exactly
(`render_chunks.py --chunk "<SEG>:<START>-<END>" --chunk-out
"<PADDED>.mp4" --record timing.json`). render_one fails closed on
any frame-count or dimension mismatch; every chunk passed.

| Chunk | Frames | Render s | | Chunk | Frames | Render s |
|---|---:|---:|---|---|---:|---:|
| SegA 0–899 | 900 | 69.2 | | SegB 3600–4499 | 900 | 117.9 |
| SegA 900–1799 | 900 | 118.4 | | SegB 4500–5399 | 900 | 82.8 |
| SegA 1800–2699 | 900 | 79.8 | | SegB 5400–5698 | 299 | 39.7 |
| SegA 2700–3599 | 900 | 93.6 | | SegC 0–899 | 900 | 114.6 |
| SegA 3600–4499 | 900 | 63.2 | | SegC 900–1799 | 900 | 101.3 |
| SegA 4500–5399 | 900 | 61.6 | | SegC 1800–2699 | 900 | 108.5 |
| SegA 5400–5628 | 229 | 18.4 | | SegC 2700–3599 | 900 | 110.9 |
| SegB 0–899 | 900 | 71.0 | | SegC 3600–4499 | 900 | 98.0 |
| SegB 900–1799 | 900 | 56.4 | | SegC 4500–5399 | 900 | 103.6 |
| SegB 1800–2699 | 900 | 71.4 | | SegC 5400–5544 | 145 | 8.7 |
| SegB 2700–3599 | 900 | 71.1 | | **Total** | **16,873** | **1660.2** |

**Driver incident, disclosed:** the first on-box driver ran chunk
invocations two-at-a-time against ONE shared `--out` dir; the
bundler writes `<out>/bundle`, and racing invocations lost 3 chunks
(SegA 4500–5399, SegA 5400–5628, SegB 0–899 — "folder already
exists … Aborting"). The workflow never hits this because every
chunk job gets its own out dir. The 3 chunks were re-rendered
sequentially, each in its own per-job out dir (71 + 24 + 81 s),
and copied into the shared layout. No library file was changed;
the fix is driver-side only and is recorded in the timings file.

## Join — verdict PASS

Join command (workflow GATEARGS for this package):
`render_chunks.py --project inputs/project --out out
--chunk-frames 900 --join-only --record out/run-record.json
--preflight-record inputs/gates/preflight-record.json
--shotlist inputs/gates/shotlist.json
--manifest inputs/gates/manifest.json`
**Exit code 0.** (--plan-frames was NOT passed: the workflow derives
it from `inputs/plan.json`'s `final_gates.plan_frames`, which this
package does not carry, and the multi-segment join path does not
consume it — the join ran exactly as the workflow runs it for this
package.)

- Segment joins (stream copy, frame-verified by the join):
  SegA 5629 frames (0.653 s), SegB 5699 (0.610 s), SegC 5545 (0.526 s).
  Segment sha256: SegA `b7774fc73efd2537f135395097f1e762f7d46a20347236f475125a175c077b75`,
  SegB `5fea70c136fd8971f37e72d7aa89aa7c15b2ffbd72f7da36f447989e84d2626a`,
  SegC `314012e321cf38553f6f243d8530235519b887ddef417a25bc7d0f3f78c9092b`.
- Determinism spot-check: NOT_APPLICABLE (preflight stills are not
  available to the box join — the same outcome as the Actions
  samples joins).
- **check_render: PASS.** Outcomes file: overall PASS, sections
  A–J all PASS, 0 failures, 0 adjudicated. Join log excerpt:
  "CHECK PASS: appearance audit clean (manifest + probe)" /
  "check_render outcomes: 0 lines, 0 blocking (exit 0 …)" /
  "check_render: 4431.486s, segments preserved … regardless of
  gate lines". Full log + outcomes at
  `runtime/e10/full-render/join.log` and
  `runtime/e10/full-render/check_render-outcomes.json`.

## Output film

The pipeline's deliverable is the joined video plus the sealed
mastered audio mix muxed once (build_audio_e10.py recipe: the audio
travels as one continuous master track, `-c:a aac -b:a 192k
-ar 48000`; the chunks/segments are video-only by design). The
video track is the stream-copy concat of the three joined
segments, assembled on the box and fetched with a sha256-verified
transfer; the mux ran locally with the identical command and the
sealed `mix-mastered.wav`.

- **Film: `runtime/e10/full-render/e10-full.mp4`**
  sha256 **cb07c2141024a1adc837f75d4b7135359c61756e680da1e3b2df35de531931ba**,
  497,976,627 bytes, 1920×1080, **562.433 s, 16,873 decoded frames**
  (ffprobe -count_frames), H.264 + AAC.
- Video-only intermediate (box concat, before mux):
  `e10-full-video-only.mp4`, sha256
  f30dd7cb119a872f23b2fffceb789cf04a3d641e834347042fd3d2b9b5904030
  — the fetched bytes match the on-box hash exactly.
- **Audio: bit-identical to the sealed sample.** Audio stream MD5
  **916456f61b09f5279f58ebccb0d98c8c** — the same value computed
  the same way on the sealed sample file in this session.
  Loudnorm analysis of the shipped film: integrated
  **−14.88 LUFS** (−14.5 ± 0.5 ✓), true peak **−1.57 dBTP**
  (≤ −1.0 ✓) — identical to the sealed sample's measurements, as
  the bit-identity requires. Narration-to-bed REL for this audio
  stream: **−13.61 dB** (measured on the sealed sample; approved
  −13.83 ± 1.0 ✓).

## Timings

Full baseline at `runtime/e10/full-render/box-run-timings.md`.
Headlines: chunk render phases sum 1660.2 s; join invocation wall
8260 s, of which gates:check_render 4431.5 s and ≈3827 s
uninstrumented inside the join process (the v2.11 join
decomposition's first target); segment concats ~2 s total.
Comparison: the same join step on GitHub Actions (fix-2 samples
package) took 9819.5 s.

## Fetch integrity note

The first film download used 3.5 MB parts over `dvb exec` stdout
and reassembled SHORT (103.8 MB): the exec stdout channel silently
truncates at 1 MiB, capping each part at 786,432 decoded bytes.
The final sha256 check caught it; nothing was used from that
fetch. The successful fetch used 780,000-byte parts with a
per-part size check (620 parts, 3 parallel streams), and the
reassembled file's sha256 matches the on-box hash exactly.
