# Duck/Opus 5.5 — fix-design attack (Duck.ai chat bc69abc8-e62b-4ddf-8c0a-ae607e573161, 2026-12-03, verbatim)

Design attack: cue-bound chart reveals and companion disciplines

1. Golden blast radius

The byte-identical constraint can't hold everywhere, and keeping it in one place forces an opt-in that can be half-adopted. Four separate constructions:

1a. The goldens only cover sample payloads. Take an in-use bar or stacked template whose golden payload is [40, 35, 25] (sum 100, all nonzero, no ties). The reconciler, zero-segment handling and coincident de-collision never fire on it, so the golden re-proves byte-identical. Next week an episode feeds [33.3, 33.3, 33.3] with total 100. The reconciler rewrites one value to 33.4. Rendered output for an in-use template has changed, and the proof still passed. The constraint certifies golden payloads, not the template's behaviour. For machinery changes that branch on data, like the reconciler, label clamp, de-collision and unit rule, the proof is vacuous unless the golden set is extended with adversarial payloads before the change. That means proving old output on new payloads, which no golden exists for.

1b. The plate-fit gate. Take an in-use template with a fixed plate and a sparse payload: two bars in a 1600×900 plate, about 18% occupancy. If the minimum-occupancy gate applies globally, this build now fails. A failed build is not byte-identical either. If the gate applies only to successors, it's keyed by template, so it's an opt-in.

1c. Timing emission. Old templates emit one global wipe with hardcoded constants. If the new builder computes anything for unbound elements from cue spans, even "whole-shot window, same ease", frame-index rounding of derived times will differ from the constants on some frame rates and shot lengths. One flipped frame breaks the golden. So the builder must pass unbound elements through the legacy path untouched. That makes binding a per-element opt-in.

1d. Half-adoption. Once binding is opt-in per element, "fails closed on missing binding" can only mean "missing on an element that declared it wants one". Construction: an eight-bar successor binds bars 1–3 to cues and leaves bars 4–8 unbound. Those five ride the legacy global wipe at t=0. Every binding check passes because none of the five declared a binding. A variant: reclassify data bars as chrome (axis, gridline, legend), which are legitimately unbound.

Required closure:

Adoption is per template, all-or-nothing, declared in the template's manifest.
In an adopted template, every element that encodes data must be bound.
"Encodes data" is decided by the builder (the element consumes a payload field), not by an author label.
In a non-adopted template the legacy path is a separate frozen module, and the new code can't reach it.

2. Cue binding proves synchrony, not correspondence

Construction.

Cue 3: "costs fell 12%". Cue 4: "revenue rose 8%".
Bind the revenue bar to cue 3 and the costs bar to cue 4.
Order, tolerance, label-lag and pixel before/after checks all pass. The viewer sees revenue appear while hearing "costs".
Second variant: bind all elements to the correct cues, but the payload has series A and B swapped in colour or legend. That also passes.

Machine evidence that would bind element to words. Reuse the forced-alignment word timings that already lock statement text:

Anchor keys. Each data element declares an anchor key: its series or category name and its displayed value string. The builder takes both from the payload, not from the author.
Lexical match inside the cue. Normalise the cue's aligned words (numbers to digits, a declared alias table such as "revenue" ↔ "sales"). Require that the element's key occurs within its bound cue's word span. Fail closed if it's absent.
Exclusivity. Fail if the cue's words also match another element's key and that element is bound elsewhere. This catches swaps directly: "costs" spoken in cue 3 while costs is bound to cue 4 is an error.
Value agreement. If a number is spoken in the cue, it must equal the element's displayed value after reconciliation. This also catches the reconciler conflict in §5.
Anchor-time reveal. The reveal window is keyed to the anchor word's timestamp, not to the cue's start (see §3).
Unanchorable cues. Deictic narration ("and this one…") is rejected. The script must name what it shows. That constraint falls on authors, and it's the price of provability.

What remains unproven is semantic correctness beyond lexical identity, for example the narration saying "rose" over a falling bar. You can add a sign check: direction words against the payload delta. That gets you most of the way, not all of it.

3. Tolerance stacking reproduces the condemned behaviour

Construction A: a long cue.

Cue: "Q3 revenue reached 4.2 million, its best quarter since the merger, driven largely by the new contracts in the north." That's 7.0s, and "4.2 million" is spoken at +0.9s.
The builder emits the bar's window as the cue span, 0.0 to 7.0s, eased.
The label starts at the element's start and completes at 7.35s, which is element end plus 0.35s.
All checks pass. The render checker passes too: the frame before 0.0s isn't final, the frame after 7.35s is.
On screen the value becomes legible roughly 6s after it's spoken. That's the cold-review defect: labels trailing narration.

Construction B: global wipe through a single cue.

Bind all eight elements to cue 1.
Ties don't violate "out of narration order", so nothing forbids it.
All eight reveal together in the first seconds and labels fade in afterwards. Cues 2–6 then play over a frozen frame.
This is the original dominant defect, passing every check.

Construction C: the early tolerance as a budget.

