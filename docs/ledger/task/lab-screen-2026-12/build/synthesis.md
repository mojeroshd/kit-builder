# Lab template-fix design — شورا synthesis of the attack round (2026-12-03, final)

Design under attack: `fix-design.md` (v1), committed e39b6bb on
`lab/screen-2026-12`. Evidence pack: `fix-attack-pack.zip`.
Attack replies saved verbatim in `runtime/lab-fix-2026-12/
attack-*.md`. This synthesis supersedes the interim synthesis
written before the repo-connected forwards arrived; where the
forwards conflict with the summary-route voices on repo facts,
**the repo forwards win**; where they converge, the convergence
is noted.

## Voices and evidence tiers — read this before the verdicts

| Tier | Voice | File | Route |
| --- | --- | --- | --- |
| **1 — repo-connected, strongest** | Hark (text forward + full red-team PDF) | attack-hark.md, attack-hark-full.pdf | Checked the design against the actual repos (kit `main` @ 6e274e99, lab @ e39b6bbc); pack files verified byte-identical to repo copies; constructions measured with the repo's own tools (measureText, valueTextConsistent) |
| 1 — repo-standard against the pack | Xingchi (GPT-6.1 Sol via Codex) | attack-xingchi.md | Read the actual design text (§1.3–1.4, §2, §5) from the worktree |
| 1 — repo-standard against the pack | Grok | attack-grok.md | Owner-run; pack hashes verified; claims sourced to the pack's commit extracts (no full local repo) |
| 2 — pack-verified, no repo | Notion | attack-notion.md | Pack hashes verified; **no repo checkout** — its C-verdicts are NOT VERIFIED (an evidence limit, not a refutation); its design-logic constructions stand |
| 2 — pack-verified, no repo | Voice 3 (owner-forwarded, Windows) | attack-voice3.md | Pack hash-verified, no repo access; UNVERIFIED marks honest; its new defects are design-logic findings and stand on their own |
| 3 — summary only | Fable 5.2 | attack-fable.md | Self-contained summary prompt; no pack, no repo |
| 3 — summary only | Gemini (Neon) | attack-gemini.md | Same |
| 3 — summary only | ChatGPT | attack-chatgpt.md | Same |
| 3 — summary only | Qwen (3.7-Plus) | attack-qwen.md | Same |
| 3 — summary only | Duck / Opus 5.5 | attack-opus.md | Duck.ai chat; summary route; reported LAST (2026-12-03 18:20 EST) — the round is now COMPLETE, no voices outstanding |

**The attack round is complete.** Every roster voice has
reported, including Duck/Opus (see the Opus addendum below).
Fable/Astra count as one
voice family (standing correlation finding); Astra was not
separately polled.

**Owner decision recorded during the round (2026-12-03 18:14
EST):** the owner GRANTED the new C35 freeze exception Route A
requires («استثنا را می‌دهم؛ اصلاح مشترک انجام شود»). See v2
§0.3. The round's overall verdict is Hark's: **ADOPT WITH
AMENDMENTS.**

## Step 1 — the C-claims (verification before attack)

### C1 — the inventory ruling's quotes and the conclusion drawn from them: **REFUTED (conclusion); quotes verbatim**

- Hark: quotes (i)–(iv) are verbatim, but the design's premise
  under (iii) — "none of the eight has ever shipped in an
  episode" — is **false**: **MoneyFlow is in E8** (shotlist
  shot E8_12; E8 has a sealed final_package stage) and
  **MoneyFlow ×1 + SlopeChart ×1 are in E9** (published,
  DECISIONS.md:2673). Both are shipped templates, absent from
  v1 §1.4's protected list. And (iv)'s force is understated:
  `src/` (layout.mjs, chart.mjs, templates.tsx) is excluded
  from the only C35 exception, so **Route A had no legal
  basis** in v1 — it needed a new owner exception. *(Granted
  2026-12-03 18:14 EST; v2 §0.3.)*
