---
name: cinematic-motion
description: Optional legacy cinematic camera/edit reference; load only when the current explanatory-motion system needs this technique.
---

**v13.6:** This is an optional legacy reference. Read agent-root MOTION_SYSTEM and explanatory-motion first. Do not inherit mandatory 3D, ambient drift, layer counts or trailer intensity. New-profile semantic clarity and exact settled holds take precedence; hard technical/data gates remain.
# Cinematic motion — restrained premium motion, documentary clarity

**Current brand override (v13.5):** read the agent-root `BRAND_STYLE.md`. Fixed muted gold, sparse explanatory composition, matte-floor default and restrained finishing supersede older orange, glossy, particle-heavy or trailer-first examples below. Historical reference frames demonstrate depth/craft, not the current palette or effect intensity. Keep all hard data, layout, synchronization and camera contracts.

> **QA boundary:** setup length (≥45 frames), headline density (≤6 words per line), and visual-only share (≈20%) are creative guidance, not automated gate criteria. Use them as by-eye prompts; only explicit check.py errors are mechanically blocking.

Historical motion references below describe available craft, not mandatory trailer intensity. The current brand uses restrained movement and documentary clarity. Faceless explainers can borrow two grammars: the **product commercial** (light reveals material,
the camera caresses one object, macro details, slow-motion hero moments) and the **trailer** (cold open, rhythm
that accelerates, hard act turns, title slams, impact hits, silence before the payoff). The narration keeps it
honest; the camera keeps it alive. Everything here is executable with `src/cinema/`.

## 1. Episode structure (map onto the existing beats — do not add beats)

| Function | What the edit does | Typical direction |
| --- | --- | --- |
| Cold open (first 5–15 s) | Image first, the most striking object of the episode, no explanation yet; title slam on the hook line | `hero-reveal` / `reveal-rise` or `dolly-zoom`, `center-slam` or `visual-only`, grade `trailer`, letterbox, `cut` in, `hit` SFX |
| Setup | Establish the world once, wide, then go inside it | `establishing-wide` (crane-up / pull-out) → `macro-detail` |
| Mechanism | Show the process physically: things flow, fill, move | `process-flow` (truck / orbit), `anchored` labels pinned to parts |
| Evidence | The number lands as an object | `data-sculpture` (orbit / push-in), `fullbleed-number` or `lower-third`, `flash` in |
| Act turn / escalation | Change of stakes = change of grammar: dip to black, glitch, impact | `impact` (dolly-zoom / whip-arrive), `dip-to-black` or `glitch`, `trailer` grade |
| Payoff | Slowest, cleanest shot of the episode; one idea, room to breathe | `orbit-showcase` / `pull-out`, `center-slam`, `light-sweep` in |

Rhythm: windows get shorter toward an act turn (accelerate), then one long held shot after it (release).
Never three windows in a row with the same length *and* the same camera.

## 2. Shot types (cinema.json `shot`)

`title-card` · `hero-reveal` · `macro-detail` · `orbit-showcase` · `exploded-view` · `process-flow` ·
`data-sculpture` · `comparison-lineup` · `establishing-wide` · `top-down-map` · `flythrough` · `impact`

## 3. Camera (cinema.json `camera`, code: `src/cinema/camera.ts`)

| Move | Use it for | Notes |
| --- | --- | --- |
| `orbit` | showcase an object, data sculpture | 20–60° over the setup; never a full spin |
| `push-in` | "look closer", rising tension | ends tighter than it starts; pairs with `focus` rack |
| `pull-out` | reveal scale / context, payoff | start on a detail, end on the system |
| `crane-up` / `crane-down` | establishing, arrival | crane-down + `revealRise` for a hero entrance |
| `truck` | follow a flow along a route, rail or pipe | lateral, constant speed, target slides with it |
| `dolly-zoom` | vertigo moment, realisation, impact | short (≤ 2 s), once or twice per episode |
| `top-down` | maps, layouts, "the whole system" | combine with `GeoMap` |
| `macro-slide` | material detail, the "one part that matters" | long lens (fov ≈ 20–24), shallow focus |
| `reveal-rise` | hero entrance from below the horizon | cold open, product moment |
| `locked-drift` | quiet hold under heavy narration | tiny handheld drift, HOLD-friendly |
| `whip-arrive` | after a whip transition | fast settle, pairs with `whip-left/right` |
| `data-front` | Column comparisons (v4.2.2, required) | frontal, eye level, long lens; heights read true; only a slow push |
| `coverage` | the window cuts between setups | use `cuts` in `CinemaShot`; each setup ≥ 45 frames, cut on a word |

Lens: commercial grade has depth of field on by default — put `focus` on the narrated part. Keep fov 24–40
for most shots; wide (> 45) only for establishing. Do not move the camera *and* the object fast at the same time.

## 4. Layouts (cinema.json `layout`, code: `src/cinema/type.tsx`)

| Layout | When | Component |
| --- | --- | --- |
| `center-slam` | title, hook line, act turn, payoff word | `TitleSlam` (≤ 4 words) |
| `lower-third` | name a place/entity/source while the image plays | `LowerThird` |
| `anchored` | explain parts of a mechanism | `AnchorLabel` pinned to 3D points (≤ 3 labels) |
| `split-left` / `split-right` | a dense claim that needs a sentence | `SplitPanel`; hero framed in the other half |
| `top-caption` | one documentary line over a wide shot | `Caption` |
| `fullbleed-number` | one number is the shot | `KineticNumber` + data sculpture behind it |
| `visual-only` | let the image speak (≥ 20% of windows is healthy) | none (`SourceTag` if needed) |

Rules: ≤ 30% of windows per layout, never > 2 in a row, never open on `split-left`. On-screen text is a
headline, not the narration: ≤ 6 words per line, ≤ 2 lines, except `split-*` bodies (≤ 18 words).

