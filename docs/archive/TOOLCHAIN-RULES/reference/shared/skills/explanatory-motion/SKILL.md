---
name: direct-explanatory-motion
description: Design and independently review image-first 2D/2.5D explanatory motion, reusable across domains; apply before storyboard, restyle, animation and visual QA.
version: 0.4.0
---
# Direct explanatory motion

## Authority and inputs
Read agent-root `MOTION_SYSTEM.md` first. Preserve channel identity, safety, narration fingerprints, claims, qualifiers, span IDs, quantitative values/units/scales and timing. This skill changes visual direction only. Missing evidence means DRAFT, never approval by inference.

## Selective loading
Read semantic-pattern-contract.md before selecting storyboard/meaning; then module-routing.md + modules.json metadata. Keep core contracts active; load only task-specific references/examples. Load icon-roles.md/svg-assets.md before icon/SVG design, camera-purpose.md before camera moves, and constrained-revisions.md before editing. Read examples.md/examples-index.json before adapting a reference. Record selection with the optional template; it is not an executable publication gate.

## Procedure
1. Write the viewer's intended inference in one sentence; identify the supported relation, not the topic icon. Distinguish transfer, selection, transformation, accumulation, constraint, comparison, hierarchy, feedback and time change. An arrow is not a universal grammar: reserve it for a sourced direction/relation.
2. Define initial state, causal action (only if supported), and readable payoff. Use literal familiar objects/icons, grouping, containment, separation, occlusion/reveal or aligned data marks. If motion cannot encode the distinction unambiguously, add the minimum necessary qualifier/label. Do not hide identity, units, exclusions or source evidence to win a word-count target.
3. For new projects declare `motion_direction_version: "0.2.0"` in meta and `direction_version: "0.2.0"` in the plan; load visual-verbs.md/verb-contracts.json, attention.md and misreading-tests.md. Supply a supported verb contract, explicit entities/identity cues, attention intervals and misreading hypotheses for each window. For new/adopted projects also declare stagecraft 0.1.0 in meta and plan; load scene-grammar.md/reveal-contract.md and complete the scene grammar, entity reveal plan and presentation-event audit. Legacy 0.1 plans are read-compatible, never silently migrated. In `src/data/motion-plan.json` bind each cinema window to exact span IDs, claim/source references, relation, expected inference, encoding risk, necessary text and motion intervals. This is a sidecar: never rewrite the locked spans to suit visuals. Cite packet references here, human-readable source names on screen.
4. Choose composition from meaning: shared baseline for comparisons; nested regions for ownership; a gate for constraint; before/after for transformation; timeline for change; connected path for transfer. Reuse components, not a whole-frame template. Preserve existing layout/shot/transition gates.
5. Direct attention before spectacle. Plan camera state A → B with a reason and finite start/end; settle to an exact endpoint. Move either the camera or the focal object strongly, not both. Parallax may separate layers, never distort quantitative comparison. Use depth on meaningful surfaces; keep numbers/labels frontal. No idle drift after settle.
6. Implement using local assets and pinned Remotion. Read `runtime.md` for APIs, `qa.md` for evidence. Prefer smooth finite easing with explicit endpoints. Freeze all transforms, blur, opacity, filters, textures and lights during declared holds. Do not pixel-round every moving frame; that causes stepping. Snap only a deliberately chosen final state when appropriate.
7. AI2 runs technical self-checks, renders representative evidence and packages hashes. AI1 independently checks semantic legibility and actual media; only the user approves a new style sample. For adoption/restyle obtain a representative 30–60 s sample approval before full rollout; a requested 10 s experiment is not full-episode approval.

## Resources (load only when needed)
- `preset.json`: versioned current theme/direction preferences, not semantic facts.
- `patterns.md`: selection criteria and misuse cases across domains.
- `runtime.md`: exact-endpoint helpers and MotionStage API, dependency compatibility.
- `qa.md`: source-vs-codec diagnosis, review ownership and honest evidence boundaries.
- `motion-plan.template.json`: deliberately incomplete DRAFT example; replace every placeholder.
- `decision-log.md`: accepted preferences, observed behavior and untested hypotheses.

## Mandatory task contracts
For task selection use `module-routing.md` + `modules.json` and the current task table in agent-root `MOTION_SYSTEM.md`. Load the applicable contract bodies, not just their summaries. Preserve all core requirements; missing/contradictory resources keep DRAFT/UNVERIFIED.

- Approval/rollout/hold evidence: `audit-binding-contract.md`, `source-input-boundary.md`, `runtime-resolution-contract.md`; no unbound consent or declaration-only executable witness.
- Native/tool changes: `native-compatibility.md`, `native-remotion-craft.md`, `tool-adoption-contract.md`, `tool-adoption-catalog.json`; no installation/upgrade or candidate-integration permission from this skill.
- Capture/evidence: `capture-path-provenance.md`, `diagnostics.md`, `research-adoption-v1316.md`. Requested settings are not actual capture proof. `renderer-fixture-spec.md/json` remains DESIGN_ONLY/NOT_RUN.
- Planning/revisions (v13.17): `reusable-explanation-workflow.md`; optional kit/templates use existing semantic fields and runtime clock, never substitute for current target preview or independent review.
- Asset/reading-region design: `svg-primary-contract.md`, `svg-layout-clearance.md`; APIs: `native-api-adoption-v1318.md`; handoff: `svg-flow-qa.md`. Keep text stable and inspect painted/swept intermediate geometry; optional svg-flow-kit is not auto-imported.
- Storyboard/animation/meaningful revision: `single-focus-contract.md`; technique/dependency selection: `research-adoption-v1319.md`. Research grants no installation authority.

{{shared:shot-typography-routing}}

New-work typography uses `typography-preset.json`; the protected legacy `preset.json` does not override it. Primary catalog 0.2.0 / core 0.4.0, palette/profile 0.1.0 and independent direction/stagecraft/binding/runtime versions remain unchanged. Optional planning records are pointers, not new formal enums, entity registries or publishing gates. Structural PASS cannot prove factual support, gaze, motion execution or comprehension. Historical studies, one-viewer observations and prior sample approval do not transfer to changed media. AI2 self-QA, independent AI1 actual-media review and scoped user style consent stay separate.


## Required episode-learned craft
Before storyboard, reveal/connector revisions or excerpt/media review, read mirrored explanatory-motion `entry-connection-readable-tail.md` (skill-local file of that name). Whole-entity entry, typed/anchored connections and actual post-settle readable endings are mandatory. Source closure, stills and structural checks do not constitute current moving-media acceptance.
