> Superseded by docs/ADVISOR_HANDOFF.md for current status and docs/RULES.md for active rules; the observations below are historical.

> **LEGACY — historical investigation, not current acceptance status.** See STATUS.md and README.md.

> Historical investigation: the owner later accepted Phase 1 using 13 suites and the offline handoff comparison. See `STATUS.md` and `README.md` for the current acceptance policy.

# Current isolation attempt — not accepted

- All 33 active suites were attempted: 13 passed (540 tests); 20 were blocked or failed. Aggregate: 1,170 tests ran, 2 failures, 87 errors, no skips. Four additional isolation tests passed.
- `commercial_motion_contract.py` carries only the existing shared policy/template data; the channel template and project initializer no longer import the Studio implementation. Legacy production inspection still needs Studio visual-contract implementation.
- `phase1_audio_helpers.py` owns the shared offline audio test fixtures; Studio-only Remotion imports are method-local. All original test methods are retained.
- The shared `shot-identity.json` contract is 192 bytes and now lives under `SYSTEM/scripts/python/tools/`; Phase 1 callers use its existing lookup path.
- The front runner verifies the pinned Phase 1 recipe and builds only the 49-file AI1 research tool under `.front-work`; `studio-build` is a separate target. Legacy tests still directly invoke the full two-role manager and production recipe, and were not weakened.
- The historical `HANDOFF_RUN-20261102...zip` fixture is 19,477,088 bytes and was restored unchanged from K25.
- The offline EP2 handoff rebuild matches the sample byte for byte, with status `EXPORTED_WITH_GAPS`. No main merge or fresh-clone acceptance test was performed.

The earlier diagnostic is preserved below; its 7-suite count reflects the prior revision.

---

# Phase 1 isolation: incomplete

## Shared build in three lines
The test runner builds both AI1 Research and AI2 Production role trees and role archives before running any suite.
The shared registry requires excluded Studio/production assets, including `explanatory-motion-examples/filetype-sort/qa/check.cjs`, Remotion episode skeletons and production runtime profiles.
All 33 suites hit the common build; individual consumers include research role/archive tests and tests importing AI2 `check`. Many Phase 1 tests do not inherently require Studio.

## Acceptance
- Candidate size: 174M on disk, including ignored local test dependencies and generated state.
- Official runner: failed before running suites at the missing `check.cjs`; no separate optional Studio build exists yet.
- Diagnostic runner (not the official acceptance runner): 7 of 33 suites fully passed (314 tests); 914 tests ran in total with 2 failures and 156 errors. Some suites failed to import or set up and therefore ran zero tests.
- Offline EP2 handoff rebuilt from the clean code and saved inputs with networking blocked; byte-for-byte identical to the attached sample (`cmp` passed). The export status was `EXPORTED_WITH_GAPS`.
- Changes so far: extracted a hash-verified research-only build path; separated three audio host utilities and made the Studio audio diagnostics import lazy. These partial changes are not accepted as a complete isolation.
- No push, release, or fresh clone: required acceptance did not pass. The previously revoked token was not used.
- The original restore and its tests were not deleted. Four untraced test source files were restored into the clean candidate.

## Ten largest candidate files

| Size | Path |
| --- | --- |
| 24.03 MiB | `kreuger_checkpoint/PROJECT/audio/owner/narration_master.wav` |
| 24.03 MiB | `kreuger_checkpoint/PROJECT/04_REMOTION_EPISODE/public/audio/narration.wav` |
| 18.13 MiB | `EPISODE_2/audio/owner/narration_master.wav` |
| 18.13 MiB | `EPISODE_2/OWNER_AUDIO_81/narration_master.wav` |
| 18.13 MiB | `EPISODE_2/OWNER_AUDIO/narration_master.wav` |
| 18.13 MiB | `EPISODE_2/04_REMOTION_EPISODE/public/audio/narration.wav` |
| 12.08 MiB | `EPISODE_2/OWNER_AUDIO_81/narration_asr.wav` |
| 12.08 MiB | `EPISODE_2/OWNER_AUDIO/narration_asr.wav` |
| 2.53 MiB | `test-deps/yaml/_yaml.cpython-313-x86_64-linux-gnu.so` |
| 1.26 MiB | `TOOLCHAIN/tests/fixtures/round2/authorized-source-deltas.json` |

The formerly 102.88 MiB `EPISODE_2/research/quota/youtube_outliers.db` was a copied cache read incidentally by a test copy operation; it was removed only from the clean candidate. The offline rebuild still matched. The two >20 MiB WAV files are inputs to the historical Phase 1 handoff tests.

## 33-suite classification

