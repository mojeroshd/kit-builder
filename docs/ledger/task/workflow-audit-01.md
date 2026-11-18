# Workflow audit 01 — read-only end-to-end audit of the five-gate episode path

Date: 2026-11-18. Auditor: the single main agent (new one-agent model), read-only.
Scope: mojeroshd/kit-builder + mojeroshd/Studio, Gate 1 (topic) → Gate 5 (final package),
walked in the order the code actually runs. No code, rules, tests or data were changed;
the only writes are this report, its commit/merge, and the named branch operations.

## Orientation (recorded at start, re-verified at end — neither main moved)

- kit-builder `main`: `cbd026f5f9843940e4aaa9f813520f933979cb98` (local HEAD = origin/main, clean)
- Studio `main` (origin): `9362e2fdd22c793ff244babb4dfca887e1e33f56`
- Studio task branch `task/visual-readiness-root-20261117`: `695bee3bf26ed65766c5e18c6f5cab84be00c892` (clean)

## Test results (run for this audit, kit-builder)

- `python3 -B TOOLCHAIN/tests/test_rules_docs.py` — **12 tests, OK** (24.7 s).
- Default suite `python3 -B TOOLCHAIN/run.py test` — **could not start in this sandbox**:
  `ValueError: Missing Python dependencies; front setup --fetch explicitly authorizes pip download`
  (TOOLCHAIN/SYSTEM/scripts/python/front_research.py:22, reached from front_test_runner.main's
  `verify_phase1_setup()`). `scripts/stage_preflight.py --gate 1 --check-tests` independently
  reported BLOCKED: test-deps absent, `ModuleNotFoundError: No module named 'typer'`.
  Not bypassed: `--fetch` is a network download and out of audit scope. This is a verbatim
  live reproduction of FRICTION_LOG #243 and is used as evidence in finding F3. No pass is
  claimed for the default suite.

## 1. Current workflow — numbered map, in the order it actually runs

Front half (kit-builder, `TOOLCHAIN/run.py front …`, dispatched by run.py:37–59 to front_cli.py):

1. **Init** — `front init` creates PROJECT.json (fresh identity, run key, gate model v31),
   writes the first epoch (`.front-runtime/EPOCH.json`) and a stage checkpoint
   (front_cli.py `init`; front_safety.finish_stage creates a checkpoint after *every* stage).
2. **Consent** — `front consent` records a bounded owner grant bound to project + epoch
   (front_safety.consent). Scoped actions additionally use current-chat consent records
   (current_consent.py: exact project/action/artifact payload, `current-chat:` intent ref).
3. **Gate 1 — topic** — optional metadata-only discovery plan; `front v31-topic prepare`
   builds a topic packet; the owner's actual reply is recorded by `v31-topic accept`
   (topic receipt). Optional comment evidence: `front comments v31-plan/run`, hash-bound
   plan, one attempt only (stage_preflight.check_comment).
4. **Topic check** — `front research v31-topic-check-plan/run`: offline plan bound to the
   topic receipt, free-tier caps, keyword candidates + recorded per-candidate judgment.
5. **Research** — `front research v31-plan` (bound to topic receipt) → `run` (guarded
   dispatcher) → `bind` (EpisodePack). Claim ledger: `front ledger create`;
   `front quantities-review` for quantities. Draft/review refuse to run before a verified
   pack is bound (front_cli dispatch guard).
6. **Visual-coverage check** — Studio-side `scripts/asset_availability.py` against the
   draft. The kit route view cannot verify this step (front_route.py hardcodes its
   signal to False — finding F7).
7. **Gate 2 — draft + review** — `front draft` (spec-driven; authored-plan policy checks
   incl. who_paid spine); `front v31-shots` prepares the shot-witness packet bound to the
   draft **and the current epoch**; independent B review (`prepare-review`/`review`;
   author-as-reviewer is refused by convention L333); owner review packet → owner's
   actual reply → `front review`. stage_preflight --review-ready re-verifies all packet
   bindings incl. epoch hash.