Every element may start 0.25s before its cue.
Element k+1's early start can therefore overlap element k's label completion window.
Under a short cue cadence (about 0.6s cues), three elements are mid-transition at once and the eye can't tell which one the narration means.

Construction D: the pixel checker is too coarse. "Not final before, final after" passes a reveal that reaches 99% in the first frame of its window. In the other direction, it passes a reveal that sits at 5% until the last frame.

Closures:

Key windows to anchor words, not cue spans.
Cap reveal duration, for example at 0.8s, independent of cue length.
Require the label to be legible (above an opacity threshold) by the anchor word time plus a δ.
Cap data elements per cue. Usually that's one, unless the cue names several keys and those keys are spoken in sequence, in which case they're staggered by word time.
The render checker samples at the anchor time plus δ and asserts the label is legible. Before/after alone isn't enough.
Add a freeze check: the maximum interval with no element transition while narration words are being spoken.

4. The old names stay loaded

The path.

An episode planner, human or model, asks the registry for "a waterfall".
The registry resolves by name or description.
WaterfallChart matches exactly: canonical name, shortest, first alphabetically, cited in the existing docs and examples.
WaterfallChart2 (or WaterfallChartV2) ranks second or is never seen.
The original's validator passes, because the defects are "on record", not enforced.
The episode ships with the global wipe.

There are other entry points too: copy-pasting an old manifest, or a template-selection prompt or few-shot example that still names the original.

What closes it. None of the eight was ever used. No episode depends on them, so no golden needs protecting. Retiring them costs nothing:

Tombstone in the registry. The name stays reserved, can't be selected, and isn't listed. Any new manifest that references it fails closed, and the error names the successor.
No alias redirect. Silently mapping the old name to the successor is a modification in place by another route. It also hides the change from anyone reading old manifests.
Purge from the selection surface. Remove the originals from docs, examples, prompts and search indexes. Otherwise selectors keep proposing them and hit the tombstone.
General rule for templates that are in use. Pin the original only to the specific frozen episode manifests that already reference it, as an allowlist. Everything else is tombstoned.

"Defects on record" without enforcement isn't a disposition.

5. What this doesn't fix, and what it introduces

Not fixed:

Near-equal flat bars. Nothing in the design touches encoding. Plate sizing, binding and reconciliation all leave 41 vs 43 indistinguishable. This needs one of: a minimum visible delta gate (a pixel difference per unit difference), a mandated direct value label, or a rule forcing a different chart form when the range-to-magnitude ratio falls below a threshold. Truncated axes are another option, but they bring their own honesty rule.
Zero-value segment. The reconciler fixes sums, not rendering. A zero still produces a zero-width segment and a broken-looking bar. This needs an explicit zero glyph or tick plus a label, or exclusion with a footnote, and a validator rule requiring one of them.
Coincident slope endpoints. De-collision separates the labels, but it doesn't say which label belongs to which line. Displaced labels need leader lines or colour-matching to their line, and the checker has to verify that association.
The layout engine crash. Making the validator envelope equal the layout fit routine stops this caption. The engine still crashes, rather than returning an error, on any input the shared routine mis-measures. Example: the validator and the renderer resolve different fonts or fallback glyphs, so the "one code path" diverges on its environment. Pin the font set and make the layout engine fail with a typed error.
Face occlusion from unrecorded faces. Placement driven by recorded face boxes doesn't cover photos without records, video with moving faces, or faces that are present but undetected. The gate needs to fail closed when a photo plate has no face record, not pass.

New defect classes the mechanism introduces:

Reconciler versus narration. "33.3%" is spoken and 33.4 is displayed. The display reconciler creates exactly the mismatch word-sync exists to prevent. Reconcile the script as well, or forbid narrating values the reconciler can perturb.
Unsatisfiable gate conflicts. The occupancy gate can force a plate large enough to hit a face box. Edge clamping can push a label into a de-collision group. No precedence is defined, so the builder either fails nondeterministically or one gate silently wins. Define a priority order: face-safety, then legibility, then occupancy.
Relocated freeze. If narration continues after the last bound cue, the frame freezes again. Nothing bounds the dwell time after the last reveal.
Narration coupling. Charts can't build until narration is sealed. A re-recorded line shifts every window, so any golden of an adopted template now depends on audio. The golden needs to pin the cue-span manifest, or it isn't reproducible.
Unit-rule awkwardness. Forcing one unit can produce "0.0085 B" or "1,200 M". It needs a precision and readability rule, or permission to split the chart.
Cue granularity becomes a script constraint. One element per anchor means scripts written in long sentences either fail or produce stacked reveals (§3B). Expect authors to fragment narration to satisfy the validator. That's a real cost, and it should be decided on purpose rather than discovered.

Bottom line: the mechanism proves timing against cue boundaries. The defect was timing against words, and boundaries plus tolerances let every condemned behaviour back in. Key everything to anchor words, enforce correspondence lexically, adopt per template rather than per element, tombstone the originals, and add explicit rules for flat bars, zeros and crash safety, which this change set doesn't address at all.
