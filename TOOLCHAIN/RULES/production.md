> **LEGACY — retained in-kit role guidance, not the active Phase 1 front path.** Current creative and editorial direction: `docs/CHANNEL.md`.

## v17 — Adaptive duration precedence for NEW episodes
9–10 minutes (540–600s) is a planning reference, NOT a duration/word/beat quota. Start with the shortest COMPLETE narrative fulfilling one audience promise: event, causal mechanism, and evidence boundary. Expand only to fix a named comprehension loss, resolve a consequential question, change the meaning of evidence, or allow purposeful visual comprehension. Remove repetition and tangents; split two independent promises instead of compressing both. Never stretch audio, add filler holds, speed-read, or authorize another synthesis just to hit a clock.
Before Checkpoint B and audio, the operator authors the actual-script-bound `.duration-plan.json` under ADAPTIVE_DURATION.md. Every beat needs its new understanding and loss-if-removed; all non-overlap holds and the ending are counted. Justify shorter/reference/longer and assess scope splitting. Independent B audit must bind `duration_plan_sha256`; local structural readiness is NOT semantic approval. New Text Lock and new governed audio planning enforce this.
New hosts use `duration_policy=adaptive-understanding.v1`. Actual decoded narration is assessed against the PRE-audio budget; deviation requires independent, exact-audio/plan-bound editorial reassessment, not automatic regeneration or repeated owner approval solely for duration. Final encoded clock includes the intentionally implemented ending; existing permissions, actual listening/AV review, immutable masters and two-request budget remain. Existing frozen hosts/locks keep their old contract; do not migrate accepted outputs. Legacy 15–20min/2070-word floors and 10–<15min short exceptions below are compatibility ONLY, not current episode targets. See ADAPTIVE_DURATION.md.

## v16 — Mandatory owner-supplied YouTube transcript stop
For a new Time And Ledger YouTube episode, actual bounded YouTube research is required. Historical source research or EDITORIAL_TEST is NOT a waiver of video/content evaluation. Never mark missing research as completed, 0/0 COMPLETE, or local file readiness as research/production readiness. No new fixed channel/video quota or forced outlier/omission requirement is introduced.
Run `python run.py research status PROJECT` at start/resume and before dependent stages. The authoritative state is `youtube_audit` in the EXISTING Brief's `## RESEARCH TO STORY` JSON, not another tracker. Assistant prepares records, not the owner. Research metadata must come from an actually permitted current source or valid supplied export. Reuse it first; only request private API access when new authorized metadata is genuinely needed. Startup does not read keys or call YouTube. An API key does not download competitors' captions.
Once relevant videos are selected, run `python run.py research select PROJECT --brief BRIEF --selection SELECTION_JSON`. It validates supplied metadata references and returns WAITING_OWNER_TRANSCRIPTS, with one batched title/URL/video_id/language list and Persian owner request. SEND THAT LIST AND STOP the dependent research evaluation until the owner supplies the files. Never fetch captions/yt-dlp/timedtext/innertube/ASR as an alternative. Independent historical research and explicitly provisional notes may continue; do not complete research, issue a Text Lock, acquire narration, or render.
Use actual full user-supplied SRT/VTT/TXT, preserving originals in evidence/transcripts/. Assistant checks the declared video/language/full-file association, imports with `python run.py research import-transcript PROJECT --brief BRIEF --video-id ID --file evidence/transcripts/FILE.srt --language en --owner-supplied`, then reads/compares the actual transcript. Import is byte/declared provenance verification, not proof of semantic completeness or owner identity; inspect actual content and tell the owner if truncated/wrong. Importing all files yields WAITING_CONTENT_COMPARISON, NOT completed research.
Assistant writes a content-supported comparison in evidence/youtube/ and binds it with `python run.py research bind-comparison PROJECT --brief BRIEF --file evidence/youtube/comparison.json`. It must bind the exact complete selected transcript hash set, record per-video opening promise, covered topics, scope-limited unanswered/not-established points, a literal supported quote and limitations, and explain a truthful treatment difference. No compulsory contrarian or omission claim. Even SUBTITLES_AND_COMPARISON_READY means ready for actual independent research review, not truth, Checkpoint A/B, production, audio/AV or publication acceptance.
Current formal EpisodePack carries these referenced evidence files in its existing hash manifest plus the ORIGINAL collector-native import/gate/provenance. Native IDs/count must match the selected/imported set. This helper never fabricates collector output or consent. New handoffs with absent audit, zero videos, partial/mismatched files, missing comparison or WAIVED transcripts fail; old accepted episode files are not migrated or reopened. No silent removal of a still-missing selected video or reset of the bound selection is allowed. A changed scope needs an explicit reviewed new Brief version, not a way to erase missing work.
Both canonical and role-export startup/resume report the research dependency. Audio/candidate/delivery stage startup blocks it. Issuing a new text lock and AudioFlow.run enforce it before locks, plans/secrets/provider execution; new-host render guard and formal pack/channel paths retain it. Arbitrary shell actions outside supported tools cannot be made impossible by this kit; no absolute LLM-behavior guarantee is claimed.

