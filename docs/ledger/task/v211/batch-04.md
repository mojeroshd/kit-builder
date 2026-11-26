# v2.11 Batch 4 — G: shared ink measurement + the owned ingest completeness check

Status: COMPLETE — fixtures 27/27 green, full sweep identical
to baseline (modulo the new suite and one environmental
flip, §8), corpus sweep clean (§8), goldens untouched.
Commits: dec4a60 (ledger/design), 32877d2 (fixtures + red
receipt), 94c9b37 (implementation), dd36935 (speckle fix +
green receipt), plus the close-out commit carrying §7–§9,
the timing records and lessons-pending-batch4.json.
Branch `task/v211-build`, batch-start HEAD **a765244** (Batch 3
merge). Spec: BUILD-BRIEF-v3 §1 row 10 + control plan G1/G2/G3 +
adjudication §15 (item 27 "same disease, two faces"; item 28
derive-with-named-residual; item 29's pinned consumption) +
ERRATA-1 **E-4** (the 1–6 px slice caught end-to-end through a
real DocPage build — closes OQ-8 the strict way).
Inventory: batch0-inventory F-48 (region-less record; the
validator half F-33 landed in Batch 1), F-47 (ingest
completeness, G-owned), F-49 (Class H — Batch 7, out of scope).
A Batch 5 agent works in parallel on a separate branch; this
batch touches only the measurer, `validate_shotlist.py`, the
ingest completeness check, and their suites.

## 1. Scope (row 10, complete)

- Extents and line membership derive from connected ink
  components grouped by line row. A cross-channel merge happens
  only across a channel that is NOT a persistent whitespace
  gutter (the persistent-channel test, §3). `CHANNEL_MERGE_FRAC`
  and the `_lines_continue` majority rule are DELETED.
- Partial/edge status derives from the same ink evidence in ONE
  place (the measurer module): the old FRAME-vs-0.005 second
  constant is deleted from both files; the validator's
  `_block_sliced_edges` consumes the measurer's recorded
  evidence only (M2 deletion-proof, item 29).
- A region-less block records INCOMPLETE (region key missing —
  Batch 1 — OR region explicitly null).
- Page furniture (frames / table rules touching ascenders) is
  excluded from ink components BEFORE extent derivation.
- The ingest completeness check — every ink pixel inside some
  measured line box — is built and tested HERE (owned
  deliverable, consumed later by Class I).
- Closure standard: derive-with-named-residual (R4). A confident
  wrong merge is the failure the fixtures exist to catch.
  Refusals are permitted ONLY for the named genuinely-ambiguous
  aligned forms/tables; the refusal-rate bound is part of the
  clean-corpus run (§8).

## 2. Baseline (recorded before any code change)

Full sweep via `runtime/v211-batch4-work/run_suites.sh baseline`
(58 runs: every `scripts/test_*.py` + every FROZEN
`*_negative_tests.py`/`negative_tests.py` under py3.12, plus the
interpreter-sensitive set under py3.13+kitdeps313). Result:
green everywhere under the proper interpreter EXCEPT the two
pre-existing environment reds recorded since Batch 1 (not this
batch's to fix): `text_scan_negative_tests` (tesseract binary
absent) and `v27_negative_tests` (frozen-battery edge_grid
harness case only, 54/55 — a pathlib open error inside the
harness, identical under both interpreters).
`asset_mix`/`fix3_face`/`preflight`/`window_gates` are red under
py3.12 and green under 3.13+kitdeps313, as in Batches 1–3.

Goldens at baseline: `git status` clean at a765244; the golden
name list is re-diffed at batch end.

Empirical probes of the CURRENT measurer (probe scripts +
outputs under `runtime/v211-batch4-work/probe1.py`,
`probe2.py`), synthetic PIL bar pages in the fix3_measurer
style:

| shape | current code | true ink |
|---|---|---|
| double-space sentence page (W=1200) | x1=**0.4058**, `extent_corrected` recorded | 0.741 |
| minority-long-line page (W=2000, 48 px channel, 2/8 lines continue) | x1=**0.5505** (majority rule refuses the merge) | 0.889 |
| aligned columns, 45 px gutter (word gaps 14) | x1=**0.8435** — merged into the right column | dominant ends 0.7055 |
| aligned columns, 0.20 in gutter (40 px @200 dpi; item-28 numbers) | x1=**0.9925** — merged | left ends 0.5753 |
| enclosing region (headline + 10 light lines) | region measure: **lines=1**, y1=0.1758 — collapsed to the headline; whole-page measure of the same page: lines=11, y1=0.4096 (correct) | 11 lines |
| 3 px slice at region left (region width fraction 0.85) | `region_edge_ink=['left']`, **partial=None** | sliced |
| 3-column aligned table grid | confident block = first column only (x1=0.2485), no refusal | ambiguous |
| frame furniture around text | frame's top rule captured into the block's y-extent | text bbox |
| fix2 doc.png (1500×2000), whole page | x0=0.16 x1=0.658 y0=0.3525 y1=0.455, lines=6, region=None | — |
| doc.png, region slicing 3 px off the text's left | `region_edge_ink` includes 'left'; partial fires only on top/bottom (region y was the block's own range); 'left' NOT in partial_edges | sliced left |

