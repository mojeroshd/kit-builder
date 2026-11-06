# Scene reuse inventory — task ledger

**Status: partial, stopped by owner priority.** No further inventory work was requested.

- Goal: inventory existing directing, cinematography, motion, scene-template and catalog material across both repositories and their available history, classify it against current rules, and map useful material to the six planned templates. No implementation, rendering, changes to Studio, or new documents beyond this ledger.
- Base Kit Builder `0c9f79c650c5c6365797acf76d9db50b3026dee1`, checkout `/data/kit-builder`; task branch `task/scene-reuse-inventory` was created and pushed before this ledger. Read `docs/RULES.md`, the entire journal and `docs/ADVISOR_HANDOFF.md` first.
- Studio main at clone: `3ddec88a0129211736c9db1f73cf3e8fb1708589`, checkout `/data/scene-inventory-studio`. Both clones report non-shallow history; branch and history discovery, content classification, licence review and six-template mapping follow.
- Plan: discover before selecting; enumerate all remote refs and historical path changes, inspect surviving and historical candidates and their licence evidence; identify cinema directories and record coverage limits; classify each relevant item, produce the mapping and report, verify documentation, push passing steps, merge and delete the branch.

## Part 1 — discovery and reviewed evidence (INCOMPLETE)

- Discovery was performed at Kit Builder `0c9f79c650c5c6365797acf76d9db50b3026dee1` and Studio `3ddec88a0129211736c9db1f73cf3e8fb1708589`; the task ledger started at `ea2644a6b4023241e73858df1ab2590eda79dd62`. Both clones are non-shallow. All accessible remote branches were fetched; Kit was later pruned to distinguish a deleted stale remote-tracking ref from live branches. Reachable history does not prove visibility of inaccessible or unadvertised refs.
- Discovery commands, in each repository: `git fetch --prune origin '+refs/heads/*:refs/remotes/origin/*' --tags`; `git for-each-ref --format='%(refname:short) %(objectname)' refs/remotes/origin`; `git rev-list --all --count`; `git ls-tree -r --name-only main`; `git log --all --format= --name-only --no-renames | sort -u`; `git rev-list --all --objects`; `rg -i 'cinema|cinematic|director|directing|shot|scene|catalog|camera|motion|storyboard|template' history-paths.txt`; `rg -i '(^|/)cinema(/|$)' history-paths.txt`; `rg -i '(^[0-9a-f]{40} |/)cinema(/|$)' objects.txt`. An initial `git ls-tree -r -l --name-only` invocation combined incompatible flags; it was corrected to the command above (C05).
- Main/history path discovery yielded 254 keyword-matching historical paths in Kit and 317 in Studio. These are search hits, not a count of distinct relevant craft items; many are duplicates, fixtures or unrelated. A full semantic classification of the hits, all historical versions and contents, and non-keyword paths is still pending. This ledger is intentionally not a completion claim.
- No exact `cinema/` path component appeared among tracked paths or Git tree objects in the available history. Kit `TOOLCHAIN/RULES/reference/shared/skills/cinematic-motion/SKILL.md`, `explanatory-motion/runtime.md`, and `docs/STUDIO_TEST_DEPENDENCIES.md` nevertheless refer to `src/cinema` runtime files. Those references are not proof that the folder exists in the accessible repository. The latest available version of each of nine tracked/historical ZIPs was enumerated and contained no `cinema/` member; earlier ZIP versions were not exhausted.

### Reviewed sources (partial)

K = kit-builder main; S = studio main. Size is Git blob bytes at the pinned main head. These provisional classifications are based on focused content inspection; some longer items were screened by sections/excerpts, not read in full. L182 forbids treating that as a completed semantic audit. Classification concerns the identified content, not a license to adopt a whole legacy workflow.

