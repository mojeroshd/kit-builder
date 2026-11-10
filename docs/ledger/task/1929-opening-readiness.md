# 1929 opening readiness

- Step: PROJECT.md Stage 4; ADVISOR_HANDOFF Next actions 2–3.
- Reuse: latest owner thumbnail decision and all gate decisions in `docs/DECISIONS.md`; `docs/RUNBOOK.md` route and v3.1 commands; read-only 1929 branch `569279be6132a2d5f9685825842c446aebf4a86e`; Studio second availability pass; route-view lesson L252, test-registration L255 and consent lessons L225/L261.
- Goal: determine the 1929 opening route through the next real owner stop, safely fix reproducible technical blockers, register publication fixtures in default acceptance, and investigate receipt-bound provider dispatch without any provider call or fabricated gate.
- Plan: verify real checkpoint and restore a scratch copy; run the documented route and all safe dry steps; reproduce blockers before fixes, prioritize integrity/consent; compare extended failures to starting main; test docs, default acceptance and pins; merge only after applicable gates pass.
- Starting Kit main: `043c9c110bc944d9733a7d68feaedd961dd22952`; 1929 research branch remains read-only; Studio main `e75c62986b2acceced2d49d8f3d6b71f43d51482`.

## Initial resume (historical)

Read the 1929 research ledger and documented restore commands; locate and verify the actual project checkpoint before scratch restore. Do not assume the research branch's spec is an approved checkpoint or create a gate. Preserve zero provider/quota calls.

### Offline checkpoint and P0 reproduction

- Restored the verified private 1929 checkpoint into scratch only (archive SHA-256 `41312c41e343b5dfcf19d9c67d60f0650edd846bff58d4834b8c4e6a48ec4a14`); its 42-sentence draft SHA-256 matches the read-only research branch. Fresh consent remains required.
- The initial route shows Research scope and quota NEXT; Topic-check and comment evidence and the remaining production gates BLOCKED; the final publication entry reports the obsolete tool missing. No provider was called and no gate was pre-filled.
- Same-main extended baseline (`043c9c1`): 1,444 run, 2 failures, 89 errors; baseline report retained in scratch for exact comparison.
- P0 confirmed offline: an unrelated synthetic consent permits a legacy audio dispatch with an unapproved plan hash to reach a mocked provider. The added regression is intentionally red; it makes no network calls.

### Intermediate resume (historical)

Bind legacy provider requests to the actual current-epoch owner receipt for the exact plan; complete red/green offline regressions, register all new tests including the publication suite, and continue the scratch route without manufacturing owner consent or modifying the 1929 research branch.

### Initial P0 fix and acceptance registration

- The documented legacy exact audio-plan owner message is now checked against the active epoch/project receipt, not merely the caller's hash. Automatic and manual ASR recheck the same receipt immediately before each mocked transport; automatic v3.1 continues to revalidate its separate Text Lock witness and action-scoped consent. No real consent or provider request was created. This is local structural binding, not authentication of the human.
- Regression: generic grant, unrelated plan, changing grant mid-run and manual-ASR bypass were red before the change; focused audio/v3.1 run 73/73 PASS after it. Current full default acceptance selects 727 registry + 117 research = 844; 844 run, 0 failed/errors/skips, 36/36 groups, offline handoff PASS. Publication validator's 29 methods are included and separately pass.
- Documentation tests 12/12 PASS. Same-main extended baseline remains recorded above, and an exact final extended comparison remains pending.
- Further audit: pre-v3.1 research currently checks the quota amount and epoch but not the plan against the actual prose receipt; investigate with a fail-first offline test. The runbook also still describes the historical publication route as missing despite the new private draft tool; examine without treating draft creation as publication or an approval.

### Intermediate resume (historical)

Reproduce and address remaining legacy research plan binding if confirmed; repair the stale publication diagnostic with red/green tests; execute only safe offline steps on the real scratch project, register any new tests, run docs/default/extended comparison and pin proofs. C41 catalog coordination and genuine owner approvals remain separate requirements; do not fake either or modify Studio under the Kit Builder role.

### Further fixes and verified state (2026-11-10)

