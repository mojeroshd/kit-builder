> **LEGACY — retained in-kit role guidance, not the active Phase 1 front path.** Current creative and editorial direction: `docs/CHANNEL.md`.

# Optional explanatory motion parts — 0.1.0

Thin reusable SVG wrappers + presentation cue arithmetic. NOT a scene generator, renderer, release gate or automatically active production import. No new dependency, clock, font loader, preset, formal motion-plan relation enum or consent authority.

## Selective use
Prefer existing MotionStage, DepthSurface, MotionConnector, finiteProgress and settledTween. Copy ONLY needed src/explanation files into a new project's src/explanation; cueMath imports its existing src/cinema/settledMotion. Do not copy/rewrite that helper. Use a parent SVG, local Inter, the existing palette and caller-owned composition/Sequence frame. Never mix global audio seconds with local frames; use the host's existing conversion and bindings.

- IconLabel: pass a centered local SVG icon (e.g. Lucide x=-size/2,y=-size/2). Move/scale this entire group, not its icon independently. Numeric units/identity labels may need a different custom group; this is not a universal template.
- PhaseGroup: explicit enter and optional exit intervals, finite caller frame, exact endpoint opacity. It does not freeze your camera, filters or noise; existing hold rules still apply.
- TextSlot: sequential content phases, fail-fast if intervals overlap/out of order. It does not police other DOM text. Deliberate source-supported comparisons use a separate layout instead.
- Connector: straight-path directed/association/subset/comparison VISUAL modes; not new formal relation enums. Every mode displays a supported meaning label. Directed head is attached to the current tip, and scales down near zero length. Subset uses dashed/qualified connection, but some relationships require containment or a split and should use custom/existing native geometry instead. A labeled line is not proof of a true relationship.
- cueFrame: name -> existing derived local frame, explicit status/ref. Unknown/missing/out-of-range cues fail instead of guessing. Status/ref presence does not authenticate evidence; estimates remain preview-only under existing contracts.
- handoffAfter: outgoing exit STARTS at the requested anchor; it does not backdate by a fade duration. Next entry follows exit+gap. Durations are author choices, NOT universal timing defaults. Ensure enough reading time remains; no audio/timing changes to force a fit.

Example (already resolved frames, not invented speech measurements):
```ts
const anchor = cueFrame(cues, 'explanation.completed');
const handoff = handoffAfter(anchor, exitFrames, gapFrames, enterFrames);
const outgoing = {enter: existingEntry, exit: handoff.exit};
const incoming = {enter: handoff.enter};
```
Use existing motion-plan span/source/claim/reveal bindings for facts. The optional cue record is presentation-derived only. No metadata/profile version change from importing a wrapper. Protected legacy skeleton/source remains untouched. Syntax/unit/pinned temporary-host typecheck evidence is scoped; actual target build/render/font/readability/sync/encoded stability and independent AI1 media review remain UNVERIFIED until performed.

## Reading-layer safety — v13.18
IconLabel and Connector preserve old compatibility, not a new moving-type default. Do not place readable labels/amounts in an animated parent group. Prefer separate stable labels via svg-primary-contract.md and optional svg-flow-kit/StableText; their source font/decoded-media clearance must still be verified.
