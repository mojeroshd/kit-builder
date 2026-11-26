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
Result: PENDING — filled in when the sweep lands, before
the implementation commit.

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
