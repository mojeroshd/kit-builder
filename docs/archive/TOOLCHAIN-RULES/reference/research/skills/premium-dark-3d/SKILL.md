---
name: premium-dark-3d
description: Optional legacy stylized 3D material/prop reference; load only when the current explanatory-motion system needs this technique.
---

**v13.6:** This is an optional legacy reference. Read agent-root MOTION_SYSTEM and explanatory-motion first. Do not inherit mandatory 3D, ambient drift, layer counts or trailer intensity. New-profile semantic clarity and exact settled holds take precedence; hard technical/data gates remain.
# Premium Dark 3D (v4.2 — filmed, not posed)

**Current brand override (v13.5):** read the agent-root `BRAND_STYLE.md`. Fixed muted gold, sparse explanatory composition, matte-floor default and restrained finishing supersede older orange, glossy, particle-heavy or trailer-first examples below. Historical reference frames demonstrate depth/craft, not the current palette or effect intensity. Keep all hard data, layout, synchronization and camera contracts.

The current look: dark studio, matte graphite/titanium/glass, readable key + rim, matte floor by default, ONE gold accent that carries
the narrated object. What changed: it is now real WebGL (`src/cinema/`) and it is **filmed** — camera moves,
lens, layouts and transitions come from `../cinematic-motion/SKILL.md`. The old "Apple product reveal, one hero,
slow drift, text on the left" recipe is retired: it produced PowerPoint.

## Source of truth
- `STYLE_BRIEF.md` — active text-only motion craft; legacy demonstrations (title slam, fund flow, share ring, map, ledger, impact,
  vault) with seven different transitions. Copy craft, never its text or values (synthetic fixture).
- Historical reel frames belong to maintenance only; do not inspect them in production.
- `EPISODE_SKELETON/STYLE_KIT.md` in the AI2 package (not shipped in AI1) — component contracts.

## Hard rules
1. `CHANNEL_CONSTRAINTS.md` always wins.
2. Fixed muted gold `#D6B56C` from `meta.json`, only on what the narration is talking about.
3. **Depict the narration with money-history props.** Coins/banknotes for payments, ledgers/documents for
   accounts, debts and contracts, vaults for reserves, scales for who bore the cost, factories for industry,
   roads/rails/ships for projects and trade, timelines for eras, tanks/pipes/valves for funds and flows,
   `GeoMap` for places. People are never drawn. Missing prop → build it from
   three.js primitives (cylinders, tori, extrusions, instanced meshes) with house materials. A frame of generic
   boxes is a failure unless the shot is a `data-sculpture` of countable units.
4. Data honesty: exact geometry at payoff (`Column`, `ShareRing`, `UnitField`), shared scale, source + unit on
   screen as a human-readable `SourceTag`. No source → no number.
5. Inter, loaded locally. Banned: grids, mono labels, dashed outlines, neon glow on its own, multicolour status.
6. Light every shot: `StudioRig` (key/rim/fill), meaningful lighting is sufficient; `LightSweep`, `Beam`, emissive accent and
   `Dust` are optional, restrained and never required decoration. Dark is not the same as unlit — the rim must separate the hero from the backdrop.
7. Materials over colour: separate objects by material (brushed vs. glossy vs. glass) and light, not by hue.

## Process for each window
1. Read the storyboard Spec and its `cinema.json` entry (shot, camera, layout, transition, props).
2. Choose the physical encoding: quantity → height/volume · comparison → same-scale lineup · share → ring arcs ·
   units → unit field · place/route → map · process → money or goods moving along routes/pipes · failure → shatter/dark.
3. Block the world around the hero, then place the camera; then the typography in its layout; then check the
   frame at start / middle / end with `npx remotion still`.
4. If it looks like a slide (flat, centred, text block + object), change the camera or the layout, not the font.

## Thumbnail
One lit hero from the motif bank, ≤ 3 words, three different compositions, static text, same light as the video.

## Production adapter
- Production code imports from `../cinema` only (plus `../lib`, `../data`, `../theme`). There is no
  `src/components/` any more; the CSS-3D `Box3D/StudioWorld` kit was removed in v4.2.
- Episode-specific props live in `src/scenes/props/` (or inline) and may be shared by several shots — a recurring
  set is good continuity — but each shot file must direct its own camera, layout and beats.
- Fixtures (`src/dev/`) are synthetic and deleted from every delivery.
