# Lab template-fix programme — DESIGN PASS (2026-12-03)

Status: DESIGN ONLY. No library code is changed by this document.
Sources: packet `lab-record.md` step-11 close-out (branch
`lab/screen-2026-12` @ c577fb4), `runtime/lab-screen/
samples-cold-review-triage.md` (M-findings), `runtime/lab-screen/
stills-cold-review-triage.md` (S1–S6), the F-1 / F-LAB_07 / F-2
records in the lab record, `docs/DECISIONS.md`, `docs/
FROZEN_FORMAT_V1.md`. All eight templates stand
SCREENED-WITH-FINDINGS; none is SCREENED-CLEAN.

---

## 1. INVENTORY — where the eight live, how they animate, and the ruling on fixing them

### 1.1 Where they live

All eight are chart templates of Frozen Format v2.11
(`TOOLCHAIN/FROZEN_FORMAT_V1/`). There is no per-template file;
the family shares one machinery:

| Layer | File | What it holds for these templates |
| --- | --- | --- |
| Contracts | `src/contracts.json` (contracts v2.4) | One entry per template: asset rules (backdrop required, `focal_required: false` — "the asset is a dimmed backdrop under the chart panel") + `required_props` (`source` + `chart`, MoneyFlow: `source` + `flow`). |
| Limits | `src/limits.json` → `templates.<Name>` | Per-template envelopes: min/max sources/points/segments/lines, char caps, font sizes, `totals_tolerance_frac` (MoneyFlow, ShareDonut, TimeBreakdown). Hash-gated (D6 receipts) — see §1.3. |
| Geometry helpers | `src/chart.mjs` | Shared palette (`CH`, incl. MoneyFlow `flowCycle`, donut/stack `segCycle`), marker geometry, arc/bezier/month helpers. No per-template code. |
| Layout + geometry builders | `src/layout.mjs` | `CHART_TEMPLATES` set (line 300); one `build<Name>` per template: `buildMoneyFlow` (961), `buildDualLineChart` (1192), `buildWaterfall` (1522), `buildSlope` (~1608), `buildShareDonut` (1765), `buildTimeBreakdown` (1839), `buildUnitGrid` (1924), `buildTimeline` (1961; milestone geometry ~895). Shared scaffold: `chartScaffold` (~492), `chartWindow` (~458), `pushChart` (579); dispatch at 3308–3343. |
| Paint | renderer templates (Remotion, `templates.tsx` path) | Paints the manifest the layout emits; geometry is computed ONLY in layout ("one code path" — chart.mjs header). |
| Goldens | `goldens/goldens.json` + `golden-props.json` | Golden renders exist for the family; any change re-proves them (see §1.2). |
| Validation | `tools/validate_shotlist.py` | Chart window check at ~820: verifies the ONE `chart.reveal`/`out` window is inside the shot. Nothing per-element. |

### 1.2 Current reveal / animation model (the same for all eight)

- The whole chart payload carries **one** window: `chart.reveal
  [startS, endS]` + `chart.out` on the `chart` (or `flow`) prop.
  `chartWindow` (layout.mjs ~458) checks only envelope discipline:
  window inside the shot, D6 minimum life, static-first rest after
  `reveal` end.
- `pushChart` emits ONE chart element with ONE `drawFrames`
  window (`frames(fps, min(rs, 0.15), re)`). Every bar, band,
  segment, line and label animates inside that single window;
  labels are separate late fades inside it (the M2/M5 behaviour).
- The composed entrance (plate + backing + chart present from
  frame 0) is a 2026-11-23 library fix and is NOT a finding.
- Text props elsewhere in the library already carry per-prop
  `{text, reveal:[s,e], out}` windows, and word-sync already
  anchors statement onsets to ASR cue timings. The chart family
  is the only payload class with no per-element timing. Cues are
  available: every shot binds `narration.cue_ids`, and the sealed
  alignment gives each cue its time span inside the shot — the
  builder already resolves these for text windows.

Per-template current model (all inherit the above; differences
that matter for the fix list):

