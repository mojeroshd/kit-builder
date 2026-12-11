> **LEGACY — retained in-kit role guidance, not the active Phase 1 front path.** Current creative and editorial direction: `docs/CHANNEL.md`.

## C11 profile scope
Read CHANNEL_EXECUTION.md and PRODUCTION_PROFILES.md. New authored-SVG hosts prioritize meaningful diagrams, finite reveals and settled holds; no mandatory camera/lens/light/3D kit, minimum layers, drift, atmosphere or persistent schematic footer. Existing profile-specific numerical, source, sync and structural gates remain. Cinema vocabulary and examples below are a legacy/capability reference, not permission to select a legacy host by accident.

# VISUAL_SIGNATURE — Minimalist Premium Dark & Gold (Pipeline v4.2 compatible)

**v13.6 visual routing:** `MOTION_SYSTEM.md` and explanatory-motion supersede conflicting legacy 3D-first/drift guidance. Hard data, safety, sync and executable gates remain.

Read `BRAND_STYLE.md` first. Minimalist Premium Dark & Gold is the house look: graphite, restrained titanium, fixed muted gold, quiet dark studio. v4.2 changes **how it is
filmed**: every window is a directed explanatory 2D/2.5D shot with a camera, a lens, a layout and a transition — a meaningful sequence of initial state, action and payoff, not a slide deck. Load the agent-root `MOTION_SYSTEM.md` and explanatory-motion skill for every visual task. Legacy 3D examples are optional references, not default recipes.

## Why v4.2 exists

An edit can pass every gate and still look like PowerPoint: a few cubes per frame, the text block always on the left,
hard cuts, one slow drift, abstract blocks that do not depict the narration, and shot files that are thin
wrappers around one config-driven template. v4.2 removes the kit and reference frames that taught "text left, object
right" and no longer bans cinematography words. The cinema gate in `check.py remotion`
now blocks the measurable symptoms; Final QA judges the rest by eye.

## Precedence

1. `CHANNEL_IDENTITY.md` wins on every conflict (editorial scope, no-advice law, and its visual hard bans: no humans, no photoreal/stock).
2. `SKILLS_REF/CHANNEL_CONSTRAINTS.md` details the production locks under it; pipeline gates and QA logic stay.
3. This file + the two skills govern look, camera and edit over older/upstream visual advice.
4. Remotion frame-driven rendering and Emil motion purpose/easing still apply.

## Fixed house look

Dark studio `#080A0C`; matte graphite / restrained titanium / brushed steel / controlled glass, readable key + rim separation, matte floor by default, no decorative haze. Stable screen-space local typography (new preset: Inter for display, numeric and body; no automatic migration of locked projects); warm-white text. Fixed muted gold `#D6B56C` from `meta.json.accent` follows only the narrated focus. `BRAND_STYLE.md` and `src/data/brand.json` define the complete profile. Use clean `commercial` finishing by default; grade vocabulary remains compatible. Restrained bloom/grain and no chromatic fringe by default. Depth of field must not obscure data, labels or sources.

Banned: grid/dot backgrounds, mono labels, dashed outlines, multicolour status palettes, centered icon+title
slides, humans, mascots, photoreal or stock imagery, miniature/diorama framing, still-image slideshows,
internal claim ids (CLM/CALC/SRC/NUM) on screen.

## The four laws of a v4.2 shot

1. **Depict, don't decorate.** Show the supported relation with recognizable domain icons, surfaces, structure and a readable change. Do not require tanks/pipes/vaults to stand for every abstract fund. Necessary labels disambiguate institutions, units, scope and evidence. People remain names/documents/institutions/data, never drawn characters.
2. **Move with intent, then stop.** Every window records actual direction. Finite push/pull/tracking/parallax must reveal information; exact settled holds are valid and desirable. No compulsory ambient drift or coverage cut just because a window lasts four seconds. Preserve executable cinema vocabulary/variety gates and state explicit reasons for quiet holds.
3. **Type is a layout decision, not a habit.** Each window picks one of: `center-slam`, `lower-third`,
   `anchored` (labels pinned to 3D points), `split-left`, `split-right`, `top-caption`, `fullbleed-number`,
   `visual-only`. No layout may dominate (gate: ≤ 30% share, ≤ 2 in a row); the episode never opens on a
   split-left text block. Many windows should carry ≤ 6 words on screen or none.
