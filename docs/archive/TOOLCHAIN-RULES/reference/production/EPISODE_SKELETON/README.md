# Retained legacy compatibility skeleton — not the new channel default

For new Time And Ledger hosts, read agent-root CHANNEL_EXECUTION.md and PRODUCTION_PROFILES.md first. Select and author the complete authored-explanatory-svg@1 contract; copying this legacy sample is not that implementation. Preserve exact tooling pins; do not migrate historical accepted hosts automatically. The legacy 3D documentation below describes this compatibility sample only.

# EPISODE_SKELETON — runnable house kit

Canonical Remotion project template for every `04_REMOTION_EPISODE/` delivery.

## Setup (pnpm)

```bash
pnpm install
pnpm run start
```

Equivalent Studio aliases (all must exist — do not drop them):

```bash
pnpm run start
pnpm run studio
pnpm run studio:audio
```

## Render

Main composition ID is the **static** string `Main` (see `src/Root.tsx`).

```bash
# Final render (uses root props.final.json — Windows-safe, no inline JSON)
pnpm run render

# Draft preview (props.draft.json: draft quality, half resolution)
pnpm run render:preview

# Generic first-frame still (works even before thumbnail titles are authored)
pnpm run still

# Episode thumbnails (only after titles are populated)
remotion still Thumbnail-1 out/thumbnail-1.png
```

Do **not** pass inline JSON with single quotes (breaks Windows CMD):

```text
BAD:  remotion studio --props='{"withAudio":true}'
GOOD: pnpm run studio:audio
GOOD: remotion studio --props=props.final.json
```

## Props file

`props.final.json` always ships at project root (`{"withAudio": true, "final": true}`).
Edit the file; scripts already point at it.

## Timing

From the AI2 package root (the folder with `check.py`; `tools/` is not inside this project), run
`python tools/align_timing.py 04_REMOTION_EPISODE/public/audio/narration.wav 04_REMOTION_EPISODE/src/data/spans.json`.
The aligner writes measured timing to `src/data/timing.json` directly; do not maintain a second copy.

Estimated preview does not require `narration.wav` (Audio mounts only on measured timing + `withAudio`).
The final props fail closed unless `estimated=false` and the narration file exists under `public/`.

## Lockfiles / workspace

- Use **pnpm** only. Do **not** commit `package-lock.json` (causes "Multiple lockfiles detected").
- Do **not** add `pnpm-workspace.yaml` unless this folder is a real monorepo.
- `package.json` includes `pnpm.onlyBuiltDependencies: ["esbuild"]` so esbuild builds are allowed.

## Pins (do not drift)

| Package | Version |
| --- | --- |
| remotion, @remotion/cli, @remotion/google-fonts, @remotion/fonts, @remotion/three | 4.0.534 |
| three / @types/three | 0.170.0 |
| @react-three/fiber | 8.17.14 (v8 = React 18; v9 needs React 19 — do not upgrade) |
| @react-three/postprocessing / postprocessing | 2.16.6 / 6.36.4 |
| lucide-react | 0.468.0 |
| react, react-dom | 18.3.1 |

Requires Node 18+. `pnpm-lock.yaml` ships with the skeleton: keep it.

Law: `../VISUAL_SIGNATURE.md` · Timing: `../AUDIO_SYNC.md` · Motion grammar: `../SKILLS/cinematic-motion/SKILL.md`

## v4.2 cinema kit (WebGL)

Every shot is a real lit 3D scene: `src/cinema/` (three.js through `@remotion/three`).

