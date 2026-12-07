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
## Current standing owner workflow
Read `SINGLE_CHAT_OPERATOR.md` first. Owner-supplied missing transcripts, Google free-only/USD0, one initial narration plan covering up to two normal synthesis calls (not retries), and at most one opening sample <=60s followed by a gated complete native1080 render supersede conflicting routine steps below. No final, independent-review, source, state or process gate is waived.

## Fixed video output policy
Read `RENDER_OUTPUT.md`: opening samples may use960x540; complete candidate/final media1920x1080. Keep layout at 1920x1080 and change render scale only. This never waives existing gates.

## Required v13.23 execution readiness
Read `PRODUCTION_READINESS.md` before new host setup or rendering. New hosts declare
production_guard_version=1.0 and use the checked ProductionCue adapter and existing
quantity_cues. New single-candidate full-episode rendering uses production_guard.py render --candidate-full, followed by exact-byte whole review and project delivery; never
raw render commands as a substitute. Missing audio capability/verified anchors,
incomplete numeric coverage or independent semantic sample/design review STOP rollout.
New-project samples require frame0 and at most60seconds, once; no routine full540 preview. Legacy --preview-full remains diagnostic and cannot be promoted. Historical style consent
is not current-source execution approval. Do not fill in another reviewer's verdict.

# REMOTION_EPISODE_DELIVERY — per-episode source (local or GitHub Actions render)

**v13.6 visual contract:** Read MOTION_SYSTEM and explanatory-motion. AI2 produces and self-tests; AI1 independently reviews output. Source/brand/text gates never authorize final acceptance. Conflicting legacy visual examples (3D-first, perpetual drift, minimum decorative layers) are superseded, not hard source/data/sync/technical gates.

## Intent

AI2 delivers `04_REMOTION_EPISODE/` — full episode motion-graphics source. The render route is the GitHub Actions workflow documented in `GITHUB_ACTIONS_PERSIAN.md` (standing route rule, owner 2026-12-06: Actions is the route during the trial phase; local and box renders are the fallback until the workflow is routine). Corrected 2026-12-07 (parity round): this line previously called the Actions workflow "optional manual", which inverted the standing rule.
Different episodes ⇒ different code. New channel hosts explicitly author `authored-explanatory-svg@1` (`PRODUCTION_PROFILES.md`); `EPISODE_SKELETON/` is retained for exact dependency pins and legacy compatibility, not as a default cinema host. Empty template-only delivery is blocking.

## Two handoff states (ONE definition everywhere)

The same authorized operator may perform source authoring and AudioFlow acquisition; no routine manual transfer or unsupported claim that AI2 cannot generate audio is required. SOURCE HANDOFF is a valid stopping state when media execution is not authorized/available; FINAL MEDIA HANDOFF requires the actual separately scoped media and reviews. Neither is publication permission; retain FINAL_QA and the human `RED_LINES_CHECKLIST.md`.

**SOURCE HANDOFF (AI2 delivers):**
1. `00_PLAN.md` + `GATE_PLAN.json` (`python check.py plan 00_PLAN.md`, real exit 0)
2. `01_SCRIPT.md`
3. `02_STORYBOARD.md`
4. `03_PUBLISHING.md`
5. `GATE_ALL.json` (`python check.py all …` real exit 0, `markdown_complete: true`)
6. `04_REMOTION_EPISODE/` (zip the folder if the chat needs a single file) with `spans.json` + `timing.estimated.json`
7. `GATE_REMOTION.json` (`python check.py remotion 04_REMOTION_EPISODE 02_STORYBOARD.md`, structural, **without**
   `--final`, real exit 0). Timing is estimated; this is not publish-ready. AI1 audits this set in FINAL_QA's SOURCE mode.

