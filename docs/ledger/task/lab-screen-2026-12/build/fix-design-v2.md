# Lab template-fix programme — DESIGN v2 (2026-12-03)

Status: DESIGN ONLY. No library code is changed by this
document. v2 amends `fix-design.md` (v1, e39b6bb) after the
شورا attack round; the full evidence and verdicts are in
`synthesis.md` (same folder). **Where v2 and v1 conflict, v2
governs. Everything in v1 that no attack touched stands as
designed.** Amendment IDs A1–A16 are the stable references;
each names the attack(s) it answers. The attack round is
complete — all voices, including Duck/Opus (final), are in.

---

## 0. CORRECTED INVENTORY — v1 §1 is replaced by this section

### 0.1 Two of the eight have shipped. The protected set is six names.

v1's premise "none of the eight has ever shipped in an
episode" is **false** (Hark, repo-verified):

- **MoneyFlow** is in **E8** (docs/ledger/task/e8-panic-1792/
  shotlist.json, shot **E8_12**; E8 has a sealed final_package
  stage) and in **E9** (×1).
- **SlopeChart** is in **E9** (×1; E9 published,
  DECISIONS.md:2673).

The protected in-use set for every golden-preservation proof
in this programme is therefore **six** names: LineChart,
BarChart, AreaCompare, AnimatedLineChart, **MoneyFlow,
SlopeChart**. Any proof set that omits the last two is void.

### 0.2 The true animation inventory — the disease, restated

v1 §1.2 claimed per-element timing does not exist. It does —
in the wrong layer, bound to the wrong thing (Hark,
repo-verified; Voice 3 converges):

- Layout/validator level: ONE window per chart.
  `chartWindow` (layout.mjs:462-476) checks a single
  reveal/out; `pushChart` (:590-601) emits one chart element
  with one `drawFrames` (:599); the validator's
  `check_chart_window` (validate_shotlist.py:816-838) checks
  only that window.
- Paint level: per-element timing ALREADY exists, derived
  from element INDEX inside the single window:
  `templates.tsx:865` `stag(i,n)` — MoneyFlow nodes (:885),
  WaterfallChart columns (:1022), ShareDonut segments
  (:1064), TimeBreakdown segments (:1075), TimelineChart
  (:1106, :1111); UnitGrid cells light sequentially (:1086);
  SlopeChart dots switch per index (:1040-1041); DualLineChart
  points switch per index (:1003). The same `stag` drives
  in-use AreaCompare (:1054) and BarChart (:896).
- Labels share ONE global fade, `fade=(u-0.55)/0.45`
  (templates.tsx:863, applied :1128). **That line is the
  M2/M5 mechanism**: labels are invisible until 55% of the
  window regardless of narration.
- TimeBreakdown's M17 root is the same layer: each rect
  scales from its own left edge
  (transformOrigin:'left', :1075), so the row fragments.
- Chart title and caption already carry their own textWindows
  (layout.mjs:528, :546) — the text-prop pattern the mechanism
  extends.

**The disease, correctly stated:** paint stagger is
index-derived and **not bound to cues**; labels ride one
global fade; nothing binds any element to the words that
introduce it. The fix is a binding + discipline change, not
the invention of per-element timing.

### 0.3 Legal basis — Route A required a new exception; the owner has granted it

- The freeze (FROZEN_FORMAT_V1.md:2839-2840; DECISIONS:2632)
  allows library change only for a viewer-visible escape in a
  shipped episode. The existing C35 exception (DECISIONS:2631)
  covers three tool files and states template bytes — `src/`,
  contracts, goldens — are NOT excepted. Route A (chartWindow,
  pushChart, chartScaffold, the solver, the paint verb table,
  the validator) is a change to frozen template bytes, and
  rule 2767 creates no exception to the freeze or to rule (1).
  **v1 presented Route A as already legal. It was not.**
- **OWNER EXCEPTION (granted 2026-12-03 18:14 EST):** the
  owner granted a new C35 freeze exception for Route A —
  «استثنا را می‌دهم؛ اصلاح مشترک انجام شود». Scope: the
  shared-machinery changes specified in THIS design, in
  exactly these files: `src/layout.mjs`, `src/chart.mjs`,
  `src/templates.tsx`, `tools/validate_shotlist.py`,
  `tools/check_render.py`, `tools/build_manifest.mjs`,
  `tools/still_preflight.py`. Any further file requires its
  own amendment to the exception. The DECISIONS.md entry
  recording this exception is written **as part of the build
  landing**, before or with the first Route A commit — the
  build may not land on the exception's oral grant alone.