| Template | Payload elements today | Notes |
| --- | --- | --- |
| MoneyFlow | 2–6 source bands + target, one window | Bands are full-width flat slabs; lengths do NOT encode values (M4). Exact-sum invariant exists (`totals invariant` LimitError) — displayed strings are unchecked (M3). |
| DualLineChart | 2 series, points + callouts, one window | Has a real joint label-placement solver with clearance rules (layout 1398–1522) — but a flat series' own line is not an obstacle for its own labels (M6). |
| TimelineChart | Phase bars (events) + milestone diamonds/labels, one window | Milestone labels are placed from the axis with NO frame clamp (M8); plate is the fixed full safe-area plate (S1). |
| ShareDonut | 2–6 segments + centre total, one window | `highlight` names ONE segment; no grouped/derived callout exists (M10). Exact-sum invariant exists. |
| UnitGrid | Grid of N cells, ONE highlight state (count), caption, one window | Single-state by construction (M13). Caption envelope is a validator char count, layout fit is a different function (F-1). |
| SlopeChart | 2–6 before/after lines, one window | (`buildSlope`, 1601.) Stagger logic exists and throws when labels cannot be staggered — but coincident endpoints stack labels two-deep AT the dot instead of solving the group (M14). |
| TimeBreakdown | Before/after stacked rows sharing `legendItems` with ShareDonut, one window | Segment tween starts segments as independent fragments (M17); a zero segment emits no geometry at all (M16). |
| WaterfallChart | Start + steps + total columns, one window | Bridge-closes invariant exists on exact values; displayed `valueText`s are author-written and unchecked for units (M18). |

### 1.3 The ruling — in place, or new version?

**Ruling: NOT in place. The eight are existing templates of the
frozen library; their bytes may not be edited. Fixes travel by
exactly two legal routes (§1.4).**

Governing lines, quoted:

1. Template-expansion rules, DECISIONS 2026-12-03 (line 2753):
   > "(1) new templates arrive only through the v2.12 additive
   > programme — new names and contracts; **existing templates
   > are never modified in place.** (2) One admission per window.
   > (3) Each admission is demand-pulled: it is pulled by a
   > verified claim in a real episode's ledger, never by the
   > template's availability. (4) A candidate is never on a real
   > episode's critical path… (5) Sunset: a template unused for
   > 6 episodes after its admission leaves the active set."

2. Lab-screening adoption, DECISIONS 2026-12-03 (line 2767):
   > "**Shared-code fixes leave the lab:** any fix a screening
   > surfaces in shared code (the chart dispatcher, shared
   > layout sets, the validator) exits the lab as its own
   > separate C35-recorded change, **with all prior goldens
   > re-proven — the lab never modifies an existing template in
   > place.**"

3. The freeze itself, `docs/FROZEN_FORMAT_V1.md` lines 2839–2840
   (and DECISIONS line 2632): a library change "is allowed only
   for a viewer-visible escape in a shipped episode, fixed by
   removing a freedom" — none of the eight has ever shipped in an
   episode, so the escape route does not apply to them at all.

4. The C35 exception, DECISIONS line 2631: "Template bytes are
   NOT excepted: `src/`, the contracts and the goldens stay
   byte-identical, hash-checked before and after any tool-file
   change under this exception." The same entry (line 2632)
   records that `limits.json` IS hash-gated: "gated spec values
   change only at episode boundaries."

5. Precedent: AnimatedLineChart's fixes (the A3 inset, the
   friction-258 `band_none` fix) travelled as a RE-LANDING — a
   new admission change on the v2.12 line — never as an edit to
   the admitted bytes (DECISIONS 2026-12-03, chart re-landing +
   W7 entries).

"Never used" does not soften the ruling: the eight have
contracts, limits and goldens in the frozen tree, episodes
E11–E13 were built against this library, and the lab's own
verdicts bind to "kit a7026ee + the frozen v2.11 gate tools" and
are "void when either changes" (lab-record binding section).
Editing them in place would retroactively change what the
screening measured.

### 1.4 The two legal routes for the fixes

- **Route A — shared machinery (one C35-recorded change, or a
  small number of them).** Anything that lives in the shared
  layers — `chartWindow`/`pushChart`/`chartScaffold`, the label
  placement/clamp machinery, the validator, the display-string
  reconcilers — is a shared-code fix under rule 2 above: its own
  C35 change, **all prior goldens re-proven**, and a hard design
  constraint: **goldens of the templates in real-episode use
  (LineChart, BarChart, AreaCompare, AnimatedLineChart) must stay
  byte-identical** — the shared change must be geometry- and
  timing-preserving for every payload that does not opt into the
  new behaviour. If a shared fix cannot meet that constraint, it
  is not a shared fix; it belongs to Route B.