{{shared:channel-execution-entry}}
## Fixed video output policy
Read `RENDER_OUTPUT.md`: opening samples may use 960x540; the complete native candidate/final is 1920x1080. Keep layout at 1920x1080 and change render scale only. This never waives existing gates.

## Required v13.23 execution readiness
Read `PRODUCTION_READINESS.md` before new host setup or rendering. New hosts declare
production_guard_version=1.0 and use the checked ProductionCue adapter and existing
quantity_cues. New single-candidate full-episode rendering uses production_guard.py render HOST --candidate-full, then same-byte whole-file acceptance/delivery; never
raw render commands as a substitute. Missing audio capability/verified anchors,
incomplete numeric coverage or independent semantic sample/design review STOP rollout.
The one new-project opening starts at frame zero and is at most 60 seconds. Other diagnostics require exact separate scope; legacy --preview-full is not a routine prerequisite or a final. Historical style consent
is not current-source execution approval. Do not fill in another reviewer's verdict.

# REMOTION_PRODUCTION — channel production law

**v13.6 visual contract:** Read MOTION_SYSTEM and explanatory-motion. AI2 produces and self-tests; AI1 independently reviews output. Source/brand/text gates never authorize final acceptance. Conflicting legacy visual examples (3D-first, perpetual drift, minimum decorative layers) are superseded, not hard source/data/sync/technical gates.

Load with `CHANNEL_IDENTITY.md`, `CHANNEL_PROFILE.md`, `VISUAL_SIGNATURE.md`, bundled `SKILLS/`, and `SKILLS/CHANNEL_CONSTRAINTS.md` (constraints win over upstream skill demos).

**Default visual router:** `SKILLS/SKILL.md` → `MOTION_SYSTEM.md` + `SKILLS/explanatory-motion/SKILL.md` for all scenes, components and thumbnails. `CHANNEL_IDENTITY.md` wins on every conflict; under it, `SKILLS/CHANNEL_CONSTRAINTS.md` wins over skills.

## Stack (fixed)

1. **Remotion** for all video generation (programmatic React/TS compositions → MP4).
2. **remotion-dev/skills** (`SKILLS/remotion-best-practices/`) for render integrity.
3. **Emil Kowalski motion** (`SKILLS/emil-motion/`) for motion feel.
4. **lucide-react** as the only icon package inside the Remotion project.
5. **Per-episode source** in `04_REMOTION_EPISODE/` (`REMOTION_EPISODE_DELIVERY.md`).
6. **Audio lock** via the actual imported/generated master and explicit timing policy (`AUDIO_SYNC.md`, `PRODUCTION_READINESS.md`); estimates never become measurements by declaration.

## Hard bans

- Still-image slideshow production as the episode visual path
- Human characters, mascots, on-screen presenters, photoreal people
- Stock footage as primary visual system
- Non-Lucide icon libraries as primary symbols

## Remotion technical law

- Drive motion with `useCurrentFrame()` + `interpolate()` / springs. CSS `transition` / `animation` and Tailwind animate classes do **not** render correctly on the timeline.
- Get `fps` from `useVideoConfig()` for seconds→frames math.
- Premount media and timed sequences where supported.
- Assets in `public/` via `staticFile()`.
- `<Audio>` from `remotion` for narration; sync to timing file / chunk boundaries.
- Structure multi-scene videos with sequences; keep props clear.
- Install packages with **pnpm only**, at the exact pins of `REMOTION_EPISODE_DELIVERY.md` (no `npx remotion add`, no `npm i`, no `create-video` scaffolding). The retained skeleton supplies legacy tooling references, not a ready authored-SVG host; explicitly author/validate that profile before assembly.
- Full references: `SKILLS/remotion-best-practices/`.

## Motion craft law (Emil Kowalski)

Before any motion: should it animate, what purpose, which properties, which curve/duration or spring.

**Purpose:** feedback, spatial consistency, state indication, preventing jarring change, explanation, rare delight.

**Easing**
- Enter/exit → ease-out
- On-screen move/morph → ease-in-out
- Constant motion → linear
- Never ease-in for explanatory entrance