8. **Text Lock** — `front text-lock`: verifies the shot packet, locks the script,
   records the shot receipt, creates the text-lock checkpoint (front_cli text-lock path).
9. **Gate 3 — audio** — `front audio v31-plan` (bound to the text receipt) → if consent
   is stale, a scoped consent packet + actual owner sentence → `front audio v31-run`
   (TTS route or owner-manual route; ASR; alignment). Owner-manual alternative:
   export → intake → align. Then `front v31-listening prepare` → owner's listening reply
   → `v31-listening confirm` (listening receipt).
10. **Handoff export** — `front handoff-v31 --listening-receipt …` (receipt mandatory for
    v31 projects) → private ZIP → `front_handoff_verify.py verify` → private GitHub
    release on kit-builder; stage checkpoint 'handoff'. Legacy exporters (v2/v3, plain
    `run.py handoff`) remain dispatchable for non-v31 projects (finding F14).
11. **Studio staging** — producer clone at the pinned handoff commit + handoff ZIP
    verified by SHA-256; `stage_v31.py` (consumer verifier + pinned baseline) → stage
    tests (`lean-render/test.cjs`). Plan authoring is per-episode and bespoke
    (e.g. build_episode_plan.py for 1987: hardcoded handoff/PDF digests, shot maps,
    photo pools); `episode_plan.prepare_episode` applies the plan checks — several only
    when the plan's own availability flags switch them on (finding F5).
12. **Gate 4 — samples** — guarded render (`render.cjs`: caption/resolution/credit gates
    → full-frame audit pass over every frame → renderMedia → stills → contact sheet →
    release-package.cjs writes captions.srt + SHA256SUMS) → private prerelease →
    owner sample approval (scoped; does not authorize a full render — RUNBOOK Gate 4).
13. **Full render** — documented as one monolithic guarded render; in practice on E2
    delivered as 6 selection-balanced chunks, each staged/rendered/uploaded, then
    ffmpeg stream-copy assembly and a global SRT built from per-chunk exports
    (undocumented path — finding F11). Private prerelease candidate.
14. **Owner final-video review** — Gate 4 acceptance by the owner. Old model: advisor
    hands the owner a fixed prompt, owner relays Gemini's answer (RUNBOOK.md:492).
    New model (owner instruction 2026-11-18): direct review by the owner.
15. **Gate 5 — publication package** — kit `scripts/publication_step.py`: offline
    private draft only (SRT words must equal locked narration; three angles on three
    distinct SUPPORTED primary claims; chapters from actual shots; never publishes).
    The owner publishes publicly himself.
16. **Bookkeeping throughout** — runlog entry per step; a checkpoint after every front
    stage (and on failure, front_cli.failure); per-repo task ledgers; DECISIONS.md
    entries; lessons only via scripts/append_lesson.py on task/lessons-* branches with
    IDs assigned at merge; task branches merged and deleted per C40.

Failure handling, overall: the front half is fail-closed (require() raises, CLI exits 2,
a failure checkpoint is written). The Studio render is fail-fast with no resume (F11).
stage_preflight is explicitly advisory — its last printed line: "Preflight is diagnostic
only: it neither authorizes nor intercepts later commands." Nothing enforces that a
preflight was run; enforcement lives inside the native commands themselves.

## 2. Recommended workflow — numbered map (deltas only where they differ)

1. **Bootstrap first (new, mechanical).** One recorded environment manifest per repo
   (dependency tree, pins, caches, browser, producer pin) + one verification command;
   a fresh sandbox runs it before anything else, and the default suite must pass from a
   clean checkout offline. (Fixes F3, F13.)
2. **Consent that survives restore.** Carry epoch + consent in the checkpoint under the
   existing project/action bindings so C16/C17 standing consent is what the code does;
   review packets stop dying on restore. Until then, make the rules say what code does.
   (Fixes F2.)
