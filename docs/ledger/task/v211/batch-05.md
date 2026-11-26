# v2.11 Batch 5 — M3: pixel oracle + scoped registration + sealed narration alignment

Branch: `task/v211-batch5` from `a765244` (Batches 1+2+3
landed, merged, coordinator-accepted, verified green). Runs
parallel to Batch 4 (G, the measurer); the coordinator merges
after both land. This batch does NOT touch the measurer /
`validate_shotlist.py` (Batch 4's surface) or
`episode_state.py`'s check set (Batch 2's, landed).

Spec: BUILD-BRIEF-v3 §1 row 4 (M3); §2 status model + the
Batch 5 section (incl. the GATE SPLIT); §5 review gates;
acceptance-discipline preamble. ERRATA-1: **E-2 is this
batch's** — acceptance includes a registration COVERAGE TEST
over Batch 0's drawable kind list (every kind registered or a
named R3 residual, no third state), built so Batch 7 can
re-run it at its exit. Inventory: Batch 0 report §4 (drawable
kind list), §5.2 (oracle + alignment existence verdicts), §8;
the E10_37 diagnosis
(`runtime/e10/scenes/e37-highlight-proof-diagnosis.md`);
CLASS-MAP-v2 Class M3 + items 1, 25, 30, 32, 34, 35.