**Duration (UI-scale beats inside scenes)**
- Micro feedback 100–160ms
- Small reveals 333–600 ms (10–18f @ 30fps; see VISUAL_SIGNATURE)
- Section moves 200–500ms
- Explanatory motion may run longer when it teaches a mechanism

**Properties**
- Prefer transform + opacity. Avoid layout thrash for style.
- Never enter from `scale(0)`; start ~0.92–0.97 + opacity 0.
- Stagger multi-element reveals 67–167 ms (2–5f @ 30fps; see VISUAL_SIGNATURE).
- Springs when momentum helps; keep bounce subtle for serious systems explainers.

Map into Remotion frame math, not CSS transitions.

## Lucide icons

```bash
# Already pinned in EPISODE_SKELETON; do not run pnpm add or change the pin.
```

Custom named-part SVG props are primary (v13.18); import named local Lucide icons only as concise institutional/actor/class fallback.

## Storyboard → code

`02_STORYBOARD.md` Specs brief Remotion scenes.

Each Spec: composition intent, layout, SVG asset/part IDs (or fallback Lucide names), motion intent, exact on-screen strings in quotes for DATA CARD.

| Route | Continuity Link starts with | Spec |
| --- | --- | --- |
| SCENE | New Composition | required |
| DATA CARD | New Composition | required + quoted text |
| HOLD | Hold Composition <id> | none |
| BUILD | Builds on Composition <id> | fixed shape |

BUILD shape:
`Using the previous composition, change only the [element] to [new description]. Keep every other subject, object, relationship and placement unchanged.`

## Operator path

1. Complete the US-first brief and hook/payoff/plain-language plan; independently review script/source quantities.
2. Confirm reviewer access/cost consent plan, explicit host profile, pins and final route before expensive work.
3. Obtain bounded narration authorization if generating audio; check actual narration and real duration before locking/long graphics. Existing master stays unchanged by default.
4. Under actual scope, produce one opening sample at most 60 seconds and obtain its required feedback. Replan all affected windows on the real master clock before the native candidate.
5. Select the explicit timing policy/consent, use the existing --candidate-full route for one native1080 candidate, verify/decode/bind the real file, then obtain required whole-file reviews and deliver those same bytes. Publication is separate. See CHANNEL_EXECUTION.md / workflow.json for scope.


## Visual density bar (channel signature)

Full law: `VISUAL_SIGNATURE.md`.

- **Silent-film test** on every shot.
- Use only layers needed to teach the relationship; no minimum decorative layer count for authored SVG.
- Ban: centered Lucide + title as the whole frame.
- New authored-SVG hosts use their complete explicit profile and purpose-built diagrams. The cinema kit is retained for explicitly selected legacy/cinema hosts only; never choose it just because files exist.
- HOLD: exact stable holds are permitted; do not add ambient drift merely to keep pixels moving.
- BUILD: one meaningful morph; lock everything else.
- Storyboard Specs must describe structures and transformations, not “nice icon diagram.”


## Legacy/cinema capability reference (not the new-host default)

Defined in `VISUAL_SIGNATURE.md`, grammar in `SKILLS/cinematic-motion/SKILL.md`, contracts in `EPISODE_SKELETON/STYLE_KIT.md`.

| Capability | Kit (`src/cinema/`) |
| --- | --- |
| Directed shot | `CinemaShot` (camera Move + coverage `cuts` + grade + overlay + letterbox) |
| Camera | `orbit`, `pushIn`, `pullOut`, `crane`, `truck`, `dollyZoom`, `topDown`, `macroSlide`, `revealRise`, `lockedDrift`, `whipArrive` |
| Light / lens / atmosphere | `StudioRig`, `LightSweep`, `GlossFloor`, `Dust`, `Beam`; grades `commercial` / `trailer` / `archive` (DOF, bloom, CA, grain) |
| Money-history props (default) | `Coin` / `CoinStack`, `Banknote` / `BanknoteStack` (no portraits or legible legends), `LedgerBook`, `Document` (seal, stamp), `Vault`, `Scale`, `Factory`, `Road` (road / rail), `TimelineRail`, `Building` (bank, treasury, exchange, HQ), `Ship` (trade routes) |
| Flow metaphors | `Pipe` (flow pulse), `Tank` (fund / reserve level), `Valve` (policy control); build belts/conveyors from primitives |
| Legacy / optional props | `Wafer`, `Chip`, `ServerRack`, `Crane`, `Container` / `ContainerStack` (kept for the rare story that literally needs them; never defaults), `Shatter` (failure / collapse) |
| Physical quantities / maps | `Column`, `ShareRing`, `UnitField` (exact), `GeoMap` (sourced coordinates) |
| Numbers / type | `KineticNumber` + `lib/formatMetric.ts`, `TitleSlam`, `LowerThird`, `AnchorLabel`, `Caption`, `SplitPanel`, `SourceTag` |
| Evidence overlays | `LedgerCard`, `HighlightSweep`, `TerminalBlock` (records / log excerpts; inside a shot overlay) |
| Transitions + SFX | chosen in `src/data/cinema.json`; `Episode.tsx` renders them |

