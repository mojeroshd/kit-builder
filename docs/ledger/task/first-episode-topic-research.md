# First real episode — topic research

Step: PROJECT.md Stage 4: first real episode, private production; publication not approved.
Reuse: `docs/RUNBOOK.md` steps 1–2, `docs/ledger/task/rehearsal-03-research.md`, comment route merge `4ead6d3`, `TOOLCHAIN/RULES/audience-selection.md`, readiness merge `d0c0b8d`, Studio catalog and `test-rehearsal-03-audio2` baseline.

## Scope and plan

Propose up to five research-supported US financial-history topics and stop for the owner's choice. No paid calls, automatic retry, transcript downloads, gate changes or public release. Start from a new project, obtain real scoped consent, run the approved bounded metadata-only research, use the separately approved exact-plan one-page comment route, document actual HTTP statuses/counts, then assess demand and competitor differences only within available evidence. Competitor content comparison requires actual owner-supplied transcripts; missing transcripts cannot be treated as evidence of a gap. Use the demand-first filter; unknown evidence is unknown, not a zero or PASS.

## Initial state

Kit main `d0c0b8d0faa45cdef15237b226dc8c3eeff760f1`; branch `task/first-episode-topic-research` was created and pushed before project work. Studio main `cb3e1de786b8509c3d7b3d404da3f0bf65c572e6`. New canonical project `/vercel/sandbox/data/first-real-episode-project`, initialized using runbook `front init` with slug `first-real-episode` and episode number `1`, an operational assumption because this is the first real episode, not a chosen topic or publication claim. Run key `RUN-20261108-first-real-episode-e1`; `front setup --verify` PASS and `front doctor` exit 2 for expected missing new-project prerequisites. No project consent, provider call, transcript download or release has been performed.

Init returned checkpoint `/vercel/sandbox/data/FRONT_CHECKPOINTS/CHECKPOINT_FRONT_RUN-20261108-first-real-episode-e1_init_70c0b1775b876a62.zip`, SHA-256 `1175b436b72f8eead1436102dd37162e94e6957b107980e6f22dbd3b1f0bfb92`. Remote storage and hash verification pending under K09; never claim the checkpoint is remote before verification. Init generated `TimeLedger_CHANNEL/AUDIO_POLICY.json` in the checkout; the directory was preserved at `/vercel/sandbox/data/first-episode-file-audit/preserved-TimeLedger_CHANNEL`, not deleted. The API key was not detected in the environment or the checked private key path; this is not an exhaustive search for credentials. Do not print or commit a key.

## Consent and count constraints

The last successful rehearsal observed 57 calls: 9 search, 20 videos, 13 channels, 14 playlistItems and 1 comment, all HTTP 200. These are historical observations, not enforceable limits or predictions for this episode. The runbook's native config reserved 95 search and 9,000 general quota units; account-wide remaining quota was unknown. Topic-check requests depend on the actual candidate inputs. The comment route is fixture-tested only, for exactly one first page on one actual video; its runbook requires a separate actual approval of the exact video, plan hash and one request after the plan exists. A blanket early approval cannot replace it. A numeric grant covering the full native reservation is required by code; the existing backlog records the mismatch with a smaller requested count. No consent may be guessed, prefilled or carried from rehearsal. No current account balance is known.

## File-access evidence

Manual reads/searches before audit: `AGENTS.md`, `docs/RULES.md`, `TOOLCHAIN/RULES/experience-journal.jsonl`, `docs/ADVISOR_HANDOFF.md`, `docs/RUNBOOK.md`, `docs/ledger/task/rehearsal-03-research.md`, `docs/ledger/task/comment-collection.md`, `docs/ledger/task/stage4-readiness.md`, `PROJECT.md`, `TOOLCHAIN/RULES/audience-selection.md`, research example config, `TOOLCHAIN/SYSTEM/scripts/python/front_cli.py`, `front_research.py`, `front_safety.py`, `front_comments.py` (searched), and Studio `docs/CATALOG.md`. These are selected known accesses, not a full OS log.

The following 99 distinct repo-relative paths were observed by a Python audit hook during CLI help, init, setup and doctor. `open` is an attempted read (the audit event precedes success), `exec` is a Python code object; attempted `.pyc` may not exist. Pseudopaths omitted. The hook does not capture all shell, native, or child-process accesses and cannot establish that unseen files are unused. Recording is observational, not a gate; it cannot alone justify deletion or reclassify the 82 UNSURE files.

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
open TimeLedger_CHANNEL/.state-bj9bhpgo
open TimeLedger_CHANNEL/AUDIO_POLICY.json
```

## Resume here

Project initialized, no research consent or provider call. Privately verify the init checkpoint under K09, prepare an honest offline discovery plan without inventing a topic or claiming the historic 57 actual calls are a new cap, and stop for the owner's actual research-scope decision. The separate comment approval cannot be obtained before an actual video and plan hash exist. Keep checkpoint and file-access evidence current; no release or publication has been approved.
