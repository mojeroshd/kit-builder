> **LEGACY — retained in-kit role guidance, not the active Phase 1 front path.** Current creative and editorial direction: `docs/CHANNEL.md`.

# Channel constraints over bundled skills

`CHANNEL_IDENTITY.md` overrides this document, including every visual constraint. No operator exception may
override its hard bans without an explicit canonical identity revision.

These constraints **win** over any upstream skill text under `remotion-best-practices/`, `emil-motion/`,
`cinematic-motion/` or `premium-dark-3d/`.

## Hard bans
- No human characters, presenters, mascots, hands, silhouettes or photoreal people
- No photorealism anywhere (including Google Photorealistic 3D Tiles / Cesium photoreal basemaps, as main look or inset)
- No stock footage
- No still-image slideshow production path
- No internal research ids (CLM/CALC/SRC/NUM) on screen; show human-readable source names
- Ready-made icon fallback: local `lucide-react` only; custom SVG props/part animation are primary under the canonical v13.18 asset-policy revision.

## Allowed (v13.6)
Image-first native SVG/React 2D and restrained 2.5D are the default. Read MOTION_SYSTEM; 3D below is optional, not a requirement.
Stylised physically based 3D (graphite/titanium/glass), virtual cinematography (camera moves, depth of field,
bloom, grain, letterbox), trailer-style transitions and SFX. "Cinematic" means the camera and the edit — it never
means photoreal footage or real people.

## Maps / geospatial
Schematic maps, trade-route and territory overlays, abstract terrain, and non-photoreal basemaps are OK.
If a skill demonstrates photoreal 3D tiles, treat it as **out of channel**. There is no inset exception: photoreal imagery is banned by `CHANNEL_IDENTITY.md`.

## Motion / render
Emil purpose/easing rules and remotion-dev frame-driven rules still apply under the bans above.

## Asset preference — v13.18
Prefer custom named-part local SVG/React props for mechanisms and drawing/flow, with stable text overlays. Lucide remains a concise fallback, not a mandatory whole-scene engine. This canonical operator-requested visual revision changes no faceless, safety, topic, brand, data or audio ban. Read explanatory-motion/svg-primary-contract.md + svg-layout-clearance.md.

## Approved typography revision — v13.20
New-work font default is local Inter (display/numeric/body), bundled local OFL1.1 asset. Explicitly activate typography-kit; no network fonts or silent fallback. Legacy projects retain Inter without automatic migration. This operator-approved typography change alters no faceless, editorial, palette, data, voice or safety constraint.