| Repo | Path | Branch / commit | Bytes | Class | Reason and rule/lesson |
|---|---|---|---:|---|---|
| K | `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/scene-grammar.md` | main `0c9f79c` | 1664 | ADAPT | Meaning-first grammar and stable anchor; apply real-asset catalog rather than legacy generator (S25, S30, L56). |
| K | `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/camera-purpose.md` | main `0c9f79c` | 1610 | ADAPT | Purposeful finite moves; enforce current document-specific limits (S31, S44). |
| K | `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/patterns.md` | main `0c9f79c` | 5362 | ADAPT | Transfer, comparison, time and uncertainty taxonomy; do not inherit old pipeline assumptions (S25, S28). |
| K | `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/map-integrity.md` | main `0c9f79c` | 2115 | REUSE | Preserve aligned geographic transforms and source/attribution discipline as editorial guidance (S06, S28). |
| K | `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/data-geometry-contract.md` | main `0c9f79c` | 2510 | ADAPT | Truthful units, missing values and one clock; verify APIs and integrate with current resolver (S02, S15, S28). |
| K | `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/entry-connection-readable-tail.md` | main `0c9f79c` | 5622 | REUSE | Storyboard visible initial state, action and settled payoff; connections attach to subjects (S25). |
| K | `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/misreading-tests.md` | main `0c9f79c` | 4425 | ADAPT | Test plausible wrong inferences without asserting unobserved audience validation; use current review workflow (S09, S28). |
| K | `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/visual-verbs.md` | main `0c9f79c` | 1395 | ADAPT | Keep source-bound entity identity and relations; remove icon assumptions (S05, S24). |
| K | `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/pre-render-review.prompt.md` | main `0c9f79c` | 2844 | ADAPT | Review intended reading and evidence, not legacy roles or inherited approval (S09, S25). |
| K | `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/connected-scenes.md` | main `0c9f79c` | 1488 | ADAPT | Reuse a single component in standalone and full compositions with the selected handoff resolver (S02, S30). |
| K | `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/native-svg-effects.md` | main `0c9f79c` | 2879 | ADAPT | Use frame-driven path reveals where meaningful; do not import unverified dependencies or icons (S24, S28). |
| K | `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/renderer-fixture-spec.md` | main `0c9f79c` | 4247 | SET ASIDE | Design marked NOT_RUN, not a real rendered test or approved reusable template (C19, S09). |
| K | `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/runtime.md` | main `0c9f79c` | 3598 | SET ASIDE | Legacy runtime expects untracked src/cinema and Inter; conflicts with channel direction (S24, S26, L56). |
| K | `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/icon-roles.md` | main `0c9f79c` | 2211 | SET ASIDE | Legacy icon guidance conflicts with current icon ban (S24). |
| K | `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/semantic-asset-provider.md` | main `0c9f79c` | 2488 | SET ASIDE | Lucide/icon provider guidance conflicts with current asset approach (S24, L56). |
| K | `TOOLCHAIN/RULES/reference/shared/skills/typography-kit/README.md` | main `0c9f79c` | 1702 | SET ASIDE | Inter-only legacy activation conflicts with current channel typography (S26). |
| K | `TOOLCHAIN/RULES/reference/shared/skills/cinematic-motion/SKILL.md` | main `0c9f79c` | 11270 | ADAPT | Camera/shot intent is useful; legacy src/cinema implementation and conflicting shot rules are not authority (S24, S30, L56). |
| K | `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion-kit/README.md` | main `0c9f79c` | 3570 | ADAPT | Conceptual components only: expected ../cinema helpers are not tracked; use current host and real assets (S30, L56). |
| K | `TOOLCHAIN/RULES/reference/shared/skills/svg-flow-kit/README.md` | main `0c9f79c` | 2785 | ADAPT | Connector arithmetic is conceptual; missing ../cinema/settledMotion prevents treating it as drop-in (S30). |
| K | `TOOLCHAIN/RULES/scene-templates.md` | main `0c9f79c` | 6690 | ADAPT | Eight old recipes supply semantic inputs only; old generator and quote limits are not current Studio templates (S30, S33, S44, S48, L56). |
| K | `TOOLCHAIN/SYSTEM/config/shared/skills/explanatory-motion/scene-grammars.json` | main `0c9f79c` | 2196 | ADAPT | Grammar taxonomy, not validated drop-in template or audience evidence (S25, S30). |
| K | `TOOLCHAIN/SYSTEM/config/shared/skills/explanatory-motion/semantic-pattern-catalog.json` | main `0c9f79c` | 2366 | ADAPT | Relation taxonomy only, bind to sourced content and real assets (S05, S30). |
| K | `TOOLCHAIN/SYSTEM/config/shared/skills/explanatory-motion/asset-catalog.template.json` | main `0c9f79c` | 845 | SET ASIDE | DRAFT placeholder is not an actual cleared asset catalog (S06, C19). |
| K | `TOOLCHAIN/tests/probe/src/data/cinema.json` | main `0c9f79c` | 75 | SET ASIDE | Single cut-window fixture is not a scene catalog (S30). |
| K | `TOOLCHAIN/tests/role_tests/scripts/python/production/test_cinema_gate.py` | main `0c9f79c` | 9627 | SET ASIDE | Legacy gate expects 3D cinema constructs, not Studio catalog acceptance (S24, L56). |
| S | `docs/DOCUMENT_MOTION_V9.md` | main `3ddec88` | 2527 | ADAPT | Real document recipe selection and frame checks predate v3 document rules (S31–S48). |
| S | `docs/MOTION_PART2_GAP.md` | main `3ddec88` | 369 | ADAPT | Names missing comparison and timeline work, not completed templates (S30, C19). |
| S | `docs/TIMING_v6.md` | main `3ddec88` | 8129 | ADAPT | Use narration-derived timing principle, not EP2 shot numbers (S02, S15). |
| S | `.agents/skills/studio-documentary-motion/SKILL.md` | main `3ddec88` | 4901 | ADAPT | Current workflow and real-asset direction; current rules supersede any conflicting guidance (C38, S30). |
| S | `.agents/skills/remotion-maps/techniques/static-map/TECHNIQUE.md` | main `3ddec88` | 1062 | ADAPT | Local map plate technique needs dated geographic sourcing, rights and API verification (S06, S28). |
| S | `.agents/skills/shot-composition/SKILL.md` | main `3ddec88` | 12995 | ADAPT | Composition and purposeful camera concepts; reject 3D/unsupported motion and follow document limits (S24, S44). |
| S | `.agents/skills/animation-principles/SKILL.md` | main `3ddec88` | 8527 | ADAPT | Easing and holds as frame-derived motion, no new timing clock (S15, S25). |
| S | `.agents/skills/chart-animation/SKILL.md` | main `3ddec88` | 10526 | ADAPT | Data-to-pixels and labels, but do not invent intermediate historical data (S28). |
| S | `.agents/skills/animated-infographic/SKILL.md` | main `3ddec88` | 10710 | ADAPT | Sequencing and connector ideas only; omit icons and dashboard-like examples (S24, S25). |
| S | `.agents/skills/map-animation/references/vector-maps.md` | main `3ddec88` | 10060 | ADAPT | Projection and route layering require verified period geography and current motion/clock rules (S15, S28). |
| S | `.agents/skills/map-animation/references/earth-studio-to-ae.md` | main `3ddec88` | 6842 | SET ASIDE | External 3D/AE workflow conflicts with 2.5D and compute restrictions (S24, C30). |
| S | `.agents/skills/kinetic-typography/SKILL.md` | main `3ddec88` | 7793 | ADAPT | Restrained readable text reveals; use channel fonts and exact approved captions (S04, S18, S26). |
| S | `src/document-shot.tsx` | main `3ddec88` | 6868 | ADAPT | Real document composition exists; v3 bands must not overlap, with S48 checks (S48). |
| S | `src/document-shot-layout.cjs` | main `3ddec88` | 4856 | ADAPT | Use camera geometry and strength helper with current document constraints and S48 band geometry (S44, S48). |
| S | `src/documentary.tsx` | main `3ddec88` | 13578 | ADAPT | Photo motion can be generalized; map coordinates and move selection are EP2/shot-id specific (S02, S03, S28). |