- Precedent, corrected (Voice 3): v1 §1.3's precedent (5) was
  wrong. AnimatedLineChart's re-landing DID change its own
  builder code (the A3 inset, the friction-258 band_none fix)
  and regenerated both goldens — a same-name code+golden
  change to an in-use template, landed as a recorded
  admission. The freeze's bar is on UNRECORDED in-place
  change; recorded admissions and recorded exceptions are the
  two lawful doors, and this programme now uses both, named
  per item in §3.
- Route B (successor templates, new names, one admission at a
  time) stands as v1 §1.4 described, for every fix that
  changes a template's own geometry, paint or state model.

### 0.4 Corrected finding counts

The mapped set is **26 distinct accepted/partial items**, not
17 (Hark, C4): the samples triage's 15 ACCEPTED + 2 PARTIAL
(M16, X1), S1–S6, and F-1 + F-LAB_07 + F-2, with the overlaps
the triage itself records. v1's per-template header counts
disagreed with its own §3.9 for all eight templates; §3 of
this document is the reconciled table and the only count
authority. Two v1 dispositions are reversed: TimeBreakdown's
S4 slab half is back in the fix set, and S6 is a gated fix,
not a checklist line. One v1 fix is deleted: WaterfallChart's
mid-animation bridge connectors (no finding behind it).

### 0.5 The golden evidence standard

- DECISIONS (ii) requires goldens "**re-proven**".
  Byte-identity is THIS programme's own stricter bar, adopted
  deliberately and labelled as such — it is not quoted from
  DECISIONS (Voice 3).
- Byte-identity is **not measurable on golden_diff**: a
  zero-code re-render already drifts (measured: G-LineChart
  0.033%, G-DualLineChart 0.272%). Identity is therefore
  checked on **manifest JSON** (the layout's emitted geometry
  + timing records), which is deterministic.
- Single-frame goldens are **blind** to timing (Hark Q1:
  goldens.json env frame:150; every chart reveal ends by
  2.4 s). The Route A proof set is therefore: (a) goldens
  re-rendered at **three frames inside the reveal** (start,
  mid, end) for every chart golden, old and new; (b)
  **frame-by-frame re-renders of the sealed shipped chart
  shots** — E8_12, E9's MoneyFlow and SlopeChart shots, and
  the E10/E11 chart shots — compared against their sealed
  renders; (c) manifest-JSON identity for every payload that
  does not opt into the mechanism. A Route A change that
  cannot produce (a)+(b)+(c) clean does not land.
- **Adversarial golden payloads (Opus, ND-22):** for every
  piece of data-branching machinery the programme touches —
  the residual rule (A4), clamps, label de-collision, the
  unit rule — the golden set must include payloads that
  **fire those branches**. A proof set in which a branch
  never executes proves nothing about it.
- **Cue-span manifest pinned (Opus, ND-26):** mechanism
  goldens depend on narration timing; each mechanism golden's
  record pins the **cue-span manifest** (cue ids, spans,
  anchor onsets) it was rendered against. A golden whose
  manifest does not match the sealed alignment is not a
  proof of anything and fails the set.

---

## 1. THE MECHANISM AS AMENDED (v1 §2, amended)

### A1 — Correspondence: anchor-word binding + closed-world roles
*(answers Q2 — unanimous; Q1's furniture half; Hark's remedy)*

- Every payload element declares, beside its cue binding
  (v1 §2.1, kept), an **anchor**: a verbatim word span inside
  its cue's sealed transcript. The validator checks the
  anchor is a subsequence of the locked narration, using the
  existing KineticStatement / word-sync machinery — the same
  evidence class that binds statement text today.
- The anchor's numeric token, when the element carries a
  value, must normalize via `tools/number_normalizer.py` (the
  expand-atom family) to the element's value; otherwise the
  anchor must share **≥ 2 content words** with the element's
  label (the absolute threshold, DECISIONS.md:2589). An
  element whose anchor fails either test is a builder error.
- The element's start binds to its **anchor word's ASR
  onset** (from the sealed alignment), not the cue onset.
- check_render gains the **magnitude probe**: the revealed
  element's painted extent at its final frame, converted
  through the chart's axis scale, must equal the anchor's
  value within display precision. The swapped-bindings
  constructions (profit↔costs, branches↔shareholders) fail
  the token test before render and the probe after it.
