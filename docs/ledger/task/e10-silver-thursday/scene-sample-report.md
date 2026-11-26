# E10 — SCENE_SAMPLE stage report (build agent, 2026-11-25/26)

Status: **built, all machine gates PASS, STOPPED before the seal.**
The coordinator runs the cold review + harvest-9 overlay checks and
gives the seal go-ahead or a fix list. No seal was recorded by this
agent. Setup gap (documented, as in E8/E9/lab): bootstrap_sandbox /
stage_preflight cannot run in this VM (no /data layout; Python 3.12
vs 3.13) — the direct toolchain gates below were run instead.

## The build

- **61 shots, 562.43 s, 57 unique assets, every asset used exactly
  once.** Shotlist: packet `shotlist.json` (sha256 523aa027482e…);
  pool: packet `pool.json`.
- Shots by template: KineticStatement 33 · DocPage 12 · NumberCard 7
  · QuoteCard 3 · LineChart 2 · MapShot 1 · AreaCompare 1 ·
  PhotoCard 1 · EndCard 1.
- Asset mix (preflight-measured): text-page flat backing 34.0% of
  runtime, text-page subject 29.4%, objects/places 25.3%, graphics
  8.0%, people 1.9%, maps 1.4%.
- The 3 QuoteCards bind quotes-plan.json Q1/Q2/Q3 exactly as locked
  (Q1 tail-clause excerpt, Q2 full 132 chars, Q3 first-clause
  excerpt — all verbatim contiguous; the validator's text-fidelity
  check confirms 3 quotes, 0 differences).
- Every legible-text image was identity-audited by viewing during
  the build (pool records carry the reads). All assets public-domain
  or licensed as recorded in the pool. **Inaccessible photos: none**
  — no photo had to be dropped or substituted for access reasons.
- DocPage camera moves never repeat adjacently; highlights are the
  measured bands drawing over exactly the spoken lines; counters
  count over their spoken windows and hold.

## Gate outcomes (verbatim)

- build_manifest 1080p: `manifest OK: 61 shots, 360 elements`
- build_manifest 540p: `manifest OK: 61 shots, 360 elements`
  (bound into the preflight record as manifest_540p_sha256, D3)
- validate_shotlist **--narration**: `VALIDATOR PASS: 61 shots, 87
  cues covered exactly once, 57 unique assets, all text within
  limits, all holds satisfy D6` + `text fidelity (v2.7 A3): 33
  statements, 3 quotes checked against the locked narration; 0
  adjudicated differences`
- word_sync_audit (against the corrected ASR, see below): `PASS —
  every word reveals at its spoken onset; no stale elements`
  (33 words-mode shots, 724 words checked standalone)
- still_preflight **--narration** — ALL LAYERS PASS:
  validator / layout / layout at 960x540 / geometry / word-sync
  (703 words in 32 words-mode shots; 4 adjudication pairs bound,
  sha256 da19076334e1…) / assembly (33 statements) / window-gates
  (plate_lead, text_hold, band_draw, count_window, first_reveal all
  pass) / asset-mix / stills pack / band-fit (5 banded shots) /
  face-overlap (44 photo shots, 1 subject face, 0 adjudicated,
  0 violations). Record: `runtime/e10/scenes/preflight-record.json`
  (61 probes bound).
- **narration_sha256 in the preflight record:
  55323f1f7cd0672c467ef28f25201a527f3b2ce1c7e2c3567ca6d5644d143cf8**
  — non-null (Hark F6 overlay satisfied) and identical to the
  text_lock seal's narration hash.

## Harvest-9 overlays — how each was discharged

1. Validator + preflight run WITH --narration; hash reported above.
2. Face layer: ran as shipped (PASS, above) AND the coordinator's
   raw-asset + eye-band data is saved at
   **`runtime/e10/scenes/face-overlay/`** (face-overlay.json: per
   photo-backed shot — 21 shots, 117 plate boxes in 1920x1080 frame
   coordinates with frame windows, photo-element box/focus/camera —
   plus the raw backing files under `face-overlay/raw/`).
   Depiction adjudications: none were needed or written (the one
   detected subject face, photo-morgan on E10_10, is uncovered; its
   pool face box stands).
