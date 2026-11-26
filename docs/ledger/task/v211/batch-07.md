# v2.11 Batch 7 (main half) — H: checker world + Singleton 31

Branch: `task/v211-build` from `be19bf8` (Batches 0–6
landed, merged, coordinator-accepted, verified green).
Parallel half: Class C (quotes) builds in another worktree
and merges after this half — this batch does NOT touch
episode_state.py's quote/proof checks or text_lock packet
requirements.

Spec: BUILD-BRIEF-v3 §1 row 11 (H — items 30, 32, 34) and
row 16 (Singleton 31), VERBATIM fixture lists; §2 Batch 7
section; §5 review gates; ERRATA-1 **E-2** (Batch 5's
registration coverage test re-runs at this batch's exit).
Consumes Batch 5's deliverables (ledger batch-05): the
pixel oracle (`pixel_oracle.py`) and the draw-path
registration (`registration` + `registration_residuals` on
every manifest shot), including its two named R3 residuals
— `chart-marker` (must close HERE via one shared marker
definition) and `chart-donut-segment` (stays named).
Evidence: the E10_37 diagnosis
(`runtime/e10/scenes/e37-highlight-proof-diagnosis.md`);
CLASS-MAP-v2 items 30, 31, 32, 34; Batch 0 inventory §4
(drawable kind list).

Method (Batches 1–6's, kept): inventory + baseline
recorded BEFORE any code change; CE list pre-registered;
every fixture run RED against branch-start `be19bf8` with
the receipt recorded verbatim (`fixtures-red-batch7.txt`,
batch-scoped names), green the same way
(`fixtures-green-batch7.txt`); clean-corpus rule; goldens
byte-identical by diff name list at branch end. Run logs:
`~/workspace/studio-work/runtime/v211-batch7-work/` (never
/tmp). Interpreters: default `python3` = 3.12.3 (PIL +
numpy; no cv2); face-capable = `runtime/python313/bin/
python3.13` + `PYTHONPATH=runtime/kitdeps313`. Node v24
for the layout engine. No pytest — test files run
directly.

## 1. Inventory survey (recorded BEFORE any code change, 2026-11-26)

### 1.1 Section D today (the deletion target)

`tools/check_render.py` §D (lines 1038–1190 at be19bf8)
reconstructs the band's screen rect ANALYTICALLY from
`doc.zoom` only: `band_rect_at()` interpolates the zoom
centre and scale with its own `spring_progress()` over the
landing window and measures the R−B warmth delta inside
the reconstructed rect (late probe) and in the
not-yet-drawn zone of the same reconstruction (early
probe). It never reads `doc.cam` — item 34's phantom
(E10_37: reported 4.2 vs true-rect 13.7 at the probe
frame, 22.8–23.4 at hold; threshold 6.0 from limits.json
`highlight_min_warmth_delta`). The diagnosis (Q5) asked
the library round to teach section D the cam record; the
brief supersedes that: section D's reconstruction is
DELETED and the pixel oracle becomes the only camera/band
measurement. Observed, NOT touched (out of this batch's
scope; flagged for the coordinator): section A's banded-
landing test (check_render.py ~line 695) also reconstructs
a band end rect from `doc.zoom` — a manifest-level layout
assertion, not a pixel measurement; row 11's deletion
proof names section D only.

### 1.2 The oracle (Batch 5, consumed as-is)

`tools/pixel_oracle.py`: `measure_band(with, without)` —
painted bounds from the differential (density-projected
`mask_bounds`), warmth delta = section D's R−B metric
rehomed, measured INSIDE the pixel-derived bounds;
`band_verdict` adds ink-slicing + expected-bounds checks
(Batch 8-I's consumer); constants PIXEL_ORACLE_TOLERANCE_PX
= 2, PIXEL_ORACLE_DELTA_TOLERANCE = 1.5, ORACLE_CHANNEL_EPS
= 3, HIGHLIGHT_MIN_WARMTH_DELTA = 6.0. Batch 5's O-4 anchor
ran on the PRE-FIX segment `runtime/e10/scenes/render-
fix2/joined/SegB.mp4` — **that file no longer exists**
(deleted in the owner's 2026-11-26 disk cleanup of
non-final videos; verified by filesystem search at this
batch's start). The surviving E10 masters are the shipped
`runtime/e10/full-render/e10-full.mp4` (16,873 frames) and
the sample splice `render-fix3/e10-sample.mp4`. §2.2
records the replacement anchor built on the shipped
master; the phantom mechanism itself is re-proven on
planted pixels carrying the diagnosis's exact record
geometry (fixture D-2).

### 1.3 Registration today (Batch 5, the assertion's input)

`src/layout.mjs` `registrationFor` / `chartRegistration`
emit, per shot, records `{id, shot_id, kind, role, space,
bbox, frames, basis}` — element records (basis 'element';
text keeps its own role, other kinds take
ELEMENT_REGISTRATION_ROLES) and chart-internal records
(chart-label with the push-site role, chart-callout,
chart-bar, chart-node, chart-flow-band, chart-line,
chart-connector, chart-axis, chart-cell, chart-square,
chart-legend-chip, chart-tick, chart-milestone; basis
'exact' or 'padded-extent' with REGISTRATION_STROKE_PAD_PX
= 2). Residuals: exactly {chart-marker,
chart-donut-segment}, each with its reason, recorded per
affected shot. Gaps this batch closes:
- `chartRegistration`'s switch has a silent `default:
  break` — an unknown chart kind registers NOTHING and
  names no residual.
- No code asserts that every element is registered, or
  that registered painted bounds clear each other. The
  only clearance assertions are placement-internal
  (DualLineChart's D4 net over its own callouts/discs) —
  axis labels are in NO obstacle set (item 30).

### 1.4 The marker disagreement (item 32)

Paint (templates.tsx ChartEl, both line charts): point
discs r=5.5 FIXED px at every resolution; endpoint ring
r=10, strokeWidth 2 → painted reach 11; endpoint centre
dot r=4.5. SlopeChart endpoint discs r=5 fixed.
Layout: LineChart placement already uses the painted
constants unscaled (discR 10 | 5.5 — but 10 understates
the ring's painted reach by its 1 px half-stroke);
DualLineChart placement scales them — `discs` r =
(10 | 5.5)·s and the name gap uses (10 | 5.5)·s — so at
540p layout believes the endpoint ring reaches 5 px while
paint reaches 11 (labels clear at 9 px from centre: the
2 px intrusion of item 32, and at 1080p layout understates
the reach by 1 px everywhere). No shared definition
exists: the numbers live as literals in two files.

### 1.5 DualLineChart placement today (Singleton 31)

`buildDualLineChart` places, IN SERIES ORDER: each
series' value callouts (first clear of 3 fixed candidates,
against previously placed callouts + all discs), then the
series name (stepped search, deferrable), then a
post-loop name shift, then — conditionally — a joint
search over the two NAMES' y positions only. The verdict
is order-dependent by construction: series 0's callouts
take the contested candidates first. CLASS-MAP item 31:
crash/recover data throws at 1920×1080, builds at
960×540; a 3-point variant throws forward, builds in
reverse. §2.3 records the repro data found by search
against be19bf8 and frozen into fixture S31-1.

### 1.6 Empirical overlap census (baseline corpus, measured)

Every overlapping pair among registration records
(space 'frame', frame windows overlapping) was dumped
over the Batch 5 corpus manifests (synthetic all-chart +
E10 + LAB, both resolutions) at be19bf8
(`runtime/v211-batch7-work/pair_dump*.py`). 3,103 pairs,
almost all surface/containment by design (photo/plate/
chart-host/map contain their contents). Among FOREGROUND
parties (chart-label, chart-callout, chart-bar,
chart-node, chart-cell, chart-square, chart-legend-chip,
chart-milestone, text, credit) exactly 14 pairs exist:
- chart-bar × chart-label/'event-label' (8): Timeline
  event labels printed ON their bars — designed overlay,
  label box centred on the bar (not containment: label
  h > bar h).
- chart-callout × chart-label/'axis-label' (2, 540p only,
  depth 2.8 px): the lab S14 DualLine at 540p — a value
  callout placed below its point dips into the last axis
  label's box ("MAR 27" row). **A live item-30 instance
  in the corpus** (§3 CE-4).
- chart-milestone × chart-label/'axis-label' (2, depth
  ≤ 6.9) and × 'milestone-label' (2, depth ≤ 1.9): the
  Timeline diamond (19.8 px box, fixed) sits on the axis;
  its lower point enters the label row's line-height
  padding — bounded by the diamond's half-diagonal
  (9.9 px).
- chart-axis × chart-milestone and chart-tick ×
  chart-label contacts (padded-extent / hairline
  records): axis furniture by construction.
No other foreground collisions ship. The clearance rule
set in §4.2 is written to bless exactly these designed
relationships and nothing else.

### 1.7 Homes

- Shared marker definition → `src/chart.mjs` (imported
  by BOTH layout.mjs and templates.tsx today; the one
  module both consumers already share), exported as
  `MARKER_GEOMETRY` + `markerRadius(endpoint)` /
  `markerReach(endpoint)` helpers.
- Registration completeness + clearance assertion →
  `src/layout.mjs`, inside `layoutShot` (the draw path
  itself; default-on, no flag — every manifest build
  runs them).
- Section D replacement → `tools/check_render.py`,
  consuming `tools/pixel_oracle.py` by the sibling-file
  loader (word_sync precedent).
- Joint re-search → `buildDualLineChart` in
  `src/layout.mjs`; axis-label obstacles also enter
  `buildLineChart`'s callout placement (same blind spot,
  single-series form).
- Fixtures → `scripts/test_v211_batch7.py`.

## 2. Baseline (recorded BEFORE any code change; HEAD be19bf8)

### 2.1 Suites

- `scripts/test_*.py` — 20 suites under py3.12: **20/20
  exit 0** except `test_v211_batch6.py` (exit 1 under
  3.12 — the face layer's interpreter gap; under
  3.13+kitdeps313: **OK, 34 tests**). Logs:
  `runtime/v211-batch7-work/baseline/`.
- FROZEN negative suites under py3.12: the non-zero set
  is {asset_mix, fix3_face, preflight, v27,
  window_gates} — the baseline interpreter-gap five
  recorded identically by Batches 5–6 (their 3.12 red is
  the face/OCR environment gap; text_scan PASSES now —
  tesseract present, an environment change Batch 5
  already recorded). Under 3.13+kitdeps313 the gap set
  resolves except v27's pre-existing edge_grid harness
  case (54/55) — the standing environment red, NOT this
  batch's to fix.

### 2.2 Corpus — pre-recorded expected verdicts

- Registration corpus (Batch 5's, re-used): synthetic
  all-chart shotlist + E10 packet + LAB at 1080p/540p.
  Expected post-batch: every manifest still builds;
  residual set shrinks to {chart-donut-segment} (E-2
  exit re-run, fixture E2-1); DualLine geometry at 540p
  changes ONLY where item 30/32's new basis moves a
  callout/name (CE-4); LineChart endpoint callouts may
  move 1 px (CE-3).
- E10_37 oracle anchor (replacement for the deleted
  SegB): the shipped master `e10-full.mp4`, E10_37 at
  start frame 10795 (packet shotlist cumulative), band
  frames 9..188 (packet manifest), cam.to == zoom (the
  episode-side fix). Fade pair: local 183 (opacity 1.0)
  vs 187 (opacity 0.2); fade probe local 185 (opacity
  0.6). Batch 5 recorded the shipped master's E10_37
  hold-family delta as 15.26 by this metric. Expected:
  the probe pair reproduces 15.26 within 1.5, the hold
  pair reads higher (full opacity), and the probe/hold
  ratio sits in [0.45, 0.75] — the fade probe
  yields the true scaled delta, no phantom. **Measured at
  batch start (oracle on the extracted frames): hold pair
  (183 vs 187) delta 23.01, bounds (66, 434, 1789, 212)
  vs the landed rect (66, 437, 1788, 206) — agreement
  within 6 px on this real-master leg (H.264 + the
  camera-settle halo of Batch 5 post-mortem 1; the
  planted-ladder legs keep the 2 px tolerance); probe
  pair (185 vs 187) delta 15.27 — Batch 5's recorded
  15.26 reproduced to 0.01; ratio 0.664.** The fixture
  anchors on: hold 23.01 ± 1.5, probe 15.26 ± 1.5, ratio
  in [0.45, 0.75], bounds within 6 px of the landed rect.
- Section D corpus: NEW check_render over a trimmed
  one-shot packet (E10_37 shotlist + packet manifest +
  the master slice as its segment) reports section D
  PASS for E10_37.

### 2.3 Singleton-31 repro (searched against be19bf8)

Found by an in-process sweep over crash/recover datasets
(`runtime/v211-batch7-work/hunt31.mjs`; the first,
subprocess-per-build hunt was too slow and is recorded
as a dead end). The frozen repro — 3 points, both series
crash to the axis floor and recover:
ALPHA = [100, 5, 45], BETA = [90, 5, 60] over labels
JAN/FEB/MAR, every point carrying a valueText. Verdicts
at be19bf8:
- forward @1920×1080: **THROW** — the D4 net catches
  labels "$60" and "BETA" overlapping (the sequential
  placement produced the overlap; the net refuses it);
- forward @960×540: OK; reverse @1920×1080: OK;
  reverse @960×540: OK.
Both of item 31's clauses in one dataset (throws at
1080p, builds at 540p; throws forward, builds reverse).
Two sibling datasets ([100,5,45]×[90,10,60] and
[90,15,60]) behave identically. S31-1 freezes the first:
post-fix it must BUILD at both resolutions in both
orders with identical geometry across orders — a
feasible assignment exists (the reverse order finds
one today); the joint search must find it without
depending on declaration order.

### 2.4 Post-mortem — first red run (fixture authoring, before any retry)

The first red run (13 tests, all red) contained five
fixture-authoring defects, none in the code under test:
(1) build_manifest.mjs takes POSITIONAL width/height/fps
and a shotlist OBJECT with .shots — the fixture passed
--require-title and a bare array (NaN geometry, "reading
'map'"); (2) segments.json is a bare LIST — the fixture
wrote an object, and the checker died iterating its key
("string indices must be integers"); (3) the D shotlist
likewise must be {'shots': [...]}; (4) cv2 does not exist
in this Python (check_render itself uses ffmpeg+PIL) —
the fixture now extracts frames the same way; (5) chart
shots require shot.asset, and the section-D text markers
are '# ---- D)' style. Root cause: the fixture was
written from memory of Batch 5's helpers instead of
re-reading them. Verified fix: each helper now mirrors
the real CLI/module contracts (build_manifest.mjs usage
line, test_v211_batch5.build_manifest, check_render's
own frame path); the corrected fixtures were re-run RED
in full before any implementation began (second receipt
block in fixtures-red-batch7.txt).

### 2.5 Post-mortem — second red run (before the second retry)

Run 2: 12/13 red for the intended reasons. Three more
fixture defects, again all authoring: (1) LAB windows
are shot-RELATIVE in the packet shotlist — the fixture
copied absolute episode times (35.23 > dur 7.6); (2) the
warmth metric's module home is pixel_oracle.warmth
(Batch 5 rehomed it) — the fixture pointed at a
non-existent check_render.band_warmth_delta, and FAIL
lines are recorded via F()/outcomes, not printed with a
'D: FAIL' prefix, so the line assertions now read the
checker's printed oracle evidence lines; (3) C-3 passed
pre-fix for a wrong reason — registrationFor /
chartRegistration are NOT exported today, so every plant
"threw" a not-a-function TypeError whose text happened
to contain 'regist'; the driver now reports MISSING
when the machinery is absent (an honest red), and the
batch EXPORTS the three functions as part of the
deliverable. Two run-2 greens are recorded as intended:
D-4 (a corpus anchor — the oracle predates the batch;
its assertions guard the §2.2 replacement anchor, and
it cannot be red without the shipped master changing)
and, after this fix, nothing else. DualLineChart also
caps series names at 10 chars — the S31-2 plant's names
were shortened to fit under that unrelated rule so the
joint search is the refusing mechanism.

### 2.6 Post-mortem — joint-search design iteration (during implementation)

Three findings from building §4.4, each verified before
the design moved:
(1) A first implementation gave NAMES flush candidates
around already-PLACED items. Refusal then proved
unreachable: each placed name mints a new escape slot
above itself, so the name stack walks up the column —
~14,000 hunted datasets (in-process sweeps: crash
staircases, zigzags, floor-pinned flats, peak-at-n−2
drops) produced ZERO refusals at both resolutions.
Root cause: the candidate set was dynamic. Fix (the
brief's letter): name candidates are STATIC — centred y,
plot edges, flush above/below x-overlapping discs, axis
labels and callout CANDIDATE positions — and the two
names are decided by a pair search (least total
movement, canonical tie-break) against the placed
callouts. §4.4's earlier amendment dropping the plot
edges is REVERSED (the edges belong to the brief's set;
the chart-bbox bound stands — the plot is inside it).
(2) With static candidates, refusal lives at the
CROWDED TOP, not the floor: 12 points (minimum stepX),
10-char value texts (maximum callout width — the
beside escape closes when stepX < gap + text width +
disc radius, first true at the top where the plot edge
cuts the upward escape), peak at the second-to-last
point, both series identical. ~300 datasets refused at
540p only (the unscaled 11 px ring / 4 px convention
bite harder there); the frozen plants refuse at BOTH.
The S31-2 plant is that family (identical 99,9xx
staircases); C-2 gained a sibling plant with SPOT /
FUTURES names and a MAR 27 final label.
(3) C-2's shape changed for a stated reason: the lab
S14 data itself is PLACEABLE by the joint search (its
540p overlap was a 2.8 px near-miss the sequential
passes produced), so a fixture demanding its refusal
would contradict item 31's must-build discipline.
C-2 is now two legs: (a) S14 builds at both resolutions
with the registered SPOT end callout clearing MAR 27 by
≥ 4 px − 0.01 — the overlap cannot ship; (b) the
genuinely unplaceable SPOT/FUTURES plant refuses at
both resolutions. The brief's intent (the SPOT-over-
MAR 27 state must fail) is preserved in the stronger
form: it can neither ship nor be forced.
Also recorded: a splice accident during implementation
inserted the new DualLine block into buildLineChart
(anchor collision on 'const callouts = []'); detected
by node --check (duplicate declaration), repaired by
line-scoped removal and a function-scoped re-splice,
verified by the S31 smoke test before proceeding. And
the D4 net now uses the placement's own separated()
predicate — per-box heights made exact-4.00 gaps flip
on float dust (460.22 + 36.54 + 4 = 500.7599… < 500.76),
the precise failure the algebra's 0.01 epsilon exists
to prevent.

## 3. Changed-expectations list (PRE-REGISTERED)

- CE-1 Manifest shape: LineChart/DualLineChart/SlopeChart
  shots gain `chart-marker` registration records; the
  `chart-marker` residual disappears from those shots'
  `registration_residuals`. `test_v211_batch5.py`'s
  NAMED_RESIDUALS shrinks to {chart-donut-segment} — its
  own R-1 docstring orders exactly this at Batch 7's
  exit (E-2). Suites asserting the old residual set move
  under this entry and no other.
- CE-2 templates.tsx paint is NUMERICALLY IDENTICAL
  (the shared constants carry the same values the
  literals held: disc 5.5, ring 10 + stroke 2, dot 4.5,
  slope dot 5) — renders are byte-identical; only the
  source of the numbers changes.
- CE-3 LineChart endpoint callout placement: the
  endpoint obstacle becomes the ring's painted REACH
  (11) instead of its radius (10) — an endpoint callout
  may sit 1 px further from the final point than at
  baseline, at every resolution. DualLineChart: all
  marker obstacles become the unscaled painted values
  (5.5 / reach 11) instead of (10|5.5)·s.
- CE-4 DualLineChart placement is rebuilt as a joint
  re-search (Singleton 31) with axis labels as obstacles:
  callout/name positions may change wherever the
  sequential placement was order-sensitive or grazed an
  axis label — in the baseline corpus exactly the S14
  540p callout of §1.6 (2 pairs, one shot). Shipped-
  episode (E10) DualLine geometry: E10 ships no
  DualLineChart (its line charts are LineChart ×2);
  LAB/synthetic S14 is the affected corpus shot.
- CE-5 check_render section D: the failure/proof lines
  keep the "highlight proof" wording (check_id mapping
  D:<shot>:highlight is unchanged), but the measured
  values now come from the oracle's fade-pair
  differential; a band whose window is too short to
  measure (no full-opacity frame + reference frame)
  records a FAIL line naming the reason (fail closed),
  where the old code measured a reconstructed rect.
- CE-6 No change to episode_state.py, still_preflight.py,
  validate_shotlist.py, word_sync_audit.py, the measurer,
  or Class C's surfaces: any suite moving because of them
  is a regression, not an expectation change.

## 4. Design

### 4.1 Section D replacement (deliverable H-1)

Section D keeps its manifest-level duties (band_none
declaration, missing-band failure) and replaces ALL
pixel measurement with the oracle:
- Frames (shot-local, from the band's recorded window):
  `full` = frames.to − 5 (the last full-opacity frame —
  the band fades out over its final 5 frames, renderer
  fact); `ref` = frames.to + 1 when inside the shot,
  else frames.to − 1 (opacity 0.2, the weakest in-shot
  reference); the camera is in its landed hold across
  this 4-frame span (the spring's tail is sub-pixel and
  the oracle's density rule rejects the residual halo —
  Batch 5 post-mortem 1).
- Late proof: `measure_band(frame[full], frame[ref])` —
  INCOMPLETE (no differential signal) or delta <
  `highlight_min_warmth_delta` (read from limits, as
  before) records the FAIL line; the printed line reports
  the oracle's bounds + delta.
- Early (draw-on) proof, when the draw window ≥ 1.0 s:
  at the mid-draw frame (draw.from + 0.3·span), warmth
  inside the ORACLE-DERIVED bounds is measured in two
  zones split at the drawn fraction (spring progress of
  0.3, the renderer's own sweep clock — a timing fact,
  not a camera reconstruction): the not-yet-drawn zone
  must still be COLD (< gate) and the drawn zone WARM
  (≥ gate) — a band that pops in whole, or is absent
  mid-draw, fails. No analytic rect is computed anywhere
  in the section: the only geometry is the differential's
  own bounds.
- A band window too short for the fade pair
  (frames.to − 5 < frames.from) fails closed with a
  named line.

### 4.2 Registration completeness + clearance (H-2)

In `layoutShot`, after `registrationFor`:
- COMPLETENESS (default-on): every element id appears
  exactly once among the records; every element carries
  a non-empty role (an element kind with no registration
  role throws — `registrationFor` refuses it); every
  chart element yields ≥ 1 internal record or ≥ 1 named
  residual; `chartRegistration`'s silent default becomes
  a throw (an unknown chart kind is a drawable drawn
  without registration). A drawable the draw path emits
  without registration therefore fails the build under
  the default configuration — no flag exists.
- CLEARANCE: over records with space 'frame', grouped
  per shot, frame windows overlapping, the assertion
  fires on any overlap (beyond 0.01 dust) between two
  PARTY records unless a legal relation (below) holds.
  Parties: chart-label, chart-callout, chart-marker,
  chart-bar, chart-node, chart-cell, chart-square,
  chart-legend-chip, chart-milestone, text, credit.
  Never parties: surfaces/backings/hosts (photo, doc,
  backdrop, matte, map, plate, chart, path, band) and
  non-shape records (chart-axis, chart-line,
  chart-connector, chart-flow-band — padded extents, not
  painted shapes; chart-tick — a 2 px hairline whose tip
  enters the label row's padding by construction,
  measured ≤ 3 px at 540p in §1.6). Padded-extent and
  hairline bounds stay registered for the face layer and
  the oracle remains the pixel backstop (Batch 5's
  model). chart-marker × chart-marker is not asserted:
  painted discs on converging/dense points merge in the
  render itself — ordinary paint, not a collision.
  Legal relations (decided by the registered kind+role
  of BOTH records — never by text or position):
  L1 a chart-label with role 'event-label' over a
     chart-bar (printed on its bar — §1.6, 8 pairs);
  L2 a chart-label FULLY CONTAINED in a chart-node,
     chart-bar, chart-cell or chart-square (printed on
     the shape);
  L3 a chart-milestone × chart-label overlap whose
     depth ≤ 9.9 px (the diamond's point inside the
     label row's padding — §1.6; deeper is the diamond's
     body on the label and fails).
  Everything else overlapping fails the build with a
  LimitError naming both records, their kinds/roles and
  the overlap. In particular a callout (or series name)
  over an axis label fails — item 30's shape — wherever
  placement could not avoid it.

### 4.3 Shared marker geometry (H-3)

`src/chart.mjs` gains `MARKER_GEOMETRY = { pointDiscR:
5.5, endpointRingR: 10, endpointRingStroke: 2,
endpointDotR: 4.5, slopeDotR: 5 }` (all FIXED px — the
renderer paints SVG in frame coordinates at every
resolution, like its stroke widths) with
`markerReach(endpoint)` = endpoint ? ring + stroke/2
(= 11) : disc (= 5.5). Consumers: templates.tsx ChartEl
(the four circle sites), layout.mjs LineChart +
DualLineChart placement obstacles (the painted reach,
unscaled — CE-3), and chartRegistration, which now
registers every line-chart point as a `chart-marker`
record (role 'marker', basis 'exact', bbox = centre ±
reach; SlopeChart endpoints at slopeDotR) and stops
pushing the chart-marker residual. The donut-segment
residual is untouched (Batch 5's reasoning stands: its
bounds are not derivable without a second arc
implementation).

### 4.4 Joint re-search (Singleton 31)

`buildDualLineChart`'s placement becomes ONE search:
- ITEMS: the ≤ 3 value callouts per series (first / peak
  / last) + the 2 series names. An item knows its anchor
  point, width, canonical position and candidate set.
  Callout candidates: the existing three (above / below /
  beside-outward) plus flush positions above/below every
  x-overlapping disc and axis label. Name candidates:
  the name's x is fixed by the existing rule (right edge
  18·s left of the final point); its y candidates are
  the centred y, and flush above/below
  every x-overlapping disc, axis label and callout
  candidate. **Amendment (fixture-hardening, recorded
  before the red run): the plot edges are NOT name
  candidates — a series name belongs to its line's end
  region; an escape to the plot top would make
  genuinely unplaceable end geometry unrefusable, and
  is poor craft besides. All name/callout candidates
  must additionally lie within the chart element's bbox
  (the scaffold's margins already reserve the callout
  strip inside it): placement never hangs furniture
  outside the chart box.**
- OBSTACLES (fixed): all point discs at the SHARED
  painted radii (§4.3) and all axis labels — both
  registered classes, tested with the placement's 4 px
  convention (+0.01 dust epsilon, as today).
- SEARCH: items are assigned in a CANONICAL order
  derived from the data (anchor x, then anchor y, then
  item text) — never from series declaration order;
  candidates are tried in a canonical preference order
  (least movement from the item's canonical position,
  then y, then x); the first complete feasible
  assignment wins. Forward and reverse declarations of
  the same data therefore produce the SAME assignment —
  identical geometry, not merely the same verdict.
- No feasible assignment → the existing fail-closed
  LimitError (the refusal names the shot; fixture S31-2
  records it). The D4 final assertion stays as the net
  behind the search.
`buildLineChart`'s callout candidates gain the same
axis-label obstacle test (its labels are placed before
its callouts; the blind spot is identical in miniature).

## 5. Fixture plan (scripts/test_v211_batch7.py)

Every fixture runs RED against be19bf8 first (receipt:
fixtures-red-batch7.txt).

Section D (H-1):
- D-1 deletion proof (structural): check_render.py's
  section D block contains no analytic camera
  reconstruction — no spring interpolation, no
  zoom-derived rect (asserted on the D block's source);
  the section measures through pixel_oracle.
- D-2 E10_37 geometry replica (planted pixels, the
  diagnosis's records): a page + band painted at the
  TRUE rect (x 0–1586, y 332–608) with the manifest
  carrying the diagnosis's zoom record (whose
  reconstruction is the phantom rect 66–1853 ×
  436–643). The fixture's own copy of the old metric at
  the phantom rect reads < 6.0 (phantom family); the
  oracle's fade-pair measurement recovers the true
  rect's bounds within 2 px and a delta within 1.5 of
  the direct warmth at the true rect, ≥ 6.0. Run
  end-to-end through check_render's CLI on a planted
  segment: pre-fix it FAILs E10_37's twin, post-fix
  section D PASSes it.
- D-3 pan-v pair (planted segment + manifest whose zoom
  record describes a push-in while the paint follows a
  pan-v camera): the band is painted strong at the
  pan-v true rect — pre-fix section D FAILs it (phantom
  vertical rect), post-fix PASSes. MUST-REFUSE twin: the
  same setup with the band painted at 0.15 opacity —
  post-fix section D FAILs (band not visible).
- D-4 fade-out probe (real corpus, §2.2): the oracle on
  the shipped master's E10_37 fade pair reproduces the
  recorded anchors — hold 23.01 ± 1.5, probe (0.6
  opacity) 15.26 ± 1.5 (Batch 5's recorded shipped
  value), ratio in [0.45, 0.75], bounds within 6 px of
  the landed rect — no phantom delta at the fade probe.
- D-5 draw-on proof: a planted segment whose band POPS
  in whole at its draw start (painted full at the
  mid-draw frame) FAILs post-fix section D's early
  proof; the normally-drawn twin PASSes.

Clearance + registration (H-2):
- C-1 semantic-role pair (unit, over planted record
  pairs fed to the build's own clearance function via a
  node driver): text-on-plate PASSES; callout-on-axis-
  label FAILS; and the SAME kinds with swapped roles
  decide by role, not kind (a 'callout'-roled label over
  a plate passes as plate-backed text does; an
  'axis-label'-roled record under a series name fails).
- C-2 "SPOT" over "MAR 27" (end-to-end): a DualLineChart
  whose final point sits at the axis minimum in a short
  plot, so the name's every candidate meets the last
  axis label or a disc — the build FAILS at 1920×1080
  AND 960×540. Positive control: the same data with the
  final value mid-range builds at both resolutions.
- C-3 unregistered drawable (default configuration): a
  planted element kind with no registration role, fed
  through the draw path's own registration function,
  throws; a built shot's registration with one record
  deleted fails the completeness check layoutShot runs;
  an unknown chart kind throws in chartRegistration.
  No flag is set anywhere — the plain build path refuses.
- C-4 item 32 dual-resolution: S14 DualLine at 1080p
  and 540p — (i) chart-marker records exist with bboxes
  = centre ± shared reach; (ii) every callout/name
  clears every registered marker by ≥ 4 px − 0.01 in
  the manifest (the invariant item 32 violated at 540p:
  9 px clearance against an 11 px reach); (iii) an
  oracle differential over PIL-painted frames (painted
  with the constants read from the shared module)
  recovers the endpoint ring's painted bounds within
  2 px of the registered bounds at BOTH resolutions.
- C-5 deletion proof (structural): templates.tsx holds
  no marker-radius literal (the four circle sites read
  MARKER_GEOMETRY); layout.mjs holds no second copy
  (no scaled disc expression); chart.mjs holds the one
  definition. A second fixed-size copy fails this
  fixture by construction.

Singleton 31:
- S31-1 MUST-BUILD: the §2.3 crash/recover pair builds
  in forward AND reverse declaration order at
  1920×1080 AND 960×540, with IDENTICAL callout/name
  geometry across orders at each resolution (an
  always-refuse implementation fails this).
- S31-2 MUST-REFUSE: a planted unplaceable configuration
  (names + callouts that cannot all clear the discs,
  axis labels and each other inside the plot) refuses
  at BOTH resolutions; the refusal (LimitError text) is
  recorded in the receipt.

Exit check (ERRATA E-2):
- E2-1: Batch 5's R-1 registration coverage test
  re-runs against the built tree (its NAMED_RESIDUALS
  now {chart-donut-segment} per CE-1): every drawable
  kind registered XOR named residual, no third state,
  over the full corpus at both resolutions. Receipt:
  fixtures-e2-batch7.txt.

## 6. As-built notes

- **H-1 (section D)**: the analytic reconstruction
  (band_rect_at + its spring/zoom interpolation) is
  deleted. Section D now: band_none / missing-band
  duties unchanged (same lines, same check_id
  D:<shot>:highlight); the measurement is
  `_pixel_oracle().measure_band` on the fade pair
  (full = frames.to − 5; ref = frames.to + 1, falling
  back to frames.to − 1); INCOMPLETE oracle status and
  unreadable frames are named FAIL lines, never passes;
  the draw-on proof zones the MEASURED bounds (drawn
  zone warm, undrawn zone cold, oracle.warmth on both).
  Evidence prints carry '(oracle)' / '(oracle early)'.
  The oracle is loaded by sibling path (validator
  precedent). D-1's structural proof: no 'zoom', no
  'band_rect_at', no 'band_zoom_rect' in the section;
  'measure_band' present.
- **H-2 (clearance)**: `assertRegistrationClearance`
  runs inside layoutShot on every build (default
  configuration — there is no flag). Parties, legal
  relations L1–L3 and non-parties exactly as §4.2.
  Registration records gained nothing structurally;
  residuals gained an additive `elementId` tag (Batch
  5's consumers unaffected — its suite is green).
- **H-3 (shared markers)**: chart.mjs exports
  MARKER_GEOMETRY + markerReach; templates.tsx's eight
  chart circle sites consume them (paint numerically
  identical — CE-2); layout's Line/Dual placement and
  registration consume the same. chartRegistration
  registers chart-marker records for LineChart (final
  point reach 11, others 5.5), DualLineChart (same per
  series) and SlopeChart (slopeDotR at both ends);
  the chart-marker residual is DELETED from
  test_v211_batch5.NAMED_RESIDUALS (CE-1) — the
  residual set is now {chart-donut-segment}, which
  STAYS a named residual per the brief.
- **H-4**: D-2/D-3/D-5 plants behave as designed
  (phantom replica: old metric 4.3-family at the
  phantom rect, oracle PASS at the true rect; pan-v
  FAIL pre-fix → PASS post-fix; weak-band twin refused
  with the oracle evidence line; pop-in caught by the
  oracle undrawn zone, its normally-drawn twin
  passing). D-4's anchors on the shipped master
  reproduced: hold 23.01, probe 15.27 vs Batch 5's
  recorded 15.26, ratio 0.664, bounds within 6 px of
  the landed rect.
- **H-5 (completeness)**: registrationFor throws on an
  unregistered kind; chartRegistration's default case
  throws; `assertRegistrationComplete` (exactly-once,
  role presence, orphan records, chart internal-or-
  residual) runs in layoutShot beside the clearance
  assertion. The three functions are exported (with
  layout.d.ts declarations) — the C-3 driver consumes
  the real exports.
- **31 (joint re-search)**: as amended by §2.6 —
  callouts by canonical-order DFS over the brief's
  static candidate set (shared disc radii, axis labels
  as obstacles); names by a pair search over static
  candidates (centred, plot edges, flush vs discs /
  labels / callout candidate positions) with
  least-total-movement selection; one 'jointly'
  LimitError family for both refusals; the D4 net
  retained, extended to axis labels, and re-expressed
  through the placement's own separated() predicate.
  buildLineChart's callouts additionally test all
  discs (shared radii — the endpoint gap is now the
  painted 11, CE-3) and axis labels.
- Observed, NOT touched (coordinator disposition):
  section A's banded-landing test and section F's
  credit end-state proof also read the camera record
  analytically. Row 11's deletion proof names section
  D only; A uses the record for a landing-window
  assertion and F for a reachability question, neither
  is a band measurement. Flagged here, not changed.

## 7. Results

- RED: five recorded runs (fixtures-red-batch7.txt).
  Final form vs pristine be19bf8: 14 FAIL + 1 ERROR +
  1 skip (D-4's master path inside the sandbox
  worktree) of 16 — every fixture red for a substantive
  reason; D-4 is the recorded corpus-anchor exception
  (§2.5). C-2's red is the item-30 defect measured:
  −2.85 px clearance at 540p.
- GREEN: 16/16 (fixtures-green-batch7.txt, run 2; run
  1's three failures + one error were the fixture
  defects triaged in §§2.4–2.6 and the C-4 geometry
  mis-assertion — every marker is centre ± a shared
  reach, only endpoints are 22 px wide).
- Suites (full re-run vs §2.1 baseline): every
  scripts/test_*.py exits 0 except test_v211_batch6
  (exit 1 — the pre-existing cv2 interpreter gap: 22
  ModuleNotFoundError(cv2) errors + 2 INCOMPLETE-state
  fails caused by that gap; no python3.13 interpreter
  exists on this box any more, so Batch 6's verified
  3.13 environment is not reproducible this session —
  an environment note, not a regression: Batch 7
  touches no face path, and Batch 6's manifest builds
  pass through the new assertions without a refusal).
  Negative suites: exit-1 set identical to baseline
  {asset_mix, fix3_face, preflight, v27, window_gates}.
  test_v211_batch5 (with the CE-1 residual change) is
  green, including R-1.
- E-2 EXIT: Batch 5's RegistrationCoverage re-run at
  this batch's exit — PASS (fixtures-e2-batch7.txt);
  residual set {chart-donut-segment}; the chart-marker
  closure is recorded there and in §6.

## 8. Corpus deltas (against §3's pre-registration)

- CE-1: NAMED_RESIDUALS shrunk exactly as registered.
- CE-2: templates.tsx paint numerically identical
  (same literals via the shared constants); goldens
  byte-identical — `git status` names ZERO golden
  files among the batch's changes.
- CE-3: LineChart endpoint gap 10 → 11 and DualLine
  disc radii (10|5.5)·s → shared (11|5.5) unscaled:
  no shipped-packet verdict changed (all suites
  green); the one measured geometry delta is the
  intended one — LAB S14's end callouts: at 540p the
  SPOT end callout moved from clearing MAR 27 by
  −2.85 px (the shipped overlap) to +20.28 px; at
  1080p it sits below the final disc clearing MAR 27
  by 7.29 px. E10 ships no DualLineChart (CE-4's
  scope note stands).
- CE-4: the joint search's geometry on the corpus is
  verdict-preserving everywhere the suites look; the
  S14 displacement above is the recorded delta.
- CE-5: the clearance/completeness assertions refuse
  nothing in the shipped corpus (every suite that
  builds E1–E10 packets, the LAB packet and the
  synthetic corpus is green) — the §1.6 census's 14
  foreground pairs are exactly the legal-relation and
  repaired cases.
- CE-6: no Class C surface touched — the change list
  is chart.mjs, layout.mjs, layout.d.ts, templates.tsx,
  check_render.py, test_v211_batch5.py (CE-1 only),
  plus this batch's new files.

## 9. Two-stage self-review

Stage 1 — spec compliance (brief §1 rows 11 + 16,
Batch 7 section, ERRATA E-2), item by item:
H-1 deletion + oracle-only measurement ✓ (D-1
structural, D-2/D-3 end-to-end). H-2 role-decided
clearance over registered painted bounds ✓ (C-1 role
pair, C-2 both resolutions, item 32 legs in C-4).
H-3 one shared marker definition, second copy fails
by construction ✓ (C-5 structural; chart-marker
residual closed and recorded). H-4 E10_37 oracle
anchors within tolerance ✓ (D-4: 23.01 hold, 15.27
probe vs 15.26 recorded, ratio 0.664; pan-v fixtures
fail pre-fix and pass through the oracle; the 0.6
fade probe yields the true scaled delta, no phantom).
H-5 unregistered drawable fails by default ✓ (C-3's
three plants through the real draw path).
31 must-build identical at both resolutions in both
orders ✓ (S31-1); must-refuse identical at both
resolutions, refusal recorded ✓ (S31-2, 'jointly').
E-2 re-run recorded ✓ (fixtures-e2-batch7.txt).
Deviations from the brief's letter, each recorded
with its reason in §2.6: C-2's split into repair +
refusal legs (the S14 data is placeable under item
31's own search — demanding its refusal would
contradict the must-build discipline); the name
candidate set follows the brief (static, plot edges
included) after the dynamic variant proved refusal
unreachable. chart-donut-segment stays a named
residual, as instructed.
Stage 2 — quality: the search is deterministic
(canonical order + canonical preference + least-
movement pair selection; identical geometry across
declaration orders is fixture-proven, not argued).
The assertions share the placement's own algebra
(separated(), markerReach) rather than restating it —
the dust-flip post-mortem (§2.6) is the evidence for
why that matters. Section D's failure modes are
fail-closed (INCOMPLETE → FAIL lines). Known limits,
stated plainly: (a) the clearance assertion's party
list is enumerative — a future drawable kind joins
it by adding a party entry or a legal relation, and
completeness refuses any kind registration does not
know, so a silent third state cannot reappear;
(b) the name pair search tests feasibility against
placed callouts with the search height (valueH),
slightly conservative vs the painted labelH — the
safe direction; (c) section A/F still read the
camera record for non-band questions (§6) — flagged
for the coordinator, untouched here.

## Coordinator review — ACCEPTED (2026-11-26)

Two-stage review, per AGENTS.md. Stage 1 (spec compliance):
brief rows 11 (H) and 16 (Singleton 31) against the built
fixtures — complete. Section D's analytic reconstruction is
deleted (structural proof D-1); clearance runs by default
over painted bounds with semantic roles; marker geometry is
one shared definition and Batch 5's chart-marker residual is
CLOSED (chart-donut-segment remains a named R3 residual);
31's joint re-search builds the frozen repro identically in
both declaration orders at both resolutions and refuses the
planted unplaceable family identically at both. The E-2 exit
re-run is green with the residual set reduced to
{chart-donut-segment}.
Stage 2 (quality): the C-2 split is ACCEPTED as adjudicated
in §2.6 — the lab S14 data is placeable by the very search
row 16 mandates, so a refusal demand would have contradicted
the must-build discipline; C-2a proves the overlap can no
longer ship, C-2b proves genuine unplaceability refuses.
The static-candidate choice for names is likewise accepted:
the dynamic alternative was hunted over ~14,000 datasets and
made refusal unreachable — recorded evidence, not taste.
Coordinator's own runs on the merged tree (1a2f1b1):
test_v211_batch7 OK; test_v211_batch7c OK;
test_episode_state OK; trust model 31/31; batch 6 suite OK
under py3.13 (the ledger's environment note was a wrong
interpreter path on the builder's side — runtime/python313
exists and passes; no regression).
Noted, not blocking: check_render sections A and F still
read the camera record analytically. Neither is a band
measurement and row 11 names section D only; both are
recorded here as an attack surface for the pre-merge
red-team pass.
ACCEPTED (with the parallel C half, reviewed in
batch-07c.md). Batch 8 (I + F) is next; its exit re-runs
Batch 6's DocPage-band fixture B-07.
