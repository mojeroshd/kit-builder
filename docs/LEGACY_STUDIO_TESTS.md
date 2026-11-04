# Suite classification — work in progress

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

Reference: `STUDIO_TEST_DEPENDENCIES.md` and `FILE_ACCESS_INVENTORY.json`.
