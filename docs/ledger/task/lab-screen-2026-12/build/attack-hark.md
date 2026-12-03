# Hark — fix-design attack (owner-forwarded 2026-12-03 18:11 EST, verbatim)

Heads: kit `main` @ `6e274e99`, `lab/screen-2026-12` @ `e39b6bbc`. The pack is verified: 11/11 sha256 match, and the design, lab record and shotlist are byte-identical to the repo. The design actually lives at `docs/ledger/task/lab-screen-2026-12/build/fix-design.md`.

## Claims

**C1: REFUTED (on context).**
- Quotes (i) `DECISIONS.md:2753`, (ii) `:2767`, (iii) `FROZEN_FORMAT_V1.md:2839-2840` and (iv) `DECISIONS.md:2631-2632` are all verbatim.
- But "none of the eight has ever shipped" is false. **MoneyFlow** is in E8 (`e8-panic-1792/shotlist.json`, E8_12, sealed `final_package`). **MoneyFlow + SlopeChart** are in E9, which was published (`DECISIONS.md:2673`). Neither is on the design's protected in-use list.
- (iv) also has more force than the design admits. `src/` (layout.mjs, templates.tsx) is excluded from the only C35 exception, so **Route A has no existing legal basis** without a new owner exception.

**C2: REFUTED (in part).**
- One window per chart is confirmed: `chartWindow` `layout.mjs:462-476`, `pushChart` `:590-601` (one `drawFrames` at `:599`), validator `check_chart_window` `validate_shotlist.py:816-838`.
- But per-element timing already exists in the paint. `templates.tsx:865` defines `stag(i)`, used for MoneyFlow `:885`, Waterfall `:1022`, Donut `:1064`, TimeBreakdown `:1075` (the M17 root) and Timeline `:1106/1111`. UnitGrid `:1086`, Slope `:1040-1041` and DualLine `:1003` also time per element. One shared label fade `(u-0.55)/0.45` sits at `:863`/`:1128`.

**C3: CONFIRMED (scope wider).**
- The validator only counts characters: `validate_shotlist.py:2735-2737` against a cap of 70.
- The layout fits by width: `fitText` (`layout.mjs:96-108`) via `:566-569` into `capMaxW` (`:558-564`), which depends on the credit, `props.source` (`:315`).
- Measured: 64 characters is **881.5 px at 24 px against 772**. AreaCompare, which is in use, shares the same path (`:3381`).

**C4: REFUTED.**
- "17" means 15+2 from the samples triage, but the parenthetical describes 26 items.
- The per-template header counts disagree with §3.9 for all eight templates. There are 7 Route-B rows, not 8 (DualLine has none).
- Quiet reclassifications: **TimeBreakdown S4** (the slab half was dropped) and **S6** (moved to a checklist with no gate).
- M13 and M10 are "fixed" only by optional props.
- One fix has no finding behind it: Waterfall's mid-animation connectors.

## Attacks: all 8 succeed

1. **Golden radius.** Goldens are a single frame, `frame:150`, and every reveal ends by 2.4 s. Byte-identical goldens are blind to any change in `stag` or `fade`, which drive AreaCompare and BarChart. Half-adoption also works: declare the donut total as "furniture" and it shows from frame 0.
2. **Cue binding.** Swap the 15 and 12 segments between their cues and every §2.3 check passes. *Remedy:* an anchor word span per element, matched by number normalization or two shared content words, with timing taken from the anchor's ASR.
3. **Old names.** The contract still exists, so the validator accepts it, and sunset has no code. D-3 only documents the path. The E13+ BarChart ban (`validate_shotlist.py:1761-1782`) is the closing pattern to copy.
4. **Tolerance stacking.** An element may start at cue end and draw time is uncapped, so labels ~4 s late pass. Today's fade already passes §2.3.4. The tolerance needs to be per element and anchored to the word.
5. **Reconciler.** These templates have no claim binding, and the 0.5% total tolerance hides a claim of "$182M". Largest-remainder **can't be built**: `valueTextConsistent(58.54,"$58.6M")=false`.
6. **Zero marker.** A value of 0.4 with text "0" passes the binding and paints about 0.56 px. No width floor exists. Layout should own one, measured at 540p.
7. **Face livelock.** Face enumeration runs *after* layout in preflight. Faces move with camera drift. lab-2 forbids changing the backing. No verdict records the no-placement case.
8. **F-1 drift.** Fit is resolution-dependent: a 22 px label floor applies, recorded at `still_preflight.py:711-713`. Fit also depends on each shot's credit. It must be derived per shot at both 1080p and 540p.

## New defects

- DualLine's M6 fix, and any "A" fix that applies to an old name, is an in-place change. The design contradicts its own §1.3 ruling.
- §2.3.6 is unsatisfiable when an element starts early within its tolerance: the "before" window is empty.
- §4.5 can be passed with specimen-tuned fixes, because lab-2 reuses the same data and the lab-only label stays the triager's choice.
- §4.1 (same backings) conflicts with §4.5 (face PASS).

## Verdict

**ADOPT WITH AMENDMENTS.**
- Get the owner's C35 exception for Route A first.
- Add MoneyFlow and SlopeChart to the protected set.
- Use multi-frame goldens and re-render the shipped shots.
- Bind each element to its anchor words.
- Drop largest-remainder.
- Add a pixel floor for zero markers.
- Run a face stage before layout.
- Derive the caption envelope per shot at both resolutions.
- Give DualLine a successor.
- Add new test fixtures for lab-2 beyond the lab-1 cases.
