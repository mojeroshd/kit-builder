# E13 Gate 4 — stills stage record (2026-12-02/03)

Scope: stills for all 60 non-chart shots of the revised 62-shot
list (start/mid/final probes each, 180 stills), composition review
of every shot, full still_preflight, cold-review stills pack.
The two LineChart shots (E13_33, E13_45) carry
pending_chart_template and were NOT rendered, per the brief.

## Frozen validator (final shotlist, after all stage fixes)

VALIDATOR PASS: 62 shots, 75 cues covered exactly once, 60 unique
assets, all text within limits, all holds satisfy D6; text
fidelity: 34 statements, 1 quote, 0 adjudicated differences.

## still_preflight — rounds and verdict

Round 1 FAIL (layout/manifest): E13_36 DocPage pan-zoom landing
containment. Round 2 FAIL: E13_45 credit bbox escapes frame
(1,951 px). Round 3 FAIL (word-sync): the run had been fed the
RAW voice-stage ASR; the design stage's corrected ASR
(scenes/asr-corrected.json) is the audit's input — invocation
error, corrected. Round 4 (final):

    preflight: validator PASS
    preflight: layout PASS
    preflight: layout PASS at 960x540 (v2.10, D3)
    preflight: geometry PASS
    preflight: word-sync PASS (771 words in 31 words-mode shots)
    preflight: assembly PASS (34 statement(s) re-assembled in
      narration order)
    preflight: window-gates PASS (plate_lead=pass, text_hold=pass,
      band_draw=pass, count_window=pass, first_reveal=pass)
    preflight: asset-mix measured (text-page flat backing 29.4%
      of runtime, subject 29.0%)
    PREFLIGHT FAIL at stills pack:
    build_stills_pack: FAIL — shots without stills: E13_33, E13_45

Every substantive layer passes. The record file is NOT written:
the pack builder requires stills for every shot in the list, and
the two chart shots cannot render until the chart template is
admitted. The preflight record — and with it Gate 5 — waits on
the chart track, by design. The cold-review pack for the 60
rendered shots was built separately with the same frozen builder
(filtered shotlist copy, runtime scenes/shotlist-stills60.json):
60 shots, 20 sheets, 5 muted-probe questions,
pack_sha256 885c7f6daa43eb93ca1e4f63bfa0a77c2597c80ffa3658053054
bc0924ed4cfa.

Face check (face_check_shots.py, against the round-4 manifest):
status: PASS.

## Fixes made at this stage (each rebuilt + revalidated)

1. Newspaper integration (owner decision 2026-12-02) — see
   design.md S05/S05b and sourcing gap 1. New pool asset
   doc-postdispatch-19330405 (St. Louis Post-Dispatch front page,
   April 5, 1933; cropped to the printed page from the IA
   microfilm scan, 4,096 px wide; rights note in the pool record:
   evidence use inside the video only, never
   thumbnail/promotion). S05 split at the cue boundary: cue 005
   becomes a KineticStatement over the front page (focal on the
   masthead/headline band, plate low); cue 006 keeps the coin
   reverse as S05b. All later shots renumbered +1; their stills
   were renamed, not re-rendered (content unchanged).
2. DocPage pan-zoom containment class (three shots): the 1.3-zoom
   focus (0.769²) exceeds the clamped 1.5 landing window.
   - S34 doc-perry (near-square page): pan-zoom Δz = 0 — move
     swapped with S32 (S32 pan-zoom, S34 push-in).
   - S44 doc-baraban: pan-zoom kept, zoom 1.3 → 1.7.
   - S32 doc-res-clause: pan-zoom kept, zoom 1.3 → 1.7 (failed
     only in the toolchain manifest — the pilot's vendored layout
     had passed it; the preflight is the authority).
3. E13_41 focal: doc-frbny-imports kept as the $14.33 backdrop
   (adjudication), focal 0.40 → 0.19 so the card sits over the
   page's gold passage, not its Silver Purchases section. NCF in
   spec.py now takes focal_for(asset) like the other builders.
4. E13_45 chart source shortened to the credit form (above).

## Adjudications owed by the design stage

- doc-frbny-imports (E13_41): KEEP + focal fix (item 3 above).
- doc-norman (E13_30): KEEP — the Norman syllabus is the same
  statutory machinery the indictment-basis cues describe; no pool
  asset fits better without stripping another beat's subject.
- Fort Knox PhotoFull (E13_53): composition PASS; FLAG recorded —
  at the locked 2.08 s it reads as a strong establishing beat
  rather than a lingering hero; the narration gives no more time
  and none was taken.

Per-shot composition verdicts: build/stills-verdicts.md
(60 rendered shots PASS; the two chart shots carry no stills).

## Addendum — chart conversion stage (2026-12-03)

Scope: merge the admitted AnimatedLineChart into episode/e13,
convert E13_33/E13_45, render their stills, and bring the full
still_preflight to a written record. NOTE (coordinator ruling
2026-12-02): origin/main was NOT merged again after 3cd88b1 —
the admission was reverted on main only (its ledger self-check
conflict), and a fresh main merge would remove the template
mid-production. The template and the E13+ BarChart ban live on
this branch, which is where E13 production needs them.

- Merge: `git merge origin/main --no-edit` → 3cd88b1 (the chart
  admission only; the branch had forked from a4f1c2f).