3. Full render (later stage) must package on the preflight path,
   never --samples; this stage's samples package used --samples as
   designed (D11) for the sample render only.
4. QC triage digit-by-digit: done in the QC addendum (below).

## The word-sync route (read before judging)

The standalone audit against the SEALED raw Whisper ASR fails with
48 violations — every one traced to atom level as a Whisper artefact
the voice stage already adjudicated in its sealed audit (dropped
words, compressed digit atoms like 'at $10.80.', glued atoms like
'Tiffany &', name mishears, padded ends). The lab precedent governs:
its word-sync PASS ran on a **corrected master ASR**. E10's
corrected stream is derived, not hand-written:
`runtime/e10/scenes/build/make_corrected_asr.py` expands the sealed
atoms with the audit's OWN expand_atom + sub-slice rule, aligns the
locked tokens to that form stream with difflib (the make_cues
matcher), takes matched stamps from real atom slices, and
interpolates only Whisper-dropped tokens between matched neighbours
(1,413/1,585 tokens matched; derivation log
`runtime/e10/scenes/asr-corrected-log.json`). The builder derives
ALL display timings from this same stream (the lab's architecture:
one acquisition for builder and audit), and the audit then passes
with zero violations. The sealed voice file was never edited.
Two assembly defects were found and fixed at the root on the way:
make_cues placed cue spans at the midpoint in atom-INDEX space
(pulling the next sentence's span start up to 1.5 s early when a
compressed atom sat on the boundary) — spans now start at the next
sentence's first MATCHED atom; and the builder's own dup/unused
guard counts only credit-bound templates (see findings).

## The face-gate catch on E10_24 (real gate, phantom face)

The face layer failed the first preflight: E10_24 (statement over
the 1973 Times Square photo) — YuNet fired on the COMPOSITED still
at score 0.555, box x200–677/y502–1042, plate coverage 22–28%.
Verification: the same detector on the RAW backing finds NO face;
the boxed region viewed directly is dark facade + street lights +
grain — no face. The adjudication path is depiction-only, so no row
was written (a "depiction" row for a phantom would be a false
record — the Hark F3 shape). A right-zone plate cannot fit this
38-word statement (manifest fit verdict), so the shot's focal
shifted up (y 0.40 → 0.15): the street-light texture moved below
the plate band. Re-rendered probes: zero detections on all three
stills; framing verified by eye (signs and marquees still read).
This is a v2.11 finding (detector false positive on grainy night
texture, created by the frosted plate's own texture).

## Other gate-driven fixes during the build

- Five SEC-page credits shortened to "SEC Staff Report (1982) ·
  Public domain" on the five short statement shots (window-gates
  D6: the full 11-word credit needs 4.40 s; those shots run
  2.87–4.37 s). The full title credit stands on the exhibit page
  and the report title page.
- E10_33 [cue E10_055] converted from a word-by-word statement to a
  PhotoCard: with corrected timings its last word starts 0.17 s
  before the cut (sentence ends flush), so a statement cannot
  complete and rest (tail rule).
