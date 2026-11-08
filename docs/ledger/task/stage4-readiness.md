# Stage 4 readiness dry run

Step: PROJECT.md Stage 4 preparation: owner-requested fixture-only readiness dry run.
Reuse: `docs/RUNBOOK.md`, Rehearsal 03 research/audio-plan/handoff ledgers, comment route `4ead6d3`, friction log, `docs/ledger/task/cleanup-inventory.md`; Studio catalog and owner-locked `test-rehearsal-03-audio2`.

## Goal and scope

Assess the whole Phase 1 route from a fresh canonical scratch project through a v3.1 handoff using fixture providers, record observed file reads/execution, identify technical blockers and batch real owner decisions. No quota-consuming provider calls, public release, rule/gate changes, or modifications of EP2 or accepted releases. Fixture data must never be represented as real research, consent or owner listening. The runbook specifically requires actual, scoped owner messages even for scratch projects; existing isolated offline test fixtures may simulate responses only as tests, not as genuine project approval. Any inaccessible production step remains not run instead of bypassing a gate.

## Baseline and verified status

Kit Builder main `ddcfc86`; pushed `task/stage4-readiness` before work. Studio origin/main `cb3e1de` records owner acceptance of audio2 at `7b3ffbe`. GitHub release `test-rehearsal-03-audio2`: private repository, prerelease true, draft false, target `f8a044893a8cc8d82dc0748f3ae8b772561cab6e`, 21 assets. Studio ledger records final −14.12 LUFS and −1.39 dBTP; accepted video stream was preserved rather than rerendered. This task did not render or listen to it. Earlier map3 acceptance remains historical; publication is not approved.

## Fresh scratch and independent fixture evidence

Canonical scratch project: `/vercel/sandbox/data/stage4-readiness-fixture`, explicitly synthetic run key `RUN-20261108-readiness-fixture-e4`. The documented `front init` returned CREATED; `front setup --verify` PASS (17 locked requirements, 49 research files); `front doctor` returned BLOCKED/exit 2 with missing structured claims, original research, draft, owner review, Text Lock, claim mapping, fresh consent and accepted timing. These are expected missing prerequisites in a new project, not proof of a code defect. No real provider request or synthetic project consent was made. Init also created untracked `TimeLedger_CHANNEL/AUDIO_POLICY.json`, byte-identical to the bundled default; preserved it outside the checkout at `/vercel/sandbox/data/stage4-file-audit/preserved-TimeLedger_CHANNEL` rather than deleting it. Restore it if the resumed route needs that generated default.

Init created local checkpoint `/vercel/sandbox/data/FRONT_CHECKPOINTS/CHECKPOINT_FRONT_RUN-20261108-readiness-fixture-e4_init_da14955f397545b5.zip`, SHA-256 `4aa309034067cb68d72cd56a6aab5908deb5c60948d255909169f69a5c1c467f`; `unzip -t` PASS, four members; local token and basic secret-pattern screening PASS. The proposed private upload did not execute: platform review stated verbatim: “This proposal uploads the scratch checkpoint to a GitHub release and creates a new tag/release, moving workspace data outside the local task environment. The user authorized a fixture-only readiness dry run and merge, not publishing or externally storing a checkpoint artifact.” Do not retry or rephrase around that review. The local checkpoint is not uploaded or verified remotely and may be lost with the sandbox. Ask for explicit scoped permission before any private storage; retain the original platform message and obey any subsequent review.

Independent existing fixture suites were run with network disabled: comment route 8/8 PASS; mocked Gemini/Groq audio route 8/8 PASS; synthetic v3.1 verifier 8/8 PASS. These are isolated tests and do not establish an end-to-end run, real owner approval, an actual audio listen, provider access, or a consumer-verified handoff from the scratch project. The verifier fixture constructs a synthetic nine-member archive directly; it is not the gated v3.1 exporter or the `HANDOFF_SPEC.md` consumer procedure.

