# E9 gate re-run on Frozen Format v2.6 — report (2026-11-25)

Companion to `scene-rebuild-v25-report.md` (the v2.5 rebuild record, left
untouched). Purpose: v2.6 changed checkers, not templates, so E9's existing
manifest/samples/stills were re-checked on v2.6 with NO re-render, preparing
the scene_sample seal. E9 still ships UNCOUNTED; the stability count starts
at E10 under v2.6. **This step does NOT seal scene_sample** — cold reviews
(D13) are still run by the coordinator on the samples file.

## What was done

1. **Library brought in:** origin/main (v2.6, kit `1a8ee7c`) merged into
   `task/e9-topic` — merge commit `82a74db`. The merge changed **zero files**
   in the E9 packet; sealed text_lock and voice artifacts are byte-unchanged.
2. **One data correction:** `voice-adjudications.json` — the E9_49 possessive
   pair was stored apostrophe-free (`connollys`/`connallys`). Under v2.6's
   word_sync_audit the apostrophe is significant (A2 fix), yielding exactly
   one violation. Corrected to the TRUE forms: display `connally's` (locked
   narration, narration.md: "History puts one more sentence in Connally's
   mouth"), ASR `connolly's` (asr-report.json deviation ctx: "puts one more
   sentence in Connolly's mouth"). Nothing else in the file changed.
   New sha256 `d61352360f991d5b53018388919cf2a233841560c65b363530f914470b6d2d52`.
3. **Packet repair (disclosed):** the packet's `shotlist.json` and
   `manifest.json` were stale v2.4-era copies (shotlist sha `35cf39f7…` with
   E9_50's pre-fix attribution reveal [0.9, 1.4]; manifest with pre-v2.5 box
   metrics, 812 content-diff lines). The v2.5 rebuild built and rendered from
   the runtime copies (`runtime/e9/frozen/shotlist.json` sha `0021c723…`,
   `manifest.json` sha `447448e4…`) and the scene record already declared
   those hashes — but the packet files were never refreshed. They are now
   byte-identical to the inputs of record; the only shotlist content
   difference is FIX-READY-1 (E9_50 reveal [0.4, 0.9]). All checkers below
   were run on the inputs of record (pool.json/cues.json were already
   identical in both places).

## Gate results (all on v2.6, existing artifacts, no re-render)

- validate_shotlist: **PASS** (52 shots, 108 cues covered exactly once,
  46 unique assets, all holds satisfy D6)
- window_gates: **ALL PASS** (plate_lead 105 pairs, 0 violations · text_hold ·
  band_draw · count_window 13 · first_reveal)
- asset_mix (D15): **PASS** — text-page FLAT 39.233% (222.0 s of 565.9 s),
  identical to v2.4/v2.5, no waiver
- word_sync (standalone): **PASS** — 444 words, 17 words-mode shots, 4
  adjudicated variant-pair consumptions from the corrected
  voice-adjudications.json (sha `d6135236…` bound in the run output)
- still_preflight: **PASS — ALL LAYERS**, preflight record REWRITTEN
  (`preflight-record.json`: shotlist `0021c723…`, manifest `447448e4…`,
  adjudications `d6135236…`, 52 probes bound, record_sha256 `ab13d44b…`)
- check_render: **ADJUDICATED (2)**, exit 0, failures [] — sections A–C, E–I
  PASS; section J PASS (44 single-line elements checked on the rendered
  files); section D's two highlight proofs covered by ADJ-E9-D11 / ADJ-E9-D40,
  which **VALIDATE under v2.6's git-proven pre-registration**: recorded_on
  2026-11-24 cross-checked against the register's introducing commit, and the
  bound artifact hashes match the files on disk (SampleD `501c51b4…`,
  SampleM `9da27373…`). Outcomes:
  `runtime/e9/frozen/check-render-samples-v26.json`.
- final_gates: **PASS** — 11487/11487 frames, silence_events 0,
  black_events 0, LUFS −14.8, TP −1.63
- small_speaker: **PASS** — REL −13.81 (approved −13.83 ± 1.5);
  `runtime/e9/frozen/small-speaker-samples-v26.json`

## Invariants

- Samples file **unchanged**: `audio-samples/e9-samples.mp4` sha256
  `d89242da13148d11dcb93b9f95612e0dd506543f3cfe110f8beb71fefdc8c5d2`
  (re-hashed during this run).
- Stills pack unchanged (pack_sha256 `67d6408f…`); manifest unchanged
  (`447448e4…`).
- Remaining before the seal: cold reviews (D13) on the samples file + triage.