- **Closed-world role inventory** (kills the furniture
  bypass): a template's contract lists its furniture as an
  ENUMERATED CLOSED LIST (plate, axes, axis labels, title,
  legend frame — data-free by construction). **Any emitted
  element not on that list IS payload** and needs a cue +
  anchor. Declaring a data-bearing element (a total, a
  series, a connector set) as furniture is unrepresentable:
  the validator cross-checks the contract's inventory against
  the elements the layout actually emits for every golden
  prop of the template, and an undeclared emitted element
  fails the build. Completeness is machine-gated, not
  author-declared. The test is applied from the builder side
  too (Opus): **an element is payload iff it consumes a
  payload field** — a chrome/furniture declaration on an
  element that reads payload data fails at layout, whichever
  side mislabels it.
- **Exclusivity (Opus, ND-21):** an anchor span may key
  exactly ONE element across the whole shotlist. The
  validator fails the build if a cue's words match another
  element's anchor bound elsewhere — the swapped-bindings
  construction then fails even when each element, read alone,
  looks correctly keyed.
- **Direction/sign check (Opus, ND-23):** where the anchor's
  narration carries a direction word (rose / fell / grew /
  shrank and their locked-narration equivalents), the
  element's payload delta must agree in sign. A partial
  correspondence proof beyond lexical identity — cheap, and
  it catches the inverted-series construction the token test
  alone can miss.