- London QuoteCard page: the full page cannot be banded (the white
  gap above the sentence is 4 px, inside the measurer's partial
  tolerance — Hark F8's mechanism); a dedicated crop carries the
  band (band derived from the measurer's own full-page measure,
  sliced by line pitch, verified by viewing).

## QC addendum (final master)

`runtime/e10/voice/qc-final-master-addendum.md` (+ raw JSON beside
it): one gemini_qc audio pass on the FINAL sealed master
(gemini-3.5-flash 503 → completed on gemini-3.5-flash-lite, 1
request). Tool verdict FAIL (58 findings) — all majors triaged as
false positives against ground truth: the negation count (spoken
script has 'not' ×15, Whisper hears ×15; QC counted the file's
non-spoken header), the number diff (every large figure matches
digit-by-digit; residuals are the known QC parser shapes), the
currency count (Gemini transcript expansion). The master stands as
sealed.

## Sample render

- Samples package: `package_render_inputs --samples`, sha256
  03756421417fed5d29695fd2bb1c7750437c14da8942b53f74d07e4f8d12eeb2,
  published as prerelease **e10-samples-20261125** (asset
  render-inputs-samples.zip).
- First Actions run (45738624185) failed in every chunk job:
  `npm ci` installed only 7 packages — the pilot's package-lock was
  a shallow stub. Root fix: a full lock generated from a clean
  package.json (300 packages in lock; clean-room `npm ci` verified:
  256 packages, remotion CLI present) and installed into the pilot;
  package rebuilt and re-dispatched (run 45740295465).
- Sample audio: the settled recipe (real EBB "Density & Time" bed,
  self-leveled ±4 dB on 15 s windows, one constant gain, closed-loop
  REL solve; converged iter 4: REL −13.60 dB vs approved −13.83,
  −14.87 LUFS, TP −1.79 dBTP).
- Actions run 45740295465: **all 21 chunk jobs succeeded** (first
  pass). The join job (check_render + final gates) was still
  running at report time (~90 min in; the coordinator reads its
  verdict from the run). Determinism spot-check by this agent: an
  Actions chunk frame (SegA f281) vs the local render's still of
  the same frame — mean pixel diff 0.004, max 10 (encoder noise):
  the two renders are the same content.
- Sample file: **`e10-sample.mp4`, sha256
  5377b7fc8d9103ad77ad296020eb3b4a387429c21aac3b8adf98b80452e83782,
  481,695,581 bytes, 562.433 s, 1920x1080 + AAC**, uploaded to the
  same prerelease (e10-samples-20261125). Download:
  https://github.com/mojeroshd/kit-builder/releases/download/e10-samples-20261125/e10-sample.mp4
- Sample audio verified on the SHIPPED file by direct measurement
  (the builder's own criteria): REL −13.61 dB (approved −13.83 ±
  1.0), −14.88 LUFS (−14.5 ± 0.5), true peak −1.57 dBTP (≤ −1.0) —
  PASS. (The builder process was killed by a VM disk-quota event
  during its final mux on the first run and by a service restart
  on the second, both AFTER convergence at iteration 4 with the
  same numbers; the shipped file was therefore verified
  independently instead of trusting its log.)
- Content check (F-PROC-4): frames pulled from the shipped sample
  itself — 333 s shows E10_34's statement mid-reveal over the
  default-chapter page with its credit; 559 s shows the EndCard
  ("THE LOAN THAT SAVED THE GOLD") exactly as designed.
- Stills pack: `runtime/e10/scenes/stills-pack/` (21 sheets, 61
  shots, pack_sha256 ac15a78c805dde33323846fbf0078c7860c75e3df748d93125f4b6142e18e152);
  probe stills: `runtime/e10/scenes/stills/` (183 = 61 x 3).
- Preflight record: `runtime/e10/scenes/preflight-record.json`,
  copy in this packet (`preflight-record.json`).

## Library / process findings (for the v2.11 queue)

1. **Face detector false positive** on grainy night texture over a
   frosted plate (E10_24 above): the gate fires on the composite
   for a face that does not exist in the raw backing either —
   the mirror image of harvest-9 F1. A "detector false positive"
   adjudication kind, bound to a raw-backing re-detection + a
   viewed crop, would close this without weakening the gate.
2. **Episode-builder dup/unused guard** counts only credit-bound
   templates (its used-assets list appends inside the credit
   branch) — it printed "no duplicates" while an asset was in fact
   doubled; caught by an independent Counter over the shotlist.
3. **make_cues index-midpoint boundary class** (assembly-side in
   this build; check whether the shared cue builders share it):
   spans placed at atom-index midpoints misplace boundaries when
   Whisper compresses atoms.
4. **gen_pool_src.py is not the pool's source of truth**: six
   late-added assets were edited into pool-src.json directly;
   re-running the generator silently regresses the pool (found
   when a credit change required a pool rebuild; the pool was
   reconstructed losslessly from the packet pool + the lab pool's
   face records). Generators should refuse to shrink a pool.
5. **Pilot package-lock stub**: prep left a shallow package-lock
   (7 root packages) that passes local renders (node_modules
   present) but starves CI's `npm ci`. A lock-completeness check
   (lock package count vs a clean resolve) belongs in packaging —
   package_render_inputs accepted the stub without a murmur.
