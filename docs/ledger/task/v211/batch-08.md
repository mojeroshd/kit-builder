# v2.11 Batch 8 (main half) — I: the highlight band derives from measured ink

Status: IN PROGRESS — inventory + design + CE list recorded
before any code change; baseline sweep running.
Branch `task/v211-build`, batch-start HEAD **1bd6bac**
(Batches 0–7 merged, coordinator-accepted, verified green).
Spec: BUILD-BRIEF-v3 §1 row 12 (Class I, item 35) VERBATIM —
the fixture list in that row is the contract; §2 Batch 8
section; §5 review gates. CLASS-MAP-v2 Class I (removal:
derive). Consumes: Batch 4 (G — the shared ink routine in
`measure_text_block.py`, `line_boxes`, the owned ingest
completeness check) and Batch 5 (M3 — `pixel_oracle.py`,
whose `slicing()` / `band_verdict()` are the perimeter
ink-slicing check). Exit check (brief §2, Batch 8): Batch
6's DocPage-band fixture B-07 re-runs at this batch's exit.
Class F builds in parallel in another worktree; this batch
does NOT touch `word_sync_audit.py` or episode_state.py's
alignment binding.

## 1. Inventory survey (recorded BEFORE any code change)

### 1.1 The band today — three authorable surfaces, one shared well

