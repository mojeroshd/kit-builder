> **LEGACY — retained in-kit role guidance, not the active Phase 1 front path.** Current creative and editorial direction: `docs/CHANNEL.md`.

# Canonical svg-layout policy sources

Edit these retained contracts here, then run `python run.py build`.
Blocks are exported byte-for-byte to their compatibility paths. Existing precedence is unchanged.
Do not edit block boundary markers. Relative links describe the exported reading context; use `where` to resolve a destination.

<!-- MODULE: svg-flow-qa.md -->
# SVG flow and text QA — bounded, actual evidence

Before full render: validate path syntax, finite coordinates, named parts, intended direction, actual label/effect extents and intermediate/swept clearance. Check measure-before-font-readiness and transform-order mistakes. Inspect possible collision rather than treating a bounding-box warning as proof.

After actual render: inspect consecutive frames during nearby movement/reveal as well as settled reading holds. Capture native + target-phone scale; verify glyph geometry is stable, no aliasing/clipping/opacity collision, no connector/halo under reading regions, correct joins/heads and supported quantities. Source PNG checks and decoded-video checks are separate capture artifacts: do not claim PNGs were encoder-consumed buffers without evidence.

Exact pixel equality, displacement/centroid diagnostics, perceptual legibility and semantic understanding are different tests. Lossy-codec RGB differences alone are not geometric jitter; tiny measured displacement is scoped diagnostic evidence, not proof that all glyphs/devices/player scales are stable. Existing check_motion_hold.py exact-hold assertions stay unchanged; a new text diagnostic never overrides them. Keep real frame IDs, ROI/native coordinate transform, fps/font/browser/capture/codec/hash provenance and tested limits. Never auto-enable GOP1, install dependencies or raise tolerances to pass.

Render representative current target evidence before adopting an optional helper/package; preserve normal gates. Independent AI1 actual-media review and style consent remain separate from producer code/render tests. The release's synthetic probe is not an episode, audience test, history check or deployment acceptance.

For bounded revisions follow svg-primary-contract.md: required overlap/jitter fixes only; optional polish does not reopen approval. Stop on unresolved blockers without certifying publication.


## Required v13.19 focus routing
Read `single-focus-contract.md` before storyboard, animation or meaningful revision; all focus, attention coverage, timing and QA requirements remain mandatory. Technique/dependency selection additionally requires `research-adoption-v1319.md`, never installation authority.

{{shared:shot-typography-routing}}
## Mandatory orphan-container prevention
Before future storyboards/renders, reject empty inner cards/capsules/placeholders without supported explanatory purpose. Reveal shell and meaningful content together; delayed quantities must not leave an unexplained shell. Inspect every unique state and entry/build/quantity/exit boundary at native and phone scale, including decoded final-media samples. Font-loaded owning-box, icon/text, connector/text and swept-clearance checks supplement—not replace—visual inspection. Never equate automated zero findings, successful rendering, six test scenes or owner cosmetic acceptance with whole-video independent approval. Keep cash, stock, guarantees, collateral and reporting boundaries visually distinct. No persistent technical overlays. Preserve accepted audio/cues and artifact hashes; do not mutate source during capture. Stop obsolete jobs before resume. If inspection tools fail, report unchecked coverage, not PASS. Existing gates and independent-role responsibilities remain unchanged.

<!-- END MODULE: svg-flow-qa.md -->

<!-- MODULE: svg-layout-clearance.md -->
# Keep labels, symbols and flow lines out of each other

No path API is a layout solver. Validate in a common SCREEN coordinate system at native target resolution. Use actual font-loaded DOM/SVG metrics (`getBBox` + effective `getScreenCTM`/DOM rect), not string-length estimates. A path's mathematical bounding box omits stroke width, joins, arrowheads, masks/filter reach and shadows; include conservative painted/effect extents. A conservative rotated AABB overlap is a warning, not proof of visible collision.

- Reserve protected reading regions with an explicit project-selected padding in target pixels; no universal6px/8px threshold. Do not run connectors, rings, shiny sweeps or moving high-contrast surfaces through/behind these regions. Separate transform layers alone cannot stop a connector crossing text.
- Give every relation source/target anchors, supported direction, route/corridor and head/shaft identity. Label connectors in separate stable slots, not the moving group. A directed head samples the CURRENT curve tip/tangent. Hide/fold the head near zero path length.
- Route around label rectangles; don't erase a relation by shrinking its text. Prefer simple orthogonal or gentle curved detours and an unambiguous termination. Crossing unrelated paths must not imply a junction: reroute or explicitly separate; reserve visual joins for actual connections. No auto-drawn unsupported extra branches.
- Audit entire swept bounds, not just first/last screenshots: entrance, mid-reveal, moving tip, camera change, branch, effect peak, exit and post-settle. Start/finish-clear geometry can still collide halfway. Endpoint anchors are shared, never approximate independent coordinates.
- Check labels against one another and props against labels, including opening roofs, window strokes, folds, extended arrowheads and filter radii. Repeat at intended phone/player scale.

