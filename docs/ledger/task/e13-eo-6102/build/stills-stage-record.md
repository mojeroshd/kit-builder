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