- Voice 3 adds two corrections: DECISIONS (ii) requires
  goldens "re-proven", **not "byte-identical"** — byte-identity
  is v1's own stricter addition and must be labelled as such;
  and byte-identity is not measurable on golden_diff anyway (a
  zero-code re-render already drifts: G-LineChart 0.033%,
  G-DualLineChart 0.272%) — identity checks belong on manifest
  JSON. Voice 3 also **REFUTES v1 §1.3's precedent (5)**:
  AnimatedLineChart's re-landing DID change its own builder
  code (A3 inset, band_none) and regenerated both goldens — a
  same-name code+golden change to an in-use template. (The
  granted exception moots the legal half; the precedent record
  still had to be corrected, and v2 §0.3 corrects it.)
- Grok's CONFIRMED stands for the quotes only; its contextual
  reading is superseded by Hark's repo check. Notion: NOT
  VERIFIED (no checkout) — evidence limit.

### C2 — "one window animates the whole payload; no per-element timing exists": **REFUTED in part**

- Confirmed by Hark (and Grok): one window per chart at the
  layout/validator level — `chartWindow` (layout.mjs:462-476),
  `pushChart` (:590-601, one `drawFrames` :599), validator
  `check_chart_window` (validate_shotlist.py:816-838).
- **Refuted by Hark:** per-element timing already exists in
  the PAINT layer: `templates.tsx:865` `stag(i,n)`, used by
  MoneyFlow (:885), WaterfallChart (:1022), ShareDonut (:1064),
  TimeBreakdown (:1075 — also the M17 root: each rect scales
  from its own left edge, so the row fragments), TimelineChart
  (:1106, :1111); UnitGrid cells light sequentially (:1086);
  SlopeChart dots switch per index (:1040-1041); DualLineChart
  points switch per index (:1003). Labels share ONE fade,
  `fade=(u-0.55)/0.45` (:863, applied :1128) — **that line is
  the M2/M5 mechanism**. Title/caption already carry their own
  textWindows (layout.mjs:528, :546). The same `stag` drives
  in-use AreaCompare (:1054) and BarChart (:896).
- Voice 3 converges ("renderer already derives per-element
  sub-timing inside the one window"). Grok's CONFIRMED covers
  only the layout half and is superseded on the paint half.
- **Corrected diagnosis (v2 §0.2):** the disease is not absent
  per-element timing — it is that paint stagger is
  index-derived and **not bound to cues**, and labels ride one
  global fade.

### C3 — the F-1 envelope claim: **CONFIRMED, with wider scope**

Hark (repo-measured): validator checks `len(caption) >
caption_max_chars` only (validate_shotlist.py:2735-2737; cap
70); layout `fitText` (layout.mjs:96-108) via `chartScaffold`
(:566-569) with maxWidth = `capMaxW` (:558-564), which is
**per-shot** (capped by the credit's right edge; the credit
renders from props.source, :313-318). Measured with the repo's
own measureText: the 64-char caption is **881.5 px at 24 px vs
772 allowed** — passes the validator, throws in layout. Scope
correction: the same caption path serves **AreaCompare**
(:3381, caption:true), in real-episode use — F-1 is a family
defect, not a UnitGrid one. Grok CONFIRMED the same on pack
evidence; Notion's pack reading agreed and its 60→64 precision
matches Hark's (lab-record :114-124 says 60; the correction at
:205-209 gives 64).

### C4 — "17 findings mapped, 0 unmapped, no quiet reclassification": **REFUTED**

