# First real episode — topic research

Step: PROJECT.md Stage 4: first real episode, private production; publication not approved.
Reuse: `docs/RUNBOOK.md` steps 1–2, `docs/ledger/task/rehearsal-03-research.md`, comment route merge `4ead6d3`, `TOOLCHAIN/RULES/audience-selection.md`, readiness merge `d0c0b8d`, Studio catalog and `test-rehearsal-03-audio2` baseline.

## Scope and plan

Propose up to five research-supported US financial-history topics and stop for the owner's choice. No paid calls, automatic retry, transcript downloads, gate changes or public release. Start from a new project, obtain real scoped consent, run the approved bounded metadata-only research, use the separately approved exact-plan one-page comment route, document actual HTTP statuses/counts, then assess demand and competitor differences only within available evidence. Competitor content comparison requires actual owner-supplied transcripts; missing transcripts cannot be treated as evidence of a gap. Use the demand-first filter; unknown evidence is unknown, not a zero or PASS.

## Initial state

Kit main `d0c0b8d0faa45cdef15237b226dc8c3eeff760f1`; branch `task/first-episode-topic-research` was created and pushed before project work. Studio main `cb3e1de786b8509c3d7b3d404da3f0bf65c572e6`. New canonical project `/vercel/sandbox/data/first-real-episode-project`, initialized using runbook `front init` with slug `first-real-episode` and episode number `1`, an operational assumption because this is the first real episode, not a chosen topic or publication claim. Run key `RUN-20261108-first-real-episode-e1`; `front setup --verify` PASS and `front doctor` exit 2 for expected missing new-project prerequisites. No project consent, YouTube provider call, transcript download or public release has been performed.

Init returned checkpoint `/vercel/sandbox/data/FRONT_CHECKPOINTS/CHECKPOINT_FRONT_RUN-20261108-first-real-episode-e1_init_70c0b1775b876a62.zip`, SHA-256 `1175b436b72f8eead1436102dd37162e94e6957b107980e6f22dbd3b1f0bfb92`. Private project prerelease `project-RUN-20261108-first-real-episode-e1` was created only after repo privacy=true, release lookup HTTP 404 and remote tag absence; the init ZIP was screened, uploaded once, downloaded and SHA-256 matched. Release/create, upload and download CLI succeeded; their individual HTTP status codes were not exposed and are not invented. Init generated `TimeLedger_CHANNEL/AUDIO_POLICY.json` in the checkout; the directory was preserved at `/vercel/sandbox/data/first-episode-file-audit/preserved-TimeLedger_CHANNEL`, not deleted. The API key was not detected in the environment or the checked private key path; this is not an exhaustive search for credentials. Do not print or commit a key.

## Offline planning and private recovery

The documented offline research plan ran with network disabled. The first plan used the five unmodified example queries and returned 40 estimated search calls and 10,080 estimated general units, `can_safely_complete=false` under the unchanged 9,000-unit general budget; it was not run against YouTube. Its local config and verified private checkpoint preserve the finding. To address this input-plan issue without changing a gate or cap, the second offline plan uses three query strings from the documented example (`financial history explained`, `the history of money`, `why the economy collapsed`), the same count as the prior rehearsal, with US/English configuration, `max_retries: 0`, captions disabled and project-local DB/export. These are initial demand-discovery queries, not chosen episodes; the prior rehearsal's exact query strings were not recorded here and are not claimed reused. The second plan reports `network_calls=0`, 24 estimated search calls and 6,048 estimated general units, `can_safely_complete=true`. These are estimates for the native collector, not exact eventual counts, account availability or a bound for subsequent topic-check and comments. Its configured reservation remains 95 search units plus 9,000 general units (9,095 combined), not a promise of 9,095 actual requests. The `api_profile` is a pending-project-identity placeholder; confirm the real account/profile and refresh the plan if it changes before any actual authorization or provider run.