### Six-template mapping (provisional, not a claim that templates already exist)

| Template | Exact file and section | Use / adaptation |
|---|---|---|
| Document | Studio `src/document-shot.tsx`, `V3DocumentShot`; `docs/DOCUMENT_MOTION_V9.md`, Selection and Frame check | Existing real-page compositor and camera selection; remove overlapping bands and apply all S31–S48 checks. |
| Photo | Studio `src/documentary.tsx`, `MovingPhoto` / `DepthPhoto`; `.agents/skills/shot-composition/SKILL.md` | Real photo and optional depth layers; replace shot-ID cycling with intent and verify asset rights. |
| Static map | Kit `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/map-integrity.md`, Maps; Studio `.agents/skills/remotion-maps/techniques/static-map/TECHNIQUE.md` | Aligned fixed map plate, sourced dated geography and labels; verify API compatibility. |
| Date/timeline | Kit `TOOLCHAIN/RULES/scene-templates.md`, timeline_date; `explanatory-motion/patterns.md`, time; Studio `docs/TIMING_v6.md`, v6 selection and implementation | Take sourced chronology and frame timing principles, not generated fixtures or hard-coded EP2 frames. |
| Comparison | Kit `explanatory-motion/patterns.md`, comparison; Studio `docs/MOTION_PART2_GAP.md`, split_compare | Common unit and baseline with sourced values; named Studio comparison remains a gap, not a completed component. |
| Money flow / Sankey | Kit `explanatory-motion/data-geometry-contract.md`, Quantitative truth; `patterns.md`, transfer; `scene-templates.md`, money_flow | Source amounts, units, node/flow definitions; check conservation where warranted. Existing example is a simple flow, not a ready verified Sankey. |