Method (Batches 1–3's, kept): inventory + baseline recorded
BEFORE any code change; CE list pre-registered; every fixture
run RED against branch-start `a765244` with the receipt
recorded verbatim (`fixtures-red-batch5.txt` — batch-scoped
names; the generic names in this directory are Batch 1's),
reworked fixtures re-run red (addendum); green the same way
(`fixtures-green-batch5.txt`); clean-corpus rule; goldens
byte-identical by diff name list at branch end. Run logs:
`~/workspace/studio-work/runtime/v211-batch5-work/` (never
/tmp). Interpreters: default `python3` = 3.12.3 (PIL 10.2 +
numpy 1.26 available; no cv2); face-capable =
`runtime/python313/bin/python3.13` + `PYTHONPATH=
runtime/kitdeps313`. No pytest — test files run directly.

## 1. Inventory survey (recorded BEFORE any code change, 2026-11-26)

Batch 0 §5.2 verdicts re-verified against the tree at
a765244: the pixel oracle does NOT exist (the word "oracle"
in the tree is comments/test names only); the sealed
narration alignment artifact does NOT exist; registration of
chart-internal drawables does NOT exist (see §1.3).

### 1.1 The draw path (what exists)

- `build_manifest.mjs` runs `layoutShotList` (src/layout.mjs)
  and writes `{env, shots}`; each shot record is
  `{shot_id, template, elements}` from `layoutShot`'s single
  return (layout.mjs:2834). Elements carry
  `id, shot_id, kind, role?, bbox, frames` (+ kind-specific
  records: doc carries `zoom` and `cam`; band bbox is in the
  doc's base frame space — `dx + x0*dw` — and reaches the
  screen only through the doc's camera).
- Chart geometry is computed in layout.mjs in ABSOLUTE frame
  coordinates and stored on the chart element as `geometry`
  (chart.mjs header: "the manifest and the render describe
  the same pixels (one code path)"). templates.tsx `ChartEl`
  paints ONLY from that geometry (+ renderer paint constants:
  stroke widths, marker radii, legend-chip placement).
- Geometry returns per chart builder (read at a765244):
  MoneyFlow {nodes{x,y,w,h}, bands{pts[]}, labels};
  BarChart {rects{x,y,w,h}, labels, baseline{x0,x1,y}};
  LineChart {line[pts], length, labels, callouts};
  DualLineChart {series[{line, length, color, name}], labels,
  callouts}; Waterfall {rects, connectors{x0,y0,x1,y1},
  labels, zeroY}; Slope {lines[{x1,y1,x2,y2}...], labels,
  axis{x1,x2,y0,y1}}; AreaCompare {squares{x,y,w,h}, labels,
  baseline(y)}; ShareDonut {paths[{d, color, opacity}],
  labels, legendRows{x,y,chip,color}, center{x,y}};
  TimeBreakdown {rows[{rects}], labels, legendRows};
  UnitGrid {cells{x,y,w,h,on}, labels};
  Timeline {axis{x0,x1,y}, ticks{x,text}, milestones{x,y},
  bars{x,y,w,h}, labels}.
  Labels and callouts are `chartLabel` records
  {text, x, y, w, h, fontKey, size, color, align} — exact
  painted boxes (ChartEl paints a div at x/y with width w).
  `labels` MIXES axis labels and value labels in one array
  (e.g. BarChart pushes valueText and category labels into
  the same list); the builder knows which is which only at
  the push site.
- Marker discs/rings are NOT in any geometry return: the
  builders compute disc records locally (DualLineChart's
  `discs`, r = (10|5.5)·s) for placement, then drop them;
  templates.tsx paints FIXED radii (disc r=5.5; endpoint ring
  r=10 + strokeWidth 2 → painted reach 11) at every
  resolution — item 32's mismatch. The manifest therefore
  carries marker CENTRES only (inside line point arrays).
- ShareDonut segments exist in geometry ONLY as SVG path
  strings (`arcPath` output) + `center{x,y}`; radii/angles
  are builder locals, not recorded.
- Legend rows paint ONLY a chip: ChartEl maps legendRows to
  a div at {x: r.x, y: r.y − chip/2, w: chip, h: chip} (no
  legend text is painted from legendRows; TimeBreakdown's
  legend text lives in `labels` as chartLabels, ShareDonut
  paints no legend text). Timeline ticks paint as lines
  axis.y±6, strokeWidth 2; milestones paint as a 14×14 rect
  rotated 45° centred on (m.x, m.y) → painted bbox
  14·√2 ≈ 19.80 square. Chart stroke widths: line 3.5,
  MoneyFlow band separator 3, baselines/axes/ticks 2,
  connectors (Waterfall) — thin lines in the same family.
- `check_render.py` section D (the current highlight proof)
  reconstructs the band rect ANALYTICALLY from `doc.zoom`
  only and never reads `doc.cam` — item 34's phantom rect
  (E10_37: reported 4.2 vs true 13.7 at the probe frame;
  22.8–23.4 at hold; threshold 6.0 from limits.json
  `highlight_min_warmth_delta`). Section D is NOT touched by
  this batch: its replacement is H's (Batch 7), consuming
  the oracle built here.
- `word_sync_audit.py` pairs shotlist statement words
  against the ASR atom file passed on its command line —
  the same atoms the cue builders consumed (items 25/37's
  common mode). It already loads Batch 3's ONE normalizer
  (sibling-file loader) and speaks the M1 status vocabulary
  (PASS/FAIL/INCOMPLETE, exit 0/1/3). `narration_assembly.py`
  pairs LOCKED narration tokens to atoms per statement via
  word_sync's pairing — the builders' alignment computation,
  unsealed and per-shot. Batch 0 §5.2: the runtime cue
  builders compute the episode alignment with difflib over
  locked tokens ↔ ASR atoms; no sealed artifact exists.

### 1.2 Homes (Batch 1/3 precedent: shared modules live in the FROZEN tools dir)

- Pixel oracle → NEW `TOOLCHAIN/FROZEN_FORMAT_V1/tools/
  pixel_oracle.py` (check_runner.py / number_normalizer.py
  precedent: one shared module in the frozen tools dir,
  consumed by path).
- Sealed narration alignment → NEW producer/verifier tool
  `TOOLCHAIN/FROZEN_FORMAT_V1/tools/narration_alignment.py`;
  the artifact is a per-episode JSON record (voice-stage
  home beside the episode's ASR/cue records — runtime data,
  not library code).
- Registration → emitted by the draw path itself:
  `layoutShot`'s return gains `registration` +
  `registration_residuals` per shot, computed in layout.mjs
  from the shot's elements + chart geometry (the only place
  that knows both). Default-on: every manifest the draw path
  builds carries it; there is no flag.

### 1.3 Registration design (deliverable b)

One record per drawable:
`{id, shot_id, kind, role, space, bbox, frames}` where
`space` is 'frame' (bbox is frame-space at the manifest's
env resolution) or 'doc-camera' (bbox is in the doc's base
frame space and reaches the screen through the named doc
element's cam/zoom — `via` carries the doc element id).
Chart-internal records also carry `basis`: 'exact' (the
record IS the painted box: labels, callouts, rects, nodes,
cells, squares, bars, legend chips, ticks, milestones) or
'padded-extent' (stroked shapes: bbox = geometry extent
expanded by REGISTRATION_STROKE_PAD_PX = 2 — derivation:
the widest chart stroke is the line polyline at 3.5
(half 1.75) + anti-alias allowance; overstating an obstacle
by ≤0.25 px is the safe direction for clearance, and H's
clearance convention is 4 px).

Element kinds (§4.1) register from the elements list with
roles: photo/doc/backdrop → 'face-carrier'; plate/band/
matte/map/credit → 'occluder'; text → the element's own
role (statement/quote/label/value/chart-title/... — H's
legal-overlap decisions key on these); chart → 'chart-host';
path → 'route'. The element's `plate` flag is copied
through (text/credit occlude when plate-carrying, §4.3).

Chart-internal kinds (§4.2) register from geometry:
'chart-label' (role recorded at the chartLabel push site —
chartLabel gains a trailing `role` field; roles used:
'axis-label', 'value-label', 'series-name', 'node-label',
'legend-label', 'center-label', 'milestone-label'),
'chart-callout' (role 'callout', or 'series-name' for the
DualLine name labels pushed into callouts), 'chart-bar'
(BarChart/Waterfall/TimeBreakdown/Timeline rects),
'chart-node' (MoneyFlow nodes), 'chart-flow-band' (polygon
extent, padded), 'chart-line' (LineChart/DualLine series
polylines + Slope segments, padded), 'chart-connector'
(Waterfall, padded), 'chart-axis' (baselines/zeroY/axes —
extent with the pad as thickness), 'chart-cell' (UnitGrid),
'chart-square' (AreaCompare), 'chart-legend-chip' (bbox by
the RENDERER's placement formula {x, y − chip/2, chip,
chip}), 'chart-tick' ({x−1, axisY−6, 2, 12} — the painted
line), 'chart-milestone' (the rotated square's bbox,
14·√2 centred on the recorded centre).

NAMED R3 RESIDUALS (recorded per shot in
`registration_residuals` when the kind occurs, with the
reason; these are the ONLY residuals):
- 'chart-marker' (point discs, endpoint rings/dots):
  geometry carries centres only; the painted radius is a
  renderer constant (r=5.5 / ring reach 11) that DISAGREES
  with layout's scaled placement radius ((10|5.5)·s) at
  s≠1 — item 32. Registering either number would certify a
  bound known wrong at one resolution. H's shared marker
  definition (Batch 7) makes markers registrable; E-2's
  coverage test re-runs at Batch 7's exit to close this.
  (Batch 0 §4.2 pre-flags marker rings as the proven R3
  case.) Milestones are NOT in this residual: no competing
  layout radius exists for them — centre + renderer formula
  is unambiguous.
- 'chart-donut-segment': geometry carries only SVG path
  strings + centre; sector raster bounds are not derivable
  from the record without re-deriving the arc (a second
  geometry implementation — the M2 shape this round exists
  to delete).

### 1.4 Oracle design (deliverable a)

`pixel_oracle.py` — the independent signal: it consumes
RENDERED PIXELS ONLY (never the builder's records for its
verdict; records may name WHERE to look, never WHAT is
there).
- `diff_mask(a, b)`: per-pixel max-channel |Δ| > eps
  (eps = ORACLE_CHANNEL_EPS = 8/255-scale units on 0..255 —
  above encode/anti-alias noise, below any painted
  element's weakest edge; validated by the ladder).
- `painted_bounds(mask)`: tight bbox of the changed region.
- `measure_band(img_with, img_without)`: bounds from the
  differential; warmth delta = section D's R−B metric
  (inside mean − surround strips) computed on img_with
  INSIDE THE PIXEL-DERIVED BOUNDS. (The metric's formula is
  rehomed here; section D's copy dies when H replaces it —
  Batch 7, recorded not done here.)
- `ink_slicing(img_without, bounds)`: glyph ink (dark-pixel
  mask of the page-only frame) crossing the bounds' top /
  bottom boundary rows → the band slices letters (item 35's
  perimeter shape; I consumes this in Batch 8).
- `clearance(bounds_a, bounds_b)`: signed separation
  (negative = overlap depth) — the chart sweep's primitive:
  each drawable's painted bounds come from its own
  differential against the common base frame.
- CLI speaking the check_runner status vocabulary
  (PASS/FAIL/INCOMPLETE, exit 0/1/3): `band`, `bounds`,
  `clearance`, `slice` subcommands over image files.
- Tolerance constants (adjudication-2 item O), derivation
  recorded in §5 of this ledger from the planted ladder:
  PIXEL_ORACLE_TOLERANCE_PX (bounds agreement) and
  PIXEL_ORACLE_DELTA_TOLERANCE (warmth-delta agreement),
  anchored on the E10_37 deltas (phantom 4.2 / true 13.7 at
  the probe frame, 22.8–23.4 at hold, gate 6.0).

### 1.5 Alignment design (deliverable c — its own gate)

`narration_alignment.py`:
- `build --narration F --asr F --out F`: tokenizes the
  LOCKED narration with Batch 3's ONE normalizer
  (canonical token stream — no second grammar); aligns the
  canonical narration tokens to the ASR atoms with difflib
  over canonical forms (the runtime builders' computation,
  Batch 0 §5.2), mapping each narration token to its atom
  span (atom index, onset, end); unmatched tokens recorded
  with atom=null — never silently dropped. Artifact:
  {schema 'narration-alignment/1', narration_sha256
  (sha256 of the narration file BYTES — the same value
  Batch 2's seal recomputes), asr_sha256 (sha256 of the ASR
  file bytes), token_count, tokens[], alignment_sha256
  (sha256 of the artifact's canonical bytes)}. Written
  byte-exact (binary write, K2a contract).
- `verify --narration F --asr F --alignment F
  [--episode-state F]`: recomputes both input hashes and
  the full alignment from the inputs and refuses on any
  mismatch; with --episode-state, also requires the
  artifact's narration_sha256 to equal the sealed record's
  narration_sha256 (Batch 2's binding — the seal's value,
  consumed not re-derived).
- `word_sync_audit.py` gains `--alignment F` (+ optional
  `--narration F`): main() refuses (FAIL) when the
  alignment's asr_sha256 ≠ the audited stream's sha256 —
  the audited atoms are not the sealed stream; audit()
  cross-validates every paired statement token's onset
  against the alignment's sealed onset for that narration
  token (streams aligned by canonical token sequence);
  disagreement beyond the audit's late tolerance is a
  violation naming the sealed alignment as its source.
  Without --alignment, word_sync's behaviour is unchanged.

## 2. Baseline (recorded BEFORE any code change; HEAD a765244)

### 2.1 Suites

Full set at a765244 (52 suites; logs in
`runtime/v211-batch5-work/baseline/suites312/` +
`suites313/`):

- `scripts/test_*.py` — 18 suites, py3.12: **18 green**
  (incl. test_episode_state, test_trust_model,
  test_v211_batch1/2/3, test_youtube_upload).
- FROZEN negative suites — 34 (33 by the
  `*_negative_tests.py` glob + `negative_tests.py`):
  under py3.12, 28 green; the 6 non-zero are the known
  interpreter/env cases. Under 3.13+kitdeps313:
  asset_mix, fix3_face, preflight, window_gates all PASS
  (their 3.12 red was the face layer's environment gap);
  v27 reads **54/55**, sole failure the pre-existing
  edge_grid harness case (53/55 under 3.12 — the two extra
  are the same interpreter gap inside its battery);
  text_scan FAIL (tesseract binary absent — the failure
  mode is the recorded one: its OCR cases cannot run, its
  fail-closed cases pass).
- Canonical baseline: **50/52 suites green under their
  proper interpreter**; the 2 reds (text_scan, v27's
  edge_grid case) are the pre-existing environment gaps
  recorded identically by Batches 1–3 — NOT this batch's
  to fix.
- Corpus word_sync baseline (for A-5): E10's plain audit
  (shotlist from the E10 packet, asr-corrected.json, cues)
  = **PASS**, exit 0 — 32 words-mode shots / 703 words, 1
  groups-mode shot / 3 groups (log:
  `baseline/corpus/e10-wordsync-plain.txt`). E10's
  text_lock seal binds narration.md at sha256
  55323f1f…d143cf8 — verified: the packet's narration.md
  hashes to exactly that value.

### 2.2 Corpus — pre-recorded expected verdicts

- Registration corpus: manifests built by the draw path
  from shipped shotlists — E10 (packet shotlist; its
  manifest under THIS library contains every §4.1 element
  kind: credit, doc, backdrop, text, photo, plate, map,
  path, band, chart, matte — verified at survey) and LAB
  (runtime/lab-v29/frozen/shotlist.json; DualLineChart +
  5 banded DocPages), plus a synthetic shotlist exercising
  all 11 chart kinds (canonical props from
  negative_tests.py GOOD_PROPS + fix3_chart's S14) and
  PhotoFull. Expected: every shot registers; every
  drawable kind present is registered or in the named
  residual set {chart-marker, chart-donut-segment}; no
  other residual appears. CORRECTION to the survey plan:
  E8's packet shotlist does NOT rebuild under this
  library (a caption fit LimitError under the current
  font metrics — it was built with its own vendored
  library at production time; reproduced on pristine
  a765244, pre-change, so not this batch's doing); E8 is
  dropped from the build corpus and E10+LAB carry it.
- Oracle corpus (E10_37 anchor): frame 5351 of the
  PRE-FIX segment file
  (`runtime/e10/scenes/render-fix2/joined/SegB.mp4` — the
  diagnosis's own measurement setup: segment-local shot
  start 5166 + local probe 185; the shipped master cannot
  carry this anchor because the episode-side fix changed
  the shot's camera before the full render). Baseline
  reproduction, measured with the fixture's independent
  warmth copy before the oracle existed: TRUE rect (cam
  record x 0–1586, y 332–608) = **13.66** (diagnosis:
  13.7); CHECKER rect (zoom record x 66–1853, y 436–643)
  = **4.14** (diagnosis: 4.14; the join reported 4.2).
  Expected: the oracle reproduces both within
  PIXEL_ORACLE_DELTA_TOLERANCE, and its fade-pair
  differential (5351 vs 5353) recovers the true rect's
  bounds within PIXEL_ORACLE_TOLERANCE_PX. (An earlier
  draft of this entry named the shipped master at frame
  5351 — that frame is a different shot there; the
  segment file is the correct source. Corrected during
  the build, before the green run.)
- Alignment corpus (E10): build the alignment from E10's
  locked narration + `runtime/e10/scenes/asr-corrected.json`;
  expected: narration_sha256 equals the E10 episode-state
  record's sealed narration_sha256 (Batch 2 binding);
  word_sync --alignment over E10's shotlist + asr-corrected
  atoms returns the same verdict as the plain audit
  (measured at baseline: see §2.1 work logs — the plain
  audit's E10 verdict is recorded before the change).

## 3. Changed-expectations list (PRE-REGISTERED)

- CE-1 Manifest shape: every shot record gains
  `registration` + `registration_residuals`; chart geometry
  label/callout records gain a `role` field. Suites
  asserting whole-record equality on manifests/geometry may
  need expectation updates naming this entry; field-level
  suites are unaffected. Determinism (same code, two runs)
  is unaffected.
- CE-2 `build_manifest.mjs` stdout/behaviour unchanged
  except the manifest content per CE-1.
- CE-3 word_sync_audit: new optional flags only; without
  --alignment every verdict is byte-identical to baseline.
- CE-4 No change to check_render.py, still_preflight.py,
  validate_shotlist.py, episode_state.py (other batches'
  surfaces): any suite moving because of them is a
  regression, not an expectation change.

## 4. Fixture plan (scripts/test_v211_batch5.py)

Gate split per the brief: fixtures O-* + R-* gate
deliverables (a)+(b); fixtures A-* gate deliverable (c)
separately. Every fixture runs RED against a765244 first
(receipt: fixtures-red-batch5.txt).

Oracle (a):
- O-1 ladder: planted page+band frames (band alphas spanning
  warmth deltas ≈3..24, known rects, incl. a 0.6-opacity
  fade-out case) — measured bounds within
  PIXEL_ORACLE_TOLERANCE_PX and deltas within
  PIXEL_ORACLE_DELTA_TOLERANCE of ground truth, every rung.
- O-2 self-certified band caught (item 35 shape): the
  builder record certifies the band over the spoken lines;
  the PAINTED band sits shifted, slicing the lines' glyphs.
  Legacy-shape control (warmth at the record's rect) passes;
  the oracle FAILS (ink-slicing at the painted bounds +
  painted-vs-ink-line bounds mismatch). Positive control:
  the correctly placed band PASSes the oracle.
- O-3 D4 blind-spot shape (item 30): planted chart frames
  (base / +callout / +axis-label) with the callout's painted
  bounds overlapping the axis label's; the legacy sweep
  replica (clearance over the obstacle set WITHOUT axis
  labels) passes; the oracle's clearance FAILS. Positive
  control: separated pair PASSes. Both at 1080p and 540p
  scales.
- O-4 E10_37 corpus anchor (§2.2): oracle warmth at the
  true rect ≈13.7, at the phantom rect ≈4.2 (env-skipped
  with a loud note if the runtime master is absent — the
  ladder O-1 carries the proof on a fresh checkout).

Registration (b):
- R-1 coverage (ERRATA E-2): manifests for a shotlist
  exercising all 8 templates + all 11 chart kinds at 1080p
  AND 540p; every Batch 0 kind (§4.1 + §4.2) is registered
  XOR named-residual; the residual set is exactly
  {chart-marker, chart-donut-segment}; no third state.
- R-2 correctness: DocPage band registers space
  'doc-camera' via the doc element; DualLineChart callout
  registered bounds equal its geometry record; axis labels
  carry role 'axis-label'; legend chip bounds follow the
  renderer placement formula.
- R-3 default-on: plain `build_manifest.mjs` CLI output
  (no flags, no env) contains registration for every shot.

Alignment (c):
- A-1 build+verify round-trip on a planted narration/ASR
  pair; artifact hashes bind both inputs; tokens tile the
  narration; onsets equal the atoms'.
- A-2 tamper refusals: a flipped onset in the artifact →
  verify refuses; narration edited after sealing →
  narration_sha256 mismatch → refuse.
- A-3 stale cue, joint corruption (row 4): shotlist +
  atoms corrupted together (a word's atoms and the
  statement's reveal times shifted consistently) — plain
  audit PASSes (common-mode control); audit --alignment
  FAILS.
- A-4 positive: uncorrupted shotlist + sealed atoms +
  --alignment → PASS (an always-refuse implementation
  fails this).
- A-5 E10 corpus (§2.2): alignment builds from E10's real
  inputs; narration_sha256 == the sealed record's value;
  word_sync --alignment verdict == the plain audit's.

## 5. Tolerance constants — derivation (adjudication-2 item O)

Recorded in `pixel_oracle.py`'s module docstring (the
constants live with their derivation):

- **PIXEL_ORACLE_TOLERANCE_PX = 2** (bounds agreement).
  Planted ladder (O-1): bands planted at known rects across
  opacities 1.0..0.18 are recovered from the differential
  with bounds error ≤ 1 px (the border is painted inside
  the rect, border-box, so the diff's dense bbox is the
  rect ± the anti-aliased edge pixel). 2 carries the
  ladder with margin and stays far below the smallest
  defect the oracle must separate (item 35's slicing shift
  is 8 px in the fixture; half a line pitch is ~15 px at
  1080p; the E10_37-class rect error is hundreds of px).
- **PIXEL_ORACLE_DELTA_TOLERANCE = 1.5** (warmth-delta
  agreement). Across the ladder the oracle's delta tracks
  the direct measurement at the planted rect within ~0.4;
  1.5 separates the E10_37 anchors (phantom 4.14 vs the
  6.0 gate — gap 1.86; true 13.66 vs the gate — gap 7.66)
  and the corpus anchor reproduces both diagnosis numbers
  within 0.06.
- **ORACLE_CHANNEL_EPS = 3** (per-channel change
  threshold). The weakest true edge on the ladder is the
  fade-0.18 border (max-channel delta ~6); eps sits below
  it with 2× margin and above the flat-area re-encode
  noise floor (~1–2) of production H.264 frames.

## 6. As-built notes and post-mortems

- **Density-projected bounds (post-mortem 1).** The first
  O-4 green attempt failed: the fade-pair differential's
  tight bbox overstated the band by ~15 px on three sides.
  Evidence: 440,876 changed pixels, only 5,176 outside the
  band rect, hugging its perimeter — a residual
  camera-settle halo on the neighbouring text lines (the
  pre-fix shot's pan spring tail), while the band's own
  diff is ~99% dense inside the rect. Root fix in the
  oracle, not the fixture: `mask_bounds` takes the DENSE
  region (row/column qualifies at ≥ ½ the peak count).
  The ladder stays exact under the rule (a solid planted
  element is its own peak). Lesson recorded
  (lessons-pending-batch5.json #1).
- **Onset-guided cross-validation (post-mortem 2).** The
  first A-5 run produced exactly 2 violations, both
  repeated-token mis-matches ('to' 79.11s vs sealed
  52.48s; 'the' 505.81s vs 492.27s): difflib aligned a
  repeated statement block to its first occurrence in the
  narration stream. Root fix in the checker, not the
  data: `_alignment_cross_check` now runs an onset-guided
  monotone DP assignment (skip-reference cheap,
  onset-agreeing match free, onset-disagreeing match
  expensive, skip-statement most expensive). A-3/A-3b
  still fail as required; A-5 passes. Lesson recorded
  (#2). difflib remains in the alignment PRODUCER, where
  both streams are complete (not excerpts).
- **Anchor provenance (post-mortem 3).** The O-4 anchor
  as first drafted (shipped master, frame 5351) measured
  a different shot: frame numbers are artifact-relative,
  and the episode-side camera fix re-framed E10_37 before
  the full render. The anchor now names the diagnosis's
  own artifact (pre-fix SegB segment) and reproduces its
  numbers exactly (13.66 / 4.14 vs 13.7 / 4.14). Also:
  `-ss` timestamp seeking landed one frame late in the
  fade (both deltas scaled ~0.7); frame-exact `select`
  extraction is required. Lesson recorded (#3). The
  shipped master's E10_37 (new landed rect) measures
  15.26 by the same metric — consistent with the family,
  recorded here as corroboration, not as the anchor.
- **Registration as-built vs §1.3.** As designed, with
  three refinements: (i) element records carry
  `basis: 'element'` (the basis vocabulary gained a third
  value beside 'exact'/'padded-extent'); (ii) the role
  vocabulary gained 'event-label' (Timeline event labels);
  (iii) REGISTRATION_STROKE_PAD_PX landed at 2 (the §1.3
  draft said 2.5; the derivation — widest stroke 3.5,
  half 1.75 + AA allowance, safe direction for clearance —
  supports 2, and the smaller overstatement is the more
  honest bound). CE-1 verified on the full E10 corpus:
  baseline vs new manifest elements are identical once the
  added `role` fields are stripped (zero geometry drift);
  E10 gains 379 registration records and exactly 2
  residuals (its two LineCharts' markers).
- **Downstream, named not built (per the brief):**
  check_render section D's replacement is H's (Batch 7),
  consuming pixel_oracle (the warmth metric's formula is
  rehomed in the oracle; section D's copy dies there);
  item 30's independent-signal proof lands in H, item
  36's in J; the 600-configuration sweep suite is K2b's
  (Batch 9) — this batch ships the oracle, a sweep-shaped
  D4 fixture (O-3, both scales), and names K2b as the
  consumer. The E-2 coverage test (R-1) re-runs at Batch
  7's exit, where the chart-marker residual must close
  via H's shared marker definition. Binding the alignment
  artifact's own hash into episode_state is Batch 8-F's
  integration point; F cannot be accepted until gate (c)
  below passes — it does.

## 7. Results

- Fixtures: RED 19/19 red on pre-fix code for the
  expected reasons only (receipt fixtures-red-batch5.txt
  + addendum); GREEN **19/19 pass** in 87.5 s (receipt
  fixtures-green-batch5.txt).
- Corpus: registration coverage over E10 (all §4.1 kinds;
  379 records, 2 marker residuals) + LAB + synthetic
  all-chart shotlist at 1080p and 540p (R-1); oracle
  E10_37 anchor reproduced (O-4); alignment E10 verdict
  == plain audit's baseline PASS, narration hash == the
  seal's bound value (A-5).
- Suites vs baseline: full set re-run (logs in
  `runtime/v211-batch5-work/final/`). scripts/test_*.py:
  **19/19 green** under py3.12 (the 18 baseline suites +
  the new batch-5 suite). Negative suites: under py3.12
  the non-zero set is {asset_mix, fix3_face, preflight,
  v27, window_gates} — the baseline's interpreter-gap
  five; under 3.13+kitdeps313 asset_mix, fix3_face,
  preflight and window_gates all PASS and v27 reads
  **54/55** with the sole failure the pre-existing
  edge_grid harness case — identical to baseline.
  text_scan now PASSES under both interpreters:
  tesseract is present in the environment now (absent
  when the baseline was recorded) — an environment
  change, not an effect of this branch (the branch diff
  contains nothing OCR-related). Canonical closeout:
  **52/53 suites green under their proper interpreter,
  zero regressions** — every baseline-green suite is
  green; the only remaining red is v27's pre-existing
  edge_grid case.
- Goldens: `git diff --name-only a765244..HEAD` contains
  ZERO golden files; the full changed-file list is the 4
  code files of this batch's scope + ledger + receipts +
  the fixture suite + timing records + lessons-pending.

## 8. Two-stage self-review

### 8.1 Stage 1 — spec compliance

- (a) Oracle + named constants with derivations: DONE
  (pixel_oracle.py; §5). Row-4 fixtures: self-certified
  band CAUGHT (O-2 — legacy control passes, oracle fails
  on slicing + bounds); D4 blind-spot shape CAUGHT (O-3 —
  legacy replica passes, oracle clearance fails, both
  scales). Verification no longer consumes the builder's
  derivation: bounds and verdicts come from differentials
  and ink measured in the frames.
- (b) Scoped registration: DONE (layout.mjs
  registrationFor/chartRegistration, default-on in every
  manifest; chartLabel roles at all 29 push sites).
  ERRATA E-2 coverage test: DONE (R-1) — every Batch 0
  kind registered XOR named-residual over the corpus at
  both resolutions; residual set exactly {chart-marker,
  chart-donut-segment}, each with its reason recorded in
  every affected shot's registration_residuals.
- (c) Sealed alignment: DONE (narration_alignment.py;
  consumes Batch 2's seal binding — verify checks the
  artifact's narration_sha256 against the episode seal's
  text_lock sha256; E10's real record passes). word_sync
  cross-validation: stale cue agreeing with its own atoms
  FAILS (A-3 hash gate; A-3b token-stream layer with the
  hash gate satisfied). NOT built, as the brief orders:
  section D replacement (H), item 30/36 proofs (H/J),
  the 600-config sweep (K2b), episode_state binding of
  the artifact hash (F).
- Discipline: inventory + baseline + CE list recorded
  before code (§§1–3, commits 127f1db/6b4ffbd); red
  before green with batch-scoped receipts; reworked
  fixtures re-run red (O-2 addendum); clean corpus with
  pre-recorded verdicts (§2.2, as corrected in §6);
  goldens untouched (§7); lessons append-ready only
  (lessons-pending-batch5.json — append_lesson.py NOT
  run); no edits to validate_shotlist.py (Batch 4's
  surface), episode_state.py's check set (Batch 2's), or
  check_render.py (H's).

### 8.2 Stage 2 — quality

- The oracle's API is the minimum H/I need (measure,
  bounds, clearance, slicing, band verdict) with the
  status vocabulary and exit codes of the M1 runner; the
  density rule is inside mask_bounds, the one place every
  bounds consumer shares, not re-implemented per caller.
- Registration is computed in the draw path from the same
  records the renderer paints (geometry + renderer
  formulas for chips/ticks/milestones) — no second
  geometry implementation anywhere; where derivation
  would have required one (donut sectors), the batch
  names a residual instead of building it.
- The alignment producer calls the ONE normalizer for
  every grammar decision; span recovery is replay
  bookkeeping asserted equal to canonical_tokens on both
  sides at every build, so a recovery bug refuses the
  seal instead of sealing a wrong artifact.
- Residual risks, honestly: (i) canonical_spans replay is
  O(words²) canonicalizations — an episode build takes
  ~20 s (measured in A-5); acceptable at the voice stage,
  worth a faster span path only if it ever gates
  interactively. (ii) The cross-validation DP is
  O(S×A) ≈ 1.2M cells on E10 (~2 s inside a ~25 s audit);
  fine. (iii) pixel_oracle's ink threshold is tuned to
  light pages (documents); dark-plate chart frames use
  the differential entry points, not ink slicing — H
  should keep that split. (iv) E8's shotlist not
  rebuilding under this library (pre-existing, §2.2)
  means the registration corpus leans on E10+LAB for
  shipped data; the synthetic corpus covers the chart
  kinds neither ships.

### 8.3 Gate verdicts (recorded SEPARATELY, per the brief's gate split)

- **Gate (a)+(b) — oracle + registration: PASS.**
  Fixtures O-1..O-4, R-1..R-3 green; corpus verdicts as
  pre-recorded; suites at baseline (see §7 closeout).
- **Gate (c) — sealed narration alignment: PASS.**
  Fixtures A-1..A-5 green, including the joint-corruption
  refusal and the E10 corpus against the real seal.
  Batch 8-F's acceptance precondition on this gate is
  satisfied.

## 9. Coordinator review (two-stage, 2026-11-26)

**Stage 1 — spec compliance: PASS, both gates.** (a) The
oracle consumes rendered pixels only; the three tolerance
constants exist as named constants with derivations
(coordinator grep: PIXEL_ORACLE_TOLERANCE_PX=2,
PIXEL_ORACLE_DELTA_TOLERANCE=1.5, ORACLE_CHANNEL_EPS=3 —
the §1.4 draft's eps=8 was superseded by the §5 ladder
derivation, recorded, not silent). (b) Registration is
default-on in the draw path; the residual set in code is
exactly {chart-marker, chart-donut-segment} (coordinator
grep of layout.mjs), each with its reason; ERRATA E-2's
coverage test (R-1) is built and re-runnable at Batch 7's
exit. (c) The alignment artifact binds Batch 2's sealed
narration hash and Batch 3's ONE normalizer; the gate
split is honoured — verdicts recorded separately, and
Batch 8-F's precondition on gate (c) is met. NOT built,
as ordered: section D replacement (H/Batch 7), item 30/36
proofs, the 600-config sweep (K2b/Batch 9). Diff =
exactly the 4 in-scope code files + records; zero goldens
(coordinator-verified). The two brief corrections (E8
corpus, O-4 anchor re-base) are evidence-backed,
reproduced on pristine a765244, and recorded in §2.2/§6 —
accepted; the shipped-master corroboration (15.26) is
correctly NOT used as the anchor.

**Stage 2 — quality: PASS.** Coordinator re-ran
`test_v211_batch5.py` on the branch tip: 19/19 OK. After
merging into task/v211-build (b1c1d3b, no conflicts — the
two batches touched disjoint files), the coordinator
re-ran on the MERGED tree: batch1 OK, batch2 OK, batch3
OK, batch4 ALL PASS, batch5 OK, test_episode_state OK.
The three post-mortems (density-projected bounds,
onset-guided cross-validation, anchor provenance) are
root fixes in the shared code with lessons recorded, not
fixture patches. Residual risks in §8.2 (alignment build
~20 s, oracle ink threshold tuned to light pages) are
honestly named and land on the right consumers (H keeps
the differential/ink split).

**Verdict: Batch 5 ACCEPTED — gate (a)+(b) PASS, gate
(c) PASS.** Lessons stay append-ready in
lessons-pending-batch5.json (rebind path, as Batches 1–4).