**FINAL MEDIA HANDOFF (same operator under actual scope, after narration exists):**
1. Actual acquired/imported immutable narration audio in `public/` and measured `src/data/timing.json` (`estimated: false`).
2. `GATE_REMOTION_FINAL.json` — `check.py` writes this name itself when `--final` is set, so the source report is never
   overwritten (`python check.py remotion 04_REMOTION_EPISODE 02_STORYBOARD.md --final`, real exit 0:
   measured timing, audio path/duration, selected validated runtime policy (adaptive plan + exact encoded total for new hosts; old reviewed planned-short only for frozen legacy hosts), `final=true` props).
3. Build checks in `04_REMOTION_EPISODE/` with real exit 0: `pnpm exec tsc --noEmit` and
   `pnpm exec remotion compositions --props=props.final.json` (the GitHub workflow runs both before rendering).
4. `GATE_STILLS.json` from the rendered video (real QA run) **or** an explicit `Stills QA: NOT RUN (<reason>)`.
5. FINAL_QA (FINAL mode) result recorded; then the human red-lines checklist.

`check.py all` hashes only 01–03. The Remotion folder is gated structurally by `python check.py remotion 04_REMOTION_EPISODE 02_STORYBOARD.md --final` (layout, lockfile pins, measured timing, narration audio path/duration, run key, placeholders and cinema/sync gates). Plan + visual quality = self-check + FINAL_QA + Studio.

**Known limits of the Remotion gate (audit-1 R10/R11/R13).** `check.py remotion` reads `cinema.json` and the shot
source text; it does not execute TypeScript or render, so it cannot prove the rendered frame matches the sheet
(a shot can declare `data-front` in `cinema.json` and frame something else). Type errors and missing compositions are
caught only by the build checks above. Runtime validation inside the project (`direction.ts`, `isMeasured`, `Timeline`,
`Ledger`, `ShareRing`, `ContainerStack`) fails loudly at render time; render determinism (same frame twice → identical
pixels) was verified once on the reference reel, not per episode.

## Folder layout (matches EPISODE_SKELETON)

```text
04_REMOTION_EPISODE/
  README.md               # Windows-safe pnpm scripts only (no single-quoted JSON)
  package.json            # unified scripts + pinned deps + pnpm.onlyBuiltDependencies
  props.final.json        # ALWAYS present ({"final": true, "withAudio": true}; the --final gate requires both)
  props.draft.json        # draft preview props ({"quality": "draft", "withAudio": true})
  pnpm-lock.yaml          # ships with the skeleton; keep it
  tsconfig.json
  remotion.config.ts
  # NO package-lock.json (pnpm only)
  # NO pnpm-workspace.yaml unless real monorepo
  src/
    index.ts              # registerRoot(RemotionRoot)
    Root.tsx              # <Composition id="Main" /> STATIC string + Thumbnail-1..3
    Episode.tsx           # measured Audio only + composition windows + withAudio prop
    theme.ts
    fonts.ts
    data/
      meta.json           # composition_id MUST be "Main" (docs only; Root uses literal)
      spans.json
      storyboard.ts
      timing.estimated.json
      timing.json         # sole composition import target; align_timing.py writes here
      thumbnails.json     # Thumbnail titles (<=3 words) copied from 03_PUBLISHING.md; empty = no Still
      cinema.json         # director's sheet: shot/camera/layout/transition_in/props per window (gated)
    scenes/
      Shot_*.tsx          # one directed shot per window (>= 25 code lines, <CinemaShot>, no thin wrappers)
      props/              # optional episode prop library shared by shots (recurring sets = continuity)
      ThumbnailStill.tsx  # 3D hero + <= 3 words, three compositions
    cinema/               # house cinema kit (copied verbatim; extend, do not fork)
    lib/
      timing.ts
      windows.ts
      sync.ts             # v4.2.2 useSync(): sync.at('<shot id>') / sync.progress(...) span anchors
      formatMetric.ts
  # NO src/dev/ (style fixtures live only in the skeleton; delete before delivery)
  public/
    audio/.gitkeep
    sfx/                  # whoosh/hit/riser/glitch/tick.wav (transition SFX, own synthesis)
```