4. **Edit with restrained intent.** Choose purposeful transitions per window, landing on narration boundaries. Prefer calm push, match-cut, blur-dissolve, dip-to-black or narrow light-sweep. Keep existing variety/hard-cut-share gates; meet them with subtle transition choices rather than spectacle. Whip, flash, glitch and loud trailer impacts are exceptions, not defaults. Matched SFX stays restrained.

## Data honesty (unchanged law)

- Quantity → height/volume/arc with one shared scale; comparison → same plane, same baseline; share → exact
  arcs (`ShareRing` throws unless shares sum to 1); units → `UnitField` with a fractional last unit; place/route
  → `GeoMap` from coordinates with a stated projection (bounds `[minLon, maxLon, minLat, maxLat]`).
- Every number has a Claim Ledger source and unit. On screen the source appears as a **human-readable name**
  in `SourceTag` ("World Bank 2023"), never as an internal id. No source → no number.
- Quantitative geometry and displayed numbers never overshoot; entrance transforms may spring, values may not.
- Camera moves change perspective, not values: no dolly-zoom or depth trick across a comparison. Column
  comparisons pay off on the frontal `dataFront()` camera (v4.2.2, gated).
- Values enter when the narration says them (`useSync`, v4.2.2, gated) — never before.
- Qualitative props (a ledger filling, a coin stack growing, a tank filling) must not imply a number the narration does not state;
  particle speed/count is schematic unless calibrated to evidence.

## Preserve the existing visual gate

Silent-film test stays mandatory: with sound off the shot shows structure + change + payoff state. The ≥ 3
coordinated layers rule is met by world + camera move + typography/proof, not clutter. HOLD keeps motion
(camera drift, light sweep, flow pulse). BUILD changes one meaningful element and locks everything else.
`00_PLAN.md → ## VISUAL THESIS` keeps claim/structure/change/payoff and adds a **Motif bank** (the 3–6 domain
props of the episode) and **Hero moments** (cold open, act turns, payoff) with their grade and transition.

## Direction sheet

`04_REMOTION_EPISODE/src/data/cinema.json` = one entry per composition window: `shot`, `camera`, `layout`,
`transition_in`, `props` (+ optional `sfx`, `letterbox`, `grade`, `transition_frames`, `note`). It is written
from the storyboard Specs before any shot code. `check.py remotion` validates vocabulary, coverage, variety and
the shot files (each ≥ 25 code lines, rendered with `CinemaShot`/`CinemaCanvas`, not a wrapper around one
local template, no duplicates, no internal ids on screen).

## Thumbnail

One lit 3D hero from the episode's motif bank, ≤ 3 words (`LIMITS.json`), same materials/light as the video,
three different compositions (hero-centre/title-top, hero-left/title-right, macro/title-bottom). No subtitles,
decorative metrics or coloured chrome. Static text only (stills render frame 0).

## Acceptance (development verification, not a pipeline gate)

In the skeleton checkout run `pnpm run dev:style` and look at `CinemaReel` (a synthetic QA fixture that shows
the kit's range: title slam, fund flow, share ring, map, ledger, impact, vault). Episode QA renders one still per
window into a contact sheet: if two neighbouring frames look like the same slide with new words, it fails.

## Canonical motion table (30 fps) — single source

| Event | Frames | ms @ 30 fps |
| --- | --- | --- |
| Element enter | 10–18 | 333–600 |
| Stagger | 2–5 | 67–167 |
| Ticker / slot-reel number | 18–36 | 600–1200 |
| Flow draw / route or pipe reveal | 12–30 | 400–1000 |
| Title slam (blur + tracking in) | 14–18 | 467–600 |
| Whip / flash / glitch transition | 10–12 | 333–400 |
| Push / zoom-through / blur-dissolve / light-sweep | 14–18 | 467–600 |
| Dip to black (act turn) | 20 | 667 |
| Camera move per setup | whole setup, eased | — |
| Coverage cut | on a narration beat, setups ≥ 45 frames | ≥ 1500 |

The AI2 package's `REMOTION_PRODUCTION.md` and this package's skill references defer to this table.

{{shared:shot-typography-routing}}