The sliver mechanism, proven by the whole-vs-region pair: the
row-segment gap join (`GAP_FRAC`) scales with the CROP height,
so an enclosing region splits lines the whole-page measure
joins; the per-segment mass floor then drops the light lines
and the extent collapses to the one heavy segment. The original
harvest repro texts for items 27/28/29 are not in the repo
(searched; only the CLASS-MAP-v2 summary numbers survive) —
fixtures are constructed from the stated shapes/numbers and
proven RED empirically, per lab precedent (Batch 3 §1).

## 3. Design

### 3.1 Measurer (`measure_text_block.py`, TOOL_ID → 2.11)

1. **Shared ink extraction** (one function, used by measure AND
   the completeness check): luminance threshold vs modal paper
   (unchanged), speckle removal (unchanged), border-strip
   exclusion (unchanged), PLUS **furniture stripping**: a pixel
   is removed when it belongs to a horizontal ink run ≥
   `FURNITURE_RUN_FRAC` (0.25) of the crop width or a vertical
   run ≥ 0.25 of the crop height. Frames and table rules are
   long straight runs; glyph strokes are not. Stripped count
   recorded as `furniture_px` when > 0. Stripping runs BEFORE
   component labelling, so a rule touching ascenders cannot
   connect glyphs into a frame-shaped component.
2. **Components**: row-run union-find over the stripped ink.
   A component taller than ~2.2× the median component height
   is figure-class: it gets a line box (completeness) but never
   joins a text row and never enters the extent.
3. **Rows**: remaining components grouped by y-overlap sweep.
   Rows are grouped into runs by start-gap ≤ 2.2× the median
   pitch; **the block is the largest-mass run, and ALL its rows
   are block rows** — there is no per-row mass floor (the floor
   is what collapsed the sliver and what the majority rule
   policed). Isolated rows (page numbers, running heads
   separated by a wide gap) form their own runs and stay out.
4. **Channels/gutters**: a candidate channel is a maximal
   x-interval blank in EVERY block row with block ink on both
   sides. It is a **gutter** iff its width exceeds
   `CHANNEL_GAP_SCALE` (2.5) × the median intra-row word gap
   (median over block rows of the median gap between
   consecutive components in the row) — the page's own rhythm
   is the scale, so the test is width-independent (the two
   harvest repros need opposite answers at similar absolute
   widths; scale is the distinguisher). Column candidates =
   the block split at gutters. **≥3 candidates each carrying
   ≥ MASS_FLOOR of the block's ink → REFUSE**
   (`MeasureRefused`, CLI prints REFUSED, exit 3): an aligned
   grid/form-table is genuinely ambiguous (R4 residual). With
   ≤2 candidates the block is the dominant one; the extent is
   the union of its rows' component boxes. `extent_corrected`
   is recorded when the final extent crosses a non-gutter
   channel relative to the dominant projection segment — the
   v2.10 record field keeps its meaning for the honest cases
   (D8 channel-split, the double-space page).
   `CHANNEL_MERGE_FRAC` and `_lines_continue` are deleted.