Paths beginning `explanatory-motion/` in this mapping are under `TOOLCHAIN/RULES/reference/shared/skills/`.

### Licence notes

Studio `docs/LICENSES.md`, Vendored skills: iart map, data, kinetic typography and motion skills are MIT; frankxai motion-design skills are CC0-1.0; no licence was found upstream for remotion-dev/skills at the recorded pin (not proof none exists). Full source commits are in that file. S07 distinguishes build-tool/skill licences from publication rights; sample media is not automatically cleared. S37 requires byte-identical vendored skills. Remotion has a separate licence; commercial eligibility has not been checked.

### Remaining work before merge

Classify every genuinely relevant discovery, including non-main and deleted versions, and finish the evidence-specific table rather than assuming a path keyword establishes relevance. Assess later content search results and non-keyword asset paths. Resolve any rule conflicts within authorized scope, run current documentation, acceptance and same-main legacy comparisons before merge (C21, K15), capture nonduplicate reusable lessons if any (C34–C37), push passing steps and merge only once all user criteria are actually met (C11, C27). No video or Studio modification was made.

### Additional history-search evidence

- Content search across every currently reachable commit used `git rev-list --all > commits-current.txt` and `git grep -I -l -i -E 'cinema|cinematic|director|directing|shot|scene|catalog|camera|motion|storyboard|template' $(cat commits-current.txt) --`. It returned 115,297 commit:path hits across 716 distinct Kit paths at 205 commits, and 50,342 commit:path hits across 416 distinct Studio paths at 134 commits. Many hits are incidental or repetitions; search is complete over accessible reachable text but review/classification of the resulting candidates is not. Counts differ from the earlier discovery because local refs changed during the task and deleted remote-tracking refs were pruned. No matching tracked pathname contained a `cinema/` component.
- Deleted Kit historical fixtures at commit `41a456cabfe6a5c94898fe966e5fdb1a9e5374c2`, under `TOOLCHAIN/tests/fixtures/scene_templates/`: `amount_reveal.json` 173 B, `document_quote.json` 197 B, `ledger_compare.json` 393 B, `map_route.json` 459 B, `money_flow.json` 216 B, `timeline_date.json` 209 B. **ADAPT** as synthetic schema illustrations only, never source evidence or a current Studio implementation (S05, S28, S30, L56). The map is a synthetic shape and the money example has just one source and destination, not a verified Sankey.
- In that same historical directory and commit, `real13-spec.json` 4,445 B and `real13-facts.json` 1,495 B are **SET ASIDE** as publication facts: examples explicitly label the facts synthetic and several quotation fragments are incomplete (S05). `real13-short-shot-exception.json` 937 B is **SET ASIDE** as an old fixture-specific exception using Inter and a stationary text beat, not authority to change current thresholds (C03, S24, S26).
- No pin reference to this ledger was found in the checked-out repository (`rg -n -F 'docs/ledger/task/scene-reuse-inventory.md'`, excluding this ledger); no pin was changed. Existing L182 already records the danger of classifying from headings or search hits, so no duplicate journal lesson was appended at this partial step.
- The initial ledger passed `python3 -B -m unittest TOOLCHAIN.tests.test_rules_docs` with `Ran 5 tests in 2.794s` and `OK`. Subsequent partial-inventory verification and its commit are recorded by the Git history and the task report. Full acceptance and same-main legacy comparison are not yet run for this partial step; K15 remains required before any merge.
