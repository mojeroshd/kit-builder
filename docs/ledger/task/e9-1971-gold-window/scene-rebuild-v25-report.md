# E9 scene rebuild on Frozen Format v2.5 — report (2026-11-25)

Companion to `scene-build-report.md` (the v2.4 build record, left untouched as the
evidence of the blocked state). شورا decision of record:
`runtime/repo-review/shora-20261124-v25-fix.md` — fix both library blocks at the
root in one v2.5 build, rebuild E9 on v2.5, E9 ships UNCOUNTED, stability count
restarts at E10.

## What was done

1. **Library brought in:** origin/main (v2.5, kit `3f9e1b6`) merged into
   `task/e9-topic` — merge commit `fd9601e`. The merge touched zero files on
   both sides (the branch had no commits the merge needed to reconcile against
   the v2.5 changes), so no sealed E9 artifact was at conflict risk.
2. **FIX-READY-1 applied:** E9_50 attribution reveal [0.9, 1.4] → [0.4, 0.9] in
   `runtime/e9/frozen/build/spec.py`; shotlist rebuilt. Only E9_50 changed.
   New shotlist sha256 `0021c723385722ed8acc74b232f86883768f9c337799f7baa559349cf29cb6ab`.
   NOTE (red-team harvest 4, verified 2026-11-24): the original text_hold
   "violation" was itself partly an artifact of window_gates counting a
   standalone "—" as a word; the documented count passes either way. The fix is
   harmless (attribution reveals 0.5 s earlier, hold 3.0 s) and is kept.
3. **Manifest rebuilt on v2.5:** 305 elements, sha256
   `447448e46dd6aa9b51a0bdb33e7a9dff164ebfa0ac81fdb26f5df388fafa3959`.
   The two BLOCK-2 label boxes now carry real slack: E9_16 "the Fed's gold
   count" 297.06 → 315.48 px (browser-true width 300.5 px); E9_46 "London gold"
   189.57 → 200.35 px (browser-true 190.8 px).
4. **Voice adjudication record created:** packet `voice-adjudications.json`
   (3 pairs: defences/defenses, connally/connolly, connallys/connollys),
   sha256 `8987eb83643b29f10f88e3a0a28c21e987f4e1474c447cd32dd8fbbbe752b100`,
   derived from the voice stage's asr-report.json and voice.md V5 adjudication.
5. **Samples re-rendered on v2.5:** same 16 windows A–P, 11,487 frames, exit 0.
   New samples file sha256 `d89242da13148d11dcb93b9f95612e0dd506543f3cfe110f8beb71fefdc8c5d2`;
   review encode sha256 `c09c6a667e1bfb2dcfee81e699833f367617b55490a5f74313648bc19d42600a`.
   Audio on the joined file: LUFS −14.8, TP −1.63, REL −13.81 (Δ +0.02 dB vs
   the approved −13.83).
6. **check_render adjudications re-registered** (the samples re-render changed
   the bound hashes; reasons unchanged): ADJ-E9-D11 → SampleD sha256
   `501c51b4462101046e0c6bf7f52b1d75bc92f75d05713f87f0b972d6b0111acf`;
   ADJ-E9-D40 → SampleM sha256
   `9da27373b6e165a04964e3c9ab0189432fd6e458abb2575e2fcc4b909c259615`.
7. **Full-proxy render re-run on v2.5** (6 segments, 16,978 frames, exit 0,
   all joins frame-verified) → 156 stills re-extracted → stills pack rebuilt:
   pack_sha256 `67d6408fa83744386fa7aa7b3e9d8e139b8cc875e94ecb34f87929f90010c141`.
8. **still_preflight run in full — ALL LAYERS PASS and the preflight record
   WAS WRITTEN** (`preflight-record.json` in this packet; 52 probes bound,
   shotlist 0021c723…). BLOCK-1 is closed: the v2.5 auditor pairs display digit
   tokens and glued ASR atoms correctly, and the 4 spelling-variant pairs pass
   legitimately through the bound voice adjudication record.

## Gate results (all on v2.5, this rebuild)

- validate_shotlist: **PASS** (52 shots, 108 cues, 46 unique assets)
- window_gates: **ALL PASS** (plate_lead, text_hold, band_draw, count_window,
  first_reveal — text_hold now passes with FIX-READY-1)
- asset_mix (D15): **PASS** — text-page FLAT 39.233% (222.0 s of 565.9 s),
  identical to v2.4, no waiver
- geometry_check: **OK** (v2.5 additionally verifies single-line text fits its box)
- word_sync (standalone): **PASS** — 444 words, 17 words-mode shots, 4
  adjudicated variant pairs consumed, record hash bound
- still_preflight: **PASS, record written** (validator, layout, geometry,
  word-sync, window-gates, asset-mix, stills pack)
- check_render: **ADJUDICATED (2)** — sections A–C, E–I PASS; section D
  adjudicated ×2 (ADJ-E9-D11/D40, re-registered hashes above); **section J
  PASS** (44 single-line elements checked on the rendered files); failures []
- final_gates: **PASS** — 11487/11487 frames, LUFS −14.8, TP −1.63, 0 silence
  events, 0 black events
- small_speaker: **PASS** — REL −13.81 (approved −13.83 ± 1.5)
- stage_preflight gate 4: **could not be re-run in this VM** —
  `/data/journal-python` is absent here (the tool blocks with exit 2). The
  v2.4 run exited 0; this is an environment gap in the friction-journal
  lookup, not an episode gate. Recorded here so the seal step can re-run it
  where the journal env exists.

## Stills review (own viewing, v2.5 render)

- All 156 stills viewed via the 18 contact sheets; all 17 muted-probe key
  stills read at full 1920×1080.
- **E9_16: "the Fed's gold count" IN FULL** (full-res final still + sample frame).
- **E9_46: "London gold" IN FULL** (full-res final still + sample frame).
- **E9_50: attribution fully revealed and still held at the final probe**
  (reveal ends 0.9 s; final still at ~3.5 s shows quote + attribution complete;
  window_gates text_hold PASS, hold 3.0 s ≥ 2.8 s required).
- **Muted probe: 17/17 MATCH** (v2.4: 15/17). Results in
  `muted-probe-results.json`.
- v2.4↔v2.5 sample diff (PSNR per window): all 41.2–52.3 dB — reflow-level
  changes only, no structural change. Lowest windows are exactly the fixed
  shots (O = E9_46, F = E9_16). Extra full-res attention was paid to the
  shots in windows B, H, I, M; no reflow defect found in any shot.
- **No new defect found anywhere in the 52 shots.**

## State

scene_sample is **REVIEW-READY, NOT SEALED**. Next: cold reviews (D13) on the
new samples file (sha256 d89242da…), triage, then the seal binding
preflight-record.json + this packet. v2.4 artifacts are preserved under
`runtime/e9/frozen/v24-backup/` for diffing.
