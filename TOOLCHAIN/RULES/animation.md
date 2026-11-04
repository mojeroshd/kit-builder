# Canonical animation policy sources

Edit these retained contracts here, then run `python run.py build`.
Blocks are exported byte-for-byte to their compatibility paths. Existing precedence is unchanged.
Do not edit block boundary markers. Relative links describe the exported reading context; use `where` to resolve a destination.

<!-- MODULE: attention.md -->

**Current required:** Read `VISUAL_DIRECTION.md`, `COMMERCIAL_MOTION.md` and the current `STYLE_REFERENCE` before new visual work. `STYLE_REFERENCE/REFERENCE.json` selects the sole current clip; earlier clip files are not required. Single focus means purposeful staged motion with settled reads, NOT a fade-only slide deck. The finite Motion adapter now supports actual geometry action.
# Attention direction — contract 0.2.0

## Intent
Assign one dominant *inference target*, not necessarily one moving object, to each local frame interval. Recognition, change and payoff-reading are jobs, not a compulsory three-shot layout. Repeat cycles when a mechanism needs them; static comparisons can earn a quiet read. Never force motion merely to fill a phase.

## Per-window attention[]
Declare start/end (local frames, end exclusive), phase (recognize/change/read), focus (stable entity or group id), primary_cue (object/camera/data/label/none), and supporting_cues (channel + concrete reason). Cover local_duration_frames exactly, in order, without gaps/overlap. Final interval must offer a readable payoff. Define focus groups explicitly; compare can focus a pair on the same plane.

Same-target camera tracking is exceptional and must keep the reading layer fixed. The required single-focus contract permits linked parts of one event, not competing independent motion. Unrelated cues stay still; a generic 'cinematic' reason is insufficient. Changing a value while simultaneously introducing a label and reframing the comparison risks competing tasks; stage them unless tracking/reveal actually clarifies the same inference.

Exact holds still freeze every pixel in their declared scope. An attention timeline states design intent; it does not prove gaze, motion execution or comprehension. Keep transitions/lead/tail ownership explicit. Quantitative values/scales never become camera tricks.

## Practical test
For each interval answer: Where should the viewer look? What should be learned there? Which visible change wins attention? What stays fixed? What competing cue can be removed without losing meaning? The last question is a design ablation, not permission to remove qualifiers, sources or identities.


## Required v13.19 focus routing
Read `single-focus-contract.md` before storyboard, animation or meaningful revision; all focus, attention coverage, timing and QA requirements remain mandatory. Technique/dependency selection additionally requires `research-adoption-v1319.md`, never installation authority.

{{shared:shot-typography-routing}}
<!-- END MODULE: attention.md -->

<!-- MODULE: reveal-contract.md -->
# Reveal and presentation contract — stagecraft 0.1.0

For every semantic entity in the existing entities[] registry, author one reveal_plan entry: entity_id, role, first_visible_frame, fully_visible_frame, visibility_semantics (expose/create/state-change), reason_now, exact owned span_ids, claim_refs, source_refs and must_not_imply[]. Bound first/full visibility inside the local window. Existing entities, span/source/claim bindings remain the single source of truth; do not create a second speculative registry or rewrite locked narration.

Distinguish the picture appearing from the depicted object being created. A drawn boundary may imply a newly established rule; a pulse beginning at a junction may imply an instruction source. Record presentation_events with finite start/end, known target_id and origin_id (or viewport), operation (reveal/highlight/move/morph/contain/camera/add-mark), meaning, why_now, claim_refs and must_not_imply[]. Include every salient mark/state/motion, not just newly appearing objects. A uniform state cue may be safer than propagating draw-on for a selected outcome; choose based on actual semantics, not a universal effect ban.

protected_entities[] names future semantic referents that must remain invisible until their own first_visible_frame. It is a planning dependency, not an executable mask or certified occlusion. Renderer implementation must protect overlapping strokes/fills/shadows and be reviewed at frame immediately before visibility, first visible, fully visible and event endpoints. For raster regions use exact source-pixel regions; for SVG use actual masks/clip/layer identities. No arbitrary coordinate guesses. Camera reveal must not prematurely expose hidden content.

New/adopted projects declare meta.motion_stagecraft_version and plan.stagecraft_version as 0.1.0 alongside direction 0.2.0. Legacy undeclared projects stay readable and are never restamped. The structural gate checks reference consistency and intent only. AI1 verifies actual media, masks, timing, source truth and necessary text. Do not import a text ban, a drawing hand, fixed scene lengths, or an entire third-party workflow.
<!-- END MODULE: reveal-contract.md -->

