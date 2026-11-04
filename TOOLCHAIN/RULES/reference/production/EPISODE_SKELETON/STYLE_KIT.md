# Premium Dark 3D — Cinematic production kit (v4.2)

Read first: `../VISUAL_SIGNATURE.md` (law), `../SKILLS/cinematic-motion/SKILL.md` (edit grammar),
`../SKILLS/premium-dark-3d/SKILL.md` (look), `../SKILLS/CHANNEL_CONSTRAINTS.md`.
Styling never alters timing.json, window boundaries or the measured audio lock.

## What changed from v4.1 and why

v4.1 drew CSS-3D cuboids next to a left-hand text block in every shot. Episodes looked like slides:
a few boxes, text always on the left, hard cuts, one slow camera. v4.2 replaces the whole visual layer:

| v4.1 | v4.2 |
|---|---|
| CSS-3D `Box3D` cuboids, `StudioWorld` fixed at 70% left | real WebGL scenes (`src/cinema/`), physically based materials, shadows, reflections |
| one "Apple product" pose, slow drift | named camera moves + coverage cuts inside a window |
| text block at `left:140` everywhere | 8 layouts chosen per window in `cinema.json`; the gate limits repeats |
| hard cuts only | 11 transitions with overlap + matched SFX |
| no lens | depth of field, bloom, chromatic aberration, vignette, grain, letterbox |
| abstract blocks for everything | domain props that depict the narration; cubes only for countable units |
| internal claim ids on screen | `SourceTag` with a human-readable source name |

## Components

| Component | Contract |
|---|---|
| `CinemaShot` | One directed shot. Pass `compositionKey` (from `props.window`) so it reads its grade/letterbox from `cinema.json`. `camera` = a Move; `cuts` = coverage `{ at: frame, move }`; `overlay(ctx)` gets the live camera for pinned labels; `focus` can rack. |
| Moves (`camera.ts`) | `orbit`, `pushIn`, `pullOut`, `crane`, `truck`, `dollyZoom`, `topDown`, `macroSlide`, `revealRise`, `lockedDrift`, `whipArrive`, `dataFront` (Column comparisons, v4.2.2). Each has an ease; `project()` maps a 3D point to screen pixels. |
| `StudioRig`, `LightSweep`, `usePulse` | Key / rim / fill rig (prop is `keyLight`, not `key`), a moving specular sweep for reveals, a beat pulse for accents. |
| `GlossFloor`, `Dust`, `Beam` | Reflective dark floor, floating particles, soft light shaft. |
| Props | Money-history defaults: `Coin` (text-free face, `spin`) / `CoinStack` (`count`, `reveal`, `activeFrom`), `Banknote` / `BanknoteStack` (no portraits or legible legends; `count`, `cols`, `rows`, `reveal`, `activeFrom`), `LedgerBook` (`open`, `rows`, `filled`, `activeRow`), `Document` (`lines`, `seal`, `stamp`), `Vault` (`open`: bolts retract, then the door swings), `Scale` (`tilt`, `activeSide`), `Factory` (`build`, `bays`, `chimneys`), `Road` (`kind` road / rail, `reveal`), `TimelineRail` (`marks`, `from`, `to`, `reveal`, `activeIndex`), `Building` (bank / treasury / exchange / HQ), `Ship` (trade routes), `GeoMap` (Natural-Earth style polygons + route + markers). Flow metaphors: `Pipe` (flow pulse, reveal, flanges), `Tank` (fill = data or qualitative fund level), `Valve` (policy control). Legacy / optional: `Wafer`, `Chip`, `Container` / `ContainerStack`, `Crane`, `ServerRack`; `Shatter` (faceted shards) for collapse. People are never modelled. Build episode-specific props from three primitives when the kit has none — that is expected work. |
| Data sculptures | `Column` (shared scale, throws outside range), `ShareRing` (exact shares, throws unless they sum to 1), `UnitField` (value/unit units, last unit fractional). |
| Typography (`type.tsx`) | `TitleSlam` (tracking-in slam with sheen), `KineticNumber` (slot-reel numerals, exact payoff), `LowerThird`, `AnchorLabel` (pinned to a 3D point, clamped to title-safe), `Caption`, `SplitPanel`, `SourceTag`, `Letterbox`. |
| `TransitionLayer` | Used by `Episode.tsx`; you choose the kind in `cinema.json`, you never wire it by hand. |
| Overlays | `TerminalBlock`, `LedgerCard`, `HighlightSweep`: 2D evidence moments, only inside a shot overlay, never a whole shot. |

## Quantity honesty (unchanged law, new primitives)

Geometry that encodes a number must be exact at payoff: no overshoot easing on data, one shared scale per
comparison, fractional last units, source + unit printed in the overlay. Camera moves change perspective, not
values: keep compared columns in one plane and do not dolly-zoom across a comparison. Qualitative props
(a ledger "filling", a coin stack "growing", a tank "filling") must not imply a number the narration does not state.
`src/lib/physicalData.ts` (`stackBlocks`, `proportionalHeight`) stays for unit math and is covered by `tools/test-style.cjs`.

## Performance

WebGL + post-processing is heavier than CSS. Guideline (not machine-enforced): ≤ ~150 meshes per shot (use
`InstancedMesh` for repeats — `UnitField` and `Dust` already do), textures ≤ 2048 px. `CoinStack` draws 1 mesh
per coin (validated cap 400) and `BanknoteStack` about 2 per bundle (cap 600): above ~150 coins / ~75 bundles,
aggregate units (1 coin = k units, with the unit stated on screen) or benchmark the shot first. Never change the
value to fit the budget. Resources a component creates are owned with `useOwned` (`src/cinema/own.ts`) so they are
freed on change/unmount; shared caches (`roundedBox`, `material()`) are process-lifetime with bounded keys —
animate size with `scale`, not dimensions. Invalid quantities (fractional counts, out-of-range fills) throw
instead of being clamped.
Draft renders (`pnpm run render:preview`) drop DOF/CA/grain. Final renders belong on a GPU machine.

## Fixture separation

`src/dev/CinemaReel.tsx` is a synthetic QA fixture that demonstrates range (title slam, flow, share ring,
map, ledger, impact, vault). Copy patterns, never its text or values. Delete `src/dev/` and the `dev:style`
script from deliveries. `Shot_1_1.tsx` and `ThumbnailStill.tsx` are templates: the gate rejects them until their template marker text is replaced.

## Maintainer test

From the AI2 package root, after installing the skeleton's pinned dependencies once:
`node tools/test-style.cjs` (geometry math) and `python -m unittest` (gates). `npx tsc --noEmit` inside the skeleton must be clean.

## Active brand profile (toolchain v13.5)

Read `../BRAND_STYLE.md`. The skeleton now implements fixed muted gold, graphite/warm-white theme tokens, matte-floor default, restrained bloom/grain and no chromatic-aberration pass. Historic orange/trailer fixture frames are not current-look approval. `src/data/brand.json` and `meta.json.brand_profile` identify the profile. Run the agent-root `check_brand.py` against the episode folder; render and review the representative sample before first full rollout. This release changes defaults, not existing episode sources or audio.
