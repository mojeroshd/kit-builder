# E9_12 chart fix on Frozen Format v2.6 — شورا round 2 (1958→1960), APPLIED (2026-11-25)

Defect 3 of the Gemini cold-review triage (the E9_12 SlopeChart's drawn
crossing read ≈1956 against the true Dec 1959–Dec 1960 crossing) is
**FIXED**. شورا round 2 (record:
`runtime/repo-review/shora-20261124-e9-fixes.md`) chose the
representable span closest to the truth after the round-1 amendment
(Dec 1959→1960) proved unrepresentable — the frozen `buildSlope`
fails closed on colliding endpoint labels (see
`scene-chartfix-v26-report.md`). This step is data-only on v2.6 (kit
main `1a8ee7c`); no library or template change. **scene_sample is NOT
sealed** — the coordinator's focused cold re-review of the changed
windows (now SampleB, SampleE, SampleJ, SampleP + the E9_24 still)
comes first.

## The change

`spec.py` (runtime build dir), E9_12's chart props only:

- GOLD: before 24.6 → **20.6** ("$20.6B"), after 11.1 → **17.8** ("$17.8B")
- DOLLAR CLAIMS: before 6.9 → **16.8** ("$16.8B"), after 47.0 → **21.0** ("$21.0B")
- beforeLabel "1949" → **"1958"**, afterLabel "1970" → **"1960"**

Values are the packet's `hero-chart-data.csv` Decembers (FRASER BMS
Tables 14.1/15.1): 1958 gold 20582 / claims_total 16845; 1960 gold
17804 / claims_total 21027 — same one-decimal $B label convention as
before. Title "THE CROSSING — CLAIMS PASS GOLD", series names,
highlight ("DOLLAR CLAIMS"), reveal and credit untouched.

## Delta proof

- Shotlist rebuilt with `build_shotlist.py`: diff vs the postfix
  shotlist proves **exactly one shot changed (E9_12)** and only its
  chart props (lines + beforeLabel + afterLabel); **pool
  byte-identical** (`4a925882…`).
- Manifest rebuilt with `build_manifest.mjs` — exit 0, **no label
  collision** (the 1958 endpoints sit ~78% of the plot height apart):
  308 elements, same count; diff proves **only E9_12's `chart`
  element changed**.
- Packet `shotlist.json`/`manifest.json` refreshed byte-identical to
  the runtime inputs of record, per the packet convention.

## Re-render scope