Hark, against the triage sources: the "17" is the samples
triage's 15 ACCEPTED + 2 PARTIAL **only**; v1's own
parenthetical ("15 M + S1–S6 + F-1 + F-LAB_07 + F-2") describes
**26** distinct accepted/partial items. Every per-template
header count disagrees with §3.9 (e.g. §3.1 "2 own fixes" vs
§3.9's 1; §3.8 "3" vs 1). "8 successor-template items" is
actually **7** Route-B rows — DualLineChart has none. Two
quiet reclassifications: **TimeBreakdown's S4 slab half was
dropped** (§3.7 re-labels it "the slab reading here was the
plate"; the stills triage and close-out item 2 put LAB_08 in
the flat-slab family), and **S6 left the fix set** via a
checklist line with no gate. Two findings are "mapped but not
closed": **M13 and M10 are fixed only by OPTIONAL props**
(`states`, `callout`) — the defects stay representable in the
successors. One fix has **no finding behind it**:
WaterfallChart's "bridge connectors at every animation t" (S4
is a final-state observation). M7 / M15 specifics / M18's
authored half are NOT quiet — the triage itself labelled them
lab-only. Notion's "no quiet reclassification found" is
superseded: it read the pack's design text, not the triage
sources Hark checked. Voice 3 converges on the mechanism
(M6's solver lives inside buildDualLineChart → its "A" fix is
in-place; see ND-9).

**Corrected count (v2 §0.4): 26 distinct accepted/partial
items.** v2's per-template table (§3) reconciles header counts
and dispositions item by item.

## Step 2 — verdicts per attack question

Canonical numbering = fix-design §5 / hark prompt. Summary-route
voices answered the same questions renumbered; mapped here.

### Q1 — Golden blast radius: **ATTACK SUCCEEDS** (on repo evidence; the interim "fails" verdict is withdrawn)

- Hark: **SUCCEEDS, twice over.** (a) *Golden blindness:*
  every golden is a **single frame** (goldens.json env
  `frame: 150`, 5.0 s) and every chart golden's reveal ends by
  2.4 s (golden-props.json: G-LineChart [0.4, 2.4],
  G-AreaCompare [0.4, 2.0], AnimatedLineChart goldens
  [0.4, 2.4]) — byte-identical goldens see only settled state
  and are **blind to every timing change**. Editing the shared
  `stag`/`fade` (templates.tsx:863/865) changes AreaCompare and
  BarChart animation in every real shot while every golden
  stays 0.000%. (b) *Furniture bypass:* §2.3.1 checks only
  roles the contract lists as payload — declare ShareDonut's
  centre total (or DualLine's flat series, or Waterfall's
  connectors) **furniture** and it enters at frame 0, punchline
  on screen before any cue, checks green. Required containment:
  multi-frame goldens (start/mid/end of reveal) + frame-by-frame
  re-renders of the sealed E8/E9/E10/E11 chart shots.
- Xingchi / Grok: **FAILS against the design text** (§1.4
  preservation + §2.3.1 completeness). Both readings are
  correct *about the text* — and both are superseded on the
  evidence: neither had the goldens' single-frame structure or
  the furniture-declaration hole in view. The text's constraint
  is real but its *proof instrument* cannot see the changes
  that matter.