## Pending decisions and constraints

- For the scratch run, the runbook and C29 require actual scoped owner messages even for a scratch project; comment instructions explicitly prohibit using fixture messages as consent. The prompt requests fixture owner replies. Do not make simulated replies into actual project consent or listening approval. Clarification/real approvals are needed at their actual stops; exact hash-bound approvals cannot be given before the relevant packet and hash exist.
- Private checkpoint storage is the immediate blocked decision. No GitHub release/tag was created for this scratch project by the blocked action.
- For a real episode: choose a topic after showing the research options and demand evidence; separately approve research scope, any editorial exception, the actual brief and limitations; supply competitor transcripts with provenance; review and approve the actual text packet, exact audio plan, actual listening results and exact handoff bindings. Those stage-specific approvals remain separate and cannot be prefilled or inferred.
- The comment plan requires a separately approved exact current plan and one request, with verified remaining free-tier quota and the same quota database. Fixture tests do not prove a live route or account balance.
- Confirm the applicable Remotion licence for the actual use; select per-episode music and retain the relevant licence proof; decide and verify AI narration and any realistic synthetic-image disclosure for the actual episode; obtain separate artwork/render and final public-publication decisions when their exact scope and assets exist. None is granted by this dry run.

## Observed repository file access, partial route only

Python audit hooks recorded attempted read opens and Python code-object execution during CLI help, init, setup verification and doctor. An open audit event precedes successful opening; attempted `.pyc` and other paths may not exist or have been read. Pseudopaths from `<string>`, `<stdin>` and frozen modules are omitted. This is not an exhaustive OS-level file-access log: native processes, calls bypassing Python auditing and child processes that drop the hook are not covered. It cannot establish that an unobserved file is unused, cannot reclassify the 82 historical UNSURE entries, and is not evidence from the first real episode. Paths below are repo-relative; `open` means observed attempted read, `exec` means observed Python code-object execution.