- **Deictic narration is unanchorable (Opus, ND-27):** a cue
  whose reference is deictic ("and this one…", "the other
  one") carries no anchorable span and is **rejected at text
  stage** for mechanism shots. This is an authoring cost,
  recorded here as decided on purpose: narration for chart
  shots must name what it shows.
- Honesty limit (Hark): the anchor proves the right element
  on the right words. M7-type correspondence (the words
  describe an event the series window does not contain)
  remains a review matter — now findable, because the anchor
  states the claim the element makes.

### A2 — Tolerances bound to the anchor word; draw capped; the 0.55 fade retired for successors
*(answers Q4 — unanimous; Hark's form adopted)*

- Label fully present ≤ **anchor ASR onset + the word-sync
  late tolerance** (the existing tolerance the word-sync
  machinery already uses — no new stacked allowances).
- Element start ∈ [anchor onset − EARLY_TOL, anchor onset +
  late tolerance]; element **draw duration ≤ DRAW_CAP** (a
  named constant, §A15 sequencing). An element may no longer
  start at its cue's end, and no draw may outrun its anchor's
  narration beat.
- The shared paint fade `fade=(u-0.55)/0.45` is **retired
  for successor templates**: on successors, labels are
  children of their element with anchor-bound windows
  (v1 §2.2's label discipline, re-anchored from element end
  to anchor onset). On old names the fade is untouched
  (golden proof, §0.5).
- Backstop: a per-shot lateness budget — Σ over elements of
  max(0, label-complete − anchor-end) ≤ SHOT_LATENESS_BUDGET —
  catches accumulation the per-element gate cannot see. The
  per-element anchor gate is primary; the budget alone would
  still allow one badly late element (Hark).
- **Displaced labels (Opus, ND-24):** a label that cannot sit
  at its element (de-collision displacement) must carry a
  **leader line or a colour match** to its element, and
  check_render verifies the association is present and
  unambiguous (no second element within the leader's target
  tolerance). A displaced label with no verifiable
  association fails the render check — displacement may not
  silently sever a label from its data.

### A8 — The rendered proof: one frame-aware rule, region-level
*(answers ND-1 — Xingchi + Notion + Hark convergence; ND-16 — Voice 3; Q6's mirror)*

v1 §2.3.6 and §2.5 contradicted each other and were
unsatisfiable at a legal start. Both are replaced by ONE
rule:

- Pre-sample = the last frame strictly before the element's
  start, at or after the shot's first frame. Post-sample =
  the first frame at or after the element's end (labels
  included). A legal start can no longer make the proof
  interval empty: EARLY_TOL is defined in frames, and a start
  at onset − EARLY_TOL always leaves its own onset frame as
  the pre-sample boundary case the rule names.
- **Shot-boundary case:** an element starting at the shot's
  first frame has no in-shot pre-frame; its pre-state is
  discharged by the manifest record (the element is absent
  from the emitted manifest before its window) and the
  outcome is recorded as PROOF-BY-RECORD, never silently as a
  frame proof. This is the only record-discharged case.
- **Region-level, not pixel-attribution:** the proof
  compares the element's REGISTERED BBOX region before/after
  (must move from not-final to final). Elements whose regions
  are not separable from their neighbours — stacked segments,
  coincident label groups, brackets — are proven as their
  **minimal separable group** (the stacked row as one unit,
  the coincident group as one unit) plus the geometry record.
  Registration gives bounds, not pixel ownership; the proof
  claims only what bounds can show (Voice 3 N4).
- No-delta elements: where an element's final state is
  pixel-identical to its pre-state by construction, the A5
  marker creates the delta; anything still delta-free
  discharges via the geometry record, named in the outcomes.
  check_render must never demand a delta the design makes
  impossible, nor reward manufactured motion (Gemini).

### A9 — Stacked-row growth: the sweep model
*(answers ND-2 — Notion; M17)*

v1 §2.2/§3.7's "each segment grows from zero at its final
stack position" contradicts the connected-row invariant.
Replaced: a stacked row's painted extent animates as **one
connected interval** sweeping left→right; segment boundaries
materialize when the sweep crosses them; the sweep may not
cross segment *i*'s right boundary outside segment *i*'s
anchor window, and segment *i*'s label is a child of its
boundary crossing. Adjacency holds at every *t* by
construction. This is successor paint (the M17 root is
TimeBreakdown's own paint case, templates.tsx:1075 — see
§3); the shared verb table carries the sweep as the one
stack verb.

### A12 — Progression proof, minimum reveal, tail bound
*(answers ND-4 — ChatGPT/Gemini; ND-5 — Gemini; ND-6 — Qwen)*

- check_render samples **≥ 1 intermediate frame** per element
  window: the element must be in a strict intermediate state
  there (neither absent nor final). An element that dumps its
  full state in the first 0.1 s of a long window fails. One of
  the samples is taken **at anchor onset + δ** (the label
  legibility instant, Opus) — not only before/after the window.
- **MIN_REVEAL_S**: minimum draw duration per element.
  Successive element starts closer than MIN_REVEAL_S are
  legal only when the elements share one cue — they are then
  one proof group (A8). No staccato sequences. An
  **elements-per-cue cap** bounds how many elements one cue
  may carry as a group (Opus); the cap is a named constant
  under A15's sequencing.
- **Tail bound (TAIL_MAX_S):** after the last chart element
  completes, any remaining narration span longer than
  TAIL_MAX_S with no visual beat (an element of ANY prop in
  the shot) fails at validation. The wipe-and-freeze defect
  may not reappear at the tail; the shot must carry a later
  beat or be re-cut.
- **Freeze bound (FREEZE_MAX_S; Opus, ND-28):** the tail
  bound generalizes — at ANY point in the shot, while
  narration words are being spoken, an interval longer than
  FREEZE_MAX_S with no element transition (in any prop)
  fails at validation. A chart may not finish early and sit
  frozen through the middle of its own narration either.

### Composed entrance — resolved (Voice 3 N3; carried in A15)

The 0.3 s composed-entrance allowance
(drawFrom = min(rs, 0.15)) governs furniture and
non-mechanism templates exactly as today. Successor
templates' payload elements are exempt — they enter on their
anchors. The exemption is successor-scoped: **the cost to
in-use templates is zero**, and their entrance behaviour is
inside the §0.5 proof set.

---

## 2. COMPANION DISCIPLINES AS AMENDED (v1 §2.4, amended)

### A4 — Display strings: largest-remainder is DROPPED; the claim's precision wins; residual is shown
*(answers Q5 — incl. Hark's unbuildability proof; ND-7 — Fable)*

- **Largest-remainder correction is dropped.** It cannot be
  built: printing 58.54 as "$58.6M" violates the frozen
  value↔valueText binding (measured:
  valueTextConsistent(58.54, "$58.6M") = false,
  layout.mjs:453 / format.mjs:73). No component is ever
  adjusted by any reconciler, anywhere in this programme.
- **Ruling — who wins, stated explicitly** (Voice 3: today
  the reconciler wins by rejecting disagreeing author
  valueText; the design must name its winner): **display
  precision is the CLAIM's precision.** Components are shown
  at that precision, each rounded independently from its
  exact value through the existing value↔valueText binding.
  The displayed total is the claim figure where a claim
  binding exists; where none exists (the eight today carry
  no claim-id binding — only AnimatedLineChart does,
  validate_shotlist.py:2585), the chart's declared total is
  the precision authority and is treated as the claim for
  this rule.
- **Residual:** residual = displayed total − Σ displayed
  components. If residual ≠ 0, the residual is **SHOWN** on
  screen as a declared residual element (bound to the
  total's anchor, entering with it) — never redistributed
  into components. A chart whose residual cannot be shown
  (no plate room, per the fit rules) fails at layout. The
  M3 specimen (58.6 + 58.5 + 65.1 displayed beside 182.3)
  becomes: components at claim precision, total 182.3, and
  the −0.1 residual visible — arithmetic the viewer can
  check, with no fictional component.
- **Unit rule — precision or split (Opus, ND-29):** a
  mixed-unit payload must either render at a common precision
  that stays readable at output size (the same fit machinery
  as A7 judges readability), or the chart **splits** — the
  author may divide it into two shots rather than print
  unreadable precision. What it may not do is mix units at
  whatever precision each value happens to carry (the M18
  class). The choice is the author's; the constraint is the
  gate's.

### A5 — Pixel floor for segments: layout owns it, measured at 540p
*(answers Q6 — Hark's pin + Voice 3's refinement)*

- Owner: **layout**. Evaluated at the **lowest render
  resolution (540p)**, where painted widths are smallest.
- value == 0 → the **absence marker** (v1 §3.7's M16 fix,
  kept: fixed minimum-width outline stub + true valueText at
  the stack position).
- 0 < painted width < MIN_PAINT_PX → **LimitError** — the
  segment is too small to draw honestly. Precedent already
  in the library: ShareDonut throws "segment too small to
  draw"; the TimeBreakdown successor gains the equivalent
  (the old name lacks it entirely — the only width constant
  today is 0.01 px clearance dust, layout.mjs:933).
- Painted width ≥ MIN_PAINT_PX but small enough to read as
  absence → the marker treatment (outline + valueText) that
  does not falsify scale: the stub is a marker, not data, and
  never enters scale computations.
- The specimen that proved the hole (0.4 in 1,000, valueText
  "0", ~0.56 px) is a planted fixture in lab-2 (A14).
  MIN_PAINT_PX lands per A15's sequencing.

### A6 — Faces: enumeration BEFORE layout, judged over the drift path, bounded disposition
*(answers Q7 — Hark's three forms; ND-12; ND-20 — ChatGPT)*

- **Stage order changes:** face enumeration becomes a
  **pre-layout stage**. (Today it runs inside still_preflight
  AFTER layout, still_preflight.py:44-56 — v1's build-time
  consumption had no producer.) The stage emits, per backing
  asset, face boxes bound to the **asset sha256 + detector
  version**; a provenance mismatch = no measurement = the
  validator refuses a chart-over-photo shot, as v1 specified.
  Stated in so many words (Opus): **a photo plate with NO
  face record fails closed** — absence of a record is a
  refusal, never a pass (the standing absence-is-never-a-pass
  rule, applied to faces).
- **Legality is judged against the UNION of face boxes along
  the camera-drift path** — chart backings carry camera drift
  (chartScaffold's cameraFor(shot)), and LAB_07's violations
  fell at frames 0, 44, 96, 590. One static box proves
  nothing about a moving plate.
- **Bounded attempts + recorded disposition:** the scaffold
  tries its candidate zones once each in score order; every
  attempt is recorded. Exhaustion produces a recorded
  **NO_LEGAL_PLACEMENT** verdict in the packet, which routes
  to exactly one of: (i) another pool asset, (ii) a
  non-chart template for the shot, (iii) a registered
  episode-scoped exception. One of the three must be recorded
  before the shot proceeds. (Contracts require a backdrop for
  every chart template, so "over matte" is not a fourth
  route.) Silent retry is unrepresentable: attempts are
  counted against the recorded face-box set + config hash.
- This disposition is the **one legal backing change** in
  lab-2 (resolves the §4.1/§4.5 conflict, ND-12): "same
  backings" holds except where a NO_LEGAL_PLACEMENT verdict
  is recorded, and the substitution is then a
  machinery-forced change, recorded as such in advance of the
  render.

### A7 — The F-1 envelope: derived PER SHOT, at BOTH resolutions, hash-bound
*(answers Q8 — Hark's pin; ND-19 — Fable/ChatGPT; implements C3's family scope)*

- There is no per-template derived envelope in limits (v1
  §3.5's form is withdrawn): fit is per-shot (the credit
  renders from props.source and caps the width) and
  resolution-dependent (22 px label floor vs scaled geometry
  — S14 passed at 1080p, threw at 540p;
  still_preflight.py:711-713).
- Derivation: the validator invokes `build_manifest.mjs`
  **twice per shot** — at 1920×1080 and at 960×540 — with the
  shot's real props.source. A text field is legal only if it
  fits at **both**. The fit routine executed is the layout's
  own (one code path, v1's decision, kept).
- The derivation tuple — {both resolutions, font-metrics
  hash, layout version (kit commit)} — is bound into the
  preflight receipt; the render step fails closed on any
  mismatch with the receipt.
- **Independent detector retained:** collapsing validator and
  layout onto one fit path removes the disagreement that
  caught fit bugs (ND-19), so check_render additionally
  measures **rendered text bounds on pixels** for
  caption-class fields. The single path computes; the pixels
  verify.
- Scope: this protects every template that shares the
  caption path — including **AreaCompare** (in use) — because
  it adds refusals, not geometry changes (see §3's split).

### A11 — Near-equal distinguishability gate, all encodings
*(answers ND-18 — Fable/Gemini/ChatGPT/Qwen)*

For any pair of marks a shot's narration compares: if their
relative value difference is < 10%, then either (a) their
rendered extent difference is ≥ DISTINGUISH_MIN_PX at output
resolution, or (b) the comparison is carried by direct value
labels at both marks (the encoding is not asked to carry what
it cannot). Otherwise layout fails with a named error
directing the author to a different encoding or a number
treatment. Checked at layout and re-checked on rendered
frames in check_render. This extends the standing owner rule
(bar charts banned under ~10% difference) from one encoding
to all of them, and it is a refusal — it changes no legal
output.

### A13 — Plate fit + occupancy: successor names only; sparse exempt
*(answers ND-8 — Fable; Voice 3's occupancy ruling; S1/S5/M12 scope)*

- Plate fit (v1 §2.4) and the occupancy floor apply **only
  to successor template names** — opt-in BY NAME, never
  through the shared scaffold at large. Applied
  scaffold-wide, the occupancy gate throws on existing
  low-variance LineChart/AreaCompare payloads; that is
  exactly the blast radius Q1 was about.
- Consequence, stated plainly (Voice 3 N1): **the originals'
  S1, S5 and M12 are NOT fixed.** They are fixed only on the
  successors. §3 says so per template.
- On successors, a declared sparse payload (≤ 2 marks,
  machine-counted — the count is verified, the declaration
  alone does not exempt) is exempt from PLATE_MIN_OCCUPANCY;
  the plate still hugs the payload extent.

### A16 — Gate precedence: face-safety > legibility > occupancy
*(answers ND-25 — Opus)*

When gates conflict over the same plate, they resolve in a
fixed order, recorded here so no conflict is settled by
whichever gate happens to run first: **(1) face-safety**
(A6 — a plate may never cover a face), **(2) legibility**
(A7 fit + A5 floor — text and segments must be readable and
honestly sized), **(3) occupancy / plate economy** (A13 —
the plate hugs the payload). A lower gate yields to a higher
one, and the yielding is recorded in the layout record (which
gate yielded, to which) — a silent win is a defect in the
machinery, not a resolution.

---

## 3. PER-TEMPLATE DISPOSITIONS — the reconciled table (replaces v1 §3)

**The split rule (Voice 3 N1, applied throughout):** Route A
may add **refusals and validator gates that bind every name**
(they change no legal output) and may change shared code
where the §0.5 proof shows zero change for non-mechanism
payloads. **Anything that changes a name's own geometry,
paint or timing lands only on its successor.** Where a
finding is fixed only on a successor, this table says so in
words — no finding is silently half-fixed.

| Template | Finding | Fixed where |
| --- | --- | --- |
| MoneyFlow *(shipped E8/E9)* | M1 window-locked nodes; M2 label fade | Successor only (mechanism A1/A2). Old name untouched; its shipped shots are in the §0.5 proof set |
| | M3 totals vs claim | **Every name, at validation** (A4 — a refusal rule; components never adjusted) |
| | M4 equal band heights | Successor only (geometry) |
| DualLineChart | M5 fade + silent flat series | Successor only (mechanism) |
| | M6 crossing solver | **Successor only** — the solver lives INSIDE buildDualLineChart (layout 1231–1560); any fix is in-place on the old name and is therefore Route B by construction (Hark + Voice 3, convergent) |
| | S6 evidence under plate | **Every name, at validation** (A10 gate below) |
| | M7 window vs event | Lab-only (closed list, A14); anchor discipline (A1) makes it reviewable |
| TimelineChart | S1 slab / plate | Successor only (plate fit is successor-scoped, A13) |
| | M8 clamped spans | Successor only (its own clamp geometry) |
| ShareDonut | M9 segments before total | Successor only (mechanism) |
| | M10 punchline has no callout | Successor, **mandatory-by-condition** (A10) |
| | S5 plate over ink | Successor only (A13) |
| UnitGrid | F-1 envelope | **Every name, at validation** (A7 — refusal; protects AreaCompare too) |
| | M12 plate | Successor only (A13) |
| | M13 one highlight | Successor, **mandatory-by-condition** (A10) |
| SlopeChart *(shipped E9)* | F-LAB_07 / S2 faces | **Every name, at build** (A6 pre-layout face stage — a refusal stage, no geometry change) |
| | M14 coincident anchoring | Successor only (its own paint case) |
| | M15 specifics | Lab-only (closed list, A14) |
| TimeBreakdown | M16 zero segment | **Refusal every name** (A5 LimitError); marker paint on successor only |
| | M17 fragmented row | Successor only (A9 sweep; root is its own paint case) |
| | S4 slab reading | Successor only (plate fit, A13) — **restored to the fix set** (v1 dropped it quietly) |
| | S5 plate over ink | Successor only (A13) |
| WaterfallChart | F-2 / S3 faces | **Every name, at build** (A6) |
| | S4 column discipline | Successor only |
| | M18 unit mixing | **Every name, at validation** (unit-consistency refusal; authored strings in the lab specimen are lab-only, closed list) |
| | ~~mid-animation connectors~~ | **DELETED from the programme** — no finding behind it (Hark C4) |

### A3 — Superseded disposition: copy the E13+ BarChart ban
*(answers Q3 — unanimous; closes decision D-3)*

When a successor is admitted, its admission record names
{successor, original, from-episode N}. The validator then
**refuses the original's name for any shotlist whose episode
number ≥ N** — the exact mechanism of the existing E13+
BarChart ban (validate_shotlist.py:1761-1782), scoped by
episode number. Sealed packets below N replay untouched; the
original's code and goldens stay in the tree for replay.
"Documented as superseded" is not a state this programme
recognizes: a name is selectable or it is refused, in code.

### A10 — Route classification with proof obligations; mandatory-by-condition props; the S6 gate
*(answers ND-3 — Grok; ND-9/ND-13 — Hark; C4 corrections)*

- Every §3 row carries its route. A successor fix that
  depends on shared machinery lands **only after** that Route
  A change has landed WITH its §0.5 proof (multi-frame
  goldens + shipped-shot re-renders + manifest-JSON
  identity). "B on A" without the A proof does not land —
  Grok's tension is resolved by making the dependency
  explicit and ordered, not by relabelling.
- **M13 / M10 are mandatory-by-condition on the successors:**
  when the shot's cue set contains a second highlight beat
  (UnitGrid successor) or a punchline cue naming a segment
  group (ShareDonut successor), the validator REQUIRES the
  `states` / `callout` prop. Single-beat authoring stays
  legal exactly where the narration carries no such beat.
  Optional-forever is rejected: a fix the author can omit is
  the defect, representable.
- **S6 gate:** the validator refuses a chart backing whose
  pool record shows numeric content inside the plate's data
  area unless the plate treatment covers that area —
  measured from the pool record's ink data, not a checklist
  line. (v1 left S6 to a Gate 4 checklist; a finding with no
  gate is not fixed.)

---

## 4. A15 — SEQUENCING: constants, the limits boundary, and lab-2
*(answers ND-14 — Voice 3 N2, the sequencing blocker; ND-15 — N3)*

limits.json is hash-gated; gated spec values change only at
episode boundaries (DECISIONS:2632). EARLY_TOL, LABEL_LAG's
successor values, DRAW_CAP, SHOT_LATENESS_BUDGET,
PLATE_MIN_OCCUPANCY, MIN_PAINT_PX, the marker threshold,
MIN_REVEAL_S, TAIL_MAX_S, FREEZE_MAX_S, the elements-per-cue
cap and DISTINGUISH_MIN_PX are all such
values, and "Route A, then lab-2" contains no episode
boundary. The chosen sequence, stated explicitly:

1. **Build step (under the owner exception):** the constants
   ship as **named code constants in the changed src files**,
   single-sourced beside the existing word-sync tolerances —
   the same non-gated placement the library already uses for
   values of this kind. No existing gated value changes.
2. **Lab-2 runs here** (it binds the kit commit, not limits
   receipts) and proves the mechanism with those constants.
3. **At the E14 episode boundary:** the constants are
   promoted into limits.json as gated values, in one
   recorded change, and the code constants become references
   to them.
4. **No episode may use a successor template before step 3
   lands.** The lab may; episodes may not. This ordering is
   part of the design, not an implementation detail.

---

## 5. THE RE-SCREEN AS AMENDED (v1 §4, amended)

### A14 — Lab-2 integrity: full fixture coverage + off-specimen fixtures + classifications fixed in advance
*(answers ND-11 — Hark; ND-17 — Voice 3; ND-12)*

- **Fixture coverage is complete or the check does not
  exist.** The lab-2 fixture list covers EVERY check this
  design claims: §2.3.1–2.3.6 as amended (A1 anchor failures —
  swapped values, wrong-span anchors, furniture-declared
  totals; A2 late labels; A8 boundary starts), the occupancy
  gate (sparse + dense), the missing-face refusal (a backing
  with no face record), A5 (sub-pixel segment), A7 (a caption
  fitting at 1080p and failing at 540p), A11 (near-equal
  pair), A12 (dump + tail-freeze specimens). v1 §4.3 covered
  none of §2.3.1/2.3.2/2.3.5/2.3.6, occupancy, or the face
  refusal while §4.5 required every §2.3 check exercised —
  that gap is closed by construction here.
- **Off-specimen fixtures per mechanism:** lab-2 reuses
  lab-1's narration and data for the COMPARISON film, but
  every mechanism additionally faces fixtures built on data
  lab-1 never contained (a 0.4-type segment in a new total, a
  moving-face backing, swapped anchors on new sentences, a
  dual-resolution caption). A fix tuned to the lab-1 specimen
  cannot pass lab-2.
- **Lab-only classifications are fixed IN ADVANCE by finding
  ID** in the lab-2 record — the closed list is M7, M15
  specifics, M18's authored strings — written before the
  film is built. The triager who sets the pass bar may not
  also assign lab-only status after seeing the film.
- Backings: same as lab-1 **except** a recorded A6
  NO_LEGAL_PLACEMENT disposition (the §4.1/§4.5 resolution).
- The pass bar is otherwise v1 §4.5's, with "every §2.3
  check" now meaning the amended checks, each with its
  fixture named.

---

## 6. DECISIONS

- **D-3 (old-name disposition): CLOSED by A3** — the E13+
  BarChart-ban pattern, enforced in the validator.
- **Route A legality: CLOSED by the owner** — exception
  granted 2026-12-03 (§0.3); the DECISIONS.md entry lands
  with the build.
- **D-1 (successor naming), D-2 (demand-pull vs batch),
  D-4 (sample cadence): still open**, coordinator decisions,
  unchanged from v1 §6. Nothing in the attack round bore on
  them.
- **Outstanding voice:** none. The attack round is complete
  (Duck/Opus reported last, 2026-12-03 18:20 EST; its
  contributions are A1/A2/A4/A12 extensions, §0.5 additions,
  and A16).

## Amendment index

| ID | Amendment | Answers |
| --- | --- | --- |
| A1 | Anchor-word correspondence binding (token/lexeme tests, exclusivity, direction/sign, builder-side payload test); magnitude probe; closed-world role inventory; deictic cues rejected at text stage | Q2, Q1 (furniture), ND-21, ND-23, ND-27 |
| A2 | Anchor-bound tolerances; draw cap; 0.55 fade retired for successors; per-shot budget backstop; displaced-label association verified | Q4, ND-24 |
| A3 | Superseded names refused by episode number (BarChart-ban pattern) | Q3; closes D-3 |
| A4 | Largest-remainder dropped; claim's precision wins; residual shown, never redistributed; unit precision-or-split rule | Q5, ND-7, ND-29 |
| A5 | Pixel floor owned by layout at 540p; ==0 marker; sub-minimum LimitError | Q6 |
| A6 | Pre-layout face stage; union over drift path; bounded attempts + recorded NO_LEGAL_PLACEMENT; no record = refusal | Q7, ND-12, ND-20 |
| A7 | Per-shot dual-resolution envelope derivation, hash-bound; pixel text-bounds check retained | Q8, ND-19 |
| A8 | One frame-aware sampling rule; shot-boundary PROOF-BY-RECORD; region/group-level proof | ND-1, ND-16 |
| A9 | Stacked-row sweep growth (adjacency at every frame) | ND-2 |
| A10 | Per-item route + proof obligations; M13/M10 mandatory-by-condition; S6 gated | ND-3, ND-9, ND-13 |
| A11 | Near-equal distinguishability gate, all encodings | ND-18 |
| A12 | Progression proof (incl. anchor+δ sample); MIN_REVEAL_S; elements-per-cue cap; tail-freeze + mid-shot freeze bounds | ND-4, ND-5, ND-6, ND-28 |
| A13 | Plate fit + occupancy successor-names only; sparse exemption | ND-8 |
| A14 | Lab-2: full fixture coverage; off-specimen fixtures; lab-only fixed in advance by ID | ND-11, ND-17 |
| A15 | Sequencing: code constants under the exception → lab-2 → limits promotion at E14 boundary; composed-entrance exemption successor-scoped | ND-14, ND-15 |
| A16 | Gate precedence: face-safety > legibility > occupancy, yielding recorded | ND-25 |
| (§0.5) | Proof set: multi-frame goldens, shipped-shot re-renders, manifest-JSON identity, adversarial branch-firing payloads, pinned cue-span manifests | Q1, ND-22, ND-26 |