- Fable / Gemini / ChatGPT / Qwen: **SUCCEED** via a
  per-element opt-in the real text forbids — the construction
  is wrong, the conclusion (half-adoption is possible) is
  vindicated by Hark's furniture route. ChatGPT's qualification
  ("the actual vulnerability is an implementation loophole:
  element enumeration… not enforced at the whole-chart level")
  is the closest summary-route statement of the real hole.
- Notion: UNDETERMINED on pack evidence, conditional on role
  inventory completeness — the condition Hark proved false.
- Voice 3: byte-identity itself is the wrong instrument
  (drift on zero-code re-render); identity belongs on manifest
  JSON (see C1).

**Synthesis: ATTACK SUCCEEDS.** Containment in v2: A10
(multi-frame goldens + shipped-shot re-renders as the Route A
proof set; identity on manifest JSON) + closed-world role
inventory (A1/A10: undeclared = payload; furniture is an
enumerated closed list; a data-bearing element declared
furniture fails).

### Q2 — Cue-binding integrity (correspondence): **ATTACK SUCCEEDS — all voices, Hark adds the buildable remedy**

Seven constructions from the first wave (swapped series,
inverted bindings, label swaps — see attack files) plus
Hark's: cue A "fifteen chosen by the branches", cue B "twelve
by the shareholders", segments bound cross-wise — every §2.3
check passes because every check is about time, never content.
Hark's remedy is buildable in this repo and v2 adopts it
verbatim in shape (A1): each element declares an **anchor** —
a verbatim word span inside its cue; the validator checks
anchor ⊆ locked narration via the existing
KineticStatement/word-sync machinery; the anchor's numeric
token must normalize (tools/number_normalizer.py) to the
element's value, or share ≥ 2 content words with the element's
label (DECISIONS.md:2589); element start binds to the anchor
word's ASR onset. Hark's honesty limit is also recorded: this
proves the right element on the right words; it cannot prove
M7-type correspondence (the series window lacking the event
the words describe) — that stays a review matter, now
*findable* because the anchor makes the claim explicit.

### Q3 — The old names stay loaded: **ATTACK SUCCEEDS — all voices; the closing pattern already exists in-repo**

Hark traces it in code: contracts.json keeps "MoneyFlow"; the
validator accepts any template with a contract
(contracts.json:2); spec.py emits the name; the sunset rule
(5) has **no code** — no "sunset", "active set" or
"superseded" key exists in src/*.json or the validator. D-3
documents without closing. The closing mechanism already
exists: the **E13+ BarChart ban** (validate_shotlist.py:
1761-1782), scoped by the shotlist's episode number. v2 A3
copies it: per successor, from episode N the superseded name
is refused. All seven first-wave voices converge (tombstone /
retire-and-reject / replay-allowlist).

### Q4 — Tolerance stacking: **ATTACK SUCCEEDS — all voices; Hark's construction is the sharpest**

Hark: §2.3.3 lets an element start as late as its cue's
**end** and caps no draw duration; §2.3.4's label rule is
already satisfied by today's fade (labels invisible until
u=0.55). Construction: 2.5 s cue, element reveal
[onset+2.4, onset+4.4], labels full at +4.4 — **~4 s late,
every check green, M2 reproduced**. The six other voices'
constructions (0.55–10 s of legal lateness) stand as lesser
forms of the same hole. Fix (Hark, adopted as A2): tolerances
per element bound to the **anchor word** — label fully present
≤ anchor ASR onset + the word-sync late tolerance; a
draw-duration cap in limits; the shared 0.55 fade retired for
successors. A per-shot budget alone would still allow one
badly late element, so the per-element anchor gate is primary;
v2 keeps a per-shot lateness budget as a backstop only.

### Q5 — Reconciler vs claim binding: **ATTACK SUCCEEDS — and the v1 reconciler is UNBUILDABLE as specified**

Hark, measured: largest-remainder must print 58.54 as
"$58.6M" to close 182.2 → 182.3; the frozen value↔valueText
binding (layout.mjs:453, format.mjs:73) rejects it —
**valueTextConsistent(58.54, "$58.6M") = false**. The
reconciler either throws on its own output or bypasses an
in-use invariant. Also: the eight templates carry **no
claim-id binding** (only AnimatedLineChart has one,
validate_shotlist.py:2585), and the totals invariant tolerates
0.5% (limits totals_tolerance_frac 0.005), so "≈150 vs 146"
passes today. Xingchi / Grok / Notion constructions (coarse
claim vs round(exact)) stand. Voice 3 states today's winner:
the reconciler, by rejection of disagreeing author valueText
— v2 must state the winner explicitly. **Ruling (Hark,
adopted as A4): display precision is the CLAIM's precision;
components are shown at that precision; any residual is
SHOWN, never redistributed; largest-remainder is dropped.**
Fable's plug-figure objection is answered by the same ruling:
no component is ever adjusted.

### Q6 — Zero-marker gaming: **ATTACK SUCCEEDS — owner and threshold now pinned**

Hark, measured: segment value 0.4 in a 1,000 total with
valueText "0" — the binding accepts it
(valueTextConsistent(0.4, "0") = true); no marker (value ≠ 0);
paints **~0.56 px**, less at 540p. No minimum segment width
exists anywhere (the only "dust" constant is 0.01 px for
clearance, layout.mjs:933). **Owner: layout. Rule (A5): mark
when painted width < N px at the lowest render resolution
(540p), N in limits, with a planted fixture.** Voice 3's
refinement is adopted alongside: value == 0 → marker;
0 < painted < min → **LimitError** (ShareDonut already throws
"segment too small to draw"; TimeBreakdown lacks any
equivalent — the successor gains it). Gemini's mirror point
(the pixel proof false-fails on no-delta elements) is handled
in A8.

### Q7 — Face-safe placement livelock: **ATTACK SUCCEEDS — worse than v1 stated, in three named ways**

Hark: (1) **Ordering** — face enumeration runs inside
still_preflight *after* layout (still_preflight.py:44-56);
the design's build-time consumption has no producer stage
before it. A **pre-layout face stage** is required. (2)
**Motion** — chart backings carry camera drift
(chartScaffold's cameraFor(shot)); LAB_07's violations fall at
frames 0, 44, 96, 590 — legality must be judged against the
**union of face boxes along the whole transform path**.
(3) **§4.1 vs §4.5 conflict** — lab-2 "same backings" against
"face PASS on every face-carrying shot" cannot both hold if
Wilson's faces block every position. Also: contracts require
a backdrop for every chart template, so "over matte" is not
an escape; each run is bounded (it throws) but **nothing
records the decision path** — no record kind for
no-legal-placement, no bounded retry, no fallback. Needed
(adopted as A6): pre-layout face stage bound by asset hash; a
recorded no-legal-placement verdict routing to listed
alternatives (another pool asset, or a non-chart template);
§4.1 amended so a recorded disposition is the one legal
backing change in lab-2. ChatGPT's provenance point folds in:
boxes bound to asset hash + detector version.

### Q8 — F-1 derivation drift: **ATTACK SUCCEEDS — the pin is per-shot, dual-resolution**

Hark: layout feasibility is **already recorded as
resolution-dependent** in this repo — label sizes floor at
22 px while geometry scales, so S14 passed at 1080p and threw
at 540p (still_preflight.py:711-713; v2.10 D3). The caption
fit is also per-shot (credit from props.source feeds capMaxW,
and the chosen caption size feeds plotBottom and the grid's
plot-area floor, :584-585). A per-template envelope "derived
into limits.json" (§3.5) therefore **cannot be correct**. Pin
(adopted as A7): derivation is **per shot**, runs the whole
buildShot at **both** manifest resolutions (1920×1080 and
960×540) with the shot's real props.source, and binds the
font-metrics hash — in practice the validator invokes
build_manifest.mjs twice. Fable/ChatGPT's common-mode warning
stands alongside: the rendered-pixel text-bounds check is
retained as the independent detector (A7).

## Step 3 — new defects (consolidated, all voices)

| # | Defect | Raised by | v2 disposition |
| --- | --- | --- | --- |
| ND-1 | §2.3.6's rendered proof is unsatisfiable at a legal early start (empty pre-start interval); §2.5 contradicts §2.3.6 on sample placement | Xingchi; Notion (shot-boundary form); Hark (same, repo form) — three-way convergence | A8 — one frame-aware sampling rule + explicit shot-boundary case |
| ND-2 | M17's construction contradicts itself: segments growing from zero at final positions cannot keep the row connected | Notion | A9 — sweep growth with boundary-crossing dependency |
| ND-3 | Route-classification tension ("B on A" unproven) | Grok | A10 — per-item classification with proof obligation; unproven shared dependency blocks the item |
| ND-4 | Endpoint proof ≠ progression (0.1 s dump passes); transition states unexamined | ChatGPT, Gemini | A12 — intermediate-frame progression proof |
| ND-5 | Tail-of-shot freeze after the last element | Gemini | A12 — tail-freeze bound |
| ND-6 | Staccato reveal rate unbounded | Qwen | A12 — minimum reveal duration |
| ND-7 | Reconciler plug figure (component adjusted into fiction) | Fable | A4 — components never adjusted (converges with Hark's unbuildability proof) |
| ND-8 | Occupancy gate false-fails honest sparse payloads | Fable | A13 — sparse exemption; and Voice 3: occupancy is opt-in BY TEMPLATE NAME (successors), never scaffold-wide |
| ND-9 | **"A" fixes on old names are in-place changes.** DualLine's M6 solver lives INSIDE buildDualLineChart (layout 1231–1560); plate fit + M17 contiguity via shared scaffold/paint are likewise in-place for the originals | Hark (Step 3.1), Voice 3 (N1) — convergence | DualLine gets a SUCCESSOR (A10); plate fit + contiguity are **gated to successor names only** — the originals' S1, S5, M12 are NOT fixed by Route A, stated plainly per template in v2 §3 |
| ND-10 | Route A had no legal instrument (C1-iv) | Hark, Grok (force understated) | **Closed by the owner**: C35 exception granted 2026-12-03 18:14 EST (v2 §0.3) |
| ND-11 | **lab-2 pass bar is gameable**: same data reused → specimen-tuned fixes pass (value===0 marker, verbatim-specimen F-1 derivation, three-photo face tuning); 0.4-type segments, 540p fits, moving faces never exercised. And "lab-only" is assigned by the same triager who sets the bar (M7-type failures filed lab-only, bar stays zero) | Hark (Step 3.5), Voice 3 (N5, fixture coverage) | A14 — off-specimen fixtures per mechanism; fixture list covering EVERY claimed check; lab-only classifications fixed IN ADVANCE by finding ID |
| ND-12 | §4.1 vs §4.5 conflict (same backings vs face PASS) | Hark, Grok (livelock form) | A6/A14 — recorded no-legal-placement disposition is the one legal backing change |
| ND-13 | M13/M10 stay representable via optional props | Hark (C4) | A10 — mandatory-by-contract-condition on successors, or recorded unfixed |
| ND-14 | **Sequencing blocker:** EARLY_TOL, LABEL_LAG, PLATE_MIN_OCCUPANCY, min-segment threshold are limits.json values; limits is hash-gated — gated values change only at episode boundaries; "Route A then lab-2" contains none | Voice 3 (N2) | A15 — mechanism constants carried as named code constants under the exception for the build + lab-2; promoted into limits.json at the E14 episode boundary; no episode uses a successor before promotion |
| ND-15 | Cue-bound starts conflict with the composed-entrance rule (drawFrom = min(rs, 0.15); the 0.3 s allowance in-use templates depend on) | Voice 3 (N3) | A15 — the mechanism's cue-bound starts are successor-scoped; the composed entrance governs furniture + non-mechanism templates untouched; cost to in-use templates: zero, stated |
| ND-16 | §2.3.6 needs per-element PIXEL ATTRIBUTION; stacked segments / brackets / coincident labels share pixels — registration gives bounds, not ownership | Voice 3 (N4) | A8 — proof weakened to bounds-level before/after per element REGION; non-separable sets proven as their minimal separable group + geometry record |
| ND-17 | §4.3's fixture list covers NONE of §2.3.1/2.3.2/2.3.5/2.3.6, the occupancy gate, or the missing-face refusal — under v1's own rule those checks don't count, yet §4.5 requires every §2.3 check exercised | Voice 3 (N5) | A14 — fixture list rebuilt to cover every check v2 claims |
| ND-18 | Near-equal distinguishability unfixed by v1 (encoding, not timing) | Fable, Gemini, ChatGPT, Qwen | A11 — distinguishability gate on rendered output, all encodings |
| ND-19 | Single-path common-mode (F-1 fix removes the disagreement detector) | Fable, ChatGPT | A7 — rendered-pixel text-bounds check retained |
| ND-20 | Face-box provenance / staleness | ChatGPT | A6 — boxes bound to asset hash + detector version |
| ND-21 | No exclusivity check: a cue's words can match another element's key bound elsewhere, so cross-bound swaps survive per-element checks | Opus | A1 — exclusivity check added |
| ND-22 | Golden proof is vacuous for data-branching machinery (reconciler, clamp, de-collision, unit rule) if no golden payload FIRES those branches | Opus | §0.5 — adversarial golden payloads required |
| ND-23 | Direction/sign unchecked: narration direction words vs payload delta never compared | Opus | A1 — direction/sign check added (partial correspondence proof) |
| ND-24 | Displaced labels: no required leader line / colour match, and no checker verification of the label↔line association | Opus | A2 — association required + checker-verified |
| ND-25 | Gate precedence undefined: face vs legibility vs occupancy conflicts resolve by whichever gate happens to run/win | Opus | A16 — precedence face-safety > legibility > occupancy |
| ND-26 | Golden reproducibility: mechanism goldens depend on narration audio; without a pinned cue-span manifest they are not reproducible | Opus | §0.5 — cue-span manifest pinned into the golden record |
| ND-27 | Deictic narration ("and this one…") is unanchorable under A1 | Opus | A1 — rejected at text stage; recorded as a deliberate authoring cost |
| ND-28 | Mid-shot freeze unbounded (A12 bounded only the tail) | Opus | A12 — FREEZE_MAX_S while narration words are being spoken |
| ND-29 | Unit rule has no precision/readability rule and no split permission | Opus | A4 — unit clause added |
| — | Face gate on a photo plate with NO face record (Opus #10) | Opus | Convergence, not new: already A6 (no record = no measurement = refusal) + A14 fixture; A6 now states it in so many words |

## Opus addendum (final voice, summary route)

Duck/Opus 5.5 reported last, against the summary. Its
premise contains one factual error — "none of the eight was
ever used" — **REFUTED** by the repo forwards (MoneyFlow in
E8/E9, SlopeChart in E9; see C1). The error does not reach
its constructions. In substance Opus **concurs with the
SUCCEEDS verdicts** and converges with the round on:
anchor-word keying, lexical correspondence, per-template
all-or-nothing adoption, tombstone without alias redirect +
purge from the selection surface, a reveal-duration cap
(~0.8 s, independent of cue length — inside A2's DRAW_CAP),
label legible by anchor time + δ, checker sampling AT
anchor+δ (A8's post-sample is defined at element end; the
anchor+δ sample is adopted into A12's intermediate-frame
rule), and an elements-per-cue cap (adopted into A12's proof
-group rule). Two of its formulations strengthen the design
beyond the other voices: "encodes data" decided by the
BUILDER — an element is payload iff it consumes a payload
field — which closes the furniture/chrome bypass from the
builder side and is adopted into A1 alongside the
closed-world inventory; and the exclusivity check (ND-21).
Its nine further contributions are ND-21…ND-29 above; its
tenth (face gate fails closed with no face record) converges
with A6/A14 as written.

## Verdict table — question × verdict (final)

| # | Item | Hark | Xingchi | Grok | Notion | Voice 3 | Fable | Gemini | ChatGPT | Qwen | **Synthesis** |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| C1 | Ruling quotes + conclusion | **REFUTED** (conclusion) | — | CONFIRMED* | NOT VERIFIED | nuance + precedent REFUTED | — | — | — | — | **REFUTED as drawn** → v2 §0 |
| C2 | One window / no per-element timing | **REFUTED in part** | — | CONFIRMED* | NOT VERIFIED | converges w/ Hark | — | — | — | — | **REFUTED in part** → v2 §0.2 |
| C3 | F-1 envelope claim | CONFIRMED, wider | — | CONFIRMED | pack-agrees | — | — | — | — | — | **CONFIRMED, family-wide** |
| C4 | 17 mapped, none quiet | **REFUTED** | — | CONFIRMED* | no-quiet* | converges | — | — | — | — | **REFUTED** — 26 items → v2 §0.4/§3 |
| Q1 | Golden blast radius | **SUCCEEDS** | FAILS† | FAILS† | UNDETERMINED | instrument wrong | succeeds‡ | succeeds‡ | succeeds‡ | succeeds‡ | **SUCCEEDS** → A10 + closed-world roles |
| Q2 | Correspondence | SUCCEEDS + remedy | SUCCEEDS | SUCCEEDS | SUCCEEDS | — | SUCCEEDS | SUCCEEDS | SUCCEEDS | SUCCEEDS | **SUCCEEDS — unanimous** → A1 |
| Q3 | Old names selectable | SUCCEEDS + pattern | SUCCEEDS | SUCCEEDS | SUCCEEDS | — | SUCCEEDS | SUCCEEDS | SUCCEEDS | SUCCEEDS | **SUCCEEDS — unanimous** → A3 |
| Q4 | Tolerance stacking | SUCCEEDS (sharpest) | SUCCEEDS | SUCCEEDS | SUCCEEDS | — | SUCCEEDS | SUCCEEDS | SUCCEEDS | SUCCEEDS | **SUCCEEDS — unanimous** → A2 |
| Q5 | Reconciler vs claim | SUCCEEDS + **unbuildable** | SUCCEEDS | SUCCEEDS | SUCCEEDS | winner stated | plug (ND-7) | mismatch | — | — | **SUCCEEDS** → A4 |
| Q6 | Zero-marker gaming | SUCCEEDS + owner pinned | SUCCEEDS | SUCCEEDS | SUCCEEDS | refinement adopted | — | proof mirror | zero visibility | — | **SUCCEEDS** → A5 + A8 |
| Q7 | Face livelock | SUCCEEDS ×3 ways | SUCCEEDS | SUCCEEDS (partial) | SUCCEEDS | — | — | deadlock form | provenance | — | **SUCCEEDS** → A6 |
| Q8 | F-1 derivation drift | SUCCEEDS + pin | SUCCEEDS | SUCCEEDS | SUCCEEDS (spec gap) | — | common-mode | — | common-mode | — | **SUCCEEDS** → A7 |
| — | New defects | ND-9…13 | ND-1 | ND-3 | ND-1, ND-2 | ND-8, 14–17 | ND-7, 8, 19 | ND-4, 5 | ND-4, 19, 20 | ND-6 | 29 recorded → A1–A16 (Opus: ND-21…29, addendum above) |

\* Superseded by Hark's repo check on the point named.
† Correct against the design text; superseded on the golden/furniture
evidence neither had in view.
‡ Construction assumes a per-element opt-in the text forbids; the
conclusion is vindicated by Hark's furniture route.

## Bottom line

**v1's factual basis was wrong in four places** (shipped
MoneyFlow/SlopeChart, paint-layer stagger, the finding count
and two quiet reclassifications, Route A's missing legal
basis), **all eight attacks succeed** — three unanimously,
Q1 on repo evidence its first-wave defenders could not see —
and twenty-nine new defects were constructed, three of them
(ND-1, ND-2, ND-11) showing v1 rules that contradict
themselves or their own pass bar. The round's verdict is
Hark's: **ADOPT WITH AMENDMENTS**. The owner has granted the
Route A exception the amendments required. `fix-design-v2.md`
carries the corrected inventory and amendments A1–A16; what
no attack touched stands as designed in v1. **The attack
round is complete — Duck/Opus was the final voice; no voices
are outstanding.**