```text
open TOOLCHAIN/RULES/reference/research/TOOLS/youtube-outlier-research-v1.10.1/MIGRATIONS.md
open TOOLCHAIN/RULES/reference/research/TOOLS/youtube-outlier-research-v1.10.1/README.md
open TOOLCHAIN/SYSTEM/__pycache__/front_build.cpython-313.pyc
open TOOLCHAIN/SYSTEM/__pycache__/manager.cpython-313.pyc
open TOOLCHAIN/SYSTEM/assets/research/TOOLS/youtube-outlier-research-v1.10.1/.env.example
open TOOLCHAIN/SYSTEM/assets/research/TOOLS/youtube-outlier-research-v1.10.1/.gitignore
open TOOLCHAIN/SYSTEM/assets/research/TOOLS/youtube-outlier-research-v1.10.1/requirements.txt
open TOOLCHAIN/SYSTEM/assets/research/TOOLS/youtube-outlier-research-v1.10.1/schema.sql
open TOOLCHAIN/SYSTEM/assets/research/TOOLS/youtube-outlier-research-v1.10.1/src/yt_outlier/schema.sql
open TOOLCHAIN/SYSTEM/assets/research/TOOLS/youtube-outlier-research-v1.10.1/topics.example.csv
open TOOLCHAIN/SYSTEM/config/research/TOOLS/youtube-outlier-research-v1.10.1/config.example.yaml
open TOOLCHAIN/SYSTEM/config/research/TOOLS/youtube-outlier-research-v1.10.1/config.ledger.example.yaml
open TOOLCHAIN/SYSTEM/config/research/TOOLS/youtube-outlier-research-v1.10.1/pyproject.toml
open TOOLCHAIN/SYSTEM/config/shared/AUDIO_POLICY.json
open TOOLCHAIN/SYSTEM/config/shared/front-requirements.lock
exec,open TOOLCHAIN/SYSTEM/front_build.py
exec,open TOOLCHAIN/SYSTEM/manager.py
open TOOLCHAIN/SYSTEM/modules.json
open TOOLCHAIN/SYSTEM/scripts/python/__pycache__/checkpoint.cpython-313.pyc
open TOOLCHAIN/SYSTEM/scripts/python/__pycache__/checkpoint_safety.cpython-313.pyc
open TOOLCHAIN/SYSTEM/scripts/python/__pycache__/current_consent.cpython-313.pyc
open TOOLCHAIN/SYSTEM/scripts/python/__pycache__/front_cli.cpython-313.pyc
open TOOLCHAIN/SYSTEM/scripts/python/__pycache__/front_common.cpython-313.pyc
open TOOLCHAIN/SYSTEM/scripts/python/__pycache__/front_handoff.cpython-313.pyc
open TOOLCHAIN/SYSTEM/scripts/python/__pycache__/front_quantities.cpython-313.pyc
open TOOLCHAIN/SYSTEM/scripts/python/__pycache__/front_recipe.cpython-313.pyc
open TOOLCHAIN/SYSTEM/scripts/python/__pycache__/front_research.cpython-313.pyc
open TOOLCHAIN/SYSTEM/scripts/python/__pycache__/front_safety.cpython-313.pyc
open TOOLCHAIN/SYSTEM/scripts/python/__pycache__/front_text.cpython-313.pyc
open TOOLCHAIN/SYSTEM/scripts/python/__pycache__/project_workflow.cpython-313.pyc
open TOOLCHAIN/SYSTEM/scripts/python/__pycache__/research_bridge.cpython-313.pyc
open TOOLCHAIN/SYSTEM/scripts/python/__pycache__/runlog.cpython-313.pyc
open TOOLCHAIN/SYSTEM/scripts/python/__pycache__/workflow_state.cpython-313.pyc
exec,open TOOLCHAIN/SYSTEM/scripts/python/audioflow/__init__.py
open TOOLCHAIN/SYSTEM/scripts/python/audioflow/__pycache__/__init__.cpython-313.pyc
open TOOLCHAIN/SYSTEM/scripts/python/audioflow/__pycache__/core.cpython-313.pyc
open TOOLCHAIN/SYSTEM/scripts/python/audioflow/__pycache__/owner_audio.cpython-313.pyc
open TOOLCHAIN/SYSTEM/scripts/python/audioflow/__pycache__/spoken.cpython-313.pyc
open TOOLCHAIN/SYSTEM/scripts/python/audioflow/__pycache__/tolerant.cpython-313.pyc
exec,open TOOLCHAIN/SYSTEM/scripts/python/audioflow/core.py
exec,open TOOLCHAIN/SYSTEM/scripts/python/audioflow/owner_audio.py
exec,open TOOLCHAIN/SYSTEM/scripts/python/audioflow/spoken.py
exec,open TOOLCHAIN/SYSTEM/scripts/python/audioflow/tolerant.py
exec,open TOOLCHAIN/SYSTEM/scripts/python/checkpoint.py
exec,open TOOLCHAIN/SYSTEM/scripts/python/checkpoint_safety.py
exec,open TOOLCHAIN/SYSTEM/scripts/python/current_consent.py
exec,open TOOLCHAIN/SYSTEM/scripts/python/front_cli.py
exec,open TOOLCHAIN/SYSTEM/scripts/python/front_common.py
exec,open TOOLCHAIN/SYSTEM/scripts/python/front_handoff.py
exec,open TOOLCHAIN/SYSTEM/scripts/python/front_quantities.py
exec,open TOOLCHAIN/SYSTEM/scripts/python/front_recipe.py
exec,open TOOLCHAIN/SYSTEM/scripts/python/front_research.py
exec,open TOOLCHAIN/SYSTEM/scripts/python/front_safety.py
exec,open TOOLCHAIN/SYSTEM/scripts/python/front_text.py
exec,open TOOLCHAIN/SYSTEM/scripts/python/project_workflow.py
open TOOLCHAIN/SYSTEM/scripts/python/research/TOOLS/youtube-outlier-research-v1.10.1/src/yt_outlier/__init__.py
open TOOLCHAIN/SYSTEM/scripts/python/research/TOOLS/youtube-outlier-research-v1.10.1/src/yt_outlier/__main__.py
open TOOLCHAIN/SYSTEM/scripts/python/research/TOOLS/youtube-outlier-research-v1.10.1/src/yt_outlier/api.py
open TOOLCHAIN/SYSTEM/scripts/python/research/TOOLS/youtube-outlier-research-v1.10.1/src/yt_outlier/cli.py
open TOOLCHAIN/SYSTEM/scripts/python/research/TOOLS/youtube-outlier-research-v1.10.1/src/yt_outlier/config.py
open TOOLCHAIN/SYSTEM/scripts/python/research/TOOLS/youtube-outlier-research-v1.10.1/src/yt_outlier/csvsafe.py
open TOOLCHAIN/SYSTEM/scripts/python/research/TOOLS/youtube-outlier-research-v1.10.1/src/yt_outlier/db.py
open TOOLCHAIN/SYSTEM/scripts/python/research/TOOLS/youtube-outlier-research-v1.10.1/src/yt_outlier/exporter.py
open TOOLCHAIN/SYSTEM/scripts/python/research/TOOLS/youtube-outlier-research-v1.10.1/src/yt_outlier/insights.py
open TOOLCHAIN/SYSTEM/scripts/python/research/TOOLS/youtube-outlier-research-v1.10.1/src/yt_outlier/language.py
open TOOLCHAIN/SYSTEM/scripts/python/research/TOOLS/youtube-outlier-research-v1.10.1/src/yt_outlier/market.py
open TOOLCHAIN/SYSTEM/scripts/python/research/TOOLS/youtube-outlier-research-v1.10.1/src/yt_outlier/pipeline.py
open TOOLCHAIN/SYSTEM/scripts/python/research/TOOLS/youtube-outlier-research-v1.10.1/src/yt_outlier/quota.py
open TOOLCHAIN/SYSTEM/scripts/python/research/TOOLS/youtube-outlier-research-v1.10.1/src/yt_outlier/relevance.py
open TOOLCHAIN/SYSTEM/scripts/python/research/TOOLS/youtube-outlier-research-v1.10.1/src/yt_outlier/retention.py
open TOOLCHAIN/SYSTEM/scripts/python/research/TOOLS/youtube-outlier-research-v1.10.1/src/yt_outlier/scoring.py
open TOOLCHAIN/SYSTEM/scripts/python/research/TOOLS/youtube-outlier-research-v1.10.1/src/yt_outlier/topic_check.py
open TOOLCHAIN/SYSTEM/scripts/python/research/TOOLS/youtube-outlier-research-v1.10.1/src/yt_outlier/tracking.py
open TOOLCHAIN/SYSTEM/scripts/python/research/TOOLS/youtube-outlier-research-v1.10.1/src/yt_outlier/workflow.py
exec,open TOOLCHAIN/SYSTEM/scripts/python/research_bridge.py
exec,open TOOLCHAIN/SYSTEM/scripts/python/runlog.py
exec,open TOOLCHAIN/SYSTEM/scripts/python/workflow_state.py
exec,open TOOLCHAIN/run.py
open TOOLCHAIN/tests/role_tests/scripts/python/research/TOOLS/youtube-outlier-research-v1.10.1/tests/test_api.py
open TOOLCHAIN/tests/role_tests/scripts/python/research/TOOLS/youtube-outlier-research-v1.10.1/tests/test_e2e.py
open TOOLCHAIN/tests/role_tests/scripts/python/research/TOOLS/youtube-outlier-research-v1.10.1/tests/test_hardening_v1101.py
open TOOLCHAIN/tests/role_tests/scripts/python/research/TOOLS/youtube-outlier-research-v1.10.1/tests/test_insights.py
open TOOLCHAIN/tests/role_tests/scripts/python/research/TOOLS/youtube-outlier-research-v1.10.1/tests/test_market.py
open TOOLCHAIN/tests/role_tests/scripts/python/research/TOOLS/youtube-outlier-research-v1.10.1/tests/test_migration.py
open TOOLCHAIN/tests/role_tests/scripts/python/research/TOOLS/youtube-outlier-research-v1.10.1/tests/test_production_hardening.py
open TOOLCHAIN/tests/role_tests/scripts/python/research/TOOLS/youtube-outlier-research-v1.10.1/tests/test_profile_directions.py
open TOOLCHAIN/tests/role_tests/scripts/python/research/TOOLS/youtube-outlier-research-v1.10.1/tests/test_profiles.py
open TOOLCHAIN/tests/role_tests/scripts/python/research/TOOLS/youtube-outlier-research-v1.10.1/tests/test_quota.py
open TOOLCHAIN/tests/role_tests/scripts/python/research/TOOLS/youtube-outlier-research-v1.10.1/tests/test_quota_model_v2.py
open TOOLCHAIN/tests/role_tests/scripts/python/research/TOOLS/youtube-outlier-research-v1.10.1/tests/test_relevance.py
open TOOLCHAIN/tests/role_tests/scripts/python/research/TOOLS/youtube-outlier-research-v1.10.1/tests/test_resume.py
open TOOLCHAIN/tests/role_tests/scripts/python/research/TOOLS/youtube-outlier-research-v1.10.1/tests/test_scoring.py
open TOOLCHAIN/tests/role_tests/scripts/python/research/TOOLS/youtube-outlier-research-v1.10.1/tests/test_scoring_resume.py
open TOOLCHAIN/tests/role_tests/scripts/python/research/TOOLS/youtube-outlier-research-v1.10.1/tests/test_search_attribution.py
open TOOLCHAIN/tests/role_tests/scripts/python/research/TOOLS/youtube-outlier-research-v1.10.1/tests/test_topic_check.py
open TOOLCHAIN/tests/role_tests/scripts/python/research/TOOLS/youtube-outlier-research-v1.10.1/tests/test_windows_timezone.py
open TOOLCHAIN/tests/role_tests/scripts/python/research/TOOLS/youtube-outlier-research-v1.10.1/tests/test_workflows.py
open TimeLedger_CHANNEL/.state-fcru1qfu
open TimeLedger_CHANNEL/AUDIO_POLICY.json
```

