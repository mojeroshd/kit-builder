> **LEGACY — retained in-kit role guidance, not the active Phase 1 front path.** Current creative and editorial direction: `docs/CHANNEL.md`.

# Runtime integration

Use `MotionStage`, `DepthSurface` and `MotionConnector` exported from `src/cinema`. They are native React/SVG components using existing Remotion and local Inter. Import `finiteProgress`/`settledTween` for exact endpoint animation. No new dependency or lockfile update is needed. Do not run npm install or remotion upgrade.

`MotionStage` takes `camera={{x,y,scale}}` in composition pixels; calculate states from explicit frame intervals. It applies the transform to the scene, not the screen-space source labels. Place source/identity text in its `overlay` prop. Keep overlay labels outside parallax. `DepthSurface` provides one shallow extrusion, not repeated shadow icons. `MotionConnector` reveals a directed relation with a finite progress value; its arrow does not prove causality or volume.

Plan in composition-local frames. Use `useSync(props)` and existing `sync.at('span.id')` for the start of new visible facts and `sync.progress()` for reveal. Generic native SVG/components are not all recognized by the existing JSX sync scanner: AI1 must explicitly audit their span anchors from motion-plan and source; do not claim automatic coverage of custom quantitative marks. Prefer existing guarded data primitives for quantitative evidence.

The cinema gate counts a real `<MotionStage>` from `../cinema` as a directed engine alongside legacy CinemaShot/CinemaCanvas. It still enforces coverage, shot-file density, duplicate/template rules and existing data/sync gates. Keep cinema.json vocabulary honest: push-in/pull-out/truck/data-front may describe their screen-space equivalents; `locked-drift` is a legacy name, not permission for residual drift. Add explanatory notes; don't label a static view as an orbit. Resolve a vocabulary mismatch rather than bypassing it.

Existing Main/skeleton fixture is retained as a legacy compatibility example, not a newly designed episode. Set meta.motion_profile = 'explanatory-dark-gold@0.1.0' only when the actual project includes a complete motion-plan.json. Missing adopted profile files block QA. The shipped template is intentionally DRAFT and must fail until real windows/spans and holds are supplied.

The skeleton disables frame-varying global FilmGrain when motion_profile is declared; legacy episodes retain their previous finishing. Declared holds must exclude active transition/lead/tail overlap. Replacing Episode.tsx requires preserving this switch or an equivalent exact-hold policy.

## Named cue / phase reuse — v13.17
Prefer existing useSync/timing, MotionStage/finiteProgress/settledTween/MotionConnector. For same-slot text, icon-label grouping or explicit after-sentence handoffs, optional ../explanatory-motion-kit may be copied selectively into a NEW project's src/explanation. It imports ../cinema/settledMotion from the existing project; it does not add a clock, font loader, dependency or frame-rounding rule. Named cue records are derived and evidence-qualified; declaration does not validate listening. Legacy skeleton bytes are intentionally unchanged. Unit/type tests are not target rendered integration.

## Required SVG-primary routing
Before asset/reading-region design read `svg-primary-contract.md` and `svg-layout-clearance.md`; before APIs read `native-api-adoption-v1318.md`; before handoff read `svg-flow-qa.md`. Existing module IDs, formal versions, locks, adoption boundaries and gates remain unchanged.

{{shared:shot-typography-routing}}