## Code requirements

1. Frame-driven only (`useCurrentFrame` / `interpolate` / `spring`).
2. Default 1920×1080 @ 30fps unless packet says otherwise.
3. Custom named-part local SVG props primary; `lucide-react` only as the ready-made icon fallback (v13.18).
4. No human / photoreal / stock / still-slideshow plates.
5. Final audio obeys the selected validated policy: measured-only by default, or separately authorized reviewed-estimate with complete unchanged evidence. Diagnostic previews may use explicit estimated timing. Never silently promote estimates.
6. One `<Sequence>` per **composition window** (HOLD/group merged). BUILD continues the same window: the scene receives `buildFrames` and morphs ONE element; nothing remounts. Unknown shot/scene ids THROW (never a silent skip).
7. Storyboard parity and source-owned explanatory relationships. Use the selected profile; no minimum decorative layers or compulsory cinema kit for authored SVG. Retain required motion/transition data and all profile-specific checks.
8. Specs explain the supported relationship, source-owned values, layout, finite changes and settled reading hold. Camera/lens intent is optional when it teaches something, not a requirement to convert a diagram to cinema. Existing visual bans remain.
9. Specs: semantic color roles OK. Code: full tokens.
10. Optional `Thumbnail-1..3` Stills for Spec graphics (systems only).
11. **No internal ids on screen.** CLM/CALC/SRC/NUM ids may live only in code comments or under `claim` / `claims` / `ref` keys of episode data files (traceability). Display strings use human-readable source names (`SourceTag`). `check.py remotion` scans shot code, the kit and episode data JSON.
12. **Narration sync (v4.2.2).** Every on-screen number, every data primitive (`Column`, `ShareRing`, `UnitField`) and every new hero element enters on the span that says it: `const sync = useSync(props)` (`src/lib/sync.ts`), then `start={sync.at('2.3')}` or `grow={ease.outCubic(sync.progress('2.3', 1.2))}`. Literal span ids of the same window only; delay ≥ 0 only. New elements enter on span boundaries (main sentences), not one per sentence; between them the scene stays alive with camera, light or a BUILD change. The anchor must sit in the prop that makes the VALUE appear, written as a plain anchor OF THE RIGHT UNIT — frame props (`start`, `delayFrames`) take `sync.at('X.Y'[, sec])` [+ n] (a frame number); ratio props (`reveal`, `grow`) take `[ease.fn(]sync.progress('X.Y', sec)[)]` (0–1): `start` for KineticNumber/TitleSlam/LowerThird/AnchorLabel/Caption/SplitPanel, `delayFrames` for LedgerCard, `grow` for Column, `reveal` for ShareRing/UnitField/CoinStack/BanknoteStack/TimelineRail. An anchor only in `accentOn` (colour), `at` (position), text props or data-* attributes does not count. Sync components take explicit props only: no JSX spread and each timing prop once. The sync gate reads `src/scenes/*.tsx` with a real TypeScript parser (vendored in `tools/vendor/typescript`, run by `tools/jsx-sync-scan.cjs`; Node required): a scene that does not parse, or a scan that cannot run, is an error, never a skip; a scan result with the wrong structure is an error too. `check.py remotion` (sync gate) blocks unanchored numbers/data marks, anchors to another window, negative delays and a number anchored before the span that says it.
13. **Column camera (v4.2.2).** A shot that renders `<Column>` frames the comparison with `dataFront({ target: [x, maxHeight / 2, z], width, height: maxHeight })` (cinema.json camera `data-front`, or `coverage` with a `dataFront()` setup): frontal, eye level, long lens, shared baseline in frame, so heights read true. Orbit/push/dolly may open or leave the shot, but the payoff frame is `dataFront`.
14. **Data card grammar (v4.2.2).** Headline = the finding, not a description ("Debt doubled in 10 years", not "Public debt 2014–2024"); a small kicker for scope + years; values labelled directly on the marks (no legend); 3–4 hairline ticks at most, no full grid; one highlighted mark in the accent; a human-readable `SourceTag`; a mark that only illustrates (no Claim Ledger value) is labelled "schematic".