- **Route B — successor templates (the additive programme).**
  Anything that changes a template's own geometry, paint or
  state model arrives as a NEW template (new name + contract +
  limits + goldens), admitted one at a time. The old names stay
  in the library untouched until their disposition is decided
  (see D-3 below).

### 1.5 Decisions the coordinator must take (the record is ambiguous)

- **D-1 — Successor naming/versioning.** Rule (1) demands "new
  names and contracts" but no recorded convention says whether a
  fixed MoneyFlow is `MoneyFlow2`, a new coinage, or a versioned
  contract under the same name. The design below assumes NEW
  NAMES (the literal reading). Coordinator rules before any
  build.
- **D-2 — Demand-pull for fix admissions.** Rule (3) pulls an
  admission from "a verified claim in a real episode's ledger".
  The lab close-out is not an episode ledger. Does the close-out
  (owner-ordered fix round, findings frame-verified) satisfy
  demand-pull for the eight successors, or does each successor
  still wait for a real episode's claim? The design assumes the
  close-out + the owner's order is the pull for the FIX round,
  and that first real-episode use remains probationary per the
  lab adoption entry ("'ready' is earned only by a candidate
  surviving its first real episode under probation").
- **D-3 — Disposition of the old names.** Contracts carry no
  deprecation/superseded field. If a successor is admitted, what
  stops a future episode from selecting the old, finding-carrying
  template — a contracts-level superseded marker (a contracts
  change = gated), a validator refusal, or the sunset rule
  running from the ORIGINAL admission? Needs a recorded answer
  before the first successor lands.
- **D-4 — Sequencing.** Route A first (the mechanism is shared
  and every successor consumes it), then Route B one admission
  per window. Confirm the window cadence for eight successors,
  or rule that the fix round is one programme with eight
  separately-recorded admissions.

---

## 2. THE SHARED MECHANISM — cue-bound staggered reveal (one mechanism, family-wide)

Root finding it kills: close-out template-level item 1 (M1, M2,
M5, and the template half of M13/M15). One reveal window animates
the whole payload at once; labels trail as a separate fade;
narration beats inside the shot get no visual counterpart.

### 2.1 Data model — what the builder emits

- Every chart payload element (a MoneyFlow band, a DualLine
  series, a TimelineChart event/milestone, a donut segment, a
  UnitGrid highlight state, a SlopeChart line, a TimeBreakdown
  segment, a waterfall column) gains a **cue binding**: the
  element names one cue from the shot's `narration.cue_ids` —
  the cue during which the narration introduces it.
- The shotlist builder resolves each cue to its sealed time span
  inside the shot (the same narration alignment the word-sync
  machinery already consumes) and emits, per element, a window
  in the EXACT shape text props already carry:
  `reveal: [startS, endS]`, with the element's labels inheriting
  from it (see 2.2). Authoring surface: the element declares
  `cue: "<cue_id>"` and optionally `revealOffsetS`; the builder
  derives the window — authors never hand-write element times,
  so windows cannot drift from the sealed alignment.
- The chart-level `chart.reveal`/`out` stays as the envelope:
  envelope start = first element's start, envelope end ≥ last
  element's end, `out` unchanged. Existing envelope checks
  (D6 life, static-first rest) keep binding the envelope.
- Static furniture (plate, axes, axis labels, title, legend
  frame) is declared furniture, not payload: it enters with the
  composed entrance as today. The payload/furniture split is
  declared per template in its contract (a list of element
  roles), not inferred from prop shape.
- Fail-closed default: a payload element with NO cue binding is
  a builder error, not a silent whole-chart reveal. There is no
  fallback to the old single-window behaviour inside the new
  mechanism; a chart that opts out entirely is the OLD template
  behaving as before (Route A preserves it byte-identically).

### 2.2 What the templates consume

- `pushChart` stops stamping one `drawFrames` on the chart
  element. The layout emits, per payload element, its own draw
  window (frames derived from the element's `reveal`), and the
  geometry record carries the window beside the element's
  geometry — the manifest stays the single source the renderer
  paints from.
- **Labels are children of their element.** A label's window is
  derived, never authored: label start ≥ element start; label
  fully present by element end + LABEL_LAG (0.35 s, a limits
  value). The renderer animates ONE verb per element kind,
  defined once in the shared chart paint (band grows, line
  draws, segment sweeps, cell state flips) — the verb table is
  shared, so no template invents its own entrance. Segment-grow
  verbs must be **contiguity-preserving**: at every t, a stacked
  row is one connected bar (this is the M17 fix, owned by the
  shared paint, not by TimeBreakdown alone).
- The final state is the union of all element end states and
  holds to `out` — the settled static-first rule is untouched;
  X1's rejected half ("charts freeze") stays rejected.

### 2.3 What the validator and gates check

New checks (validator `validate_shotlist.py` + layout
LimitErrors + check_render), all fail-closed:

1. **Binding completeness.** Every payload element (per the
   contract's role list) carries a cue binding naming a cue in
   the shot's `cue_ids`. Missing or foreign cue = FAIL.
2. **Narration order.** Element windows are non-decreasing in
   the order the narration introduces the elements (the binding
   order in the prop). An element bound to a later cue may not
   complete before an element bound to an earlier cue starts.
3. **Cue precedence tolerance.** An element may not START
   before its cue's onset minus EARLY_TOL (0.25 s — stated here,
   lands as a limits value beside the word-sync tolerances,
   which use the same early/late discipline) and may not start
   after its cue's end. An element may not COMPLETE before its
   cue's onset at all (no finished element waiting for its
   narration).
4. **Label discipline.** Every label's derived window satisfies
   2.2 (start ≥ element start; complete ≤ element end +
   LABEL_LAG). A label that trails its element beyond LABEL_LAG
   is unrepresentable — layout throws, validator mirrors.
5. **Envelope rest.** After the LAST element completes, the
   complete chart rests ≥ `static_first_min_complete_s` before
   `out` (the existing static-first check, re-anchored from the
   envelope end to the last element's end).
6. **Rendered proof (check_render).** Per element, sample one
   frame inside [cue onset − EARLY_TOL, element start) and one
   frame after the element's end: the element must NOT be at its
   final state in the first and MUST be (with its labels) in the
   second — the DocPage band-proof pattern (check_render section
   D) applied to chart elements. Absence of a samplable frame
   pair = incomplete, never a pass.

### 2.4 Companion shared disciplines (same Route-A change set)

The close-out's other family items are shared-layer fixes and
are designed here once, not per template:

- **Plate fit (kills S1/S5/M12 family item 3).** Today
  `chartScaffold` fixes the plate at the full safe area
  (`plateBox = safe`) regardless of payload. New rule: builders
  return the payload's painted extent; the scaffold sizes the
  plate to payload extent + fixed padding and centres it on the
  measured emptiest zone of the backing (the `zone_scan`
  precedent used for statement plates). Validator gate: payload
  extent must cover ≥ PLATE_MIN_OCCUPANCY (60%, a limits value)
  of the plate area, or layout throws — a sparse payload on a
  full plate becomes unrepresentable at build time. Constraint
  per §1.4: payloads that already fill the plate produce the
  identical plate box as today (golden-preserving).
- **Label clamp + de-collision framework (kills family item
  4).** Every label record already carries role + bbox
  (chartLabel, layout ~472). Add the shared post-pass: (a) no
  label bbox may exit the plate (clamp by construction; layout
  throws if clamping would overlap another label), (b) labels
  sharing an anchor point (coincident endpoints, flat-series
  endpoints) are placed as a solved GROUP — offset radially
  from the anchor with leader ticks, pairwise-disjoint bboxes
  verified — never stacked at the anchor. Templates declare
  anchors; the framework places.
- **Display-string reconciliation (kills M3 + the display half
  of family item 5).** One shared reconciler derives ALL
  displayed value strings in a chart from the exact values:
  displayed total = round(exact total) at the chart's display
  precision (the total is claim-bound and never adjusted);
  displayed components are rounded and then corrected by
  largest-remainder, in last-digit units, so displayed
  components sum EXACTLY to the displayed total. Author-supplied
  `valueText` that disagrees with the reconciler is rejected by
  the validator (extending today's exact-value totals
  invariants to displayed strings).
- **Unit consistency (kills the template half of M18).** One
  chart = one unit at one scale: the builder normalises all
  values to the unit of the largest |value| before the
  reconciler derives strings; the validator parses displayed
  strings and FAILS a chart whose strings carry mixed unit
  suffixes (B/M/K) or mixed scales.
- **Face-safe chart placement (kills F-LAB_07, F-2, S2, S3 —
  family item 7).** The plate is already an occluder in the
  face layer; the failure mode is that placement discovers the
  collision at preflight instead of being unable to express it.
  Fix at build time: the scaffold receives the backing asset's
  RECORDED face boxes (the face layer's own enumeration over
  the actual asset — LAB_09's lesson: the design assumed only
  LAB_01/LAB_07 carried faces and the layer found one in
  LAB_09's photo, so design assumption is not a data source).
  Zone selection (plate fit, above) scores any plate position
  intersecting a recorded face's derived true box as illegal;
  layout throws when no legal placement exists, and the
  validator refuses a chart-over-photo shot whose backing asset
  has NO recorded face measurement. The face gate itself is
  unchanged and remains the proof.

### 2.5 How a lab re-screen proves the mechanism

See §4. The mechanism-specific proof: the excerpt map for the
re-screen carries, per element, its cue and expected window
(computed from the sealed alignment BEFORE any review); the
triage frame-probes at cue boundaries (one frame before onset −
EARLY_TOL, one after element end) are checked against the map —
the manual method this round's triage used, mechanised by
check_render §2.3.6 and repeated by the cold-review triage.

---

## 3. PER-TEMPLATE FIX LIST

Counts count concrete fix items per template; "mechanism" =
inherited from §2 (not re-designed per template). Route per
§1.4: A = shared change, B = successor template.

### 3.1 MoneyFlow (LAB_02) — 2 own fixes + mechanism

| Finding | Fix | Route |
| --- | --- | --- |
| M1 simultaneous reveal; M2 labels trail | Per-source cue bindings; each band + its label + value enter on the cue that names the operation. | A (mechanism) |
| M4 equal-reading slabs (S4) | Band LENGTH encodes value on the scale shared with the target: band painted length ∝ value (the flow bands already step colour by `flowCycle`; they gain value-proportional extent and a visible terminus), so 58.5 vs 65.1 reads at a glance. Full-width flat rectangles are removed from this template's paint. | B |
| M3 displayed 182.2 vs 182.3 | Display reconciler (§2.4): components corrected by largest-remainder to sum to the displayed total at display precision. | A |

### 3.2 DualLineChart (LAB_03) — 2 own fixes + mechanism

| Finding | Fix | Route |
| --- | --- | --- |
| M5 labels late | Per-series cue bindings; each point callout is a child of its point and completes when the draw reaches the point (+ LABEL_LAG). | A (mechanism) |
| M6 $100M / FULL FUND labels ON the flat line | Flat-series rule in the placement solver: a series whose value range is within display precision of constant registers its OWN line as an obstacle for its own name/value labels; endpoint labels are placed off-line (above/below) by the existing joint solver, which already enforces clearance against markers, axis labels and other labels — the obstacle set is what changes. | A (solver is shared layout) |
| S6 numeric ghost backdrop | NOT a template fix: backdrop choice is shot design. Recorded as a design rule for the fix round's shot-design checklist — a chart backing whose pool record shows numeric content requires the plate treatment that keeps ghost figures out of the data area, or a different backing. No code. | — (checklist) |
| M7 narration-vs-series; trough point unlabelled | Lab-only (series window / authored valueTexts). No template change; the re-screen keeps the same data deliberately (§4) so the comparison stays clean. | — |

### 3.3 TimelineChart (LAB_04) — 2 own fixes

| Finding | Fix | Route |
| --- | --- | --- |
| S1/M8 milestone label CLIPPED at frame edge ("ESERVE") | Milestone labels join the shared clamp framework (§2.4): label bbox clamped inside the plate by construction; if the milestone sits at the axis extreme, the label anchors inward (right-aligned at the left extreme, mirrored at the right) — layout throws if the clamped label would collide. Clipped text becomes unrepresentable. | A (framework) + B (milestone anchoring is this template's geometry) |
| S1 near-empty full-frame plate | Plate fit (§2.4): plate hugs the phase bars + milestone row; occupancy gate applies. | A |

### 3.4 ShareDonut (LAB_05) — 2 own fixes + mechanism

| Finding | Fix | Route |
| --- | --- | --- |
| M10 punchline figure (27) not displayable | New optional prop `callout: { label, segments: [segment labels], valueText? }`: layout validates the named segments exist, sums them exactly, derives the displayed value through the reconciler (an author valueText that disagrees is rejected), jointly emphasises the named segments (shared segCycle treatment + a bracket tying them), and places the callout in the plate's free zone. The callout is a payload element with its own cue binding — it enters when the narration delivers the punchline. | B (new prop = new contract) on A (mechanism + reconciler) |
| S5 donut-left, empty right half | Plate fit (§2.4); when a callout exists, its placement consumes the free zone the fit would otherwise expose. | A |

### 3.5 UnitGrid (LAB_06) — 3 own fixes

| Finding | Fix | Route |
| --- | --- | --- |
| F-1 validator envelope vs layout fit disagree (render-blocking) | **DECISION: TIGHTEN THE VALIDATOR ENVELOPE — by construction, not by copying numbers.** The validator's per-template text limits are DERIVED by running the layout's own fit routine (same font metrics, laid-out width, min size, line count) for the template's text fields; there is one fit code path, so envelope and layout cannot drift apart again. Layout's LimitError stays as the fail-closed backstop. Reasoning: (1) the validator is the contract every stage trusts — a shotlist that passes it must render, so the envelope is the promise and the envelope is what must become true; (2) wrapping treats the symptom by silently changing the design — the caption field is one-line BY DESIGN, and a wrapped caption changes plate geometry and holds while masking over-length text instead of rejecting it at design time, where rejection is cheap; (3) a Python-side re-implementation of the fit would recreate the exact drift F-1 proved, so the derivation must execute the real fit (the preflight already shells to the node layout; the validator check follows that route). This adopts the close-out's recorded recommendation. Note the gate: `limits.json` values are hash-gated and change only at episode boundaries (DECISIONS 2632) — the derived envelope replaces the hand-kept char caps for chart text fields at a boundary, as its own C35-recorded change. | A |
| M12 empty right half (S5) | Plate fit (§2.4): grid + count + caption zone sized to the payload. | A |
| M13 no second visual state for the second narration beat | New prop `states`: an ordered list of highlight states, each bound to a cue (mechanism). State 1 = the current highlight (5 gold). State 2 splits the highlighted cells into two visual classes (paid-in = solid gold; callable = gold outline/wash) at the second cue. States apply cumulatively; a single-state chart remains legal authoring, but a `states` list whose cues do not cover the shot's highlight-relevant beats is a design-review item, not a machine check (the machine cannot know which beats are highlight-relevant — stated honestly). | B (new prop) on A (mechanism) |

### 3.6 SlopeChart (LAB_07) — 2 own fixes + mechanism + face

| Finding | Fix | Route |
| --- | --- | --- |
| F-LAB_07 face FAIL (4 violations) + S2 face fragments | Face-safe placement (§2.4): plate placement consumes the Wilson photo's recorded face boxes; no legal placement ⇒ layout refuses and the shot design must change backing or plate extent. The face gate re-proves it. | A |
| M14 coincident-endpoint label stacking (3 of 4 endpoints) | Coincident-group placement (§2.4 framework): endpoints within display precision form a group; labels are offset radially from the shared dot with leader ticks, ordered by line order, pairwise-disjoint — a solved case in the framework. buildSlope's existing stagger throw remains for genuinely unsolvable sets. | A (framework) + B (group anchoring in this template's geometry) |
| M15 narration/visual order (minor) | Lab-only specifics; the template half is per-line cue bindings (mechanism) with prop line order following narration order. | A (mechanism) |

### 3.7 TimeBreakdown (LAB_08) — 2 own fixes + plate/slab family

| Finding | Fix | Route |
| --- | --- | --- |
| M16 zero segment invisible, unmarked (partial) | Zero-segment marking: a segment with value 0 renders an explicit ABSENCE MARKER at its stack position in the affected row — a fixed minimum-width outline stub carrying its valueText ("0") — so the row's composition shows the hole and the legend's "27 » 0" gains its on-chart counterpart. Automatic (derived from the value), not a prop: an unmarked zero becomes unrepresentable. | B |
| M17 fragment-sliver tween | Contiguity-preserving segment grow (§2.2): each segment scales from zero width AT its final stack position; the row is one connected bar at every t. Owned by the shared paint verb table. | A (paint) |
| S4/S5 flat bars in the top third of an empty plate | Plate fit (§2.4). (The bars themselves are proportional stacks; the slab reading here was the plate, unlike MoneyFlow/Waterfall.) | A |

### 3.8 WaterfallChart (LAB_09) — 3 own fixes + face

| Finding | Fix | Route |
| --- | --- | --- |
| F-2 face FAIL over the escort photo (frame 0) + S3 photo slivers | Face-safe placement (§2.4), fed by the face layer's enumeration of THIS asset (the design's §4.8 assumption missed the face; the fix consumes measurements, not assumptions). | A |
| S4 flat slabs | Column discipline in the successor: column widths sized to the payload under plate fit (columns no longer expand to fill a full-size plate), and step columns carry the bridge connectors as first-class geometry at every animation t, so a mid-animation column never reads as a free-standing slab. Heights were already value-proportional; the fix is proportion + fit, not a paint restyle. | B on A (plate fit) |
| M18 mixed units ($2.81B beside $805.5M) | Unit consistency (§2.4): builder normalises to one unit/scale; validator rejects mixed-unit displayed strings. (The lab's mixed valueTexts were authoring; the template half — no check existed — is what this fixes.) | A |

### 3.9 Fix counts

| Template | Own fixes | Inherited shared items |
| --- | --- | --- |
| MoneyFlow | 2 (proportional bands; — M3 is shared) | mechanism, reconciler |
| DualLineChart | 1 (flat-series obstacle rule; M5/M6 mechanism+solver) | mechanism, solver framework |
| TimelineChart | 1 (milestone inward anchoring) | clamp framework, plate fit |
| ShareDonut | 1 (grouped callout prop) | mechanism, reconciler, plate fit |
| UnitGrid | 2 (states prop; F-1 is shared) | envelope derivation, plate fit, mechanism |
| SlopeChart | 1 (coincident-group anchoring) | framework, face-safe placement, mechanism |
| TimeBreakdown | 1 (zero-segment marker) | contiguity paint, plate fit |
| WaterfallChart | 1 (column discipline) | plate fit, unit consistency, face-safe placement |

Family total: 8 templates, 17 accepted/partial findings mapped
(15 M + S1–S6 overlaps + F-1 + F-LAB_07 + F-2), 5 shared
mechanism/discipline items (§2.2–2.4), 8 successor-template
items, 0 findings left unmapped. Lab-only findings (M7,
LAB_03 trough label, M15 specifics, M18's authored strings)
carry no code fix and are listed so the re-screen does not
re-litigate them.

---

## 4. RE-SCREEN PLAN — lab-2

1. **Same film, fixed machinery.** A second lab film on the
   same packet skeleton: SAME narration text, SAME voice take
   (the sealed lab take and alignment are reused — narration is
   unchanged, so cues and timings are identical), SAME data and
   backings, SAME 10 shots. Only the machinery changes: Route-A
   shared changes + the eight successors under their new names.
   Any narration/data change voids the comparison and is out of
   scope.
2. **Gates at full strength, as before:** frozen-route
   validator (now with §2.3 checks), still_preflight on a clean
   tree, face layer (real PASS/FAIL with counts on LAB_01,
   LAB_07, LAB_09), check_render (now with §2.3.6 per-element
   proof), final_gates on the joined film. No synthetic flag,
   no omitted-gate list beyond the lab's standing one.
3. **Planted-defect fixtures BEFORE the film** (standing rule:
   every proven defect class becomes a standing test). The new
   checks must be shown to FAIL on: an element bound to the
   wrong cue (early beyond EARLY_TOL); a label trailing beyond
   LABEL_LAG; mixed-unit displayed strings; unreconciled
   displayed rounding; an unmarked zero segment; a milestone
   label outside the plate; a chart plate intersecting a
   recorded face box; a UnitGrid caption inside the old char
   envelope that the derived fit rejects (the F-1 specimen,
   verbatim). A check with no failing fixture does not count
   as a check.
4. **Cold review, same route:** stills pack + samples file,
   Gemini web standard mode, excerpt map — now carrying
   per-element cue windows — built from the sealed shotlist
   BEFORE any review is read; triage with the same
   frame-verification discipline and the same fixed-dimension
   scores (Thesis, Causality, Composition, Information, Pacing)
   so the two rounds are comparable.
5. **Pass bar:** ZERO accepted TEMPLATE-LEVEL findings in the
   lab-2 triage, face layer PASS on every face-carrying shot,
   check_render + final_gates PASS, and every §2.3 check
   exercised by its fixture. Lab-only findings may recur only
   where they are the deliberately-kept data choices (M7's
   series window) and are recorded as such in advance.
   Anything less returns the affected template to
   SCREENED-WITH-FINDINGS with the new findings on its record;
   there is no third verdict and no partial pass for the family
   as a whole — verdicts stay per-template.
6. **Recording:** lab-2 gets its own packet section + verdicts
   bound to the new kit commit and gate versions, exactly as
   lab-1 bound to a7026ee. A lab-2 pass screens the SUCCESSORS;
   it does not admit them (admission stays one at a time,
   D-2/D-4) and does not change the lab-1 verdicts, which stand
   as the record of the originals.

---

## 5. RISKS + RED-TEAM QUESTIONS

Risks the design carries knowingly:

- **Blast radius of Route A.** `chartWindow`, `pushChart`,
  `chartScaffold` and the placement solver are shared with
  templates in real-episode use. The byte-identical-goldens
  constraint (§1.4) is the containment; if it cannot be met for
  a given fix, that fix silently becomes a library change to
  shipped-episode machinery — the exact thing the freeze bars.
- **Synchrony ≠ correspondence.** The mechanism proves an
  element appears WITH its cue, not that the element IS what
  the cue talks about. M7 (narration describing a crossing the
  series never shows) passes every timing check in this design.
- **Plate fit vs text fit.** A plate shrunk to a sparse payload
  shrinks the space labels must fit into; plate fit (§2.4) and
  the F-1 derived envelope pull in opposite directions and can
  jointly make legal lab-1 shots unrepresentable.
- **Face data completeness.** Face-safe placement is only as
  good as the recorded face boxes. LAB_09 proved the design's
  own face census wrong once; an asset measured before a better
  detector existed carries stale boxes.
- **Reconciler side-effects.** Largest-remainder correction can
  make two different exact values display identically (58.63
  and 58.54 can both land on 58.6 at tenth precision after
  correction) — trading an arithmetic complaint for an
  equality the data does not support.

Questions a red-team should attack (the first three are the
ones this design most needs answered):

1. **Golden blast radius:** construct a payload for an in-use
   template (LineChart / AreaCompare / AnimatedLineChart) whose
   golden changes under the §2 mechanism or plate fit despite
   the byte-identical constraint — or prove the constraint
   forces the mechanism to be opt-in per element, and that an
   opt-in mechanism can be silently half-adopted inside one
   chart (some elements cue-bound, some not) while passing
   §2.3.1.
2. **Cue-binding integrity:** bind every element to a cue that
   satisfies every §2.3 timing check while the picture still
   contradicts the narration (wrong element on the right cue;
   right elements on swapped cues inside one multi-element
   cue). If the checks pass, the mechanism proves synchrony
   only — what machine evidence, if any, can bind an element
   to the WORDS of its cue the way word-sync binds statement
   tokens?
3. **The old names stay loaded:** after a successor is
   admitted, the original template remains in contracts,
   limits and goldens with lab-1 findings on its record. Show
   the concrete path by which a future episode still selects
   it (nothing in this design removes it), and whether D-3's
   answer actually closes that path or merely documents it.
4. **Tolerance stacking:** EARLY_TOL (0.25 s) + LABEL_LAG
   (0.35 s) + draw durations — construct a chart where every
   element is within tolerance yet the viewer's experience is
   the M2 defect again (labels perceptibly late on every
   element). Are the tolerances per-element or should they be
   budgeted per shot?
5. **Reconciler vs claim binding:** the displayed total is
   "claim-bound and never adjusted", but the reconciler
   derives it as round(exact total). Construct a chart whose
   sealed claim figure is NOT round(exact total) at display
   precision (a claim stated at coarser precision than the
   data) — which one wins, and which gate notices?
6. **Zero-marker gaming:** TimeBreakdown's absence marker is
   automatic from value == 0. A segment with value 0.4 at a
   scale where it paints < 1 px is visually identical to the
   M16 defect but carries no marker. Where is the threshold,
   and who owns it?
7. **Face-safe placement livelock:** a backing whose recorded
   faces cover every legal plate position makes layout throw
   forever; the design says "change the backing". Is there a
   recorded, bounded path from that throw to a design
   decision, or does the fix round rediscover LAB_07's
   preflight failure one stage earlier with no new options?
8. **F-1 derivation drift, second form:** the validator
   derives its envelope by executing the layout's fit — at
   WHICH resolution and font set? If the derivation runs at
   1080p but a shot renders at a segment scale where the fit
   differs, F-1 returns wearing a new coat. Pin the
   derivation's parameters to the render's, or show they
   cannot differ.