Rules: pick what the narration earns; each window has one idea and one hero, but the camera, layout and transition
vary across the episode (gate limits in `LIMITS.json → cinema`). Frame-driven only. Numbers match the Claim Ledger.

## Motion timing

Use the **Canonical motion table** in `VISUAL_SIGNATURE.md` only (enter, stagger, title slam, transitions, coverage @ 30fps). Do not invent a second table.

## Episode project template law (no setup friction)

Every `04_REMOTION_EPISODE/` **must** match `EPISODE_SKELETON/` for tooling:

1. Scripts: `start`, `studio`, `studio:audio`, `render`, `render:preview` (see skeleton `package.json`; `render:linux` = software GL).
2. `pnpm.onlyBuiltDependencies: ["esbuild"]`.
3. Pins: Remotion stack **4.0.546** (incl. `@remotion/three`), `three@0.170.0`, `@react-three/fiber@8.17.14`, `@react-three/postprocessing@2.16.6`, `postprocessing@6.36.4`, `lucide-react@0.468.0`, React **18.3.1**; retain `@remotion/google-fonts` only because it is pinned for upstream stack compatibility. Do not import/use it to load fonts; new approved typography loads bundled local Inter (no automatic migration of locked projects) via `@remotion/fonts@4.0.546` (no network font requests).
4. Root `props.final.json` always present; no `package-lock.json`; no unused `pnpm-workspace.yaml`.
5. `<Composition id="Main" />` static string only (never `id={variable}`).
6. README: Windows-safe — `pnpm run studio:audio` / `--props=props.final.json`; never single-quoted inline JSON props.

Full contract: `REMOTION_EPISODE_DELIVERY.md`.


## Minimalist Premium Dark & Gold (toolchain v13.5)

Apply `BRAND_STYLE.md` and current `VISUAL_SIGNATURE.md`. Set fixed gold and `brand_profile` from `EPISODE_SKELETON/src/data/brand.json`; run `check_brand.py` and deliver `GATE_BRAND.json`. Use matte/graphite structure, warm-white type, one gold focus, sparse labels, meaningful motion and restrained post-processing. Older reference fixtures are examples of craft, not default palette/intensity. Before first full rollout render a 30–60-second representative brand sample and obtain actual operator approval. Missing render/build evidence remains UNVERIFIED. Preserve script fingerprints, claims, timing and IDs for visual-only changes.

## v13.18 SVG / text clearance
Read MOTION_SYSTEM and routed SVG-primary/clearance guidance; optional helper kit is selective, not a new rendering engine or production dependency. Preserve all formal source/sync/gate/pin requirements.


**Required focus contract (v13.19):** Before visual planning, construction or review, read `SKILLS/explanatory-motion/single-focus-contract.md`. One primary semantic event at a time; finish, settle and allow its read before the next. Related parts may co-animate; unrelated/ambient motion is still. This supersedes conflicting legacy multi-cue defaults, not identity, timing locks or gates.

Check actual narration anchors, stable native text and rendered clearance. A declared non-overlap schedule alone does not prove actual focus. Do not introduce early numerical extents, extra clocks, unapproved audio edits or open-ended optional polish.

{{shared:shot-typography-routing}}

### v15 environment route — reuse first
Use run.py setup --project PROJECT (no --fetch) before any installation request. It discovers/verifies owned exact runtime files and prepares a separate PROJECT/04_REMOTION_EPISODE without source/audio/permission/account carryover. Repeating the same binding only revalidates bytes; no download/install/render/copy. Only when no accessible runtime exists and actual installation consent is present add --fetch; the fixed shared slot avoids fresh independent installs per chat. Missing other-chat files cannot be inferred into existence. Registry metadata is not readiness or authority; before guarded dispatch source cache and project dependency bytes are checked. Unbound existing dependencies, incomplete slots and hash mismatches stop without overwrite/repair/fallback. Exact pins/security and independent/project review gates remain unchanged; optional model profiles not covered.