5. **Record**: gains `line_boxes` — [x0,y0,x1,y1] fractions for
   EVERY line segment (all candidates' rows, mass-dropped
   runs' rows, figure boxes) = the completeness inventory.
   `lines`/`line_pitch`/`line_pitch_x` keep their semantics
   (block rows / block column segments).
6. **Region**: ALWAYS recorded as a 4-list; no `--region`
   records the whole image `[0.0, 0.0, 1.0, 1.0]` and the
   edge/partial derivation ALWAYS runs (against the image
   frame for a whole-page record) — F-48 closed on the
   measurer side.

### 3.2 Partial derivation — ONE place

`measure_text_block.sliced_edges(tb)` + the measurer's own
measure-time derivation, same module, same FRAME constant; the
0.005 tolerance is deleted everywhere.

- Measure time: edge E is partial iff ink exists in the FRAME
  STRIP itself (the columns/rows the old code discarded blind)
  within the block's perpendicular span AND the block's edge
  reaches the frame's inner boundary on that side. A sliced
  glyph leaves ink in the strip; a glyph that merely starts
  near the edge does not (its ink begins inside the measured
  area).
- Record consumption (`sliced_edges`): recorded `partial: True`
  → its `partial_edges` (fallback `region_edge_ink`, fallback a
  non-empty sentinel) — item 29's pinned consumption: a partial
  block with NO edge-ink entry still marks sliced. Otherwise
  region + `region_edge_ink` + block geometry under the FRAME
  window: the block edge within FRAME × region_span of the
  region edge on an edge-ink side is sliced (the frame is the
  blind zone; the 0.005 constant could never see inside it for
  regions wider than ~0.667 of the image — item 27's
  arithmetic).
- Pinned-shape verification (by construction, re-verified in
  the fixture suite): F1 (region [0,0,1,1], edge-ink ['left'],
  x0=0.0075 → window 0.0075 → sliced); fix3 D9 control (block
  x1≈0.63 vs region x1=1.0 → not sliced); fix3 D9 legacy (block
  x1 == region x1 → sliced).

### 3.3 Validator (`validate_shotlist.py`)

- `_block_sliced_edges` becomes a thin adapter that loads the
  measurer module (Batch 3's sibling-loader pattern) and calls
  `sliced_edges`. A load failure records INCOMPLETE in
  `check_band_fit`, never a silent [].
- `check_band_fit` order: sliced/partial FAIL first (violation,
  return — as today); then region key missing OR region null →
  INCOMPLETE (extends Batch 1's F-33 to the null value,
  Sol F2); then provenance/fit exactly as today.

### 3.4 Ingest completeness (owned deliverable)

`check_ingest_completeness(path, block)` in the measurer
module + a CLI mode: recomputes ink via the SAME shared
extraction (speckle/furniture/border exclusions included —
completeness judges the same ink the measurer judged),
verifies the record's `source_sha256` against the image, and
checks every ink pixel lies inside some recorded `line_boxes`
entry. Returns (ok, uncovered_count, sample_box). Stated limit
(control plan R4): it detects under-coverage only; an
over-broad box passes it.

## 4. Pre-registered changed expectations (CE list)

Recorded BEFORE touching the measurer/validator. Any
expectation change beyond this list is a regression unless
added here with evidence before the batch closes.

- **CE-B4-1**: fix3_measurer D8/D9 outcomes unchanged (channel
  split measures the full line + `extent_corrected`; genuine
  2-column keeps the dominant column with NO
  `extent_corrected`; D9 region-slice shapes keep their
  verdicts). Numeric drift inside the suites' own tolerances is
  reconciled here; movement outside a stated tolerance is a
  regression unless listed.
- **CE-B4-2**: suite pools recording `"region": null`
  (fix2_validator_negative_tests.py:131,
  fixbuild_adjacency_negative_tests.py:127,
  negative_tests.py:231) now record `[0.0, 0.0, 1.0, 1.0]` —
  the new measurer's whole-page shape — because region: null
  now records INCOMPLETE in check_band_fit (G3 / Sol F2). A
  case whose PURPOSE is the region-less shape keeps null and
  expects INCOMPLETE.
- **CE-B4-3**: measure() records gain `line_boxes` (and
  `furniture_px` when > 0); TOOL_ID becomes
  `measure_text_block/2.11`. No suite pins the old TOOL_ID
  (grep-verified).
- **CE-B4-4**: fix3_validator's MEASURED control block (fix2
  doc.png): region becomes [0.0,0.0,1.0,1.0]; any
  region_edge_ink/partial the new derivation records on
  doc.png is reconciled here with measured evidence.
- **CE-B4-5**: run_edge_grid / edge_grid suites consume
  measure() on drawn pages; expectation drift from the new
  derivation is reconciled here with evidence.

## 5. Fixture plan (`scripts/test_v211_batch4.py`)

All fixtures run RED against a765244 first (receipt:
`fixtures-red-batch4.txt` beside this ledger), then GREEN after
the fix (`fixtures-green-batch4.txt`).

Measurer (synthetic PIL bar pages, fix3_measurer style):
- **G-a double-space** (MUST-BUILD): left group ends 0.405,
  48 px sentence gap, continuation to 0.741 → new x1 ≥ 0.72.
- **G-b minority long lines** (MUST-BUILD): 8 lines end 0.55;
  2 continue across a 48 px channel to 0.889 → new x1 ≥ 0.85.
- **G-c1 45 px gutter** / **G-c2 0.20 in gutter**: aligned
  columns → new dominant-column extent (≤0.72 / ≤0.60) or
  refusal; NEVER the merged extent (≥0.80 / ≥0.95).
- **G-d sliver**: enclosing region over headline + light lines
  → new measures all 11 lines (or refuses); whole-page control
  measures 11 lines.
- **G-e furniture**: frame + ascender-touching rules → new
  extent = the text bbox on all four sides.
- **G-f sliced region [0.05,0.1,0.85,0.9]** (text sliced at
  the region's left edge) → new partial True, 'left' in
  partial_edges.
- **G-g slice window**: region left edge 3 px inside the
  text's left edge, region width fraction 0.85 → new partial
  True with 'left'.
- **G-h refusal**: aligned 3-column grid → MeasureRefused;
  CLI exits 3 with REFUSED.
- **G-i completeness**: measured page passes; one line_box
  deleted (planted) → FAIL; a line added to the image after
  measuring (sha re-bound, stale boxes) → FAIL; doc.png
  measured → passes.
- **G-j region default**: measure() without region records
  [0.0,0.0,1.0,1.0].
- Refusal-rate bound inside the suite: ZERO refusals across
  every must-build page above and doc.png.

Validator guard:
- **V-1** F1 shape (region [0,0,1,1], region_edge_ink ['left'],
  x0=0.0075) → sliced ['left'] (old: []).
- **V-2** partial=True, no edge-ink entry, no partial_edges →
  sliced non-empty (old: []).
- **V-3** partial=True with partial_edges ['right'], block far
  from every edge → ['right'] (recorded evidence beats
  geometry).
- **V-4** D9 control shape (edge ink present, block NOT
  reaching that edge) → [] (control; green on both).
- **V-5** region=None pool block → validator run INCOMPLETE
  (old: PASS); region key absent → INCOMPLETE (control,
  Batch 1).
- **V-6** M2 deletion-proof: neither file's partial derivation
  contains the 0.005 second constant (structural, house
  pattern); a record carrying partial=True with geometry the
  old 0.005 rule clears still marks sliced from the record
  alone (= V-2/V-3).

**E-4 end-to-end** (validator CLI packets, fix3_validator
pattern; real page = fix2 bundle doc.png, 1500×2000):
region slices exactly 3 px off the text's left edge (region
top/bottom in whitespace, right edge 0.97 — width fraction
≈0.80); pool text_block = that measurement; DocPage shot band
= the measured block exactly (the normal authoring case from
OQ-8). OLD code → validator PASS (the hole); NEW code → FAIL
with the partial violation. Positive twin: region starting in
the whitespace left of the text (whole block inside) → PASS
on new code. The must-build/must-refuse pair for E-4.

## 6. RED run (against a765244, before the fix)

Receipt: `fixtures-red-batch4.txt` beside this ledger
(verbatim). A pristine-worktree run was attempted first and
hit a disk quota creating the checkout; the run was executed
in this worktree pre-fix, whose scope files are byte-identical
to a765244 (`git diff a765244 -- TOOLCHAIN/ scripts/` empty;
only this ledger and the fixture file are added) — the
coordinator can re-verify from the receipt header.

Result: **19 FAIL / 4 PASS**. The 4 passes are the controls,
green on old code by design (G-d whole-page, V-4, V-5
region-absent control, E-4 positive twin). Every defect case
fails with the predicted values: G-a x1=0.4058, G-b x1=0.5505,
G-c1 x1=0.8435 (merged), G-c2 x1=0.9925 (merged), G-d region
measure = 1 line / y1=0.1758 (the sliver), G-e extent = the
frame's box on all four sides (0.1, 0.8505, 0.1269, 0.2927),
G-f/G-g partial=None (G-g with `region_edge_ink=['left']` —
item 29 verbatim), G-h confident first-column block + CLI
exit 0, G-j region=None, G-i no completeness check, V-1/V-2/
V-3 sliced=[], V-6 the 0.005 constant present in both files,
V-5 region:null → VALIDATOR PASS, and **E-4: the 3 px-sliced
measurement records partial=None and its DocPage packet PASSES
the old validator end-to-end — the OQ-8 hole, reproduced**.
The G-i sub-cases are skipped on old code (the check does not
exist; the existence case carries the red).

## 7. Implementation (94c9b37, dd36935)

As designed in §3, with these landings worth recording:

- **Union-find adjacency defect (caught in-batch, root
  fix)**: the first smoke run merged every text line into
  one component — `_components` merged the current row's
  runs against the previous INK row's runs without checking
  `y == prev_y + 1`, so lines sharing x-overlap fused across
  their whitespace gaps. Every downstream derivation (word
  scale, rows, runs) inherited the blob: bar pages refused
  or mismeasured. Fixed in the labeler (frontier resets on
  any row gap); lesson recorded in
  lessons-pending-batch4.json.
- **Heavy-speckle regression (fix2 B-F6, caught by the
  shipped suites, root fix)**: deleting the projection mass
  floor also deleted the speckle defence — at 30,000 specks
  ~8% survive the v2.9 any-neighbour rule as touching
  clusters, and row-run chaining bridged text rows through
  speckle rows (block widened to x0=0.0107, lines=70). The
  fix is in the ONE shared extraction, not a re-added
  floor: a pixel needs ≥2 ink neighbours, peeled twice
  (support rule — random clusters cannot sustain it, real
  strokes can). fix2 B-F6 passes; the batch fixtures and
  fix3 suites stay green. Lesson recorded.
- **Word formation**: the gutter test's scale is the median
  gap between WORDS, words formed by joining components
  across gaps ≤ 0.35 × the median component height. On real
  scans the raw component gaps are letter gaps; the design
  analysis is in lessons-pending-batch4.json.
- **line_pitch_x deliberate non-change**: the 2.10 record
  carries the row pitch expressed in x units (a proxy the
  band-fit cap consumes). Row 10 does not indict it and
  changing it would move band-fit margins beyond this
  batch's scope; semantics preserved verbatim.
- Named residuals (accepted, recorded): (a) a page with no
  multi-word row gives no word-gap evidence — persistent
  channels there are treated as gutters (columns by
  construction); (b) the figure threshold keys on the
  median component height — a halftone-dense region can
  shift that median (no shipped page does); (c)
  completeness judges the frame-interior ink — the same
  ink the measurer judges; ink in the frame strip is the
  partial derivation's evidence, not completeness's;
  (d) a drop cap taller than 2.5 × the median component
  height is figure-class (excluded from the extent, still
  boxed for completeness).

## 8. Green run, corpus sweep, CE reconciliation

- **Fixtures: 27/27 ALL PASS** (receipt:
  `fixtures-green-batch4.txt`). Refusals inside the suite:
  exactly the one named shape (G-h grid, library + CLI);
  zero refusals on every must-build page and doc.png.
- **Full sweep** (`run_suites.sh green`, 59 runs incl. the
  new suite): identical to baseline except (1)
  test_v211_batch4 rc=0 (new) and (2) text_scan rc=1→0 —
  the baseline red was a transient OCR failure during that
  sweep (tesseract 5.3.4 is installed at /usr/bin/tesseract;
  the suite passes standalone and in the green sweep; no
  Batch 4 file touches it). v27's sole failure is the same
  pre-existing edge_grid harness case in both sweeps.
- **Corpus sweep** (shipped pools E8/E9/E10/lab;
  `runtime/v211-batch4-work/corpus_sweep.py`, outputs
  corpus-sweep-2.txt + region-drift.txt): 12 text_blocks.
  Guard verdicts UNCHANGED on every recorded block:
  6 clear→clear, 6 INCOMPLETE→INCOMPLETE (region key absent
  — pre-F-33 frozen records). Re-measurement: 12/12 assets
  located and measured, **refusals 0**. The 3 unique
  region-scoped blocks (doc-buildup-043, doc-brokers-018,
  doc-liqonly-046) re-measure with extent drift ≤ 0.0112.
  All three ALSO measure partial=True — and the 2.10
  measurer, run on the same regions from a765244, agrees
  (partial on all three; the shipped records are 2.9-era
  and predate the field). The tight authored regions hug
  their passages inside the frame strip; the verdict is
  the gate working, and pool-stage regions need padding
  (lesson recorded). The 6 region-less blocks are passage
  records whose regions were never recorded; whole-page
  re-measurement is a different measurement (drift listed
  in the sweep output, not comparable) — what binds for
  them is: no refusals, no errors, verdicts unchanged.
  One whole-page re-measurement (doc-london-092-crop, a
  cropped derivative) marks partial on its own top edge —
  the crop's text does run to the crop's edge; nobody
  binds a whole-crop measurement as a pool block.
- **CE reconciliation**: CE-B4-1 — fix3_measurer ALL PASS,
  expectations unmoved (D8 split + extent_corrected; D8
  control dominant-only; D9 shapes hold). CE-B4-2 — the
  three suite sites updated to [0.0,0.0,1.0,1.0] with
  comments; fix2_validator PASS, adjacency PASS,
  negative_tests rc=0 in the sweep. CE-B4-3 — records gain
  line_boxes (+ furniture_px when > 0); TOOL_ID is
  measure_text_block/2.11. CE-B4-4 — doc.png whole-page:
  region [0.0,0.0,1.0,1.0], no edge ink, no partial; x1
  moves 0.658 → 0.6613 (the component extent is the true
  ink edge; the projection's COL_FLOOR trimmed sparse
  columns) — fix3_validator ALL PASS on the new MEASURED.
  CE-B4-5 — edge_grid/run_edge_grid consumers: all scripts
  suites identical to baseline; the v27 battery's sole red
  is the pre-existing harness case in both sweeps.
- **Goldens**: `git diff a765244 --name-only` contains no
  golden path (diff = the two scope tools, three suite
  reconciliations, this ledger + receipts, the fixture
  suite, timing records, lessons-pending).
- **Timing**: measurer wall on doc.png — old 0.70 s, new
  0.77 s; measure + completeness 1.25 s. Run records:
  timing/batch4-*.json.

## 9. Two-stage self-review

### 9.1 Spec compliance (pass 1)

Row 10, item by item: extents/line membership from
connected components grouped by line row ✓ (§3.1, G-a..G-e);
persistent-channel test for cross-channel merges, with
CHANNEL_MERGE_FRAC and the majority rule DELETED as
mechanisms (grep: the names survive only in the
docstring's history note; no GAP_FRAC/WIDOW constant
remains either) ✓; partial derived
in ONE place — sliced_edges lives in the measurer, the
validator's copy is a loader adapter, the second constant
is gone from both files (V-6 structural + the fixtures) ✓;
region-less block records INCOMPLETE (validator null-region
branch; V-5) and the measurer always records a region
(G-j) ✓; furniture excluded before extent derivation
(G-e) ✓; ingest completeness built + tested here (G-i,
function + CLI, both directions smoke-tested) ✓.
Must-build pair measures TRUE ink (G-a 0.7417, G-b 0.8895)
✓; must-refuse confined to the named grid (G-h; refusal
count across suite + corpus = that shape only) ✓; the
45 px and 0.20 in gutters measure the dominant column,
never merged (G-c1 0.706, G-c2 0.576) ✓; the sliver
measures true (G-d: region = whole-page extent, 11 lines)
✓; sliced region marks partial (G-f), the 1–6 px slice
marks partial (G-g) AND is caught end-to-end (E-4 packet
FAILs on the new validator, PASSed on the old) ✓; the F1
record FAILS the guard (V-1) ✓; partial-without-edge-ink
FAILS (V-2 unit + fix3 D9 end-to-end) ✓. ERRATA E-4 ✓ —
OQ-8 closes the strict way. Acceptance discipline: baseline
first ✓, CE list pre-registered ✓ (§4, reconciled §8),
red receipts batch-scoped ✓, clean-corpus run ✓, goldens
byte-identical ✓, lessons append-ready (not appended) ✓.
Scope: no file outside the brief's list was modified
(diff name list, §8) — Batch 5's files untouched.

### 9.2 Quality (pass 2)

- The derivation reads as one story: extraction → components
  → rows/runs → words → channels → candidates → extent,
  with every constant named for the job it does; the two
  deleted mechanisms are named in the docstring with the
  items that indicted them.
- Failure modes are loud in the house patterns: refusal is
  a typed exception + CLI exit 3; completeness raises when
  it cannot run; the validator records INCOMPLETE when the
  measurer cannot be loaded — no silent pass was added
  anywhere (the adapter's except path was re-read after
  landing: it records the incomplete and continues with
  sliced=[] ONLY because a recorded partial still fails
  through tb.get("partial") and every other band-fit check
  still runs).
- Weak spots I am recording rather than hiding: (1) the
  figure threshold and the no-word-evidence fallback are
  judgment calls with named residuals (§7) — the corpus
  does not exercise them; the pre-merge red-team pass is
  the right place to attack them. (2) check_ingest_
  completeness scans boxes linearly per pixel (0.48 s on
  doc.png) — fine at pool scale, worth a y-bucket if Class
  I runs it per-frame. (3) The corpus's region-less blocks
  cannot be extent-compared (their regions were never
  recorded) — the sweep binds verdicts + refusals only,
  and says so.
- The speckle strengthening touches the shared extraction
  both deliverables use; it was forced by a shipped
  fixture, root-fixed in the extraction, and re-verified
  against every fixture that consumes measured ink
  (fix2/fix3 suites + batch fixtures + corpus).

## 10. Coordinator review (two-stage, 2026-11-26)

**Stage 1 — spec compliance: PASS.** Every row-10 item is
present as specified: component-based extents with the
persistent-channel (gutter) test; `CHANNEL_MERGE_FRAC` and
`_lines_continue` deleted as mechanisms (coordinator grep:
the names survive only in the docstring history note); the
0.005 second constant gone from BOTH files (coordinator
grep, zero hits); partial derived in ONE place
(`sliced_edges` in the measurer; the validator's copy is a
loader adapter); region-less AND region-null both record
INCOMPLETE; furniture stripped before components; ingest
completeness built, owned, and tested here. ERRATA E-4
verified end-to-end by the coordinator's own fixture run:
the 3 px-sliced packet FAILs the new validator and the
positive twin PASSes. Must-build pair measures true ink
(G-a 0.7417, G-b 0.8895); refusal confined to the one named
grid shape across suite + corpus. Diff scope = the two
scope tools + 3 pre-registered CE-B4-2 reconciliations +
records; no golden path in the diff (coordinator-verified);
Batch 5's files untouched.

**Stage 2 — quality: PASS.** Coordinator re-ran, on the
merged branch tip 859c0e9: `test_v211_batch4.py` — ALL PASS
(27/27, exit 0); `fix3_measurer_negative_tests` ALL PASS;
`fix3_validator_negative_tests` ALL PASS;
`fix2_validator_negative_tests` PASS. The adapter's
load-failure path was re-read in the diff: it records
INCOMPLETE and continues with sliced=[] ONLY because a
recorded `partial` still fails via `tb.get("partial")` —
no silent pass. The two in-batch defects (labeler
adjacency, speckle defence) were caught by the batch's own
fixtures/shipped suites and root-fixed in the shared code,
with lessons recorded — the discipline the brief requires.
The red run's in-worktree execution (quota-blocked pristine
checkout) is honestly receipted with the byte-identity
evidence; accepted. Named residuals in §7 and the §9.2
attack surface (figure threshold, no-word-evidence gutter
fallback, completeness frame-interior scope) carry to the
pre-merge bounded red-team pass, as the agent flagged.

**Verdict: Batch 4 ACCEPTED.** Lessons stay append-ready in
lessons-pending-batch4.json (rebind path, as Batches 1–3).