Research checkpoint for the five-query plan SHA-256 `58c4de1d53f23ebc1a8cea5d677ffaaab92c85849f76bb047b797493a2a15e33`, database archive SHA-256 `688029030d5c3cf604a7b61967d927a9cc88da290d3fffd22a888581fb0c4aaf`; three-query plan checkpoint SHA-256 `143850ef0fb52b2cabeee9754e4a7c1536418cbb41cb073dde9423089233e9bc`, DB archive SHA-256 `1d47987d1fff20e01e1e928859f14534f7c738b62a8bbcff431cc50ad4b57119`. Each ZIP passed integrity and exact-token screening, was uploaded once to the private project prerelease, downloaded to a new directory and hash-matched. Their per-operation HTTP statuses were not surfaced by `gh` CLI. Research-plan checkpoints are local planning data, not research results or an owner grant. Plans regenerated the default untracked channel directory, preserved separately outside the checkout under `first-episode-file-audit`; no generated directory was deleted.

## Corrected quota proposal — not approved

On 2026-11-08 the owner withdrew the earlier proposed message and requested a single bounded total, endpoint breakdown and a bounded topic-check. No YouTube Data API request or owner approval has occurred. The current official [YouTube quota cost calculator](https://developers.google.com/youtube/data/determine_quota_cost) and [API overview](https://developers.google.com/youtube/data/getting-started) both say `search.list` costs **1** per call in its own default 100-call daily bucket; the other relevant list endpoints each cost **1** in the separate default 10,000-unit daily pool. The 100-unit search cost is the repository's conservative legacy `shared_pool` model, not the current `bucketed` documentation. Default quotas are not proof of this account's remaining balance; reset is at Pacific midnight. The earlier request's separate 95 and 9,000 caps reflected the bucketed model, but was too broad and left topic-check unbounded, and must not be treated as consent.

The 6,048 estimate **excludes** the 24 search calls. Including those calls at the current bucketed cost, native research estimates 6,072 total units. Proposed bounded scope is one native run, up to five actual candidate topic checks (no more than three search calls per topic), and one separate first-page `commentThreads.list` request on one actual video, with no caption requests, transcript downloads, paid calls or automatic retries:

| Endpoint/stage | Estimated calls | Unit cost | Estimated units |
| --- | ---: | ---: | ---: |
| `search.list`, native research | 24 | 1 (search bucket) | 24 |
| `videos.list`, native research | 2,424 | 1 (general) | 2,424 |
| `channels.list`, native research | 1,224 | 1 (general) | 1,224 |
| `playlistItems.list`, native research | 2,400 | 1 (general) | 2,400 |
| Topic-check, at most 5 topics: `search.list` | 15 | 1 (search bucket) | 15 |
| Topic-check: `videos.list` | 15 | 1 (general) | 15 |
| Topic-check: `channels.list` | 15 | 1 (general) | 15 |
| One separately approved `commentThreads.list` | 1 | 1 (general) | 1 |
| **Estimated total** | **6,118** |  | **6,118** |
| Shared contingency | 382 | 1 | 382 |
| **Proposed conservative sum** |  |  | **6,500** |

The 382-unit shared contingency is about 6.2% of the 6,118 estimate. Topic-check's 15 searches and nominal 30 general calls use `topic_check.estimate` for five topics; it is not an actual candidate-specific plan. The metadata estimate may be exceeded: `api.videos()` can split certain item-level 403 batches into further calls even with `max_retries: 0`. Endpoint rows above are estimates, not separately enforced ceilings. The ordinary client enforces shared per-profile, per-Pacific-day bucket budgets, not endpoint-by-endpoint or per-topic subcaps. The actual proposal therefore limits topic-check to at most five topics and 15 searches; all its metadata shares the strictly limited 6,461-unit general bucket with research and comments. The total of the two configured bucket ceilings is at most 6,500 per Pacific day, not a native cross-day/run counter. Do not start if cumulative task usage, actual available account quota, same-day execution or compliance with the no-automatic-retry instruction cannot be established. In particular, investigate the item-level 403 splitting before any live execution; do not imply `max_retries: 0` disables it. Do not change a gate or make an unapproved call to solve this.

The updated offline plan sets the search cap to 39 (`search_daily_limit: 44`, `search_safety_reserve: 5`) and general budget and general pool to 6,461 (`general_daily_limit: 10000`, `general_safety_reserve: 3539`, `general_daily_budget: 6461`). The existing reservation is 6,500, `network_calls=0`, native `can_safely_complete=true`. This is a more restrictive input configuration, not an altered gate or a claim that Google's buckets are one pool. The prior 9,095 reservation and message are superseded. The provisional account/profile placeholder and the future actual topic CSV still require verification and fresh plan binding; exact topic-check metadata and remaining quota are not proven. Comment approval remains separately bound to the actual video, one request and plan hash.

Updated research checkpoint SHA-256 `18605b835c9578728b2cfbaa2a6e39bbfd281fa6ac3ba43c5940e6077e529df7`; separate research DB archive SHA-256 `929d11dd61433be2cfd15a0b2d92aeb40d6d7ed5271eadea0678adf23cc61668`. Both were integrity- and exact-token-screened, uploaded once to the private project prerelease and independently downloaded with matching hashes. `gh` did not expose individual upload/download HTTP statuses. No YouTube API calls were made.

## Consent and count constraints

The last successful rehearsal observed 57 calls: 9 search, 20 videos, 13 channels, 14 playlistItems and 1 comment, all HTTP 200. These are historical observations, not enforceable limits or predictions for this episode. The runbook's native config reserved 95 search and 9,000 general quota units; account-wide remaining quota was unknown. At the previous planning step, topic-check requests depended on actual candidate inputs and had not yet been bounded separately; the corrected proposal above limits their topic count and shares the enforced general bucket. The historical 57-call endpoint breakdown cannot honestly be represented as an exact limit for a new run; the client does not enforce independent endpoint-specific general subcaps, as recorded above. The comment route is fixture-tested only, for exactly one first page on one actual video; its runbook requires a separate actual approval of the exact video, plan hash and one request after the plan exists. A blanket early approval cannot replace it. A numeric grant covering the full native reservation is required by code; the existing backlog records the mismatch with a smaller requested count. No consent may be guessed, prefilled or carried from rehearsal. No current account balance is known.

## Actual owner approval and 403 fix

The owner replied in this current chat: “اجازه می‌دهم: پژوهش رایگان یوتیوب برای پیشنهاد حداکثر پنج موضوع، با سقف روزانهٔ مجموع ۶۵۰۰ واحد، طبق همین برنامه. بررسی نظرها فقط با تأیید جداگانهٔ بعدی.” Reference: https://app.notion.com/chat?t=4126d1a593ca8027875c00a9dee38c31. The separate comment request is not approved. The owner supplied the YouTube key as a private attachment; it was installed in the project-private excluded `.env` with mode 0600 and never printed. The message and reference were saved in the project; no `front consent` grant and no live call have yet been made. The advisor separately directed fixing any 403 to stop after recording it, with a fixture proving zero follow-on calls, before live research.

After the owner reply, local manual checkpoint SHA-256 `107335a170e04c27aa89a3efb1fb89a6216993fae8425806234706b4bc866f96` was ZIP-tested, screened against both actual credentials without revealing them, uploaded to the private project prerelease, downloaded and hash-verified. The referenced research DB archive `929d11dd61433be2cfd15a0b2d92aeb40d6d7ed5271eadea0678adf23cc61668` had already been privately uploaded and verified; it was not re-uploaded. `.env` is excluded from the checkpoint. Successful CLI operations did not expose exact HTTP statuses.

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

### Additional offline-planning observations

After the initial 99 paths, the same partial Python hook observed 64 additional paths while preparing and running the two offline plans. Many are generated tool-cache copies or attempted `.pyc` reads, not additional tracked source files; the same limitations apply.

```text
open .front-tool-cache/4bd08b129b9f6fdc466e191a8a2d2a5d7823374640fe2309b8935b271f28fdf9/.env.example
open .front-tool-cache/4bd08b129b9f6fdc466e191a8a2d2a5d7823374640fe2309b8935b271f28fdf9/.gitignore
open .front-tool-cache/4bd08b129b9f6fdc466e191a8a2d2a5d7823374640fe2309b8935b271f28fdf9/MIGRATIONS.md
open .front-tool-cache/4bd08b129b9f6fdc466e191a8a2d2a5d7823374640fe2309b8935b271f28fdf9/README.md
open .front-tool-cache/4bd08b129b9f6fdc466e191a8a2d2a5d7823374640fe2309b8935b271f28fdf9/config.example.yaml
open .front-tool-cache/4bd08b129b9f6fdc466e191a8a2d2a5d7823374640fe2309b8935b271f28fdf9/config.ledger.example.yaml
open .front-tool-cache/4bd08b129b9f6fdc466e191a8a2d2a5d7823374640fe2309b8935b271f28fdf9/pyproject.toml
open .front-tool-cache/4bd08b129b9f6fdc466e191a8a2d2a5d7823374640fe2309b8935b271f28fdf9/requirements.txt
open .front-tool-cache/4bd08b129b9f6fdc466e191a8a2d2a5d7823374640fe2309b8935b271f28fdf9/schema.sql
exec,open .front-tool-cache/4bd08b129b9f6fdc466e191a8a2d2a5d7823374640fe2309b8935b271f28fdf9/src/yt_outlier/__init__.py
open .front-tool-cache/4bd08b129b9f6fdc466e191a8a2d2a5d7823374640fe2309b8935b271f28fdf9/src/yt_outlier/__main__.py
open .front-tool-cache/4bd08b129b9f6fdc466e191a8a2d2a5d7823374640fe2309b8935b271f28fdf9/src/yt_outlier/__pycache__/__init__.cpython-313.pyc
open .front-tool-cache/4bd08b129b9f6fdc466e191a8a2d2a5d7823374640fe2309b8935b271f28fdf9/src/yt_outlier/__pycache__/api.cpython-313.pyc
open .front-tool-cache/4bd08b129b9f6fdc466e191a8a2d2a5d7823374640fe2309b8935b271f28fdf9/src/yt_outlier/__pycache__/config.cpython-313.pyc
open .front-tool-cache/4bd08b129b9f6fdc466e191a8a2d2a5d7823374640fe2309b8935b271f28fdf9/src/yt_outlier/__pycache__/csvsafe.cpython-313.pyc
open .front-tool-cache/4bd08b129b9f6fdc466e191a8a2d2a5d7823374640fe2309b8935b271f28fdf9/src/yt_outlier/__pycache__/db.cpython-313.pyc
open .front-tool-cache/4bd08b129b9f6fdc466e191a8a2d2a5d7823374640fe2309b8935b271f28fdf9/src/yt_outlier/__pycache__/exporter.cpython-313.pyc
open .front-tool-cache/4bd08b129b9f6fdc466e191a8a2d2a5d7823374640fe2309b8935b271f28fdf9/src/yt_outlier/__pycache__/insights.cpython-313.pyc
open .front-tool-cache/4bd08b129b9f6fdc466e191a8a2d2a5d7823374640fe2309b8935b271f28fdf9/src/yt_outlier/__pycache__/language.cpython-313.pyc
open .front-tool-cache/4bd08b129b9f6fdc466e191a8a2d2a5d7823374640fe2309b8935b271f28fdf9/src/yt_outlier/__pycache__/pipeline.cpython-313.pyc
open .front-tool-cache/4bd08b129b9f6fdc466e191a8a2d2a5d7823374640fe2309b8935b271f28fdf9/src/yt_outlier/__pycache__/quota.cpython-313.pyc
open .front-tool-cache/4bd08b129b9f6fdc466e191a8a2d2a5d7823374640fe2309b8935b271f28fdf9/src/yt_outlier/__pycache__/relevance.cpython-313.pyc
open .front-tool-cache/4bd08b129b9f6fdc466e191a8a2d2a5d7823374640fe2309b8935b271f28fdf9/src/yt_outlier/__pycache__/scoring.cpython-313.pyc
open .front-tool-cache/4bd08b129b9f6fdc466e191a8a2d2a5d7823374640fe2309b8935b271f28fdf9/src/yt_outlier/__pycache__/workflow.cpython-313.pyc
exec,open .front-tool-cache/4bd08b129b9f6fdc466e191a8a2d2a5d7823374640fe2309b8935b271f28fdf9/src/yt_outlier/api.py
open .front-tool-cache/4bd08b129b9f6fdc466e191a8a2d2a5d7823374640fe2309b8935b271f28fdf9/src/yt_outlier/cli.py
exec,open .front-tool-cache/4bd08b129b9f6fdc466e191a8a2d2a5d7823374640fe2309b8935b271f28fdf9/src/yt_outlier/config.py
exec,open .front-tool-cache/4bd08b129b9f6fdc466e191a8a2d2a5d7823374640fe2309b8935b271f28fdf9/src/yt_outlier/csvsafe.py
exec,open .front-tool-cache/4bd08b129b9f6fdc466e191a8a2d2a5d7823374640fe2309b8935b271f28fdf9/src/yt_outlier/db.py
exec,open .front-tool-cache/4bd08b129b9f6fdc466e191a8a2d2a5d7823374640fe2309b8935b271f28fdf9/src/yt_outlier/exporter.py
exec,open .front-tool-cache/4bd08b129b9f6fdc466e191a8a2d2a5d7823374640fe2309b8935b271f28fdf9/src/yt_outlier/insights.py
exec,open .front-tool-cache/4bd08b129b9f6fdc466e191a8a2d2a5d7823374640fe2309b8935b271f28fdf9/src/yt_outlier/language.py
open .front-tool-cache/4bd08b129b9f6fdc466e191a8a2d2a5d7823374640fe2309b8935b271f28fdf9/src/yt_outlier/market.py
exec,open .front-tool-cache/4bd08b129b9f6fdc466e191a8a2d2a5d7823374640fe2309b8935b271f28fdf9/src/yt_outlier/pipeline.py
exec,open .front-tool-cache/4bd08b129b9f6fdc466e191a8a2d2a5d7823374640fe2309b8935b271f28fdf9/src/yt_outlier/quota.py
exec,open .front-tool-cache/4bd08b129b9f6fdc466e191a8a2d2a5d7823374640fe2309b8935b271f28fdf9/src/yt_outlier/relevance.py
open .front-tool-cache/4bd08b129b9f6fdc466e191a8a2d2a5d7823374640fe2309b8935b271f28fdf9/src/yt_outlier/retention.py
open .front-tool-cache/4bd08b129b9f6fdc466e191a8a2d2a5d7823374640fe2309b8935b271f28fdf9/src/yt_outlier/schema.sql
exec,open .front-tool-cache/4bd08b129b9f6fdc466e191a8a2d2a5d7823374640fe2309b8935b271f28fdf9/src/yt_outlier/scoring.py
open .front-tool-cache/4bd08b129b9f6fdc466e191a8a2d2a5d7823374640fe2309b8935b271f28fdf9/src/yt_outlier/topic_check.py
open .front-tool-cache/4bd08b129b9f6fdc466e191a8a2d2a5d7823374640fe2309b8935b271f28fdf9/src/yt_outlier/tracking.py
exec,open .front-tool-cache/4bd08b129b9f6fdc466e191a8a2d2a5d7823374640fe2309b8935b271f28fdf9/src/yt_outlier/workflow.py
open .front-tool-cache/4bd08b129b9f6fdc466e191a8a2d2a5d7823374640fe2309b8935b271f28fdf9/tests/test_api.py
open .front-tool-cache/4bd08b129b9f6fdc466e191a8a2d2a5d7823374640fe2309b8935b271f28fdf9/tests/test_e2e.py
open .front-tool-cache/4bd08b129b9f6fdc466e191a8a2d2a5d7823374640fe2309b8935b271f28fdf9/tests/test_hardening_v1101.py
open .front-tool-cache/4bd08b129b9f6fdc466e191a8a2d2a5d7823374640fe2309b8935b271f28fdf9/tests/test_insights.py
open .front-tool-cache/4bd08b129b9f6fdc466e191a8a2d2a5d7823374640fe2309b8935b271f28fdf9/tests/test_market.py
open .front-tool-cache/4bd08b129b9f6fdc466e191a8a2d2a5d7823374640fe2309b8935b271f28fdf9/tests/test_migration.py
open .front-tool-cache/4bd08b129b9f6fdc466e191a8a2d2a5d7823374640fe2309b8935b271f28fdf9/tests/test_production_hardening.py
open .front-tool-cache/4bd08b129b9f6fdc466e191a8a2d2a5d7823374640fe2309b8935b271f28fdf9/tests/test_profile_directions.py
open .front-tool-cache/4bd08b129b9f6fdc466e191a8a2d2a5d7823374640fe2309b8935b271f28fdf9/tests/test_profiles.py
open .front-tool-cache/4bd08b129b9f6fdc466e191a8a2d2a5d7823374640fe2309b8935b271f28fdf9/tests/test_quota.py
open .front-tool-cache/4bd08b129b9f6fdc466e191a8a2d2a5d7823374640fe2309b8935b271f28fdf9/tests/test_quota_model_v2.py
open .front-tool-cache/4bd08b129b9f6fdc466e191a8a2d2a5d7823374640fe2309b8935b271f28fdf9/tests/test_relevance.py
open .front-tool-cache/4bd08b129b9f6fdc466e191a8a2d2a5d7823374640fe2309b8935b271f28fdf9/tests/test_resume.py
open .front-tool-cache/4bd08b129b9f6fdc466e191a8a2d2a5d7823374640fe2309b8935b271f28fdf9/tests/test_scoring.py
open .front-tool-cache/4bd08b129b9f6fdc466e191a8a2d2a5d7823374640fe2309b8935b271f28fdf9/tests/test_scoring_resume.py
open .front-tool-cache/4bd08b129b9f6fdc466e191a8a2d2a5d7823374640fe2309b8935b271f28fdf9/tests/test_search_attribution.py
open .front-tool-cache/4bd08b129b9f6fdc466e191a8a2d2a5d7823374640fe2309b8935b271f28fdf9/tests/test_topic_check.py
open .front-tool-cache/4bd08b129b9f6fdc466e191a8a2d2a5d7823374640fe2309b8935b271f28fdf9/tests/test_windows_timezone.py
open .front-tool-cache/4bd08b129b9f6fdc466e191a8a2d2a5d7823374640fe2309b8935b271f28fdf9/tests/test_workflows.py
open .front-tool-cache/4bd08b129b9f6fdc466e191a8a2d2a5d7823374640fe2309b8935b271f28fdf9/topics.example.csv
open TimeLedger_CHANNEL/.state-0xv193i8
open TimeLedger_CHANNEL/.state-zwxs2vnt
```

### Additional quota-correction observations

The Python hook observed 10 further paths during the offline capped plan. The same attempted-open and missing-native/child limitations apply. Additional manual code reads: `quota.py`, `topic_check.py`, `pipeline.py`, `api.py`, `cli.py` and `topics.example.csv` under the pinned research tool. No inference about unused files is justified.

```text
open TOOLCHAIN/SYSTEM/scripts/python/research/TOOLS/youtube-outlier-research-v1.10.1/src/yt_outlier/__pycache__/__init__.cpython-313.pyc
open TOOLCHAIN/SYSTEM/scripts/python/research/TOOLS/youtube-outlier-research-v1.10.1/src/yt_outlier/__pycache__/api.cpython-313.pyc
open TOOLCHAIN/SYSTEM/scripts/python/research/TOOLS/youtube-outlier-research-v1.10.1/src/yt_outlier/__pycache__/csvsafe.cpython-313.pyc
open TOOLCHAIN/SYSTEM/scripts/python/research/TOOLS/youtube-outlier-research-v1.10.1/src/yt_outlier/__pycache__/db.cpython-313.pyc
open TOOLCHAIN/SYSTEM/scripts/python/research/TOOLS/youtube-outlier-research-v1.10.1/src/yt_outlier/__pycache__/language.cpython-313.pyc
open TOOLCHAIN/SYSTEM/scripts/python/research/TOOLS/youtube-outlier-research-v1.10.1/src/yt_outlier/__pycache__/pipeline.cpython-313.pyc
open TOOLCHAIN/SYSTEM/scripts/python/research/TOOLS/youtube-outlier-research-v1.10.1/src/yt_outlier/__pycache__/quota.cpython-313.pyc
open TOOLCHAIN/SYSTEM/scripts/python/research/TOOLS/youtube-outlier-research-v1.10.1/src/yt_outlier/__pycache__/scoring.cpython-313.pyc
open TOOLCHAIN/SYSTEM/scripts/python/research/TOOLS/youtube-outlier-research-v1.10.1/src/yt_outlier/__pycache__/topic_check.cpython-313.pyc
open TimeLedger_CHANNEL/.state-vc8ko48w
```

## Resume here

The owner approved the actual 6,500-unit research scope and supplied the private key; the real reply was checkpointed and verified. The comment request remains separately unapproved. Before any live call, reproduce and fix the 403 stop conflict with network-disabled fixtures, update required pins, test and push. The changed tool invalidates the previous research plan: run the documented offline plan again, preserve its verified checkpoint, and verify the actual profile, available free quota and one-Pacific-day cumulative bound. Record the real owner message through the documented consent route only for its actual scope. If these prerequisites cannot be satisfied, stop without a provider call or gate bypass. Obtain a separate fresh approval of the exact video, comment plan hash and one request after the actual plan exists. Endpoint counts are estimates under shared budgets, not individual hard caps. Preserve access evidence; no public publication is approved.