<!-- MODULE: single-focus-contract.md -->
# Single focal event — required craft contract, v13.19

One meaningful primary visual event at a time. This is the default for NEW work and meaningful visual revisions, not a command to re-render accepted episodes. It supersedes conflicting legacy advice to add simultaneous independent cues or perpetual ambient motion. Higher-priority identity, locked narration/timing, quantitative fidelity, schemas and gates remain unchanged.

## What counts
A focal event is one viewer task with one supported relation and payoff, not one SVG node. A bar and its exact-value label, the parts drawing one house, or a missing segment and its amount may co-animate when they explain that SAME event. Naming two unrelated changes as one group does not make them one task. Already-visible context can remain visible and still.

Finish the primary event, settle exactly, then allow the needed quiet reading before the next event. No universal seconds/animation-count quota; budget from the locked speech and actual legibility. If it does not fit, simplify/remove optional decoration or change the visual segmentation, not the narration/speed. Do not delay a cue past its spoken concept merely to fill a queue.

During that event keep unrelated objects, labels, background particles, loops and camera moves still. Same-target tracking is exceptional, justified in the plan, and cannot transform the reading layer; default to moving the object OR camera, not both. No compulsory always-mid-motion rule. Quiet reads are intentional; liveliness comes from purposeful formation and continuous meaning, not idle drift.

## Scheduling, not a second clock
Use the existing motion-plan and attention[] as authority. attention[] STILL covers the full local duration exactly, without gaps/overlap, including recognize/read/hold phases. Motion-event intervals are only a derived view and may have quiet gaps. Bind named events to existing span/phrase references, one chapter-local frame clock and the existing rounding policy; apply source/local offsets once. Record target, parts, start/end, spoken anchor, what stays fixed, and payoff/read interval in the existing plan/notes. No new registry, schema version or publication gate is introduced.

Every event has finite endpoints; evaluation at a random frame must not depend on the previous frame. Scheduled active windows use [start,end); end is settled. Optional focusSchedule.ts checks declared temporal overlap only. It cannot detect unlisted motion, validate semantic grouping, measure gaze or authorize publication. Review the actual scene too.

## Speech and quantitative reveals
Do not reveal an amount, its equivalent bar extent, rank or gap before the corresponding spoken claim. Use the actual approved audio/word anchor where available, not a guessed script duration. Labels/context can arrive first when they do not disclose the pending result. Word alignment remains a candidate until spot-checked; estimated, ASR-derived and manually verified times must be identified honestly. Never change source audio, values, units or timing to fit animation without approval.

## Semantic construction and stable reading
Prefer custom SVG with recognizable labeled objects and finite path reveals, not abstract unexplained geometry or interchangeable topic-icon cards. Draw parts in a useful order, then stop. Keep native screen-space text stable; no inherited camera/object transform, rough glyphs, wobble, blur or continuous scaling. A static seeded rough contour is not temporal jitter, but remains an optional approved style, never default for charts/text/axes.

Show differences on the original common scale when possible: needs vs revenue with the missing segment extending the revenue to the need. Preserve approximate-value qualifiers; do not imply exactness, payment, construction progress or causality that the sources do not support. Geometry cannot be repaired by adding disclaimers alone.

## Practical checks and closure
For each event: Where should I look? What changes? Why now in the narration? What stays fixed? What is the readable payoff? Inspect the event start/middle/end plus consecutive reading frames at native and intended player scale. Check actual font/painted/swept bounds, not only anchor points. Review meaningful seams for opaque ground/flash, causal continuity and safe clearance. A decoder error, empty/partial output or missing font is NOT a pass.

Existing technical and independent-review ownership remain. User approval of the Chapter8 focus sample supports this style choice only, not historical accuracy, every future asset or publishing. Follow existing bounded revision/stop rules: one scoped correction pass and targeted verification; optional polish does not open endless audits. Unresolved material blockers stop delivery; do not silently waive them at a round limit.

{{shared:shot-typography-routing}}
For `authored-explanatory-svg@1`, this contract and SVG profile contracts define visual failures. Legacy-cinema continuous ambient motion and three-static-frame hard-fails do not apply; preserve readable holds.
<!-- END MODULE: single-focus-contract.md -->