3. **Gate 1 — topic, with inventory coverage.** Topic candidates cite, alongside primary
   sources, what the existing asset inventory (bank plates, photo pools) can actually
   illustrate. No new gate; one extra input to an existing step.
4. **Inventory-first scene design (new, mechanical — the F1 fix).** Before directions
   are written, the planner loads a machine-readable inventory manifest: music bank,
   owner plates, Remocn components, vendor layouts **with eligibility status** (the
   owner's 2026-11-15 rejection of the 12 registry layouts is recorded in the manifest
   as ineligible-until-new-sample-approved, so the gate enforces the owner's verdict
   instead of relying on memory), SFX catalogue, ported skills. The plan declares per
   category what it uses, or an explicit recorded waiver. A checker in
   `prepare_episode` **rejects** a plan that (a) uses an item not in the inventory,
   (b) leaves an eligible category at zero use without a waiver, or (c) sets its own
   guard flags off. "Reuse:"/"Step:" lines stay as the human-readable summary of a
   check that now exists, not as the check itself.
5. **Full-set staging dry-run at sample time.** Stage the complete episode and run the
   full stage test set once before samples are shown, so selection-scoped guards
   (resolution exemption, layout-diversity share) are evaluated on the full set while
   fixing is still cheap. (Fixes F4, F5.)
6. **Samples → one batched owner approval round** (unchanged mechanics; C16/C17 batching).
7. **Full render = the proven chunked path, documented**: per-chunk output directories,
   verify → move → hash → upload per chunk, stream-copy assembly, global SRT from
   per-chunk exports, assembled loudness check. (Fixes F11.)
8. **One full-render approval rule**, written identically in C17, S29, the lean-render
   README and the RUNBOOK (owner chooses which model; the other text is deleted). (F6.)
9. **Gate 5 draft against the real candidate once per episode** (not fixtures only),
   still private, still never publishing. (Fixes F8.)
10. **One status source + one-agent language.** Studio writes a small per-gate status
    record the kit route view can read (or steps 11–14 are formally retired from the
    route view); a single owner-approved pass rewrites advisor/executor/Issue-#1
    language to the single-main-agent model, gates unchanged. (Fixes F7, F9, F10.)

## 3. Findings

