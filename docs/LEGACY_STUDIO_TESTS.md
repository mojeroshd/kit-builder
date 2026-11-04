# Suite classification — isolation remains incomplete

All 33 active suites were attempted with no skipped tests. A passing suite is classified Phase 1. The 20 failing or blocked suites below have unresolved Studio coupling, but many are mixed and contain Phase 1 tests; this is not permission to discard, waive, or call every test in them Studio-only. The full output is in `TEST_RUN.txt`.

## Passing Phase 1 suites

- `tests/test_audioflow_existing_audio.py` — 92 tests passed.
- `tests/test_demand_first.py` — 50 tests passed.
- `tests/test_evidence_tools.py` — 39 tests passed.
- `tests/test_front_handoff_v1.py` — 40 tests passed.
- `tests/test_full_workflow_v25.py` — 12 tests passed.
- `tests/test_operator_two_chunk_consent.py` — 3 tests passed.
- `tests/test_owner_transcripts.py` — 5 tests passed.
- `tests/test_runlog_v30_2.py` — 14 tests passed.
- `tests/test_stage3_asr_repair.py` — 26 tests passed.
- `tests/test_front_milestone2.py` — 73 tests passed.
- `tests/test_k23_visual_intent.py` — 7 tests passed.
- `tests/test_directing_inputs.py` — 62 tests passed.
- `tests/role_tests/scripts/python/research/TOOLS/youtube-outlier-research-v1.10.1/tests` — 117 tests passed.

## Remaining Studio-coupled or mixed suites

| Suite | Ran | Failures | Errors | Evidence / first reported blocker |
| --- | ---: | ---: | ---: | --- |
| `tests/test_adaptive_duration_v17.py` | 36 | 0 | 3 | ModuleNotFoundError: No module named 'check' |
| `tests/test_audioflow.py` | 86 | 0 | 1 | ImportError: cannot import name 'remotion' from 'audioflow' (TOOLCHAIN/SYSTEM/scripts/python/audioflow/__init__.py) |
| `tests/test_audioflow_candidate.py` | 97 | 0 | 1 | ImportError: cannot import name 'remotion' from 'audioflow' (TOOLCHAIN/SYSTEM/scripts/python/audioflow/__init__.py) |
| `tests/test_bounded_execution.py` | 0 | 0 | 1 | FileNotFoundError: [Errno 2] No such file or directory: 'TOOLCHAIN/SYSTEM/runtime/shared/skills/explanatory-motion-examples/filetype-sort/qa/check.cjs' |
| `tests/test_current_consent_v22.py` | 0 | 0 | 1 | ModuleNotFoundError: No module named 'production_guard' |
| `tests/test_discovery_remediation.py` | 35 | 0 | 16 | ModuleNotFoundError: No module named 'visual_direction' |
| `tests/test_hygiene_v30_2.py` | 8 | 0 | 1 | ValueError: Missing/oversized recipe source: SYSTEM/assets/production/runtime-profiles/proven-svg-4.0.534/package.json |
| `tests/test_importer_safety_local3.py` | 0 | 0 | 1 | FileNotFoundError: [Errno 2] No such file or directory: 'TOOLCHAIN/SYSTEM/runtime/shared/skills/explanatory-motion-examples/filetype-sort/qa/check.cjs' |
| `tests/test_listen_headerless_lr01.py` | 23 | 0 | 1 | ModuleNotFoundError: No module named 'check' |
| `tests/test_offline_authoring.py` | 80 | 0 | 5 | FileNotFoundError: [Errno 2] No such file or directory: 'TOOLCHAIN/SYSTEM/runtime/shared/skills/explanatory-motion-examples/filetype-sort/qa/check.cjs' |
| `tests/test_owner_audio_v30_2.py` | 23 | 0 | 3 | ModuleNotFoundError: No module named 'check_motion_timeline' |
| `tests/test_owner_subtitle_stop_v16.py` | 37 | 0 | 4 | ValueError: Missing/oversized recipe source: SYSTEM/assets/production/runtime-profiles/proven-svg-4.0.534/package.json |
| `tests/test_rc10_audio_replay.py` | 32 | 0 | 2 | ModuleNotFoundError: No module named 'visual_direction' |
| `tests/test_research_autonomy.py` | 15 | 0 | 24 | FileNotFoundError: [Errno 2] No such file or directory: 'TOOLCHAIN/SYSTEM/runtime/shared/skills/explanatory-motion-examples/filetype-sort/qa/check.cjs' |
| `tests/test_research_bridge.py` | 98 | 0 | 14 | FileNotFoundError: [Errno 2] No such file or directory: 'TOOLCHAIN/SYSTEM/runtime/shared/skills/explanatory-motion-examples/filetype-sort/qa/check.cjs' |
| `tests/test_research_pack_status_v22_3.py` | 7 | 0 | 1 | FileNotFoundError: [Errno 2] No such file or directory: 'TOOLCHAIN/SYSTEM/runtime/shared/skills/explanatory-motion-examples/filetype-sort/qa/check.cjs' |
| `tests/test_research_reuse.py` | 0 | 0 | 1 | FileNotFoundError: [Errno 2] No such file or directory: 'TOOLCHAIN/SYSTEM/runtime/shared/skills/explanatory-motion-examples/filetype-sort/qa/check.cjs' |
| `tests/test_research_stop.py` | 7 | 0 | 7 | FileNotFoundError: [Errno 2] No such file or directory: 'TOOLCHAIN/SYSTEM/runtime/shared/skills/explanatory-motion-examples/filetype-sort/qa/check.cjs' |
| `tests/test_restore_runlog_v30_2_2.py` | 21 | 1 | 0 | {"status": "BLOCKED_RECIPE_DRIFT", "reason": "Missing/oversized recipe source: SYSTEM/assets/production/runtime-profiles/proven-svg-4.0.534/package.json", "automatic_fallback": false, "install_or_execution_started": f... |
| `tests/test_restore_script_v30_2_3.py` | 25 | 1 | 0 | {"status": "BLOCKED_RECIPE_DRIFT", "reason": "Missing/oversized recipe source: SYSTEM/assets/production/runtime-profiles/proven-svg-4.0.534/package.json", "automatic_fallback": false, "install_or_execution_started": f... |

The missing Studio dependencies are not copied into this kit. Original tests remain intact. In particular, checkpoint, replay, research, consent and restoration tests may be Phase 1 responsibilities even where they currently reach a Studio validation or role build. Resolve at test/function granularity; do not use this list as an exclusion filter.