## Timing path (single rule)

1. `tools/align_timing.py` writes measured timing directly to `src/data/timing.json`.
2. Keep the narration WAV at the path in `timing.json` under `public/` (normally `public/audio/narration.wav`).
3. Restart Studio after replacing the timing module data.
4. Never `fetch('timing.json')` inside compositions.
5. Preview may use `timing.estimated.json`; `props.final.json` requires measured timing and mounted narration.
6. Review the one authorized opening before the full candidate. After the candidate exists, inspect actual selected early/settled and decoded states using existing stills/contact-sheet tools under scope. No routine whole540 preview or duplicate full encode is required. Report `GATE_STILLS.json` or truthful NOT_RUN; count distinct representative states actually viewed, not automatic visual PASS for every scene.

## spans.json

Emit ordered verbatim spans for the aligner. Prefer:
`python check.py export-storyboard 02_STORYBOARD.md --out 04_REMOTION_EPISODE/src/data` (grouped `### SHOTS` members, real routes, fps from `meta.json`, pause tags priced in the estimate)

**Window ownership.** `composition_key` resolves HOLD/BUILD to its base shot. Adjacent chained HOLD/BUILD is supported; a HOLD/BUILD that reopens an earlier composition after another window is rejected because one static component cannot safely reuse sync anchors across separate span sets. Copy every `composition_key` verbatim into `src/data/storyboard.ts` `compositionKey` (literal array; set `buildsOn` / `holdsFrom` to the link target). One shot file per contiguous window. If an older spans.json exists, re-run export-storyboard (narration is untouched; spoken hash unchanged).

## Non-goals

No cloud MP4 by default. The operator may use existing authorized local AudioFlow/runtime tools; do not install on the owner machine or perform downloads outside actual scope. Precise alignment cannot be claimed from metadata or rough lexical placement.

## Project contract (mandatory — every generated episode)

Preserve exact dependency pins and lockfile from `EPISODE_SKELETON/` (never deliver `src/dev/`). For new channel hosts, author the explicit `authored-explanatory-svg@1` profile contract (`PRODUCTION_PROFILES.md`); copying the legacy cinema kit is only for explicitly selected legacy hosts. Do not invent alternate scripts, IDs, or dep versions.

### 1. Unified `package.json` scripts (exact names)

These five are mandatory and byte-exact; the skeleton also carries `render:linux` (software GL: `--gl=swangle`), `still`, `build`, `upgrade` (allowed extras).
Remove `dev:style` (it points at the deleted `src/dev/`).

```json
"scripts": {
  "start": "remotion studio",
  "studio": "remotion studio",
  "studio:audio": "remotion studio --props=props.final.json",
  "render": "remotion render Main out/episode.mp4 --props=props.final.json --scale=1",
  "render:preview": "remotion render Main out/preview.mp4 --props=props.draft.json --scale=0.5"
}
```

Composition ID in `render` / `render:preview` **must** match `<Composition id="Main" />` in `src/Root.tsx`.

### 2. pnpm build authorization

```json
"pnpm": {
  "onlyBuiltDependencies": ["esbuild"]
}
```

Prevents `ERR_PNPM_IGNORED_BUILDS` for esbuild.

### 3. Pinned dependencies (no drift)

| Package | Version |
| --- | --- |
| `remotion` | `4.0.546` |
| `@remotion/cli` | `4.0.546` |
| `@remotion/fonts` | `4.0.546` (local Inter) |
| `@remotion/google-fonts` | `4.0.546` (always include) |
| `@remotion/three` | `4.0.546` |
| `three` / `@types/three` | `0.170.0` |
| `@react-three/fiber` | `8.17.14` (v8 = React 18) |
| `@react-three/postprocessing` | `2.16.6` |
| `postprocessing` | `6.36.4` |
| `lucide-react` | `0.468.0` |
| `react` / `react-dom` | `18.3.1` |