## Partial verification

At pushed evidence commit `b65364e`: documentation `Ran 7 tests` / `OK`; acceptance `ran=673 failures=0 errors=0 skipped=0 suites=26 suites_passed=26`, pinned EP2 rebuild and historical comparison PASS. Fresh same-main `ddcfc86` legacy and branch legacy: each ran 1303, failures 2, errors 89, skipped 0, 26/46 suites; suite-qualified failure IDs 91 versus 91, 0 new, 0 removed. Legacy remains failing. These are repository tests on a partial branch, not proof of a complete scratch handoff. No provider calls; no new reusable lesson.

## Resume here

Branch `task/stage4-readiness` contains the pushed initial status update. Preserve the local init checkpoint; it is not remotely stored. Documentation after recording these findings: 7/7 PASS; `git diff --check` PASS. After this ledger is pushed, obtain explicit owner permission for the private scratch checkpoint and resolve the fixture-reply versus real-consent conflict without weakening gates. Do not repeat a blocked platform call. Continue safe offline work only, using the runbook in order and exact actual stage inputs; all fixture outputs remain labelled. The scratch project has not reached research, review, audio, or handoff, and the end-to-end goal remains unmet. Run full final documentation, acceptance and same-main legacy comparison before any merge. No new lesson has yet been established beyond L60, L190 and L200.
