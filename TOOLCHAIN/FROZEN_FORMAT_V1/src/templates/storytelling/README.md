# Storytelling registry

Standalone, documentary-grade Remotion components (owner 2027-01-01)
built on one shared contract. The first entries are the REVIVE verdicts
of `docs/TEMPLATE_ARCHAEOLOGY.md`, modernized onto the contract.

| File | What it is |
|---|---|
| `contract.ts` | Shared props (`StorytellingProps`: `durationInFrames`, `source`, optional `excerpt`, `claim`), the WARM UNIFIED palette re-exported from `../../theme` (values never change here), 1920x1080 @ 30 fps, the library's one safe area (`limits.json` `global.safe_margin_px_at_1080` = 64 px and the fractions that mirror it), minimum text sizes, and the baked-spring motion presets from `../../camera.mjs`. |
| `components.ts` | One export line per component. The only shared file a new component touches. |
| `index.ts` | `STORYTELLING_REGISTRY` (id -> entry), built from `components.ts`. Never edited to add a component. |
| `LocatorMap.tsx` | Located events on real Natural Earth geography (world-atlas 110m): camera push that lands and holds, places pop in, great-circle route draws on. REVIVE of MapShot. |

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

## Not a shotlist template (yet)

An entry here renders from its own props; it is **not** in
`templates.tsx` `TEMPLATES`, not in the validator allowlists and not
copied by `tools/sync_library.py` (which vendors only the top level of
`src/`). From Episode 38 the validator's visual allowlist refuses any
untyped template name, so no episode can use a storytelling component
until it is admitted the way every template is: a `layout.mjs` case,
`contracts.json`, limits, goldens, edge-grid coverage and validator
typing, by owner order. Episode cadence is unchanged by this registry.
