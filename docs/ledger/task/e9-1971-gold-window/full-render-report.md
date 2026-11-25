# E9 full render report — 1971, the Sunday night America closed the gold window

Date: 2026-11-25. Worktree `kit-wt-e9topic`, branch `task/e9-topic`.
Library: Frozen Format v2.6 (kit main `1a8ee7c` + D6 reader fix), NOT edited.
Status: **FULL RENDER COMPLETE + VERIFIED — stage NOT sealed.** The cold
review of the full video comes first (coordinator); this report is its input.

## Route

GitHub Actions chunked route (`.github/workflows/render.yml`), exactly as
E8 was produced. Boxes.dev not used (Actions available throughout).

- Inputs pack: `tools/package_render_inputs.py` from the prepped pilot
  (`front-projects/e9-1971-gold-window/06_FROZEN_PILOT`, `src/data.json`
  in its full state, identical to `data-full.json`).
  `package-lock.json` regenerated from the registry (300 packages in the
  lock) because the pilot carries none and its `node_modules` is a
  symlink to the E6 pilot's (the E8 corrupt-lock class); `npm ci` proven
  locally from the lock before packaging (256 packages installed,
  `@remotion/cli 4.0.534` runs).
- Packager preflight gate: the sealed preflight record's full hash set
  verified against every provided file — shotlist `40963508…`, pool
  `4a925882…`, cues `b164741e…`, manifest `715af367…`, pack `91deb8ee…`,
  record self-hash `2ce1ba7a…` — all matched.
- Zip hand-verified before dispatch (the audit-7 missing-preflight
  class): `gates/shotlist.json`, `gates/manifest.json` AND
  `gates/preflight-record.json` all inside; `plan.json` carries the 6
  segments / 16,978 frames / 1920×1080 and no `final_gates` block
  (multi-segment plan; final gates run locally on the master).
  Zip: `runtime/e9/full/render-inputs-e9-full.zip` (104.0 MB),
  sha256 `e3b7bc1d8f66bb842c05db9367efb09cbe896023afa7c9db4dba6ea0940d38ab`.
