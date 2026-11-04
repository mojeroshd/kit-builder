# Build semantic SVG assets, not opaque decorative objects

Use the asset-catalog.template.json only for assets that need custom parts; retain existing entity IDs/source bindings. The template is DRAFT, not a second entity registry or an executable gate.

Specify: asset ID/version, entity references, semantic role, source/license/provenance, viewBox, named parts, stable identity cues, safe bounds, anchors and allowed changes. Separate container, type badge, operation control and status. Include a plausible forbidden reading.

Name persistent parts so the same part can be tracked before/after. Define correspondence and invariants before morphing; automatic path resampling cannot establish semantic correspondence. If only layout changes, call it reflow/reformat, not analysis or content transformation. Use expose/create/state-change semantics from the existing reveal contract.

Prefer inline local SVG with pinned dependencies. Keep geometry/anchors in asset coordinates and motion in the frame-driven scene. Preserve supported units/scale; do not turn data quantities into arbitrary icon proportions. Validate clipping, strokes, masks, bounds, transformed viewBox and small-screen legibility in actual intermediate frames.

Graphite is an optional authoring candidate, not a pipeline dependency. Test its actual export for stable IDs, named groups, fonts, external references and masks before adoption. A flattened SVG/image may be unsuitable for part animation. Keep editable source plus sanitized local export; apply existing asset/security/license policies. Do not import arbitrary scripts or remote assets into a render.

## Supplemental asset integrity — v13.15
Read semantic-asset-provider.md + tool-adoption-contract.md for source/version/hash/notices and part identity. Existing asset-catalog remains authority; optional tool record contains references only. Imported SVGs require existing asset/security policies (local safe input, no scripts/external fetches), exact bounds/parts and actual rendered readability. Provider switch or optimized asset bytes invalidate prior asset evidence; no hidden mutable CDN source.

## Required SVG-primary routing
Before asset/reading-region design read `svg-primary-contract.md` and `svg-layout-clearance.md`; before APIs read `native-api-adoption-v1318.md`; before handoff read `svg-flow-qa.md`. Existing module IDs, formal versions, locks, adoption boundaries and gates remain unchanged.