| Module | What it gives you |
| --- | --- |
| `CinemaShot` | one shot = world + camera Move (+ coverage cuts) + post grade + typography overlay + letterbox |
| `camera.ts` | orbit, pushIn, pullOut, crane, truck, dollyZoom, topDown, macroSlide, revealRise, lockedDrift, whipArrive, dataFront (Column comparisons); `project()` pins 2D labels to 3D points |
| `fx.tsx` | grades `commercial` / `trailer` / `archive`: depth of field, bloom, chromatic aberration, vignette, grain (draft mode drops the heavy passes) |
| `rig.tsx`, `floor.tsx`, `atmos.tsx` | studio key/rim/fill rig, light sweeps, glossy reflective floor, dust, volumetric-style beams |
| `props/` | money-history objects: Coin(Stack), Banknote(Stack), LedgerBook, Document, Vault, Scale, Factory, Road (road/rail), TimelineRail, Building, Ship, GeoMap; flow metaphors Pipe, Tank, Valve; legacy/optional Wafer, Chip, Container(Stack), Crane, ServerRack; Shatter; data sculptures (Column, ShareRing, UnitField) |
| `type.tsx` | layouts: center-slam, lower-third, anchored, split-left/right, top-caption, fullbleed-number, visual-only (TitleSlam, KineticNumber, LowerThird, AnchorLabel, Caption, SplitPanel, SourceTag) |
| `transitions.tsx` | whip-left/right, push-up, flash, zoom-through, light-sweep, dip-to-black, blur-dissolve, glitch, cut/match-cut |
| `overlays/` | TerminalBlock, LedgerCard, HighlightSweep (2D, only inside a shot overlay) |

`src/data/cinema.json` is the director's sheet: one entry per composition window (shot type, camera, layout,
transition_in, props, optional sfx/letterbox/grade). `Episode.tsx` overlaps neighbouring windows by half a
transition each side and mounts SFX from `public/sfx/`. `python check.py remotion` gates the sheet and the shot files.

### Rendering WebGL

- Windows / macOS with a GPU: `pnpm run render` (ANGLE is set in `remotion.config.ts`).
- Linux / no GPU / CI: `pnpm run render:linux` (software GL, `--gl=swangle`). Measured on a 2-vCPU sandbox in software GL:
  ~11 s per frame at half resolution with full post, ~4 s per frame in draft at half resolution. A 15–20 minute episode
  (~27k–36k frames at 30 fps) at those rates is days in software. GitHub-hosted runners were not benchmarked; run the
  workflow's `speed-test-10s` first (see `../GITHUB_ACTIONS_PERSIAN.md`) and use a GPU machine for finals unless the
  extrapolation fits the 6-hour job limit with margin.
- Fast look check: `pnpm run render:preview` (draft quality, half resolution: no DOF / CA / grain passes).
- One frame: `npx remotion still Main out/f.png --frame=300` (add `--gl=swangle` on Linux).
- If a frame times out, raise `--timeout` rather than simplifying the shot; `remotion.config.ts` already allows 180 s.

## Dev reel

`pnpm run dev:style` opens `src/dev/` (CinemaReel + one composition per demo shot). It is a synthetic QA fixture that shows
the kit's range; never copy its text or numbers. **Delete `src/dev/` from every episode delivery** (`check.py remotion` rejects it)
and remove the `dev:style` script. Thumbnail stills are `Thumbnail-1..3` (text from `src/data/thumbnails.json`, ≤ 3 words,
one lit 3D hero, three different compositions).

## Active brand profile (toolchain v13.5)

Read `../BRAND_STYLE.md`. The skeleton now implements fixed muted gold, graphite/warm-white theme tokens, matte-floor default, restrained bloom/grain and no chromatic-aberration pass. Historic orange/trailer fixture frames are not current-look approval. `src/data/brand.json` and `meta.json.brand_profile` identify the profile. Run the agent-root `check_brand.py` against the episode folder; render and review the representative sample before first full rollout. This release changes defaults, not existing episode sources or audio.

## v13.6 explanatory motion adoption

The Main fixture and legacy 3D kit remain compatibility examples, not a newly approved episode. Read agent-root MOTION_SYSTEM. Import MotionStage/DepthSurface/MotionConnector and settledMotion helpers from src/cinema for actual 2D/2.5D scenes. Copy and complete SKILLS/explanatory-motion/motion-plan.template.json into src/data/motion-plan.json, set meta.motion_profile, and run check_motion_profile.py plus existing gates. Do not migrate legacy content/locks by copying template spans. Missing profile/plan evidence blocks adoption. No new dependencies or lockfile changes.