- Prerelease: `render-inputs-e9-full-20261125` (mojeroshd/kit-builder).
- Actions run **45559188182**
  (https://github.com/mojeroshd/kit-builder/actions/runs/45559188182):
  plan + all 23 chunk jobs SUCCESS (every chunk frame-verified on the
  runners). The join job verified all 6 segments and ran check_render:
  CHECK FAIL (2) — the two pre-adjudicated section-D highlight lines
  (below) — so the run conclusion is "failure" SOLELY from those lines,
  the same shape as E8's run. The finished segments were uploaded
  regardless (decoupled upload) and are the segments joined here.
  Join log saved at `runtime/e9/full/actions-join-log.txt`; run record
  (53 phases, 4,686.6 s of phase time) at `runtime/e9/full/run-record.json`.

## Sealed inputs

- shotlist `40963508e4d090af2a80e77b5f22481baeee5fe29de813ddfe1e9a2c03f03fc2`
- manifest `715af36707f290b510d34861185af727ddd8b8067c7aa0d8112ee6d13b537fba`
  (308 elements, 52 shots, env 1920×1080 @ 30 fps)
- pool `4a9258820dab6e75a28d949b8e65cc6d5719d281e7d5f0f844feb8df3d420498`
- narration master `runtime/e9/voice/narration_master.wav` (565.92 s)
- Total frames: 16,978 (shotlist last shot ends 565.9333 s; data.json
  segment sum 2921+2642+2836+2983+2779+2817 = 16,978). The 11,487-frame
  figure from the scene stage was the SAMPLES file's count, not the
  episode's.

## Chunks (23, all rendered on Actions, downloaded + hashed locally)

| chunk | frames | sha256 |
|---|---|---|
| SegA-000000-000899 | 900 | `1762b57d787ee2c0aa0ea7f40b42520bcf20c06ac03a2bd322744e8bcbacfdd2` |
| SegA-000900-001799 | 900 | `23a1f6e3c0fe988d47574c818fd99622155e2fe7e7b08e98af26f67921468086` |
| SegA-001800-002699 | 900 | `f0ed4b972070b01a373a1768f064fed47570d6b0277ad7169e0b32b4b0f02738` |
| SegA-002700-002920 | 221 | `ceedcc83480e6e4b3f5d791637719a4380278ae945cfd5c8b434623d974083e6` |
| SegB-000000-000899 | 900 | `361715f12714ee738cb216fb69215e12c41314cafb6db4f1f246a803823a7e4f` |
| SegB-000900-001799 | 900 | `0e4d22957e12fb735ee6a59c1a6c9b8d6acef1522e656d3c1e3d41c8d0727fe0` |
| SegB-001800-002641 | 842 | `ec237b0e0a2c08788ad419ff4f09ba074e364cf6a2a7471f5af0bfaafa4f2646` |
| SegC-000000-000899 | 900 | `dc31594fca9c5bb0846a03d21e368171c82cdb4212756a541cd96840415c0d78` |
| SegC-000900-001799 | 900 | `0457b500f78c874d123461c1af66e5d33412867eaaced15944419fd76cc93ac0` |
| SegC-001800-002699 | 900 | `393aa3ad169eb95e9aedacf76c22bd3b0928c8d2eab36da6b9cf112e4fa7c3fc` |
| SegC-002700-002835 | 136 | `be4c7fb82ba8afd5f006262c6d415ae03f013bd57a58f8d4468ff3e818976874` |
| SegD-000000-000899 | 900 | `90c87645cb09c3d71f18454d9963d81961de47d2597d836addb91ad93897453d` |
| SegD-000900-001799 | 900 | `c7d501b18544fe4ac1d734235b4b4d42f91fa2a338b29c8f64aeca0d40d44216` |
| SegD-001800-002699 | 900 | `008e99e11d29da3b2e3e9846427a6836894568ea0f1f6f3a562312ee2f7b825f` |
| SegD-002700-002982 | 283 | `59fd3e69d675218bdbe6291d8e5b2ebf913026cba2898eb15797236cd6224aef` |
| SegE-000000-000899 | 900 | `ca583f3c74201397145f67198eac3ee6c2461c1e0adc791701ab3a5d3ba211e1` |
| SegE-000900-001799 | 900 | `eb2df617c462ac01ebc79469c5ec7d18a7d109140b8e08bf8e4f584ee4098d5d` |
| SegE-001800-002699 | 900 | `375915ba6e0b86952a10b34c75c32d377b4d431527e51599217a03bc50ee9094` |
| SegE-002700-002778 | 79 | `08b4d14ad4e1e4c49f3410d5ff387a5460566d1fe6b71e1e1c4999808c9b6899` |
| SegF-000000-000899 | 900 | `bb7cc8c77a76239b547524f923a16678846ecfe5420191f47fbc8474a8a0cb56` |
| SegF-000900-001799 | 900 | `8e26b14c67218bb0d9a00474c8ddf2804dbc71631f1c844cdd57c010f07d4d9c` |
| SegF-001800-002699 | 900 | `3cc178d24a44dd06085f67d2be3d856942053420b1ef629afabb1f876a2994e9` |
| SegF-002700-002816 | 117 | `9eaf44efd29d83cc487b0ff0317c82f06a309f174ed416d4050805a985650575` |

Chunk files at `runtime/e9/full/chunks/` (list also in
`runtime/e9/full/chunk-hashes.txt`).

## Joined segments (stream-copy join on the runner, verified twice)

Each segment independently ffprobe-verified locally (`-count_frames`):
1920×1080 h264 @ 30 fps with the exact frame count.

| segment | frames | sha256 |
|---|---|---|
| SegA | 2921 | `5f398c466dc8717900f6cdbda0a15b294629746e11db8b8b235fc720df35bdce` |
| SegB | 2642 | `c4f1bb21aa8e19abdaa9e9db29e9f61bb75096740b522ab9a3835f65b500b8b5` |
| SegC | 2836 | `2037887c02fd9f014b08074453b4327b8d51035c80d757f6e136b08ce1ad4988` |
| SegD | 2983 | `24b5b9a221fcb3d15625913ab0e5561587210736bb5e48035816beff23cd9619` |
| SegE | 2779 | `9c2e6f24563179d4e2e83053c5f2a2700ba8e58c7f71ccf527304d396bf29a76` |
| SegF | 2817 | `fd43618e37a976b9f95f38e798f4616610c52c5f2d0949e2398c89f05bac36c1` |

Segments at `runtime/e9/full/segments/`.

## Audio

`runtime/e9/frozen/build/build_audio_e9_full.py` — the samples mix with
`WORK=runtime/e9/full/audio`, `SEGS_IN=runtime/e9/full/segments` (the E8
full-variant pattern; the mix recipe itself unchanged: bed self-leveling
on the bed alone, one constant solved gain, one-bus loudnorm, narration
+ music only). Bed leveling spread 9.76 → 3.75 dB; gain solved −19.6 dB
in 3 iterations; the build's own fail-closed verification on the
finished file: LUFS −14.78 (target −14.5 ± 0.5), true peak −1.51 dBTP
(≤ −1.0), REL −13.82 (approved −13.83, delta +0.01). Report:
`runtime/e9/full/audio/audio-report.json`.

## Deliverable

- file: `runtime/e9/full/e9-full.mp4`
- sha256: `f2d7d4a2696a637f458727338678735b606aabb81e8300a54ff107815f90291d`
- bytes: 347,486,019 · duration 565.933 s · 1920×1080 · 16,978 frames

## Verification on the joined file

- **final_gates: PASS** — frames 16978/16978, vdur 565.93, adur 565.92,
  silence_events 0, black_events 0, LUFS −14.78, TP −1.51.
- **small_speaker: PASS** — REL −13.82 dB (approved −13.83 ± 1.5), band
  loss −2.3 dB, LR correlation 1.0, 112 gaps ≥ 0.7 s, gap recovery
  ≤ 300 ms fraction 0.991. Stems: the build's per-segment
  SegX-narr.wav / SegX-bed.wav concatenated with the concat filter
  (each 565.920333 s, no padding). JSON:
  `runtime/e9/full/small-speaker-full.json`.
- **check_render (Actions join, on the runner): CHECK FAIL (2)** —
  the only failures are the two section-D highlight proofs below;
  text completeness passed (49 single-line elements checked).
- **check_render (local, with the packet adjudication register):
  sections A–C, E–J PASS; section D FAIL on the same two lines** —
  "highlight proof E9_11: no surround strips available at frame 916"
  and "highlight proof E9_40: no surround strips available at frame
  1966" (308 elements probed; §J text completeness PASS, 49 elements).
  The scene-stage adjudications ADJ-E9-D11 / ADJ-E9-D40 were NOT
  applied: by design (the v2.6 B2 mechanism) each entry is bound to
  the artifact it was registered against — ADJ-E9-D11 to SampleD
  `501c51b4…`, ADJ-E9-D40 to SampleM `9da27373…` — while the files
  under check here are the full segments (SegB `c4f1bb21…`, SegE
  `9c2e6f24…`), so the checker reports the entries as not applied and
  the lines still FAIL. The failure mode is byte-for-byte the
  recorded checker limitation from the scene stage (same shots, same
  frames, same "no surround strips" cause on the two banded DocPage
  shots), not a render defect: the highlights themselves are
  frame-verified in the sealed stills pack, and both shots' bands
  passed every other section here. Outcomes:
  `runtime/e9/full/check-render-full-outcomes.json`; log:
  `runtime/e9/full/check-render-full.log` (elapsed 5,125.6 s under
  shared-CPU contention). As with E8's single adjudicated line, the
  stage record is the coordinator's to carry with this disclosure.

## Spot frame verification (from the delivered file, by frame number)

Extracted with the select filter by frame NUMBER (never `-ss`, per the
E8 determinism finding) at the preflight key-still convention
(start + dur − 13); saved at `runtime/e9/full/spotframes/`:

- **E9_07** (global frame 2070): reads "…They built two institutions
  side by side, the International Monetary Fund and the World Bank,"
  — correct word order. ✓
- **E9_24** (frame 8597): the Triffin QuoteCard carries its
  attribution on screen — "ROBERT TRIFFIN — NOVEMBER 1960". ✓
- **E9_41** (frame 14148): "Who walked away clean? The men who closed
  the window. Nixon and Connally never had to reopen it, defend it,
  or hand the gold back." — correct word order. ✓
- **E9_42** (frame 14508): "…the accounts of everyone who had
  believed it…" — correct word order. ✓
- **E9_45** (frame 15497): "It lasted 14 months. In February 1973,
  the dollar was devalued a second time to $42.22 an ounce." —
  correct word order. ✓

## Incidents / environment notes

- The local `gh run watch` session was killed by a runtime restart
  (SIGTERM, ~39 min in) and its captured output lost — the E8 incident
  class. No action was taken on partial information; the run's state
  was re-verified against jobs/artifacts ground truth (all chunks
  success; only the join outstanding at that point).
- `scripts/bootstrap_sandbox.py` and `stage_preflight.py` cannot run
  in this VM (`/data` absent) — the environment gap already recorded
  at the scene stage; the seal's own stage check was run by the
  coordinator for scene_sample and stands.

## State

full_render is **NOT sealed**. Next: the coordinator's cold review of
this exact file (`f2d7d4a2…`), then the seal on its outcome.