## 5. Transitions (cinema.json `transition_in`, code: `src/cinema/transitions.tsx`)

| Transition | Meaning | SFX default |
| --- | --- | --- |
| `cut` | default continuity, fast rhythm | none |
| `match-cut` | same shape/position, new subject (coin face → map disc) | tick |
| `whip-left` / `whip-right` | "meanwhile / elsewhere", energy | whoosh |
| `push-up` | next step in a sequence | whoosh |
| `flash` | the reveal of a number or fact | hit |
| `zoom-through` | go inside / deeper | riser |
| `light-sweep` | product moment, premium reveal | whoosh |
| `dip-to-black` | act turn, gravity, before the payoff | hit |
| `blur-dissolve` | time passes, soft change | none |
| `glitch` | digital / failure / hacking beats | glitch |

At least 4 different kinds per episode; hard cuts ≤ 50%. A transition must mean something — do not cycle them.
`Episode.tsx` centres every transition on the narration boundary and mounts the SFX; you only choose.

## 6. The cinema.json shot list (write it BEFORE any shot code)

```json
{
  "schema_version": "cinema-1.0",
  "grade": "commercial",
  "sfx": { "enabled": true, "volume": 0.22 },
  "windows": {
    "Shot_1_1": { "shot": "hero-reveal", "camera": "reveal-rise", "layout": "center-slam", "transition_in": "cut",
                  "props": ["Coin"], "letterbox": true, "grade": "trailer", "sfx": "hit" },
    "Shot_1_2": { "shot": "process-flow", "camera": "truck", "layout": "anchored", "transition_in": "whip-left",
                  "props": ["LedgerBook", "Document", "CoinStack"] },
    "Shot_1_3": { "shot": "data-sculpture", "camera": "orbit", "layout": "fullbleed-number", "transition_in": "flash",
                  "props": ["ShareRing"] }
  }
}
```

Keys = composition keys from `spans.json` (one per window; HOLD/BUILD share their owner's window). Draft the
whole sheet, read it top to bottom like an editor (layout column, camera column, transition column), fix
repetition, then write code. `check.py remotion` enforces vocabulary, coverage and the variety limits in
`LIMITS.json → cinema`.

## 7. Writing a shot file

```tsx
export const Shot_2_3: React.FC<SceneProps> = ({ window: win }) => {
  const f = useCurrentFrame(); const { durationInFrames: d } = useVideoConfig();
  return (
    <CinemaShot compositionKey={win.compositionKey}
      camera={truck({ target: [0, 0.9, 0], radius: 7, offsetFrom: -1.4, offsetTo: 1.2 })}
      cuts={[{ at: Math.round(d * 0.55), move: macroSlide({ target: [0, 1.1, 0.6], dist: 2.4 }) }]}
      focus={[0, 1.1, 0.6]}
      overlay={({ cam, cutIndex }) => cutIndex < 0
        ? <AnchorLabel cam={cam} at={[-2.4, 2.2, 0]} text="Revenue in" start={10} />
        : <LowerThird title="Dedicated fund" sub="<publication title, year>" />}>
      <StudioRig target={[0, 0.8, 0]} /> <LightSweep start={8} length={50} />
      <Tank position={[-2.4, 0, 0]} fill={0.3 + 0.4 * ease.outCubic(progress(f, 10, 60))} />
      <Pipe points={loop} reveal={ease.outCubic(progress(f, 4, 30))} />
      <GlossFloor /> <Dust />
    </CinemaShot>
  );
};
```

Use the `buildFrames` scene prop (`props.buildFrames`, computed by `windowBuildFrames(win, fps)` in `Episode.tsx`; `win.builds` holds seconds, not frames) for BUILD beats (change one element at that frame). Use frame-driven animation only.

**Sync (v4.2.2).** Numbers, data marks and new hero elements start on their span: `const sync = useSync(props)`,
`start={sync.at('2.3')}`, `grow={ease.outCubic(sync.progress('2.3', 1.2))}`. New elements enter on span
boundaries, not one per sentence; in between keep the frame alive (camera, light, a BUILD change).

## 8. Anti-PowerPoint checklist — legacy-cinema@1 ONLY

This entire checklist, including items 2 and 4, applies strictly to `legacy-cinema@1`.
It is not an SVG hard-fail list. For `authored-explanatory-svg@1`, AI1 visual QA uses only
single-focus-contract.md, typography-contract.md and SVG profile contracts. Earned static
reading holds and still ambient backgrounds must not trigger forced motion or layout churn.

Render the draft preview and run `python check.py stills 04_REMOTION_EPISODE out/preview.mp4` (v4.2.2: stills per
window, 4×3 contact sheets, static-window warnings), or render single stills by hand, and check:

1. Could any two neighbouring frames be the same slide with new words? → change camera/layout/props.
2. Is the text in the same place in 3+ consecutive frames? → change layout.
3. Does every frame show a *thing from the narration*, not a generic block? → build the domain prop.
4. Is the hero lit (rim separation, highlight) and in focus? Is the background alive (haze, dust, beam)?
5. Does every number have an exact sculpture + unit + human-readable source? No internal ids on screen?
   Does it appear only when it is said? Do columns read on the frontal `data-front` camera?
6. Is there a cold open image before any explanation, at least two act-turn moments, and a calm payoff?
7. Do transitions mean something (not a cycle), with SFX under the voice?
8. Thumbnails: three different compositions of an episode hero, ≤ 3 words.

## 9. Render budget

WebGL + post costs time. Draft check: `pnpm run render:preview`. Single frames: `npx remotion still`. Finals on a
GPU machine (`pnpm run render`); on Linux/no GPU use `pnpm run render:linux` and expect hours for a full episode.