- Conversion: spec.py `_s29`/`_s40` now build
  chart("AnimatedLineChart", …) in the admitted contract's shape
  (goldens G-AnimatedLineChart / G-AnimatedLineChart-B are the
  authority — integer-year x, per-point claims C50/C14/C28/C51/
  C52 for Series A, C47 throughout Series B, breakFromPrevious
  on B's 1934 point). build_shotlist.py: AnimatedLineChart added
  to the no-credit templates; the pending_chart_template setter
  retired. Shotlist diff vs the pre-conversion build: ONLY
  E13_33 and E13_45 changed; pool.json identical.
- Validator (verbatim, final shotlist): "VALIDATOR PASS: 62
  shots, 75 cues covered exactly once, 60 unique assets, all
  text within limits, all holds satisfy D6 — text fidelity
  (v2.7 A3): 34 statements, 1 quotes checked against the locked
  narration; 0 adjudicated differences".
- Episode-branch toolchain fix (FLAGGED for the chart
  re-landing on main): the admitted validator contradicts
  itself for a document-backed AnimatedLineChart — F4 requires
  props.band_none on a document-class asset in any non-DocPage
  template; the chart strict grammar (validator +
  src/animated-line-chart.mjs) rejects band_none as undeclared.
  The goldens use a photo asset, so admission never fired both.
  Fix on this branch only: "band_none" admitted in both prop
  sets, with dated comments in both files. It is a declaration,
  not a visual prop; the layout ignores it. First-run evidence:
  without band_none → FAIL (F4); with it → FAIL (strict
  grammar); after the fix → PASS.
- Break note (E13_45): shortened in two steps to "Revalued to
  $35" — the 540p manifest cannot place the golden's full note
  clear inside the plot (label sizes floor at 22 px at 540p
  while geometry scales). Post-mortem before the second retry:
  reproduced against build_manifest.mjs at 960×540 in <1 s and
  bisected — "Revalued at $35 an ounce" (24 ch) and "Revalued
  at $35/oz" (18 ch) fail; "Revalued to $35" (15 ch) passes.
  Full caveat travels in cue 059b's narration, as designed.
- Chart stills: E13_33 + E13_45 rendered (start/mid/final),
  viewed at full size — verdicts in stills-verdicts.md (both
  PASS; final states equal the static geometry and hold
  2.76 s / 3.49 s).
- STALE-STILLS ROOT CAUSE (the stage's expensive lesson): the
  first full preflight reached the face layer and flagged
  unregistered faces on E13_31/E13_47. Frame-level proof
  (direct Remotion renders at local frames 0/last vs the filed
  stills) showed the filed probes were stale — rendered under
  the pre-renumbering pilot data, renamed +1 at the newspaper
  revision, and never re-rendered because render_stills.py
  skips existing files; their frames no longer matched the
  shots' segment positions. The manifest chain and the renderer
  agree to ~5 px; the stills were the liars. Remedy applied:
  all 186 stills deleted and re-rendered under the current
  data.json, and the three face-fixed shots re-rendered again
  after their fix. STANDING RULE for this pipeline: after any
  shotlist revision that renumbers or re-times shots, delete
  the entire stills set before re-rendering — a rename is not
  a re-render, and a still's "ok" line never proves freshness.
- Face-overlap layer (first end-to-end run): 9 shots flagged.
  4 depiction adjudications recorded in
  ../face-adjudications.json (engraved Washington E13_03,
  engraved Chase E13_55, halftone portrait printed on the
  Post-Dispatch page E13_05, detector false positive on the
  coin's date numeral E13_33). 3 photographic occlusions fixed
  in design (E13_07 focal+camera, E13_10 focal, E13_16 zone —
  details in design.md). E13_31/E13_47 cleared by the honest
  stills. E13_35 needed the library's banked QuoteCard
  backdrops in the episode assets dir (copied: quote-bg-04/05/
  06; the shot's pick is quote-bg-06-low-dust.jpg).
- FINAL PREFLIGHT (verbatim layer verdicts): validator PASS;
  layout PASS; layout PASS at 960x540; geometry PASS; face
  adjudications bound (4 rows, sha256 f9d89ba35a20…);
  word-sync PASS (771 words in 31 words-mode shots); assembly
  PASS; window-gates PASS; asset-mix measured (text-page flat
  backing 29.4%, subject 29.0%); stills pack PASS; band-fit
  crops verified; face-overlap PASS (61 backed shots, 43
  protected faces, 7 adjudicated, 269 review records, 15
  glance records). RECORD WRITTEN: runtime
  preflight-record, record_sha256 233287235ac634a5…, 62 probes
  bound, shotlist 6db258f614a6…. Standalone face_check_shots
  against the regenerated manifest: status PASS.
- Cold-review pack rebuilt at all 62 shots: 21 sheets, 7
  muted-probe questions, pack_sha256
  9d874f5596b495991aca6479c73b49ba1f0f8e532900a1f12fe992fc8e062a79
  (supersedes the 60-shot pack 885c7f6daa43…).

Gate 4's stills stage is COMPLETE: all 62 shots rendered and
verdicted, preflight record written, pack assembled. The two
coordinator-side items this stage surfaces: (1) the band_none
contradiction fix rides this branch and is flagged for the
chart re-landing on main; (2) no merge from main until the
coordinator calls it.
