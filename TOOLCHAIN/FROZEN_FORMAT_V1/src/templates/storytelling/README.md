# Storytelling registry

Standalone, documentary-grade Remotion components (owner 2027-01-01)
built on one shared contract. The first entries are the REVIVE verdicts
of `docs/TEMPLATE_ARCHAEOLOGY.md`, modernized onto the contract.

| File | What it is |
|---|---|
| `contract.ts` | Shared props (`StorytellingProps`: `durationInFrames`, `source`, optional `excerpt`, `claim`), the WARM UNIFIED palette re-exported from `../../theme` (values never change here), 1920x1080 @ 30 fps, the library's one safe area (`limits.json` `global.safe_margin_px_at_1080` = 64 px and the fractions that mirror it), minimum text sizes, and the baked-spring motion presets from `../../camera.mjs`. |
| `components.ts` | One export line per standalone component (empty since the LocatorMap retirement, 2027-01-01). The only shared file a new component touches. |
| `index.ts` | `STORYTELLING_REGISTRY` (id -> entry), built from `components.ts`. Never edited to add a component. |
| `story-geometry.mjs` | The ONE geometry of the storytelling shot templates (owner orders 2027-01-01): every box and wrapped line of `DossierCastGrid` / `PrimaryArtifactCard` / `FlowNetworkDiagram` / `MapLocationZoom` / `CodeSpecTerminal`, measured with the format's font metrics. `layout.mjs` instantiates it (injected measurer) for layout, registration and the painted-text law; the components paint exactly those boxes. Also the pure helpers: `findPhraseRange`, `resolveCue` / `cueEmphasis`, `initialsOf`, `monogramShadeIndex`. Types in `story-geometry.d.mts`. |
| `story-palette.ts` | The shot templates' palette: WARM UNIFIED tokens from `../../theme.ts` plus `alpha()` tints of them; the one per-repository file (the crimson is this channel's `STAMP_RED`). |
| `DossierCastGrid.tsx` | **Registered shot template** `DossierCastGrid`: a people / cast breakdown (2..5 members, grid or sequential, timed spotlight cues). Portrait optional; omitted or failing to load, a deterministic monogram (the `<Img onError>` state flip releases delayRender). |
| `PrimaryArtifactCard.tsx` | **Registered shot template** `PrimaryArtifactCard`: tweet / email / headline / court_filing, the artifact's exact words with a never-guessed phrase highlight swept across line wraps. |
| `FlowNetworkDiagram.tsx` | **Registered shot template** `FlowNetworkDiagram` (second set, 2027-01-01): who-to-whom flow between 3..6 named parties (money, approvals, a load path); edges draw one by one, one `broken` edge stops short with a crimson X and its warning. Pure helpers `flowTimeline` / `flowActiveNode`. |
| `MapLocationZoom.tsx` | **Registered shot template** `MapLocationZoom`: the ONE canonical locator / zoom map of the storytelling family (it replaced the standalone `LocatorMap`, retired 2027-01-01) — embedded Natural Earth 1:110m vector geography (no tiles, no package), a camera that flies and zooms between 1..3 stops (`mapCameraAt`, pure), a date / caption card per held stop. `MapShot` stays registered for sealed episodes. |
| `CodeSpecTerminal.tsx` | **Registered shot template** `CodeSpecTerminal`: a real, cited code / spec / standard / log excerpt in EB Garamond at the 36 px floor (no monospace face in the format), the spoken token marked as an exact `match` on its line (never guessed), optional annotation. Pure helpers `tokenizeCode` / `codeRows` / `findCodeMatch` / `codeScrollAt`. |

## Add a component

1. Create `MyThing.tsx` in this folder. Import everything visual from
   `./contract` (`PALETTE`, `TYPE`, `FRAME`, `SAFE`, `SAFE_BOX`,
   `MIN_TEXT_PX`, `SPRINGS`, `EASE`, `baseProblems`). Define no colour,
   font or margin of your own.
2. Extend `StorytellingProps` for your props. Export
   `entry: StorytellingEntry<MyProps>` with `id`, `component`,
   `validate` (start from `baseProblems(p)`), a real, sourced `sample`,
   and `status: 'unregistered'`.
3. Append one line to `components.ts`:
   `export { entry as MyThing } from './MyThing';`
4. Run `node TOOLCHAIN/FROZEN_FORMAT_V1/tools/storytelling_smoke.mjs
   --node-modules TOOLCHAIN/FROZEN_FORMAT_V1/bootstrap/node_modules` and
   `python3 -B TOOLCHAIN/FROZEN_FORMAT_V1/tools/storytelling_registry_tests.py`.

## Owner rules every component keeps

- RULES S06: no AI-generated real people, places or documents. Maps are
  real geodata; people and documents are real, licensed assets.
- RULES S23: a document is shown as a typeset QuoteCard excerpt with its
  quoted substring (`excerpt.text`), never as an atmosphere image.
- No generic metaphors (no floating icons, no box-beams, no waves).
- Every frame cites its source (`source.credit`, credit size, bottom-left).

## Standalone entries and registered shot templates

An entry in `components.ts` renders from its own props; it is **not**
in `templates.tsx` `TEMPLATES` and not in the validator allowlists.
From Episode 38 the validator's visual allowlist refuses any untyped
template name, so no episode can use a standalone entry until it is
admitted the way every template is: a `layout.mjs` case,
`contracts.json`, limits, goldens, edge-grid coverage and validator
typing, by owner order. Episode cadence is unchanged by this registry.

`DossierCastGrid` and `PrimaryArtifactCard` (owner order 2027-01-01)
are the first components admitted by that route. They are shot
templates, not `components.ts` entries: `templates.tsx` imports each
file directly (the `STORYTELLING_REGISTRY` index stays out of the
render path) and registers them in `TEMPLATES`; `layout.mjs`
`layoutStoryShot`, `contracts.json` / `limits.json` envelopes,
`validate_shotlist.check_story_template` (typed non-photo), golden
props + edge-grid cases, `tools/storytelling_templates_tests.py` and
`tools/storytelling_templates_smoke.mjs` (CI job `storytelling-smoke`)
cover them.

`tools/sync_library.py` vendors `src/` recursively, so this folder
ships with the host bundle (`templates.tsx` and `layout.mjs` import
from it).

`FlowNetworkDiagram`, `MapLocationZoom` and `CodeSpecTerminal` (second
owner order 2027-01-01) are admitted by the same route; `templates.tsx`
imports each by file. All five require `props.source` (RULES S06: the
on-screen citation of a real record). The standalone `LocatorMap`
(REVIVE of MapShot on d3-geo / world-atlas) is retired: MapLocationZoom
is the one map of the storytelling family, self-contained (no geography
package), and `MapShot` itself is untouched for sealed episodes.