- Legacy research P0 confirmed: an unrelated synthetic current-epoch grant with enough quota reached a mocked subprocess for a different plan. It now requires the actual exact-plan owner message and rechecks the plan and same receipt before every request in the existing research launcher. The v3.1 topic witness remains separate. The per-request launcher was exercised with a synthetic changed grant; no live calls were made.
- Also reproduced and fixed a direct manual-ASR bypass of a partially witnessed v3.1 packet. Focused audio, milestone and v3.1 tests: 147/147 PASS; the added partial-witness and per-request research tests individually PASS. The final `test_legacy_plan_binding.py` has seven registered methods.
- Route P1: the diagnostic tested the retired historical publisher rather than `scripts/publication_step.py`; red before fix (`MISSING-TOOL` instead of `NEXT`), then route tests 21/21 PASS. RUNBOOK now distinguishes the private draft from the still-missing historical publisher and from publication approval.
- Actual scratch route after the fix: Research scope and quota NEXT; Topic-check/comments BLOCKED; Topic choice and sources DONE; all subsequent steps BLOCKED, including publication. No `MISSING-TOOL` remains. Two out-of-order warnings remain because bound research/draft exists but native rounds and comment attempts are not in this restored project. The adapted verified EpisodePack has topic-check evidence, but reports zero comments and `native_transfer: null`; do not forge prior round/attempt files or infer completion. Fresh consent is missing. The approved brief is not script, audio or publication approval. Studio second pass: 28/42 candidates and 27/42 distinct, with contextual-only items and unresolved rights; not clearance. Draft is 42 sentences / 634 words, estimated 275.65 seconds, not an approved one-minute opening. No opening was prepared or gate pre-filled.
- Default acceptance prior to the final module-pin update: 731 registry + 117 research = 848 selected/run, 0 failures/errors/skips; 36/36 suites and offline handoff PASS. It includes the 29 publication tests and seven new binding tests. Documentation tests 12/12 PASS, and `git diff --check` PASS. Fresh acceptance after final module-pin update: 848/848 PASS, 0 failures/errors/skips, 36/36 groups and offline handoff PASS; report `/vercel/sandbox/data/1929-opening-readiness/default-pins.json`.
- Same-main extended (pre-final-module-pin) comparison: main 1,444 run, 2 failures, 89 errors; branch 1,481 run, 2 failures, 89 errors; no skips. All 91 failure/error identities are identical, including a suite-level import error; zero added/removed. This is not a passing suite. See `1929-opening-readiness-failure-comparison.txt`; raw JSON reports are in `/vercel/sandbox/data/1929-opening-readiness/` and its `main-baseline/` subdirectory.
- Pin caveat: main's historical module registry already had stale entries for `front_safety.py` and `front_research.py`. The current changes update exactly those two `release_sha256` values to the current sources; a structural comparison proved all other module entries and fields unchanged. The earlier pushed intermediate commit `5e1c992` changed `front_safety.py` without updating its historical module pin in that same commit: this was an execution mistake against C25. The final task commit contains the further safety change and matching pins, but the intermediate history remains. Do not conceal this; resolve C25 transaction/merge semantics without rewriting the pushed branch unless authorized, and do not merge until resolved.
- C41: Studio `origin/main` is `e75c62986b2acceced2d49d8f3d6b71f43d51482`, with its publication validator row. Studio worktree is older `630bbf9`; read the remote ref, not its worktree, for current catalog. Changed reusable front route, safety, and research tools need current Studio catalog coordination under C41, but Kit Builder must not execute Studio changes. No cross-role edit was made.

### Resume here

This is a deliberately incomplete, pushed working branch, not a merge or production authorization. Restore `task/1929-opening-readiness` from remote, read `docs/DECISIONS.md`, the rules and this ledger; re-run extended same-main comparison after the final module-pin update and rerun default acceptance if later changes affect it. Verify and address C25's earlier intermediate commit, coordinate C41 catalog work without crossing roles, append any genuinely new reusable lessons with `scripts/append_lesson.py` and proof, and rerun documentation/pin proofs. Investigate the out-of-order imported research/comment evidence and complete the safe, zero-provider dry route only up to the next real owner stop; do not invent research history, consent, a one-minute script, or approvals. Resolve all blockers before C40 merge/delete; no upload, provider/quota call, render or publication is authorized by this task.

### 2026-11-10 resumed: advisor decisions and music credit

- Advisor instruction in the current task: do not rewrite pushed intermediate `5e1c992` (C37); disclose its C25 same-commit pin gap as a lesson and here, with matching final pins and a normal merge if applicable gates pass. The earlier gap is not retroactively cured.
- C41: checked Studio `origin/main` catalog `e75c62986b2acceced2d49d8f3d6b71f43d51482` for every changed path against starting main; no catalog row names any of them. Under the advisor's scoped decision, these internal fixes to existing commands need no Studio row. No Studio work was done.
- Restored the historical CAVERNS — Density & Time music credit in the private draft. Studio `origin/main:docs/ledger/task/first-episode-silver-render.md` records its selection and actual full private render. This is not rights clearance, render acceptance or publication approval. The unchanged generator input will not reproduce the manually restored line; see publication ledger correction.
- Re-downloaded the named existing 1929 private checkpoint; SHA-256 `41312c41e343b5dfcf19d9c67d60f0650edd846bff58d4834b8c4e6a48ec4a14` matches the original ledger. No upload or provider call. Documentation test 12/12 PASS after the credit correction.

### Resume here (2026-11-10, current)

Use the pushed task branch, never redo pushed passing steps. Bootstrap with owner-supplied `Token.txt` (SHA-256 `5f11bf0e21154f13161d71d8c463d9d3f40c351aa4dc43cafd56c170650530fe`) if a new sandbox needs it reattached. The checkpoint downloaded in this sandbox is local only and can be recovered from the named existing private release and verified against the hash above; restore to a fresh canonical scratch location and never transfer consent. The fresh post-pin same-main extended runs are in progress; compare every failure/error identity, document results, pin proofs and lesson append proof; rerun final docs. Continue only safe zero-provider dry steps to the real owner stop and batch fresh consent scope plus opening sentence selection without inventing a packet or approval. No publication, upload, real provider/quota request, Studio work, rendering, or fabricated consent is authorized. Merge and delete only once applicable gates and task definition of done pass.