- Samples: ONLY **SampleE** (E9_12's window) re-rendered and
  re-joined (769 frames verified). Verified against the postfix
  check_render artifact hashes: **SampleE is the only one of the 16
  windows whose bytes changed** — SampleD `501c51b4…` / SampleM
  `9da27373…` and all others byte-identical, so the ADJ-E9-D11/D40
  bindings hold.
- Full proxy: ONLY the chunk containing E9_12 re-rendered
  (**SegB 900–1799**, 900 frames verified; E9_12 spans SegB frames
  923–1691, entirely inside it) and SegB re-joined (2642 frames
  verified). All 156 stills re-extracted; checked against the
  preflight record's bound key-still hashes: **E9_12 is the only
  shot whose key still changed**. Stills pack rebuilt — only
  `pack.json` + `sheet-03.jpg` (E9_12's sheet) differ in git.
- Samples file reassembled with the unchanged audio chain
  (`build_audio_e9.py`; its fail-closed verification re-measured
  LUFS −14.8, TP −1.63, REL −13.81 — identical to the postfix file).
  Review encode (CRF 30) rebuilt.
- Process note: the first audio-build attempt failed at its first
  mux — `build_audio_e9.py` reads its segment table from the pilot
  project's `src/data.json`, which at that moment held the FULL
  segments (restored for the SegB chunk render), so it looked for
  `render-samples/SegA.mp4`. No artifact was harmed (the samples
  file was never touched; its hash still read `1fc761ff…` after the
  failure). Re-ran with the sample data in place, then restored
  `data.json` to the full data. Lesson: the audio build requires
  data.json in its SAMPLE state; the chunk render requires it in
  its FULL state.

## Gate results (all on v2.6, new artifacts)

- validate_shotlist: **PASS** (52 shots, 108 cues covered exactly
  once, 46 unique assets, all holds satisfy D6; run with
  --assets-dir for the focal/face audit)
- window_gates: **ALL PASS** (plate_lead · text_hold · band_draw ·
  count_window · first_reveal — 0 violations each)
- asset_mix (D15): **PASS** — text_flat_pct **39.233%** (222.032 s
  of 565.934 s), identical to the pre-fix measurement, no waiver
- word_sync (standalone): **PASS** — 444 words, 17 words-mode shots,
  4 adjudicated variant pairs from voice-adjudications.json
  (sha `d6135236…`, bound in the run output)
- still_preflight: **PASS — ALL LAYERS** (validator, layout,
  geometry, word_sync, window_gates, stills_pack); preflight record
  REWRITTEN (`preflight-record.json`: shotlist `fca9be93…`, manifest
  `b03a87e1…`, pack `99db6b16…`, adjudications `d6135236…`, 52 probes
  bound, record_sha256 `7bf89674…`)
- check_render: **ADJUDICATED (2)**, exit 0, failures [] — sections
  A–C, E–I PASS; **section J PASS** (44 single-line elements checked
  on the rendered files); section D's two highlight proofs covered
  by ADJ-E9-D11 / ADJ-E9-D40, which **VALIDATE** (their bound
  SampleD/SampleM hashes are unchanged). Outcomes:
  `runtime/e9/frozen/check-render-samples-chartfix.json`.
- final_gates: **PASS** — 11487/11487 frames, silence_events 0,
  black_events 0, LUFS −14.8, TP −1.63 (new samples file)
- small_speaker: **PASS** — REL −13.81 (approved −13.83 ± 1.5),
  band loss −2.57, 79 gaps, recovery 0.987 (identical to postfix);
  `runtime/e9/frozen/small-speaker-samples-chartfix.json`

## Frame verification (fixing agent, full 1920×1080)

E9_12 final still (`runtime/e9/postfix-evidence/chart/after_E9_12_final.png`;
before-frames alongside it): the completed chart reads — title
"THE CROSSING — CLAIMS PASS GOLD"; left column **1958**: GOLD $20.6B
upper, DOLLAR CLAIMS $16.8B lower (claims start BELOW gold; labels
cleanly separated, no collision); right column **1960**: DOLLAR
CLAIMS $21.0B upper (claims end ABOVE gold), GOLD $17.8B lower. The
lines cross in the later part of the span (~54% across — drawn
crossing ≈1959), inside the true window's edge and consistent with
cue E9_034's "By 1961". All four value labels and both year labels
legible and correct. The muted-probe entry Q-E9_12 was refreshed
from this still; its MATCH verdict stands (see
`muted-probe-results.json`, chartfix note).

## Residual (accepted by شورا round 2, recorded)

The chart shows the crossing year correctly but cannot show
December 1959's near-equality (claims $19.4B vs gold $19.5B) — the
frozen SlopeChart fails closed on colliding endpoint labels. The
staggered-label root fix is queued as a tracked item in the v2.7
build scope (with a dual-series chart), so future crossing charts
can use their true endpoints.

## New hashes

- shotlist `fca9be93aabc7b874029ef57cb4bb8c6b564e713d821dfad61b098f91a882f7e` (was `bf1a4e9e…`)
- manifest `b03a87e14984e414011098844a4335436e272f3364af94b6436facd0c76d05a2` (was `9a261353…`; 308 elements)
- pool `4a9258820dab6e75a28d949b8e65cc6d5719d281e7d5f0f844feb8df3d420498` (unchanged)
- samples file `50eb50a471a62a0faa67d5f5d33c84af780e69a0105478d402710ad69fb0efce` (was `1fc761ff…`)
- review encode `fdc6d4ab2dabffcd2931988ec57a4992a9393a75e984c3a7e1633a5dd538a070` (was `2bde5a2a…`)
- stills pack `99db6b16fe81c31b849af24693e83379e6409c1e841a6e39f3491e1f84161b02` (was `498d05c2…`)
- preflight record_sha256 `7bf89674333ed5e07edf0a07e42cca861ab2f94d6fb02acbc034cf180b516cd6`

## State

scene_sample is **REVIEW-READY-ON-V2.6-POSTFIX-CHARTFIX, NOT
SEALED**. All five accepted cold-review defects are now fixed in
data (E9_03, E9_24, E9_32, E9_49 in the postfix batch; E9_12 here,
with the residual above). Next: the coordinator's focused cold
re-review of the changed windows (SampleB, SampleE, SampleJ,
SampleP + the E9_24 still), then the seal.