The 33 active registry entries are classified by intent and direct dependencies. Mixed does not mean all tests in the suite are Studio tests: retain and split the Phase 1 tests before excluding any Studio tests. These are not yet separate runnable suites. Original tests remain in the K25 restore.

| Suite | Classification | Evidence | Diagnostic result |
| --- | --- | --- | --- |
| `tests/test_adaptive_duration_v17.py` | Mixed / Studio-coupled | duration plus production check | blocked or failed |
| `tests/test_audioflow.py` | Mixed / Studio-coupled | audio plus Remotion diagnostics | blocked or failed |
| `tests/test_audioflow_candidate.py` | Mixed / Studio-coupled | audio candidates plus Remotion diagnostics | blocked or failed |
| `tests/test_audioflow_existing_audio.py` | Phase 1 | existing narration audio | pass |
| `tests/test_bounded_execution.py` | Mixed / Studio-coupled | both-role shared manager build | blocked or failed |
| `tests/test_current_consent_v22.py` | Mixed / Studio-coupled | consent plus production guard | blocked or failed |
| `tests/test_demand_first.py` | Phase 1 | research/project initialization | blocked or failed |
| `tests/test_discovery_remediation.py` | Phase 1 | research discovery and checkpoint | blocked or failed |
| `tests/test_evidence_tools.py` | Phase 1 | evidence | pass |
| `tests/test_front_handoff_v1.py` | Phase 1 | handoff and historical audio fixture | pass |
| `tests/test_full_workflow_v25.py` | Mixed / Studio-coupled | end-to-end workflow and production guard | blocked or failed |
| `tests/test_hygiene_v30_2.py` | Mixed / Studio-coupled | logging plus production recipe inspection | blocked or failed |
| `tests/test_importer_safety_local3.py` | Mixed / Studio-coupled | importer safety plus shared manager build | blocked or failed |
| `tests/test_listen_headerless_lr01.py` | Mixed / Studio-coupled | audio listen plus production check | blocked or failed |
| `tests/test_offline_authoring.py` | Mixed / Studio-coupled | authoring plus commercial-motion fixture and role build | blocked or failed |
| `tests/test_operator_two_chunk_consent.py` | Phase 1 | consent; imports shared audio test helper | blocked or failed |
| `tests/test_owner_audio_v30_2.py` | Phase 1 | narration/audio; shared shot identity | blocked or failed |
| `tests/test_owner_subtitle_stop_v16.py` | Phase 1 | narration/subtitle stop | blocked or failed |
| `tests/test_owner_transcripts.py` | Phase 1 | transcripts | pass |
| `tests/test_rc10_audio_replay.py` | Phase 1 | audio replay; imports shared audio test helper | blocked or failed |
| `tests/test_research_autonomy.py` | Mixed / Studio-coupled | research plus both-role manager validation | blocked or failed |
| `tests/test_research_bridge.py` | Mixed / Studio-coupled | research plus commercial-motion fixture and role build | blocked or failed |
| `tests/test_research_pack_status_v22_3.py` | Mixed / Studio-coupled | research plus both-role archives | blocked or failed |
| `tests/test_research_reuse.py` | Mixed / Studio-coupled | research plus shared manager render | blocked or failed |
| `tests/test_research_stop.py` | Mixed / Studio-coupled | research plus both-role exports | blocked or failed |
| `tests/test_restore_runlog_v30_2_2.py` | Mixed / Studio-coupled | runlog plus production recipe validation | blocked or failed |
| `tests/test_restore_script_v30_2_3.py` | Mixed / Studio-coupled | script restore plus production recipe validation | blocked or failed |
| `tests/test_runlog_v30_2.py` | Phase 1 | run logging | pass |
| `tests/test_stage3_asr_repair.py` | Phase 1 | ASR repair; imports shared audio test helper | blocked or failed |
| `tests/test_front_milestone2.py` | Phase 1 | front workflow and research | blocked or failed |
| `tests/test_k23_visual_intent.py` | Phase 1 | handoff visual-intent contract | pass |
| `tests/test_directing_inputs.py` | Phase 1 | handoff directing metadata; historical archive fixture | blocked or failed |
| `tests/role_tests/scripts/python/research/TOOLS/youtube-outlier-research-v1.10.1/tests` | Phase 1 | native research tool tests | pass |

## Studio build status

The original runner still invokes the global build for every suite. The separate optional Studio build and method-level split are not implemented; no tests have been deleted or waived. Some Phase 1 suites fail because they share fixtures/imports with Studio-oriented checks. The diagnostic runner did not change the production test boundary and is not an acceptance pass.

Reference: historical inventories deleted 2026-12-11 simplification (git history).