- **The rectangle is authored data.** `shot.props.band`
  {x0,y0,x1,y1} (crop-view fractions) is written by the
  episode builder and consumed by: `src/layout.mjs` (the
  band element's bbox, the camera target, the banded
  landing, the cam moves' spoken region), `src/templates.tsx`
  (the renderer paints the band DIV from `shot.props.band`
  directly — not from the manifest element), and
  `tools/validate_shotlist.py` (shape check + band-fit).
- **The timing is authored data.** `shot.props.bandWindow`
  {reveal:[from,to], out} is written by the episode builder
  (from ASR word onsets); layout records it on the element
  as frames + `draw`; the validator mirrors its min-draw /
  draw-before-out rules; `tools/window_gates.py` re-judges
  it as a fallback when the manifest carries no band element.
- **The gate compares the band against its own source.**
  `check_band_fit` (validate_shotlist.py) requires the
  authored band to sit within `gates.band_fit_margin_frac`
  of the pool's `text_block` edges — the same record the
  band was copied from (item 35's mechanism; CLASS-MAP:
  "builder and checker drinking from the same well"). The
  pool block itself was measured at pool stage on a
  --region scoped to the passage — the region WAS the
  anchor, and E10_37's original block was "pitch-sliced
  from a wrong anchor and covered the lines FOLLOWING the
  quote" (the shipped pool record's own tool note).
- E10's shipped pattern (runtime evidence): spec.py authors
  each band by hand; fix round 2 re-measured the blocks as
  "per-line ink extents of exactly the passage's printed
  lines, identified against the locked narration" — i.e.
  the passage was always identified editorially, against
  the narration; only the GEOMETRY was authored/copied.
  Class I keeps the editorial act (naming) and deletes the
  authored geometry.

### 1.2 What Batch 4/5 hand this batch

- `measure_text_block.py` (TOOL_ID `measure_text_block/2.11`):
  ONE ink extraction (`_extract_ink`), components, rows;
  `measure()` records the block + `line_boxes` — EVERY line
  segment of the measured area (all runs' rows + figure
  boxes), sorted by (y0, x0) = reading order — plus
  `source_sha256`, `region` (always recorded; whole page =
  [0,0,1,1]), `line_pitch`. `check_ingest_completeness(path,
  block)` verifies every ink pixel lies inside some recorded
  line box (under-coverage only; raises when it cannot run).
  `sliced_edges(tb)` is the one partial derivation.
- `pixel_oracle.py`: `slicing(img_without, bounds)` — glyph
  ink straddling the bounds' top/bottom boundary rows;
  `band_verdict(img_with, img_without, ink_lines, margin)` —
  visibility + slicing + painted-vs-expected bounds (the
  expected bounds are the ink lines' union + margin).
  Tolerances: PIXEL_ORACLE_TOLERANCE_PX = 2,
  PIXEL_ORACLE_DELTA_TOLERANCE = 1.5.
- Registration (Batch 5/7): the band element registers
  space 'doc-camera' via the doc element, from its bbox —
  the element shape {id, kind 'band', bbox, frames, draw}
  is what check_render section A (bbox), section D
  (frames/draw + pixels), geometry_check and
  docpage_readability consume. Batch 6's B-07 hand-builds
  exactly this element shape; it does not read props.band.
- `still_preflight.py` band-fit layer (v2.7 D4): for every
  shot with `props.band`, edge strips are cropped around
  the manifest band bbox into the pack (`band-edges/`) and
  content-checked; the record lands in the preflight
  record's `band_fit` section. This is the stills-pack
  surface the brief's contact sheets extend (§3.6).

### 1.3 Corpus probes (E10's five banded shots, 2.11 measurer)

Whole-page measures of the five shipped pages (probe
scripts + outputs in `runtime/v211-batch8-work/probe_e10*.py`):
inventories of 37–44 lines (report pages) and 11 lines
(E10_37's crop); the shipped corrected pool blocks identify
each passage's lines against the fresh inventory (the spans
are computed in the fixture from the shipped records, not
hard-coded). E10_37's page carries the quote's lines and
the following lines the original block wrongly covered —
the wrong-anchor shape survives in the shipped data.

## 2. Baseline (recorded BEFORE any code change)

Full sweep via `runtime/v211-batch8-work/run_suites.sh
baseline` (every `scripts/test_*.py` + every FROZEN
`*_negative_tests.py`/`negative_tests.py` under py3.12,
plus the interpreter-sensitive set under py3.13+kitdeps313).
Result (summary + per-suite logs in
`runtime/v211-batch8-work/baseline/`):

- Every `scripts/test_*.py` green EXCEPT
  test_v211_batch6 rc=1 under py3.12 — the known
  interpreter gap (py3.13 run rc=0).
- Pre-existing frozen-suite reds at 1bd6bac, all with
  signatures this batch must reproduce EXACTLY (not
  chase, not worsen):
  - asset_mix / preflight / window_gates negative tests
    (both interpreters) and the v27 frozen battery's
    window_gates + preflight sub-batteries — ALL rooted
    in ONE defect at HEAD: `still_preflight.py` main()
    calls run_face_layer with a `face_rows` name that is
    never assigned anywhere in the file (verified:
    `git show HEAD:...still_preflight.py | grep -c
    face_rows` = 1, the use only). A Batch 6 leftover in
    the face layer's main() wiring — outside this
    batch's scope (Class B/F surfaces); reported here
    for the coordinator and the pre-merge replay.
  - text_scan_negative_tests rc=1 — OCR could not run
    in this environment (pre-existing).
- measure() golden records for the five E10 pages +
  fix2 doc.png (whole-page and two region measures)
  captured pre-change in
  `runtime/v211-batch8-work/golden-before.json`; the
  post-change capture is byte-identical (this batch does
  not modify measure()'s code path at all — derive_band
  reuses its private machinery and asserts its inventory
  against a fresh measure() record).

Goldens at baseline: `git status` clean at 1bd6bac.

## 3. Design

### 3.1 The data names only the passage

- `props.band` and `props.bandWindow` are DELETED as data.
  A shotlist carrying either is refused (validator
  violation; layout LimitError) — the deleted override
  path admits nothing.
- `props.passage = {"lines": [first, last]}` — 0-based
  inclusive indices into the asset's whole-page line
  inventory (the pool `text_block`'s `line_boxes`, in the
  measurer's recorded reading order). Indices are names,
  not geometry: they carry no coordinates, and every
  coordinate derives from the named lines' measured ink.
  This is the editorial act E10's fix round 2 already
  performed ("identified against the locked narration"),
  recorded as data instead of as a copied rectangle.
- The pool `text_block` for a banded asset must be a
  WHOLE-PAGE measurement by the current measurer (region
  [0,0,1,1], `line_boxes` present, `source_sha256` bound
  to the asset file) — measured once at ingest.

### 3.2 The derivation — ONE place, the shared ink routine

`derive_band(path, block, passage)` in
`measure_text_block.py`, beside `measure()` and built on
the same analysis (the extraction/components/rows code is
factored into one `_analyse()` the two share; `measure()`'s
records stay byte-identical — Batch 4's suite pins them):

1. Re-analyse the page from its own ink; the fresh line
   inventory must EQUAL the pool block's recorded
   `line_boxes` (else the naming cannot be grounded —
   BandIncomplete). The block's `source_sha256` must match
   the file (else BandIncomplete).
2. Rows split into segments at gutter-scale gaps
   (CHANNEL_GAP_SCALE × the page's word-gap scale — G's
   own channel test at row level). The passage's segment
   in each named row is chosen by x-continuity across the
   passage's rows (seeded by the rows carrying exactly one
   segment); a passage row whose segment cannot be
   determined, or that names a figure-class box, is
   BandIncomplete — fail closed, no guessing.
3. Per named line, the band segment = the segment's true
   ink box expanded by a FIXED margin, capped at the
   neighbour midpoint against ALL nearby ink:
   - margin = `BAND_MARGIN_PITCH_FRAC` (0.5) × the page's
     line pitch, on every side (the pitch is the page's
     own text scale; at E10's pages this reproduces the
     shipped bands' ~half-gap margins);
   - vertical caps: the midpoint to the nearest ink row
     above/below whose x-range meets the segment's
     (margin-expanded) x-range; horizontal caps: the
     midpoint to the nearest segment in the same row;
   - a side whose available half-gap is below
     `BAND_MIN_MARGIN_PX` (3 px, page pixels) cannot hold
     a safe margin — BandIncomplete (the unconstructable
     shape: the author then chooses a presentation from
     the EXISTING approved set at authoring time — e.g.
     the excerpt crop — never a shrunken margin).
4. The record: {"tool": TOOL_ID, "source_sha256",
   "passage": [first, last], "lines": [[x0,y0,x1,y1]…],
   "rect": [union]} in full-image fractions at the
   measurer's 4-dp rounding — deterministic, so a gate
   re-derivation compares EXACTLY. Derivation never
   writes to the image or the block (non-destructive,
   fixture-proven).
5. A passage line whose ink touches the measurement
   frame strip (the fresh analysis's partial evidence on
   a side the band would expand toward) is
   BandIncomplete: the inventory cannot certify that
   line's full ink.

The episode builder embeds the record as
`props.band_derived`. It is a derived record, not
authored data: the validator re-derives it from the bound
asset + pool inventory and refuses ANY mismatch (§3.4) —
a hand-written or hand-shifted record does not stand.

### 3.3 Layout + renderer — camera/timing derive from the bands

`src/layout.mjs` (DocPage):
- bandProp := the derived record's rect converted from
  full-image to VIEW coordinates through the shot's crop
  (identity without a crop); the record's per-line
  segments convert the same way. All existing consumers
  (camera target, banded landing, cam spoken region) read
  the derived rect exactly where they read the authored
  one. A banded shot with a missing/malformed record
  throws (fail closed at build).
- The band element gains `lines`: the per-line segment
  bboxes in doc base-frame pixels; `bbox` stays the union
  (registration, section A, geometry consumers unchanged).
- Timing derives: the element's frames are
  [0, duration_s] and `draw` = {from: 0, to: land_s} —
  the highlight draws on over the camera's own landing
  window (the move IS the highlight path) and holds to
  the shot end. land_s derives from the band (via the
  landing computation), so a changed band changes the
  timing with it; no authored window remains. If land_s
  is below `gates.docpage_band_min_draw_s` the shot is
  unrepresentable as banded and layout throws.
`src/templates.tsx` (DocPage): the band paints from the
manifest ELEMENT's `lines` (one strip per line inside the
union-bbox container, the draw sweep clipping the
container) — `shot.props.band` is no longer read, so the
paint and the manifest are the same record by construction.

### 3.4 The validator — band-fit is replaced by re-derivation

`check_band_fit` is DELETED (with its only consumer, the
DocPage band branch). In its place, `check_band_derived`:
- `props.band` / `props.bandWindow` present → VIOLATION
  (deleted authorable paths, v2.11 Class I).
- No passage and no focus → the existing "needs a band or
  focus" violation, reworded to the passage; no passage
  and no `band_none` → the existing declaration violation.
- Passage present:
  - shape errors → VIOLATION;
  - no `band_derived` record → VIOLATION (the band is
    derived by the tool, never authored);
  - pool block missing, region-measured, pre-2.11, or
    without `line_boxes` → INCOMPLETE (the inventory
    cannot ground a derivation; re-measure whole-page);
  - no --assets-dir / unreadable asset → INCOMPLETE
    (provenance not verified — the v2.10 M1 pattern);
  - ingest completeness over the pool block: hash
    mismatch → INCOMPLETE; uncovered ink → VIOLATION
    (the inventory under-covers the page — the
    over-coverage fixture's completeness half);
  - `derive_band` re-derivation ≠ the recorded record
    (tool, source hash, passage, lines, rect — exact)
    → VIOLATION; BandIncomplete → INCOMPLETE with the
    derivation's reason.
- The bandWindow draw mirror in the DocPage branch is
  deleted with the data it mirrored (the draw window is
  layout-derived and judged on the manifest by
  window_gates + check_render, as today).
- `gates.band_fit_margin_frac` dies with the fit check
  (removed from limits.json + limits.mjs if nothing else
  consumes it — verified by grep before removal).

### 3.5 window_gates — the manifest element is the only band record

The band gate's element path is unchanged (it already
judges the manifest element's `draw`). The shotlist
fallback is deleted with its input: banded := the shot
carries `props.passage`; a banded DocPage whose manifest
carries no band element records the existing
`band_draw_missing` violation (the v2.9 silent-skip shape,
kept).

### 3.6 still_preflight — band-boundary contact sheets in the pack

The band-fit layer's banded test becomes `props.passage`.
Beside the existing per-edge crops, the layer now writes
a **band-boundary contact sheet** per banded shot into
the pack (`band-edges/<shot>_sheet.png`): the still
cropped to the band's union bbox (with margin), 2×,
with every derived segment's boundary drawn over the
still at its recorded position and the shot labelled —
the reviewer's one-glance proof that each line's band
hugs its ink and slices nothing. The sheet is recorded
in the preflight record's `band_fit` section {file,
sha256} beside the crops, and content-checked like the
crops (a flat/unreadable sheet is not evidence). The
layer is factored into `run_band_layer(...)` (the
run_face_layer pattern) so fixtures drive it directly.

### 3.7 What is NOT built

- No new presentation code path: an unconstructable band
  records INCOMPLETE and the author falls back to the
  existing approved presentations at authoring time.
- No OCR / text matching: passage selection stays the
  recorded editorial naming (the named residual —
  wrong-passage selection — watched by ingest
  completeness, the perimeter check and the contact
  sheets, per the class map).
- Class F's surfaces (word_sync_audit.py, the
  episode_state alignment binding) are untouched.

## 4. Pre-registered changed expectations (CE list)

Recorded BEFORE the implementation. Any expectation
change beyond this list is a regression unless added
here with evidence before the batch closes.

- **CE-B8-1 (validator band suites)**: suites whose
  packets ground a band on `props.band` = the pool
  text_block (fix2/fix3 validator negative tests,
  negative_tests band cases, Batch 1's + Batch 4's
  validator-packet helpers) are re-pointed to the new
  regime: the asserted properties that survive (a band
  that slices text fails; a partial/region-less block
  never lets a banded packet PASS) are re-planted as
  their Class I shapes (authored rectangle → violation;
  hand-shifted derived record → re-derivation mismatch;
  region/region-less inventory → INCOMPLETE). The
  band-fit property itself (band vs block margin) is
  DELETED by row 12 and its cases are removed with this
  entry as their record.
- **CE-B8-2 (Batch 4 E-4)**: the end-to-end slice case's
  outcome class changes FAIL → INCOMPLETE: the sliced
  REGION block no longer grounds a band at all (Class I
  deletes region grounding), so the packet is refused as
  underivable — still caught end-to-end, never a PASS.
  The measurer-side E-4 assertions (partial recorded)
  are untouched.
- **CE-B8-3 (window gates)**: fix2_window / window_gates
  band cases that judge a shotlist `bandWindow` record
  are re-pointed to the manifest element's derived draw
  (the only band timing record left); the
  band_draw_missing property is preserved, keyed on
  `props.passage`.
- **CE-B8-4 (edge grid)**: run_edge_grid's banded case
  (which copied the band into the pool — the v2.7 shape
  its own comment flags) is rebuilt on a real measured
  page + passage + derived record.
- **CE-B8-5 (still preflight)**: preflight band cases
  keyed on `props.band` are re-keyed on `props.passage`;
  the band_fit record gains the sheet entry.
- **CE-B8-6 (manifest shape)**: the band element gains
  `lines`; suites asserting whole-element equality on
  band elements may need expectation updates naming this
  entry. Element bbox/frames/draw semantics are
  unchanged; draw.from is now always 0 and draw.to the
  shot's land_s (was: the authored window).
- **CE-B8-7 (Batch 6 B-07)**: B-07 hand-builds the
  manifest band element (bbox/frames, doc-camera
  registration) — the shape this batch preserves — so it
  is expected to re-run green UNCHANGED at the exit
  check; if the run shows otherwise, the fixture is
  migrated here with the reason recorded.
- **CE-B8-8 (edge-grid drawn ink, added at close with
  evidence)**: run_edge_grid's drawn band lines switch
  from the float recipe (0.15 offset, 0.7 height) to
  integer raster-safe proportions (0.2 offset, 0.6
  height). Evidence: the band-wide case's footprint
  pitch is 14.6 px; the float recipe rasterizes its
  lines 2–3 px apart — a page no band can be derived
  on (half-gap below the oracle's 2 px tolerance), so
  the grid's tier-1 self-check could not go green
  under Class I for reasons unrelated to any case's
  data. Case data (band rect, crop, aspect) is
  unchanged; only the synthetic ink's leading is drawn
  at integer pixels.

## 5. Fixture plan (`scripts/test_v211_batch8.py`)

Every fixture runs RED against 1bd6bac first (receipt:
`fixtures-red-batch8.txt`), then GREEN after the fix
(`fixtures-green-batch8.txt`). Synthetic pages are PIL
bar/text pages in the fix3_measurer style, plus the E10
corpus (runtime assets; env-skipped with a loud note if
absent — the synthetic fixtures carry the proof on a
fresh checkout).

Derivation (measurer):
- **I-1 MUST-BUILD, E10 corpus**: the five original
  banded shots (E10_08/12/15/29/37) — passage spans
  recovered from the shipped corrected pool blocks
  against a fresh whole-page inventory; derive_band
  yields a record for each; every segment contains its
  line's full ink; no segment contains any non-passage
  line's ink; the oracle's slicing() over each painted
  segment (page + painted band) is False. Refusal on
  any of the five FAILS the row.
- **I-2 wrong anchor (E10_37)**: the passage names the
  quote's lines; the derived rect covers exactly those
  lines' ink and does NOT cover the following lines'
  ink (the original defect's landing); a control
  derivation naming the following lines lands there
  instead — the anchor is the naming, not the page.
- **I-3 MUST-REFUSE, unconstructable**: a planted page
  whose passage lines sit closer than the minimum
  margin allows (and a passage naming a figure box)
  → BandIncomplete; through the validator, the packet
  records INCOMPLETE, never a band.
- **I-4 author-supplied rectangle REJECTED**: a
  shotlist carrying `props.band` (no passage) fails
  the validator with the deleted-path violation and
  fails layout with a LimitError; `props.bandWindow`
  likewise; a hand-shifted `band_derived` record fails
  the validator's re-derivation.
- **I-5 perimeter / 6 px shift**: on a synthetic page
  with ~4 px derived margins, the painted derived band
  passes the oracle (slicing False, band_verdict PASS
  against the lines' expected bounds); the same band
  shifted 6 px FAILS (slicing True; band_verdict FAIL).
- **I-6 over-coverage across a gutter**: a two-column
  synthetic page; the left-column passage's segments
  cap at the gutter midpoint (no segment crosses it);
  a widened recorded record fails re-derivation; a
  pool inventory with the right column's line boxes
  deleted fails ingest completeness and the validator
  refuses the packet.
- **I-7 camera/timing derivation**: manifests built by
  node for the same shot under two different passages
  — zoom/cam and the band element's draw window change
  with the derived band and equal the layout values
  computed from it (draw.to == doc zoom land_s; band
  bbox == the segments' union mapped through the doc
  box); no authored band/bandWindow anywhere in the
  shotlist.
- **I-8 non-destructive**: the page file's sha256 and a
  fresh measure() record are identical before and
  after derive_band runs.
- **I-9 contact sheets**: run_band_layer on a planted
  mini-pack (stills + manifest) writes the sheet for
  the banded shot into the pack with its recorded
  hash; for the 6 px-shifted element the sheet's drawn
  boundaries sit on the shifted positions (pixel-proven)
  while the oracle's slicing verdict on the same still
  + bounds FAILS — the sheet shows the defect the
  machine records.

Validator/layout integration is exercised through
I-3/I-4/I-6's packets (validator CLI, fix3 pattern) and
I-7's manifest builds (node build_manifest.mjs).

**Exit check**: Batch 6's B-07 (scripts/test_v211_batch6.py,
py3.13 + kitdeps313) re-runs at this batch's exit; the
result is recorded in §7.

## 6. Implementation (as built)

- **measure_text_block.py** — `derive_band(path, block,
  passage, view=None)` added beside `measure()` (which
  is NOT modified; golden measure records captured
  before/after are byte-identical). It re-runs the
  shared routine's private machinery via two new
  helpers: `_page_inventory` (every inventory entry —
  text rows and figure boxes — in measure()'s order)
  and `_row_segments` (a row's components split at the
  page's PERSISTENT gutters: x-channels blank in every
  row, wider than CHANNEL_GAP_SCALE × the page word-gap
  scale — measure()'s own channel derivation, applied
  page-wide). Per passage line, the segment is chosen
  by x-continuity chains across the span (the shot's
  crop `view`, when present, filters chains; exactly
  one surviving chain or BandIncomplete). Each line's
  band = segment ink + fixed margin
  (BAND_MARGIN_PITCH_FRAC = 0.5 × page pitch), capped
  at the midpoint to ALL nearby ink (vertical: nearest
  x-overlapping inventory entry; horizontal: nearest
  same-row segment — same-row segments are all the ink
  that y-overlaps the line's band, so the cap population
  is complete). Any side's capped margin <
  BAND_MIN_MARGIN_PX = 2 (the oracle's own tolerance)
  → BandIncomplete; a figure entry in the passage, a
  sliced-edge line (fresh partial evidence), neighbour
  ink interleaving the segment's y-band, or any
  recorded-vs-fresh measurement mismatch (line_boxes,
  source hash, box, pitch, partial evidence) →
  BandIncomplete. Record: {tool, source_sha256,
  passage, view, lines (per-line 4dp fraction rects),
  rect (union)}. CLI: `--passage F,L [--view …]`,
  INCOMPLETE + exit 1 on BandIncomplete.
- **layout.mjs** — `derivedBandRects(shot, crop)` maps
  the record into view coordinates. `props.band` /
  `props.bandWindow` present → LimitError; a banded
  shot (props.passage) with a missing/malformed record
  → LimitError. The band element gains `lines`
  (per-segment doc base-frame px), keeps union
  bbox/frames; frames = frames(fps, 0, duration_s);
  draw = {from: 0, to: landS}; landS below
  gates.docpage_band_min_draw_s → LimitError.
  templates.tsx paints per-line segment divs from the
  band ELEMENT (union-bbox container, draw clip sweep);
  `shot.props.band` is no longer read anywhere in src.
- **validate_shotlist.py** — `check_band_fit` DELETED,
  replaced by `check_band_derived`: deleted-key
  violations for props.band/bandWindow; passage shape;
  pool block not a whole-page current measurement →
  INCOMPLETE; sliced-edge passage contact (via the
  KEPT `_block_sliced_edges`) → INCOMPLETE; provenance
  (recorded source hash ≠ bound file hash) → VIOLATION
  (the old check's A4 property, preserved); Batch 4's
  ingest completeness (cannot run → INCOMPLETE,
  uncovered ink → VIOLATION); re-derivation equality
  (BandIncomplete → INCOMPLETE; record ≠ re-derived →
  VIOLATION; derivable-but-unrecorded → VIOLATION).
  `gates.band_fit_margin_frac` removed from limits.json
  + limits.mjs (its only consumer was the deleted
  check). contracts.json + contracts.mjs
  `highlight_binding` text updated to the Class I
  mechanism (1-line diff each).
- **window_gates.py** — gate_band_draw's shotlist
  fallback branch DELETED; band_draw_missing re-keyed
  on props.passage (CE-B8-3).
- **still_preflight.py** — the band layer is factored
  into `run_band_layer(...)`; banded keyed on
  props.passage; a band element without `lines` fails
  the layer; new `band_boundary_sheet()` writes
  `band-edges/<sid>_sheet.png` (union bbox + 24 px,
  2×, label bar, each segment outline in (220,30,30)
  width 3), content-checked (stddev > 1.0) and recorded
  in band_fit[sid]["sheet"] {file, sha256} (CE-B8-5).
- **run_edge_grid.py** — build_grid converts banded
  golden cases after measuring the drawn page: band/
  bandWindow popped, passage = whole inventory,
  band_derived = derive_band result (CE-B8-4).

### Post-mortems (failures met while building, root-caused before retry)

- **PM-B8-1 (row split too eager)**: the first segment
  rule split a row at any gap > 2.5 × word scale.
  E10_08's line 38 failed containment: a one-row wide
  gap is not a column gutter. Root cause: gutter-hood
  is a PAGE property (blank in every row), not a row
  property. Fix: segments split only at persistent
  gutters (above). The same evidence showed line 38's
  inventory box is inflated by a 3 px speck across the
  gutter at 0.843–0.936 (the row's text ends at 0.7585);
  the fixture's containment is therefore measured
  against the row's component ink inside the segment's
  gutter span, computed from the shared routine's
  component inventory — never from the derivation's own
  segment selection.
- **PM-B8-2 (cramped plant absorbed)**: the first
  unconstructable plant (2 px gap, 30 px bars) did not
  refuse — the shared routine's row grouping
  (join gap = 0.25 × median component height) absorbs
  a 2–3 px gap into ONE row at that scale, so the
  passage spanned ordinary rows. The plant was rebuilt
  at the scale where the rows stay distinct (8 px bars,
  3 px gap, join gap 2 px) and the refusal is the
  margin cap (half-gap 1.5 px < 2 px). The figure plant
  was likewise rebuilt: a solid rectangle is stripped
  as furniture before classification; the plant is now
  a thick X (one connected component, no furniture
  run), which the inventory classifies as a figure.
- **PM-B8-3 (I-5 oracle axis)**: the first I-5 draft
  called band_verdict with a caller margin of 5 px —
  that tests the oracle's bounds-agreement axis
  (Batch 5's own fixture axis), not the derived band.
  The derived margin is the midpoint cap itself; I-5
  asserts the oracle's slicing() + band_verdict WITHOUT
  a caller margin (the axis check_render section D
  consumes), shifted 6 px → FAIL.
- **PM-B8-4 (baseline red, NOT this batch)**: at
  1bd6bac, still_preflight.py main() passes an
  undefined name `face_rows` to run_face_layer
  (verified at HEAD: the name occurs once — the use).
  This is the single root of the baseline reds in
  asset_mix / preflight / window_gates negative tests
  (both interpreters) and the v27 battery's
  window_gates/preflight sub-batteries. It is a Batch 6
  leftover on the Class B/F surface — OUT OF SCOPE for
  Batch 8-I; recorded here for the coordinator and the
  pre-merge replay. This batch's sweep must reproduce
  that signature EXACTLY, neither better nor worse.
- **PM-B8-5 (equality set too wide)**: derive_band's
  recorded-vs-fresh equality initially compared
  region_edge_ink too. The fix3 D9 control case (a
  whole-page block with region_edge_ink planted for an
  edge the block does not reach — standing expectation:
  PASS, "not a slice") refused INCOMPLETE.
  region_edge_ink is legacy region bookkeeping, not a
  derivation input; it is excluded from the equality
  set with the reason recorded in the code. Slice
  protection is unchanged: the partial/partial_edges
  comparison stays, and the validator separately
  applies _block_sliced_edges to the passage. The
  companion D9 legacy region case is re-planted as
  INCOMPLETE under CE-B8-1/CE-B8-2 (a sub-page region
  block cannot ground a derivation at all).
- **PM-B8-6 (view shape contract)**: derive_band's
  view parsing accepted only a sequence; shotlist
  crops are dicts ({x0, y0, x1, y1}), so a dict view
  raised "the view is malformed". The defect hid
  because every corpus derivation exercised at the
  time had crop=None (the validator converts the crop
  to a list before calling). derive_band now
  normalizes a dict view at entry; fix2's f3a case
  (cropped packet) exercises the dict path end to end.
- **PM-B8-7 (LAB S7 framing)**: Batch 5's converted
  LAB corpus failed on one shot: S7 (pan-h). Its
  derived band IS the passage's ink (view x
  0.07–0.984) where the authored band was narrower
  than the ink, so the pan-h end framings no longer
  keep the first/last lines inside the safe frame.
  The correction is the authoring act the layout
  error itself names — re-crop the excerpt so the
  spoken lines sit nearer the centre — recorded in
  the conversion as LAB_RECROPS (same vertical
  window, x widened 0.06–0.86 → 0.0–0.97; verified
  solo at 1080p before the full re-run). The rule
  was not relaxed and the passage was not narrowed.

## 7. Results

**Batch 8 fixtures** (`scripts/test_v211_batch8.py`,
18 tests): RED run recorded before implementation
(`fixtures-red-batch8.txt` — every fixture failing
against 1bd6bac); GREEN run on the final tree:
**OK, rc=0** (`fixtures-green-batch8.txt`, refreshed
after the last measurer edits — PM-B8-5/PM-B8-6 — so
the receipt covers the committed code). Every row-12
fixture lands: I-1 five E10 shots derive contained
bands; I-2 E10_37 anchors to the spoken lines; I-3
unconstructable + figure passages record INCOMPLETE;
I-4 authored band/bandWindow rejected by validator
and layout, shifted record refused by re-derivation;
I-5 the 6 px shift fails the oracle's perimeter
check; I-6 gutter over-coverage refused (midpoint cap
+ ingest completeness); I-7 camera/timing derive
(draw == the layout-computed land_s; a changed
landing changes the draw; no authored values); I-8
derivation non-destructive (file hash + measure()
record identical around it); I-9 boundary contact
sheets generated into the pack with recorded hashes,
and the shifted band's sheet shows the defect the
oracle records.

**Golden stability**: measure() is unmodified (the
diff adds derive_band and its helpers after it);
golden measure records captured before/after are
byte-identical (runtime/v211-batch8-work/
golden-before.json == golden-after.json).

**Exit check (brief, Batch 8)**: Batch 6's B-07
(`test_b07_docpage_band_over_printed_portrait_fails`)
re-ran at this batch's exit under the runtime
py3.13 + kitdeps313: scripts/test_v211_batch6.py,
34 tests, **OK, rc=0** — B-07 green UNCHANGED, as
CE-B8-7 predicted (it hand-builds the manifest band
element, whose core shape this batch preserves).

**Sweep reconciliation** (full sweep baseline at
1bd6bac vs post-change; every mover accounted for):

| suite | baseline | final | disposition |
|---|---|---|---|
| test_v211_batch8 | — (new) | rc=0 | this batch |
| test_v211_batch1 / batch4 | rc=0 | rc=0 | migrated (CE-B8-1/CE-B8-2); re-run green on the final tree |
| test_v211_batch5 | rc=0 | rc=0 | corpus conversion in memory (CE-B8-1) + LAB_RECROPS (PM-B8-7); 19 tests OK (skipped=1, as baseline) |
| test_v211_batch7 | rc=0 | rc=0 | its only failure was the E-2 re-run of Batch 5's coverage — same root, fixed with Batch 5 |
| fix2_validator | rc=0 | PASS | band cases converted; B-F1/F2/F3 re-planted in Class I shapes (CE-B8-1) |
| fix3_validator | rc=0 | ALL PASS | variant() converted; D9 partial + legacy region re-planted INCOMPLETE (CE-B8-1/2); D9 non-adjacent control restored by PM-B8-5 |
| fix2_window | rc=0 | PASS | bandedness re-keyed on props.passage (CE-B8-3) |
| window_gates (py3.12 + py313) | rc=1 | rc=1 | UNCHANGED red: the PM-B8-4 face_rows signature, byte-identical modulo tmp paths |
| fixbuild_adjacency | rc=0 | PASS | page redrawn as word bars; measured block; derived props (CE-B8-1) |
| geometry | rc=0 | PASS | converted copy of the goldens (goldens file untouched, pins intact) |
| harvest7 | rc=0 | PASS (0 failing) | named-band assertions re-planted to the deleted-key refusal (CE-B8-1) |
| text_fit | rc=0 | PASS (5/5) | E9 packet converted on a copy; packet on disk untouched |
| edge_grid | rc=0 | PASS | CE-B8-4 conversion + CE-B8-8 drawn-ink proportions |
| negative_tests | rc=0 | PASS | A1 page/pool converted; -05/-06, wide-band and all six camera-move cases green on derived bands |
| v27 battery | rc=1 | rc=1 | signature IDENTICAL to baseline: only the window_gates + preflight sub-batteries fail (PM-B8-4 root) |
| asset_mix / preflight (both interpreters), fix3_face (py3.12), test_v211_batch6 (py3.12) | rc=1 | rc=1 | UNCHANGED reds: PM-B8-4 face_rows signature / known interpreter gap, exactly as baseline |
| text_scan | rc=1 | rc=0 | IMPROVEMENT, not this batch: the baseline run's OCR could not run in this VM ("OCR could not run for 1 shot(s)"); the post run's OCR works and all 5 cases pass. No text_scan code was touched. |
| all other suites | — | — | rc unchanged from baseline |

**Named residuals** (per row 12): measurement
quality is carried by G (merged inventory rows —
e.g. E10_37's row 4 ≈ 3 printed lines — bound the
derivation's granularity to the inventory line);
wrong-passage selection is watched by ingest
completeness + the band-boundary contact sheets.
F-2 (quote backdrops as preflight assets) remains
the E11 pipeline follow-up recorded at Batch 6.
The PM-B8-4 face_rows defect remains open for the
coordinator / pre-merge replay (Class B/F surface).

**Lessons**: `lessons-pending-batch8.json` (5
lessons, append-ready; append_lesson.py NOT run —
the coordinator appends after convergence, per the
round's standing arrangement).

## 8. Coordinator two-stage review — ACCEPTED (2026-11-26)

**Stage 1 — spec compliance (brief v3 row 12, verbatim).**
Passage-only naming (`props.passage = {lines}`); the
authorable `props.band`/`props.bandWindow` and the
band-from-`text_block` path are DELETED in layout,
validator and templates — the paint now reads the
manifest element, so paint and record are the same by
construction. `derive_band()` sits in
`measure_text_block.py` on G's shared ink routine;
`measure()` is unmodified and its golden records are
byte-identical before/after. Per-line bands = segment
ink + fixed margin (0.5 × pitch), capped at neighbour
midpoints against all nearby ink; unconstructable →
BandIncomplete → INCOMPLETE. Camera and timing derive
from the bands; band-boundary contact sheets land in
the stills pack with recorded hashes. Fixtures I-1…I-9
all present; the RED run was recorded unconditionally
against 1bd6bac; CE-B8-1…CE-B8-8 pre-registered
(CE-B8-8 added at close, with its raster evidence
attached). Exit check: Batch 6's B-07 re-runs green
UNCHANGED. Nothing beyond the row was built (no OCR,
no new presentation path). One design-to-build delta,
recorded in §6: BAND_MIN_MARGIN_PX is 2 as built (the
pixel oracle's own tolerance), not the 3 of the §3.2
draft — the minimum margin is the checker's resolution;
accepted.

**Stage 2 — quality.** The post-mortems are root-cause
level: PM-B8-1 (gutter-hood is a page property, not a
row property), PM-B8-3 (the builder caught its own
fixture testing the wrong oracle axis and corrected
it), PM-B8-7 (the LAB S7 re-crop is the authoring act
the layout error itself names — verified solo at 1080p
before the full re-run; the rule was not relaxed).
The §7 sweep reconciliation accounts for every mover
with a CE or a PM; no silent expectation drift.

**Coordinator verification (my own runs).** Batch 8
suite 18/18 OK on the I tree (b24822e) and again 18/18
OK on the merged tree (46bfb35). Batch 6 suite 34/34
OK under py3.13 + kitdeps313 on both trees (the B-07
exit check). Merged-tree regression: batch8f 24/24,
episode_state 153/153, trust model 31/31, batch7
16/16, batch7c 18/18 — all OK, all mine.

**PM-B8-4 — coordinator fix (commit a6a556f), CLOSED.**
Verified at the merged tree: `still_preflight.py`
main() passed `face_rows` to run_face_layer and bound
`face_adjudications_sha` into the record, but neither
name was ever assigned — Batch 6 wired the face-layer
call into main() and never loaded the
`--face-adjudications` record its own CLI already
parsed. Every CLI run on this branch died at the face
layer; the frozen preflight / asset_mix / window_gates
negative suites were red at every HEAD since Batch 6.
It escaped my Batch 6 acceptance because the batch6
fixtures drive run_face_layer directly and I did not
re-run the frozen preflight suites at that acceptance —
my gap, recorded. The fix loads the record fail-closed
(bare JSON list of rows; the file's sha256 bound into
the record), mirroring the word-sync adjudications
pattern beside it. Proof, my own runs under py3.13 +
kitdeps313: preflight, asset_mix and window_gates
negative suites flip red → PASS; under py3.12 the GOOD
case now reaches the honest detector_unavailable
INCOMPLETE (exit 3) instead of crashing. A pointer
addendum is appended to batch-06.md.

**Verdict: Batch 8 (Class I) ACCEPTED.** The Class F
half's review is in batch-08f.md §8 (accepted
provisionally, per ERRATA-1 E-1).