Optional svg-flow-kit/math.ts provides conservative rectangle and polyline-segment/rectangle checks plus affine bound transforms and current-tip heads. It only checks supplied SCREEN geometry. It does not parse arbitrary curves, measure fonts, solve routes, verify semantics or certify a whole frame. Use real sampled/painted curve bounds and rendered midframes; never hide a FAIL by increasing tolerated error. The helper is not an executable publication gate.

{{shared:shot-typography-routing}}
<!-- END MODULE: svg-layout-clearance.md -->

<!-- MODULE: svg-primary-contract.md -->
# SVG-primary craft — v13.18

Operator-requested asset policy: prefer custom local SVG/React domain props with named parts for draw-on, assembly, state change and flow. A ready-made Lucide icon is itself SVG; this preference concerns semantic part-level authoring, not one file format versus another. Lucide remains the only ready-made icon-package fallback, not the primary scene engine. Use it when a compact static marker is clearer/cheaper. No blanket redraw quota or icon ban. Maintain faceless/safety/brand/data/audio contracts.

Before geometry choose the supported relation and entity identity from EXISTING motion-plan/asset fields. Do not create a second entity or facts registry. Preserve entity counts, quantities, exclusions and original narration/timing. Draw-on of a house can mean illustration, not literal building construction; label/disambiguate when needed. An arrow/path is not evidence of money transfer, causality or a percentage.

## Named parts and phases
Record separate body/roof/window/door, shaft/head, document/status and labels with stable anchors. Prefer one continuous stroke per timed part. Multi-M paths need explicit subpath scheduling: one global dash reveal does not establish a meaningful per-part order. Decide endpoints, direction, closed-path seam, joins, fill/mask timing and readable payoff. Surface fill is separate from drawing a line, never an accidental closed-path fill. Reflow is not entity transformation. Unknown topology/correspondence means no morph adoption.

Use existing frame/Sequence clock and finiteProgress/settledTween. No CSS timers, wall clocks, new animation engine, idle drift or mandatory particles. Numeric values remain discrete supported values, not invented intermediate rates. Freeze effects at reading holds; camera/object motion supports the event, not a spectacle quota.

## Two layers
World/shape motion belongs to the graphics layer. Readable labels/amounts belong to a native-resolution screen-space overlay with fixed anchors, sizes and weight during reading, local font readiness, no inherited animated scale/rotation/blur. Opacity-only entrances settle. Integer final/native anchors may be chosen; do NOT round every moving shape frame. Use existing MotionStage.overlay when suitable. Existing optional IconLabel/Connector groups are legacy compatibility utilities, not safe moving reading-layer defaults.

Read svg-layout-clearance.md before layout/animation; native-api-adoption-v1318.md before any new API/package. Read svg-flow-qa.md before evidence handoff. Optional ../svg-flow-kit is selectively reusable, NOT automatically imported into EPISODE_SKELETON. Primary catalog0.2.0/core0.4.0/profile/direction/stagecraft/formal schemas remain unchanged. No new publication gate or silent legacy migration.

## Scope / closure
AI2 builds and self-QA; AI1 independently reviews actual required media; user approves style. Use one focused preflight plus one actual-media review; a third round only for a demonstrated unresolved blocker/new regression. This is a revision budget, never permission to waive mandatory gates or publish with a blocker. No findings quota, full rerender for optional polish, or escalating research/tool installs without a concrete need. Defaults retain required evidence; risk-based external supplemental model review is not a mandatory Gemini dependency.


## Required v13.19 focus routing
Read `single-focus-contract.md` before storyboard, animation or meaningful revision; all focus, attention coverage, timing and QA requirements remain mandatory. Technique/dependency selection additionally requires `research-adoption-v1319.md`, never installation authority.

{{shared:shot-typography-routing}}
<!-- END MODULE: svg-primary-contract.md -->


## Actual output review, not just declared boxes
Inspect actual early and settled states and samples decoded from the delivered file when media work is authorized. Wrap long labels in native text; ensure dates sit over their intended event labels, not merely near a timeline. A distinct-state hash map can identify repeated identical screenshots, but report actual images viewed, not independent review of every scene or motion frame. Re-render/review only affected source states; retain source/audio identity and disclose experimental scope separately.
