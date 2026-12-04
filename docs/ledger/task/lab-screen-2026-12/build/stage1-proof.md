# Stage 1 proof — Route A shared mechanism (fix-design v2)

Built on branch `task/lab-fix-build` over the Stage 0 commit.
Scope: exactly the C35 exception's files — `src/layout.mjs`,
`src/templates.tsx`, `tools/validate_shotlist.py`,
`tools/check_render.py`, `tools/build_manifest.mjs` (unchanged —
no amendment needed it), `tools/still_preflight.py` — plus new
negative-test files. `limits.json` / `deliverable-spec.json`
untouched (A15: mechanism constants are NAMED CODE CONSTANTS —
`MECH` in layout.mjs, `MECH_*` in validate_shotlist.py and
check_render.py — promoted at the E14 episode boundary).

## What landed, by amendment

- **A1 anchor binding** — layout emits a `mech` record on the
  chart element for every payload element carrying a complete
  binding {cue, anchor, anchor_onset_s, reveal} (partial fields
  refuse the build; binding is per-element, quantified⇒bound is
  the validator's half). Validator `check_mechanism_bindings`:
  anchor is a verbatim subsequence of its cue (the validator's
  own canon machinery), numeric anchors must normalize to the
  element's value (number_normalizer), word anchors need ≥2
  shared content words with the label, one anchor keys ONE
  element shotlist-wide (exclusivity), direction/sign check,
  deictic-only anchors rejected.
- **A2 tolerances** — validator timing vs anchor onset (late
  tolerance read from the spec's word_sync, 0.2 s), draw cap,
  per-shot lateness budget; layout stamps each bound label
  with its anchor-bound window (`mechWin`) and templates.tsx
  paints stamped labels over that window instead of the shared
  0.55 fade (unstamped labels keep the legacy fade — golden
  proof below); check_render K verifies displaced-label
  association (leader + unambiguous, 24 px).
- **A3 superseded names** — `check_superseded` beside the E13+
  BarChart ban, driven by `SUPERSEDED_TEMPLATES` (EMPTY in
  Stage 1; Stage 2 populates it per successor landing).
- **A4 display precision** — validator `check_display_precision`
  on MoneyFlow/ShareDonut/TimeBreakdown/WaterfallChart (every
  name): one unit suffix per chart; components rounded at the
  total's claim precision must sum to the displayed total, or
  the residual must be SHOWN via a declared `residual`
  element; a component displayed finer than the claim is
  refused. Largest-remainder redistribution is NOT implemented
  (v2 A4 dropped it as unbuildable).
- **A5 pixel floor** — layout refuses a positive TimeBreakdown
  segment painting under 3 px at 540p (zero keeps its
  zero-width rect; the successor paints the marker — Stage 2).
  The same floor constant guards the successor work.
- **A6 pre-layout face stage** — still_preflight runs
  `run_face_stage` BEFORE the validator/layout layers: every
  used backing is enumerated on the raw asset (the face
  layer's own YuNet enumerator), records bound to asset
  sha256 + detector id + model hash are written to
  `face-records.json` and hash-bound into the preflight
  record; a missing asset or a detector that cannot run is
  INCOMPLETE (never a pass); a face union covering ≥98% of a
  chart shot's backing records NO_LEGAL_PLACEMENT with its
  three routes and fails the preflight.
- **A7 dual-resolution envelope** — validator runs
  build_manifest per caption-scaffold shot (UnitGrid /
  AreaCompare with caption/title text) at 1920×1080 AND
  960×540 with the shot's real props; the derivation tuple
  {resolutions, font-metrics hash, kit commit} is exposed for
  the preflight receipt.
- **A8 rendered region proof** — check_render section K:
  per bound element (or minimal separable group), pre/post/
  settled region MAD verdicts from the rendered frames;
  shot-boundary starts and no-delta-by-construction elements
  discharge as named PROOF-BY-RECORD lines; unsamplable is
  INCOMPLETE. No-op when no mech records exist.
- **A11 distinguishability** — layout gate: a near-equal pair
  (<10% relative difference) whose rendered extents differ by
  <4 px at 1080p scale is refused unless both marks carry
  direct value labels.
- **A12 progression** — validator: tail/freeze gaps vs cue
  spans, elements-per-cue cap 4; check_render K: intermediate
  frames (incl. anchor onset + 0.15 s) must show a strictly
  intermediate state — a final state at the intermediate
  sample is a FAIL ("state dump").
- **A16 precedence** — face-safety > legibility > occupancy
  is realized by stage order: the A6 face stage runs before
  every other preflight layer; occupancy is successor-scoped
  (A13, Stage 2).

Stage-2-scoped by design (per v2 §3): A9 sweep paint, A10's
paint half, A13 plate fit, successor geometry. The validator
half of A10 (`check_mandatory_by_condition` for UnitGrid2 /
ShareDonut2) is already in place and fires only on successor
names; its planted fixtures land with the successors.

## Proof results

**Protected output unchanged (v2 §0.5 standard):**

- Manifest-JSON identity, per shot, at 1920×1080 and 960×540,
  base tree (6e274e9) vs Stage 1 tree — IDENTICAL verdicts and
  hashes for: all 26 golden shots (51/52 builds; the one
  failure is the pre-existing G-AnimatedLineChart-B 540p fit
  failure, identical on both trees), E8 (130/132; E8_47
  pre-existing), E9 (104/108; E9_11/E9_40 pre-existing),
  E10 (112/122; five shots pre-existing), E11 (152/152).
- Adversarial payloads (8 branch-firing shots: MoneyFlow
  clamp, negative waterfall, tiny donut segment, crossing
  slopes, zero TimeBreakdown segment, flat LineChart —
  refused by the library's own rule on both trees — near-equal
  bars, AreaCompare): 14/16 builds, IDENTICAL base vs new.
- Multi-frame golden PIXEL renders (pilot host, scratch copy,
  library synced per tree): the six protected templates'
  golden shots (LineChart, BarChart, AreaCompare, MoneyFlow,
  SlopeChart, AnimatedLineChart A/B/Doc) at reveal start /
  mid / end + frame 150 — **32/32 stills pixel-identical
  (0.000%), golden_diff PASS**. Frame-150 renders also match
  the registry goldens (LineChart 0.033% = the recorded
  environment noise; all others 0.000%).

**Every new check has a planted failing fixture:**

- `tools/labfix_layout_negative_tests.py` — 11 checks: bound
  MoneyFlow record shape, partial binding refusal, draw-cap
  refusal, A5 sub-floor refusal + zero-segment admission,
  A11 refusal/admission. ALL PASS.
- `tools/labfix_validator_negative_tests.py` — 20 checks:
  swapped anchors, anchor-not-in-cue, numeric mismatch,
  exclusivity, deictic, partial binding, late start, draw cap,
  tail freeze, A4 mixed-units / residual-unshown /
  residual-shown / finer-precision, A7 F-1 specimen (the
  64-char LAB_06 caption) fails dual-resolution + landed
  caption passes, A3 synthetic-table refusal/admission +
  shipped table empty, derivation tuple. ALL PASS.
- `tools/labfix_check_render_negative_tests.py` — 17 checks
  over a fake frame provider: region PASS/FAIL paths,
  shot-boundary PROOF-BY-RECORD, group proof, no-delta
  discharge, state-dump FAIL, magnitude PASS + swapped-value
  FAIL, label association PASS/FAIL/ambiguous, EXEMPT and
  INCOMPLETE paths. ALL PASS. Existing
  `check_render_outcome_negative_tests.py` unchanged: 15/15.
- `tools/labfix_face_stage_negative_tests.py` — 9 checks incl.
  the real detector on the lab assets (Morgan portrait ≥1
  face; every used backing recorded; missing asset refuses).
  ALL PASS.

**Regressions:** existing suites on the new tree —
gate_negative_tests PASS, geometry_negative_tests PASS,
fix3_chart_negative_tests ALL PASS,
chart_admission_negative_tests ALL PASS. Validator on the
sealed E11 packet: PASS, output identical to base. Validator
on E8's packet copy: the same 99 pre-existing violations as
base, plus A7 correctly naming E8_47 (its UnitGrid title fits
at neither resolution on base layout either — pre-existing).

**Designed consequence:** the NEW validator refuses the lab-1
specimen packet on A4 with two TRUE positives — LAB_02
displays 58.6+58.5+65.1 = 182.2 against a $182.3M total
(unshown 0.1 residual) and LAB_09 mixes $B/$M suffixes in one
waterfall. Lab-1 was a screening specimen, never sealed; the
lab-2 data (Stage 3) must carry the residual declaration and
single-unit precision. This is the absence-is-never-a-pass
rule working as designed.

**Infinall drafting step:** the brief asked for Fable/Astra
drafts of the core algorithms via a live browser; this build
agent has no browser. The v2 text specified the algorithms
completely (subsequence binding, tolerances, probe math), so
they were implemented directly from the spec and proven by
the fixtures above. Flagged for the parent: either accept the
spec-direct implementation or commission the Infinall review
of the landed code as a separate pass.