### 4. Deterministic files

- Always emit root `props.final.json` (default `{"withAudio": true}`) so `--props=props.final.json` never 404s.
- Never emit `package-lock.json`. Keep the skeleton's `pnpm-lock.yaml` (the WebGL stack is version-sensitive).
- Never emit root `pnpm-workspace.yaml` unless the episode is a real monorepo.

### 5. Static composition ID (Remotion Studio AST)

In `src/Root.tsx` register:

```tsx
<Composition id="Main" component={Episode} ... />
```

**Forbidden:** `id={meta.composition_id}` or any dynamic variable. Dynamic IDs break Studio (“Expected one composition with ID… found 0”).

### 6. Windows-safe README commands

- Forbidden: `--props='{"withAudio":true}'` (single-quoted JSON breaks CMD).
- Required: `pnpm run studio:audio` or `--props=props.final.json`.
- Prefer `pnpm install` / `pnpm run …` over npm aliases in episode README.


**Required focus contract (v13.19):** Before visual planning, construction or review, read `SKILLS/explanatory-motion/single-focus-contract.md`. One primary semantic event at a time; finish, settle and allow its read before the next. Related parts may co-animate; unrelated/ambient motion is still. This supersedes conflicting legacy multi-cue defaults, not identity, timing locks or gates.

Check actual narration anchors, stable native text and rendered clearance. A declared non-overlap schedule alone does not prove actual focus. Do not introduce early numerical extents, extra clocks, unapproved audio edits or open-ended optional polish.

{{shared:shot-typography-routing}}

## Mandatory3-thumbnail final output
Read THUMBNAIL_POLICY.md and use the integrated final publication pack command. Exactly3 JPG1920x1080 only in thumbnails/;3 content-distinct angles complementary to the title with honest hooks. No1280/PNG/extra copies. Planning3 specs alone is not completed final thumbnail delivery.

### v15 environment route — reuse first
Use run.py setup --project PROJECT (no --fetch) before any installation request. It discovers/verifies owned exact runtime files and prepares a separate PROJECT/04_REMOTION_EPISODE without source/audio/permission/account carryover. Repeating the same binding only revalidates bytes; no download/install/render/copy. Only when no accessible runtime exists and actual installation consent is present add --fetch; the fixed shared slot avoids fresh independent installs per chat. Missing other-chat files cannot be inferred into existence. Registry metadata is not readiness or authority; before guarded dispatch source cache and project dependency bytes are checked. Unbound existing dependencies, incomplete slots and hash mismatches stop without overwrite/repair/fallback. Exact pins/security and independent/project review gates remain unchanged; optional model profiles not covered.

## Finish the deliverable, not just its archive

When video is the requested outcome, a source/continuation ZIP is not its substitute. Diagnose the immediate missing dependency early and continue the supported route; do not repeatedly hand the owner technical recovery work. Preserve the distinctions between draft, governed candidate, owner-accepted output and native gate completion.

After acceptance of exact video bytes, packaging may rename/copy those bytes without another encode when permitted by the existing contract. Bind acceptance to the actual video digest, not a filename. A publication-assets package is not an online upload or publication grant. Owner acceptance must not be rewritten as independent review or a missing native receipt; an exceptional provisional render is not a general bypass recipe.

Technical QA records the actual encoded stream properties. An encoder may output AAC at a different sample rate/channel count than the immutable source WAV. Inspect and disclose the output; do not reject it only because it differs from source format, claim PCM byte identity, or re-encode accepted media unnecessarily. Decoding/correlation and selected frames are technical evidence, not actual listening or whole-file independent AV acceptance. Chapter navigation can describe accepted scene boundaries without claiming word timing. Omit unsupported timed captions rather than invent them.