| # | Step | Problem | Evidence | Fix | Severity | Confidence |
|---|------|---------|----------|-----|----------|------------|
| F1 | Episode design / plan construction (Studio) | Built assets are never consumed: every plan check is a cap, none is a floor. Nothing requires using the music bank, Remocn, vendor layouts or the SFX catalogue, and the plan environment provisions only the 7 kit SFX. E2 result: 1/9 music tracks, 0/18 Remocn components, 0/12 vendor layouts, 7/103 SFX. | episode_plan.py: `validate_vendor_registry_share` only caps each registered layout at 20% and silently returns on incomplete directions; `prepare_episode` checks are all maximums (documents ≤22%, owner plates ≤25%, money-flow ≤15%, photo reuse ≤6); `preflight_environment` SFX_PINS = exactly the 7 files E2 used. build_episode_plan.py hardcodes effects = room tone + whoosh; `apply_layout_assignments` is a separate manual step the build path never calls, and it rejects every quantitative registry layout ("three sourced values are not supported by the staging adapter"). CATALOG.md: Remocn "12 selected MIT components vendored; not integrated"; ~20 `.agents/skills/*` rows "available, not ported". Rules side is text-only: C20/S30/A16 "search first", C41/C42 "Reuse:"/"Step:" lines — no checker reads them. Nuance: the 12 vendor layouts are owner-rejected since 2026-11-15 (CATALOG verdict) until a new sample is approved — their non-use is partly by owner decision; the missing step is that nothing surfaces the inventory or queues a new sample. | Inventory-first plan step + mechanical rejection (recommended step 4). | Critical | Confirmed |
| F2 | Restore / consent / review packets (kit) | C16/C17 promise standing consent survives restore and is re-recorded automatically; the code makes that impossible on the documented flow, and every restore also invalidates prepared review packets. | front_safety.py: `create()` excludes `.front-runtime` via the REBUILD set and writes manifest `consent_transfer: False`; `restore()` always calls `new_epoch(target)`, and its 'RETAINED' grant branch is unreachable on a fresh-directory restore because CONSENT.json is never in the archive. stage_preflight.check_draft fails any packet whose `v31_review_epoch_sha256` ≠ current epoch. Recorded consequences: L329 (restored epoch changed the packet hash; positive owner message returned FAIL), L333 ("Do not restore between showing a Gate 2 packet and front prepare-review"). RUNBOOK "Restore and fresh consent", ADVISOR_HANDOFF.md line 4 and PROJECT.md backlog ("Runtime alignment") all admit "Automatic re-recording remains unimplemented". front_cli.py embeds the workaround: handoff-v31 / v31-run error paths append the 'accepted sentence' for manual re-recording. | Carry epoch+consent in the checkpoint under existing bindings, or stop binding packets to epoch; align rules text with code until then. | Critical | Confirmed |
| F3 | Environment bootstrap (both repos) | The working environment is not reproducible from the repos: dependency tree, caches and session state are sandbox-local and rebuilt per tool/epoch. The default test suite cannot even start in a fresh sandbox. | FRICTION_LOG #235 (preflight/child-env mismatch, untracked FRONT_FAILURES.jsonl), #243 (offline deps unavailable; runner cannot start), #244 (duplicated child-env assembly); L327, L334. Live in this audit: stage_preflight --check-tests BLOCKED ("No module named 'typer'", test-deps absent from the clone); default `run.py test` died at front_research.py:22 with the #243 message verbatim. Studio side: continuation ledger root cause 5 — restore depends on private releases + source caches + an external dependency dir; two E2 derivatives existed in no release and one (B4_C10 padded-safe) could not be reproduced byte-exact. front_test_environment.py now shares env assembly (L334 fix) but the deps themselves remain an external binding. | One bootstrap manifest + one verification command per repo, exercised on a clean sandbox (recommended step 1). | Critical | Confirmed |
| F4 | Samples → full staging (Studio) | Sample approval does not prove the full path: several guards are computed over the staged *selection*, so they pass on samples and fail (or first fire) on the full set. | docs/ledger/task/e2-gate4-samples-02.md:16 — at sample approval: "36 tests OK, 4 skipped: … three E2 full-stage tests (full-episode staging outside scope)". contained-resolution.cjs `eligibleAssets()`: the contained-image exemption requires exactly one referencing element *in the staged timeline*; the Ohio image (1 use per sample, 3 in the full set) failed the full-stage resolution gate samples had passed (continuation ledger, Ohio entry; L340). The review-2008 layout-diversity guard is likewise selection-scoped: E2's first chunk partition failed it at render time after staging and tests passed (continuation ledger P4). stage_v31.py:111,134,216 — `visual_review` is an optional staging input; sample staging runs without the whole-plan visual-review binding (v31-timeline.cjs:191). | Full-set staging + full test set once at sample time (recommended step 5). | Important | Confirmed |
| F5 | Plan checks (Studio) | The checks bought with churned sample rounds arrived late, and today they are opt-in via flags the plan file sets on itself. | L330 (mid-clause fragments passed character/ink checks; complete-clause rule added after), L331 ("sample diversity and native master dimensions were not checked during offline planning"; perspective-projected bounds, per-sample diversity, ≥2266×1275 masters all learned from rendered-sample churn). The checks now exist (episode_plan.py `validate_document_clause`, `validate_documentary_variety`, `validate_vendor_registry_share`) but `prepare_episode` runs them only when availability flags say so (`require_variety`, `require_documentary_variety`, `require_narrated_relation`, `source_plan_mode`) — a plan can silently opt out of the guards. | Make the bought checks unconditional for v31 episode plans; flags only for legacy plans. | Important | Confirmed |
| F6 | Full-render approval (rules vs rules) | Two contradictory standing instructions are live at once. | RULES.md C17 lists "Studio sample/full renders" as automatic under standing approval; RULES.md S29 says "obtain separate approval for a full native-resolution render"; lean-render/README "One render round" step 3: "obtain scoped render approval", and full renders "require their own scoped render approval where applicable"; RUNBOOK Gate 4: "Sample-specific approvals do not authorize full render." Practice followed the stricter text (CATALOG records a separate owner full-render authorization sought and granted 2026-11-17); the owner's 2026-11-18 batching instruction follows C17. | Owner picks one model; delete the other text everywhere (C38). | Important | Confirmed |
| F7 | Cross-repo status (kit route view) | The kit's route view can never show Gates 4–5 done, so "where are we" has no single truthful source; progress lives in prose ledgers. | front_route.py `evidence()`: signals `visual_coverage`, `storyboard`, `video_review`, `publication` are hardcoded False ("Studio's output is not bound to current draft by kit", "no active package receipt contract"); `route()` therefore reports those steps NEXT/BLOCKED forever — including now, after E2's Gate 4 completed and was owner-accepted (DECISIONS.md, 2026-11-18). | Studio-written per-gate status record the route can read, or formally retire steps 11–14 from the route view. | Important | Confirmed |
| F8 | Gate 5 (kit publication_step) | Never exercised end-to-end on a real episode; the first real run will be its first integration test. | publication_step.py is fail-closed (SRT words must equal locked narration exactly; 3 distinct SUPPORTED primary claims; chapters ≥10 s from actual shots; release URL must match the Studio releases pattern; captions.srt uniquely bound by the checksum manifest). But CATALOG.md's row shows only fixture drafts; E1 (1987) and E3 (2008) closed Gate 5 as route tests on handoff-timed drafts, not rendered videos (ADVISOR_HANDOFF.md:24,28); E2's publication is the owner's own deferred action. | Run it once against the real E2 candidate package as a private draft. | Important | Likely |
| F9 | Current-state documents (kit) | Hand-maintained "current state" prose lags reality and carries stale SHAs; no freshness check exists. Lead (a) as stated is **Refuted**; lead (b) **Confirmed**. | (a) PROJECT.md:15 and ADVISOR_HANDOFF.md:24 *both* say "Gate 3 accepted" — they agree with each other; the real defect is both are stale one gate further: neither records E2's Gate 4 completion and owner acceptance of 2026-11-18, which DECISIONS.md does record. (b) ADVISOR_HANDOFF.md:10 "Current code anchors" records kit main `09d3d759…` and Studio main `77f6bfa8…`; actual mains at audit: kit `cbd026f5…`, Studio `9362e2fd…`. Same class: CATALOG.md "Kit checkpoint and restore" row pins "tested revision aa2c7fb0". test_rules_docs.py (12 tests, passing) does not flag stale SHAs. | Generate anchors from git at commit time, or drop SHAs from prose and link branches. | Minor | Confirmed |
| F10 | Whole path — old three-agent model (lead h) | Rules, docs and code still assume advisor + two executors, Issue #1 prompts and chat-hopping, a full day after the owner replaced that model with a single main agent. Every new session must translate the old model first — the same "back to day one" tax as F1. | RULES.md: an entire Advisor section (A01–A16; A15 advisor hands the owner the video-review prompt) and C35 "only the advisor adds rules to RULES.md". Standing files docs/ADVISOR_START.md, ADVISOR_QUEUE.md, ADVISOR_HANDOFF.md. RUNBOOK.md:44–46 "New chat resume — Copy the template below into a new Kit Builder chat…"; RUNBOOK.md:18 fresh-agent chats receive token/key files; RUNBOOK.md:492 video review via advisor→owner→Gemini relay (DECISIONS 2026-11-08 makes the owner's own acceptance the criterion). CATALOG/DECISIONS cite kit-builder Issue #1 and Notion chat links as the decision channel (e.g. CATALOG 2026-11-15/16 verdicts). Code: append_lesson.py role-byte-locks for `AI1_Research_Agent`/`AI2_Pipeline_Agent`; front_test_runner.py copies the research tool from `.front-work/AI1_Research_Agent/TOOLS/…`; front_route.py maps 'publish' to `TOOLCHAIN/.work/AI2_Pipeline_Agent/publishing.py`; stage_preflight COMMON_TAGS includes 'advisor', routed to every gate. | One owner-approved language pass to the single-agent model; gates and checks unchanged. | Important | Confirmed |
| F11 | Full render (Studio) | The documented full-render path cannot complete in the actual sandbox; the path that works is undocumented, and the renderer has no resume and reuses a shared output dir. | render.cjs renders every frame twice (full-frame audit pass, then renderMedia) in one process with no checkpoint/resume; the sandbox is replaced roughly hourly. E2's monolith died twice; delivery used the undocumented chunked workaround (continuation ledger P4). render.cjs never cleans `output/<round>`: chunk 1's leftover stills broke chunk 2's packager with ENOENT *after* a passed audit (L343); render.cjs also writes `src/timeline.json` into the tracked tree as a side effect. | Document/support the chunked path with per-chunk output dirs (recommended step 7). | Important | Confirmed |
| F12 | Consent records (kit) | The 24-hour `expires_at` on current-chat consent records is recorded but not enforced by its verifier. | current_consent.py `make()` sets `expires_at = recorded_at + 86400`; `verify()` checks `end-start == 86400` and `start <= now` but never `now <= end` — an arbitrarily old record passes this verifier. (Scoped to the files read; another verifier may enforce it.) | Enforce the expiry or remove the field. | Minor | Likely |
| F13 | Failure logging (kit) | The front failure log lands in the checkout root, where the docs test suite then trips over it. | front_cli.py `failure()` appends to `LEDGER_FRONT_FAILURE_LOG` or a default at the kit repo root (`FRONT_FAILURES.jsonl`, untracked); stage_preflight.check_test_environment fails test runs when an untracked FRONT_FAILURES.jsonl exists, because test_rules_docs scans untracked root files (FRICTION_LOG #235). The failure path and the test path fight by construction. | Default the failure log outside any checkout (e.g. the checkpoint store dir). | Minor | Confirmed |
| F14 | Dispatcher surface (kit) | Legacy parallel paths remain wired into the live dispatcher, and mode special-casing (v31 vs legacy) is where L328-class bugs breed. | run.py dispatches both `front` (front_cli.py) and a separate `handoff` (front_handoff.py); exporters exist in v2/v3/v31 variants; legacy plan-consent sentences (`legacy_plan_sentence`, `require_legacy_plan`) remain live for non-v31 projects; run.py --help itself says "Historical direct commands are retained but not certified". ProjectAuthority originally treated every stage as post-audio until the `pre_audio` mode was bolted on (L328). | Retire non-v31 dispatch to an archive branch after E2 (owner approval). | Minor | Confirmed |

### Lead verdicts (from the audit assignment)

- **a. Refuted as stated** — PROJECT.md and ADVISOR_HANDOFF.md agree ("Gate 3 accepted");
  the real defect is one-gate docs lag in both (see F9).
- **b. Confirmed** — stale main SHAs in ADVISOR_HANDOFF.md:10 (see F9).
- **c. Confirmed** — C17 vs S29/README/RUNBOOK contradiction (see F6).
- **d. Confirmed** — full staging did not exist at sample approval (3 full-stage tests
  skipped), and selection-scoped divergence is still in the code (see F4).
- **e. Confirmed, single root step** — the sandbox/session bootstrap: environment, epoch
  and consent are reconstructed per sandbox from non-repo state with no single recorded
  bootstrap identity (see F2, F3, F13).
- **f. Confirmed** — the checks that came too late were the offline plan-time checks:
  complete-clause selection (L330) and perspective geometry + per-sample diversity +
  native-master resolution (L331); all were first "tested" by rendered sample rounds
  (see F5).
- **g. Confirmed** — see F1. The exact step is Studio episode-plan construction
  (directions/availability authoring + `prepare_episode`): it validates only maximums,
  and the preflight provisions only the minimal kit asset set, so a plan that ignores
  the entire built inventory passes every mechanical check.
- **h. Confirmed** — see F10 for the full list.

## 4. The single most important fix to do first

**F1 — the inventory-first mechanical gate at episode-plan construction**
(recommended workflow step 4).

Why first: it is the owner's top frustration, it is the only finding that recurs on
every episode and every agent generation, and E2 proved it cannot be fixed by effort
or good intentions — a competent run with full access still shipped 1/9 music, 0/18
Remocn, 0/12 layouts and 7/103 SFX, because every mechanical check in the path is a
cap and none is a floor. Promises, rules text and "Reuse:" lines have been tried for
months (C41/C42, the 2026-11-15 owner directive) and changed nothing. A checker that
rejects a plan ignoring the eligible inventory is the smallest change that makes the
failure impossible instead of discouraged. F3 (bootstrap) is the close second and is
cheaper, but it costs hours per episode; F1 costs the channel's quality on every
episode.

## 5. خلاصه برای مالک (ساده و کوتاه)

اپیزود ۲ سالم به پایان رسید، اما سه مشکل اصلی پیدا شد. اول و مهم‌تر از همه: آهنگ‌ها، افکت‌ها و قالب‌های آماده‌ای که قبلاً ساخته شده‌اند هیچ‌جا به‌صورت خودکار وارد طراحی اپیزود نمی‌شوند و برای همین باز هم تقریباً استفاده نشدند؛ پیشنهاد اصلی این است که قبل از طراحی هر اپیزود، یک بررسی خودکار باشد که اگر از موجودی آماده استفاده نشده باشد، طرح را رد کند. دوم: هر بار که محیط کار از نو ساخته می‌شود، ساعت‌ها وقت برای راه‌اندازی دوباره و رضایت‌گیری تکراری تلف می‌شود. سوم: بعضی قانون‌ها با هم تناقض دارند و سندهای وضعیت پروژه از واقعیت عقب‌اند. در این بررسی هیچ چیزی تغییر نکرده؛ فقط گزارش آماده است تا خودتان تصمیم بگیرید.

## Scope notes

- Read in full: kit DECISIONS.md, RULES.md, PROJECT.md, ADVISOR_HANDOFF.md, RUNBOOK.md,
  both AGENTS.md, Studio CATALOG.md (two passes), lean-render/README.md, the Studio
  continuation ledger, TOOLCHAIN/run.py, scripts/stage_preflight.py,
  scripts/project_authority.py, scripts/append_lesson.py, scripts/publication_step.py,
  front_route.py, front_cli.py, front_safety.py, current_consent.py,
  front_test_runner.py, front_test_environment.py, episode_plan.py,
  build_episode_plan.py, render.cjs, frame-verifier.cjs, release-package.cjs,
  srt-export.cjs, contained-resolution.cjs; journal entries L327–L334 and FRICTION_LOG
  #235/#243/#244 read verbatim.
- Not read line-by-line: front_handoff.py and the v31_topic / v31_listening /
  v31_content_audio internals; their roles and guards are cited via run.py/front_cli
  dispatch, stage_preflight and the RUNBOOK. No finding rests solely on them.
- Nothing in this audit required a network fetch, a render or a credential. The one
  stop: the default kit test suite cannot start in this sandbox without the
  out-of-scope `--fetch` download (recorded above and as F3 evidence).
