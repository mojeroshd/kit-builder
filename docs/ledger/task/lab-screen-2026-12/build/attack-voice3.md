# Third owner forward — fix-design attack (owner-forwarded 2026-12-03 18:14 EST, verbatim; pack-verified, no repo access)

**Verification status.** The pack opens. All 11 files listed in `MANIFEST.md` match their stated byte sizes and SHA-256 hashes, so the pack is intact. I extracted it to `C:\Users\SAEED\Desktop\fix-attack-pack\`.

**I could not reach the kit-builder repo.** No `kit-builder` or `lab-fix-2026-12` directory exists under `C:\Users\SAEED` to depth 4. A search of `C:\` to depth 6 has found nothing so far. So every piece of evidence below comes from the hash-verified pack extracts, with line numbers as the extracts give them. That falls short of your "repos, not the pack alone" bar. Four things are not in the pack, so I marked them **UNVERIFIED**:
- `FROZEN_FORMAT_V1.md`
- `validate_shotlist.py`
- `templates.tsx` (the renderer)
- exact `DECISIONS.md` line numbers

---

## Step 1 — claims

**C1 — CONFIRMED for quotes (i), (ii) and (iv); (iii) UNVERIFIED. One supporting citation in the same section is REFUTED.**
- **(i) CONFIRMED.** `DECISIONS-extract.md` L18 (entry 2750–2760) reads, verbatim: "existing templates are never modified in place", followed by rules (1)–(5). The design's line numbers 2753 and 2767 fit the extract's block offsets (heading, blank line, then bullets). That is inferred, not checked against the file.
- **(ii) CONFIRMED, with context.** L35 says it. The words the design elides ("exits the lab as its own separate C35-recorded change, with all prior goldens re-proven") are a licence for shared-code fixes, not a ban. The entry requires goldens to be "re-proven", not kept "byte-identical". Byte-identity is the design's own stricter addition and should be labelled as such.
- **(iii) UNVERIFIED.** `FROZEN_FORMAT_V1.md` is not in the pack. The closest text is DECISIONS L9: "the freeze allows library changes only for viewer-visible escapes in shipped episodes". The phrase "fixed by removing a freedom" cannot be checked.
- **(iv) CONFIRMED, with a scope caveat.** L8 says "Template bytes are NOT excepted", but it is scoping one narrow exception for three tool files. It does not, by itself, bar a different C35 change. The `limits.json` hash-gate ("gated spec values change only at episode boundaries") is in L9's "Verification context" clause.
- **REFUTED: the design's precedent (5) in §1.3.** It says AnimatedLineChart's fixes went in as a re-landing, "never as an edit to the admitted bytes". But L44–45 records that the re-landing changed AnimatedLineChart's own builder code (A3 inset, `band_none`) and "both AnimatedLineChart goldens regenerated (0.609% / 1.477%)". That template was admitted on `episode/e13`. The precedent is a same-name code and golden change to an in-use template, which undercuts both the precedent claim and D-1's "new names" reading.

**C2 — CONFIRMED for the layout. The validator is UNVERIFIED, and the renderer has its own sub-timing.**
- `chartWindow` (extract L26–40) returns a single `{rs, re, out}`.
- `pushChart` (L155–167) pushes one chart element with one `drawFrames: frames(fps, min(rs, 0.15), re)`.
- All 12 dispatch cases call `pushChart` (L1449–1506).
- The validator's check near line 820 is not in the pack.
- Caveat: the renderer already derives per-element sub-timing from that one window. Samples triage M5 shows labels absent at 60% drawn and present later. M17 shows staggered segment slivers. So timing does exist below the manifest level. It lives in `templates.tsx`, which goldens of in-use templates also depend on. The design's §2.2 rewrite of the shared paint touches that code.

**C3 — CONFIRMED, but the design misdiagnoses the cause.**
- **Envelope:** `limits-extract.json` L78 has `caption_max_chars: 70`, a character count. The layout also applies it (`.length > caption_max_chars`, extract L110) before fitting.
- **Fit:** `fitText(garamond400, startSize 28·s, minSize 24·s, maxLines 1, maxWidth capMaxW)` (L129–132).
- **Lab record:** `lab-record.md` L114–118 shows the throw, verbatim, with "maxWidth=772 maxLines=1 minSize=24". L207–209 corrects "60" to **64** characters "by the same count".
- **The 772:** it is not a property of the template. It comes from the credit-avoidance clamp `capMaxW = min(plate.w − 80s, 2·(W/2 − (credit.x + credit.w + 16s)))` (L121–124). The caption envelope therefore depends on the credit string, which is a different prop. This matters for Q8.

**C4 — REFUTED.**
1. **The count doesn't add up.** "15 M + S1–S6 + F-1 + F-LAB_07 + F-2" would be 24, not 17. The 17 is the samples triage's 15 accepted plus 2 partial (samples triage L200). That set includes **X1**, which the design never maps by name, and **M7**, which gets no fix.
2. **S6 has been quietly reclassified.** The stills triage accepted it as "REAL, minor" (L50–53), and the close-out lists it on LAB_03. The design moves it to a new "checklist — no code" bucket that neither triage file nor the close-out created.
3. **TimeBreakdown has been dropped from the flat-slab family.** Close-out template item 2 names MoneyFlow, TimeBreakdown and WaterfallChart, and stills S4 says "LAB_08's bars share the treatment". Design §3.7 redefines it as "the slab reading here was the plate". There is no triage record for that change.
4. **Close-out item 7's interim restriction has no enforcement.** It says "Neither template may be used over a face-carrying photograph until…". Nothing in the design enforces it.
5. **The counts contradict themselves.** Section headers disagree with §3.9: MoneyFlow, UnitGrid and Waterfall each have a header count higher than the table. It claims "8 successor items", but only 7 rows are Route B, and DualLineChart has none.

---

## Step 2 — the eight attacks

**1. Golden blast radius — ATTACK SUCCEEDS.**
- **Plate fit breaks an in-use golden.** The plot is already inset from the plate (36s per side, plus title and caption rows), and the painted extent of a LineChart polyline is its data bounding box. Take a series with low variance on a zero-based axis: say a band 20% of plot height across the full width. That is under the 60% occupancy gate. Applied through the shared `chartScaffold`, it throws on an existing LineChart or AreaCompare golden.
- **Therefore the gate must be opt-in by template name**, not by payload.
- **Half-adoption passes §2.3.1.** Binding completeness is checked only against the contract's author-declared role list. A successor that declares value callouts as "furniture" gets them through on the composed entrance, unbound.
- **The byte-identical check can't be run as recorded.** The re-landing record shows a zero-code re-render already drifts (G-LineChart 0.033%, G-DualLineChart 0.272%, L45). A one-frame label-fade shift sits under that noise floor. Byte-identity has to be checked on manifest JSON, not on `golden_diff`.

**2. Cue-binding integrity — ATTACK SUCCEEDS.**
- **Construction:** LAB_02 has cues c1 (Morgan), c2 (contract), c3 (gold). Bind the contract band to c1 and the Morgan band to c2, and order the props to match. §2.3.2 compares windows against the binding order in the props, which the author controls, so the check is circular. Every §2.3 check passes.
- **Machine evidence that would bind to the words:** require each element to declare a token anchor. Its label or valueText must normalise to tokens inside its cue's aligned ASR words (for example, "$58.6M" ↔ "fifty-eight point six"), using the same discipline word-sync uses for statements.
- **Limit:** this needs number folding (strict ASR match was only 81%). It still cannot catch M7-class claims, where the narration describes a relation (a crossing) rather than naming a label.

**3. The old names stay loaded — ATTACK SUCCEEDS; D-3 only documents the path.**
- **Path:** `CHART_TEMPLATES` (layout line 304, extract L5) lists all 12 names. Dispatch has a case for each, and the contracts still carry the entries. A future shotlist with `"template": "MoneyFlow"` validates and renders.
- **D-3 is three options, none chosen.**
- **The sunset rule may never apply.** It counts from "admission", and the eight predate the 2026-12-03 rules.
- **The same path exists today** for SlopeChart over a face, despite close-out item 7.
- **Closing it** takes a recorded validator refusal: its own C35 change, landed with or before the first successor.

**4. Tolerance stacking — ATTACK SUCCEEDS, and the default case reproduces M2.**
- **Default:** if the builder derives the element window as the full cue span, labels complete at cue end + 0.35 s on every element. Every label then lands after its narration has finished.
- **Worse:** §2.3.3 lets an element start as late as its cue's end, and draw duration has no cap. With a 3 s cue and a 2 s draw, the label lands about 5.35 s after the name is spoken.
- **And M2 itself is legal:** "label start ≥ element start" still allows a fade that begins only at the element's end.
- **Fix:** a per-element deadline anchored to the first spoken token of the element's name, plus a draw-duration cap. A per-shot budget doesn't address this, because the defect is per-element latency relative to the words.

**5. Reconciler vs claim — ATTACK SUCCEEDS.**
- **Construction:** set the MoneyFlow target to 182 (claim "$182M") with sources 58.63, 58.54 and 65.12. The sum is 182.29, which is 0.16% off and within `totals_tolerance_frac` 0.005, so the existing invariant passes.
- **The reconciler can't resolve "exact total" either way.**
  - If it uses the sum, it displays $182.3M, which contradicts the claim.
  - If it uses the target, largest-remainder pushes the components down 0.2 to reach 182.0, so components misstate their own data.
- **Who wins:** the reconciler, because an author valueText that disagrees is rejected.
- **What gate notices:** none. Claim binding is "SUBSTITUTED" in the lab, and the design names no displayed-string-vs-claim check.

**6. Zero-marker gaming — ATTACK SUCCEEDS.**
- **Construction:** a TimeBreakdown `afterTotal` of 805.5 with a 0.4 segment, on a row about 1500 px wide, paints about 0.75 px. It gets no marker.
- **Second case:** at integer display precision the reconciler shows 0.4 as "0", still with no marker.
- **No owner today:** ShareDonut already throws "segment too small to draw — merge it" (L1212). TimeBreakdown has no equivalent check.
- **Owner:** a limits value (min painted px at 1080), evaluated in layout. Value == 0 gets the marker; anything between 0 and the minimum is a LimitError.

**7. Face-safe livelock — ATTACK SUCCEEDS.**
- **No bounded path.** The throw produces no record of legal regions or of the largest legal plate against the minimum plot size (300s × 180s, L147). There is no fallback ladder and no limit on retries.
- **Plate placement is checked against the static asset, not the camera path.** LAB_07's violations were at frames 0, 44, 96 and 590, and `cameraFor(shot)` moves the photo. A placement that is face-free at frame 0 can still fail later, so "change the backing" rediscovers the failure at preflight.
- **Fix:** the validator computes feasibility over the camera path from the recorded faces. Infeasible becomes a recorded design decision with fixed options: (a) a document or flat backing from the pool, or (b) a camera or crop change.

**8. F-1 drift, second form — ATTACK SUCCEEDS.**
- **The inputs differ per shot.** The fit's `maxWidth` depends on the credit string (L121–124) and on `plateBox`, which under §2.4 plate fit depends on payload extent and the backing's zones. So the envelope cannot be a per-template constant.
- **The resolution differs.** Preflight lays out at both 1080 and 960×540 (`lab-record.md` L228–229). `fitText` at s = 0.5 with `round2` metrics can cross the line threshold differently.
- **Pin:** the validator runs the real `layoutShot` for the actual shot (all props, credit, faces, plate fit) at every env resolution the pipeline uses. Character caps become advisory.

---

## Step 3 — new defects

- **N1 — Some Route A fixes would modify existing templates in place, which the §1.3 ruling forbids.**
  - **M6:** the design calls it A ("solver is shared layout"). But the joint label solver and its LimitErrors (extract L857, L930, L965–974) sit inside `buildDualLineChart`, which spans layout lines 1231–1560. Changing its obstacle set edits DualLineChart in place, so it must be B.
  - **Plate fit and M17's contiguity paint:** if these reach the original eight through the shared scaffold or paint, they change those templates' geometry and goldens, which is also in-place. They must be gated to successor names only. Then the originals' S1, S5 and M12 are not "fixed by A".
- **N2 — `limits.json` is hash-gated to episode boundaries** (C1 iv). EARLY_TOL, LABEL_LAG, PLATE_MIN_OCCUPANCY and the minimum-segment threshold are all limits values. The plan "Route A, then lab-2" has no episode boundary between those steps, so the plan can't be built as sequenced.
- **N3 — Cue-bound starts conflict with the composed-entrance rule.** That rule says draws start "within the 0.3 s allowance", with `drawFrom = min(rs, 0.15)` (L156–160). If the first payload cue starts after 0.3 s, either that shared rule, which in-use templates depend on, changes, or the check fails.
- **N4 — §2.3.6 cannot be implemented fail-closed.**
  - If an element starts exactly at onset − EARLY_TOL, which is legal, the sampling interval is empty. That is "incomplete", so legal shots fail.
  - "Element at final state" needs per-element pixel attribution. Stacked segments, brackets and coincident labels share pixels, and registration gives bounds, not ownership.
- **N5 — A defective mechanism can meet the §4.5 pass bar.**
  - The §4.3 fixtures cover none of these checks:
    - §2.3.1 missing or foreign cue
    - §2.3.2 narration order
    - §2.3.5 envelope rest
    - §2.3.6 per-element rendered proof
    - the occupancy gate
    - the missing-face-measurement refusal

    Under the design's own rule ("no failing fixture = not a check") they don't count, yet the bar requires "every §2.3 check exercised".
  - Lab-2 reuses lab-1's data, so coincident endpoints, small segments and late cue onsets are each exercised at most once.
  - The pass condition is "zero template-level findings", and the same triager decides what is template-level. The S6 and TimeBreakdown reclassifications in C4 show that route is already in use.
  - A label lag of 0.35 s or less, with the default cue-end window from attack 4, is the kind of thing a standard-mode cold reviewer is unlikely to flag.

To make this repo-verified, put the kit-builder checkout (both commits) somewhere on this machine or attach archives of it. I'd then re-check the C1 line numbers, `FROZEN_FORMAT_V1.md` 2839–2840, `validate_shotlist.py` near line 820, and `templates.tsx`.
