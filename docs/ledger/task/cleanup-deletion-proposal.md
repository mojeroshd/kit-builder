# Repository cleanup — classification and deletion proposal

**Status: superseding three-file proposal only. No shared-repository deletion is approved or performed.**

## Current decision — tested against main `2b20c67`

The owner directed testing all four files before deletion. Offline, `test_front_ku1.py` passed 19/19 and exercises current `front_text`, `front_research` and `owner_audio`; its 19 tests were registered in Phase 1 acceptance and the file is retained. The following three files fail at import and target modules absent from the current tracked tree, not current implementations:

| Proposed file | Failure and code targeted | Static test methods |
| --- | --- | ---: |
| `TOOLCHAIN/tests/test_front_ku2.py` | `ModuleNotFoundError: No module named 'front_ku2'`; targets K-U2 quota, seed and outlier primitives. | 16 |
| `TOOLCHAIN/tests/test_front_ku2_simple.py` | Same missing `front_ku2`; also imports absent `front_ku2_simple` client. | 5 |
| `TOOLCHAIN/tests/test_ku3_research_policy.py` | Same missing `front_ku2`; targets its `median_comparison` and `QUERIES`, plus absent `SYSTEM/config/research/ku3_discovery.yaml`. | 5 |

These files are obsolete as runnable tests in this checkout; this does **not** establish that the research-policy concepts themselves are obsolete or that current research code has equivalent coverage. No tracked file with either missing module or the K-U3 config was found in current main; the searched reachable history did not establish when or whether the modules had been removed. Import errors prevent the 26 methods from running, so no individual assertion result is claimed. Historical and external consumers remain uncertain. See [current task ledger](cleanup-test-registration.md).

If the owner agrees, the exact proposed reply is: «حذف سه فایل آزمون قدیمیِ وابسته به کد ناموجود در گزارش پاک‌سازی را تأیید می‌کنم و از دست رفتن ۲۶ آزمون غیرفعال را می‌پذیرم.» This is a proposed sentence, not approval. Recheck current file hashes and scope before any separately approved deletion.

## Basis and limits

- Baseline: main `93949f8f2942cf828d35b7eaeffbf5a115cf28ab`; task branch evidence at `3916f6e5c5213329fef09ac054edcd5b4b73bb66`. Previous [inventory](cleanup-inventory.md): 4 SAFE, 25 NEEDED-BY-EP2, 82 UNSURE. The user's replacement of 0b rules out a real silver replay; all new route observations below are **fixture evidence**, not real-project execution or real owner approval.
- Original evidence: [first-episode-topic-research](first-episode-topic-research.md#file-access-evidence), the silver-E1 branch's `FILE_ACCESS_EVIDENCE.txt`, `FILE_ACCESS_OFFLINE_DISCOVERY.txt` and five hash-verified audit JSONLs extracted from its verified private handoff checkpoint, and [silver-publication-file-access](silver-publication-file-access.txt). These sources explicitly exclude some pre-recording stages, native shell/Git/non-Python access, and children replacing `PYTHONPATH`; attempted opens are not necessarily successful reads. Copytree snapshots are not independently semantic dependencies. Do not infer non-use from an absent event.
- New compressed [fixture access trace](cleanup-fixture-file-access.jsonl.zst) has 211,845 Python audit events; uncompressed SHA-256 `5ce0907c74771dd20100fd83988d69e61457792d51973231b7e7433bd1129b22`; compressed SHA-256 `8a33d3a2ce0f3ad892ca1ce657065afb592eecf1ce93ac553db60b9e15003770`. The [hook](cleanup-fixture-audit-hook.txt) records attempted Python opens and executed code, not success or a complete syscall trace. The unchanged acceptance runner generates its own no-network guard and overwrites `PYTHONPATH`; instrumentation appends the same audit hook to that temporary guard, preserving its no-network guard and all test selections. Tests that clear/replace environment may have an unlabelled `child` or escape the hook. Native subprocesses, shell/Git and external/manual consumers are not fully traced. Python socket connect, DNS and bind were denied; this is not a system-wide network-isolation claim. No provider calls.
- Documentation references: among the 82, 53 have explicit non-ledger textual path references; 0 are targets of a direct Markdown link in tracked Markdown (a directory-level fixture reference can cover more). Textual/historical references are not all active dependency links. The results include 29 runtime-pinned paths and 20 paths in the full legacy test registry; these groups are disjoint and do not establish silver execution. The legacy suites are not Phase 1 selected suites; one of their modules is imported by selected tests.
- Acceptance dependencies: 35 of the 82 are classified USED based on selected tests or required documentation; nine of these individually block the current EP2 rebuild, extending the 25 earlier independently established NEEDED-BY-EP2 paths to **34 distinct files**. The 25 remain byte-unchanged from the earlier inventory and all exist. The other 18 per-file probes block the selected Kreuger handoff fixture. Each was restored; failures and exact diagnostics are preserved in [individual probe log](cleanup-fixture-individual-probes.txt). The three CTC fixtures, older handoff archive, imported bridge test and three documentation-required files account for the other eight USED.
- First instrumented acceptance attempt ran 553 tests with 1 failure, 7 errors and 1 skip because the independent clone did not have the bootstrap-managed ignored `test-deps` link. Restoring the existing local dependency link, without installing, weakening a gate or changing test selection, yielded the passing baseline below.

## Fixture and scratch results

- Baseline traced acceptance: 689/689, 27/27 suites, zero failures/errors/skips. The five separately run selected route modules (`test_front_milestone2`, `test_auto_audio_route`, `test_handoff_v31`, `test_handoff_word_projection`, `test_groq_acquisition`) passed 126/126. These are fixture simulations, not silver replay.
- Individually withholding each of the nine formerly UNSURE EP2 fixture files blocked the pinned EP2 rebuild; individually withholding each of the 18 Kreuger files blocked its selected handoff fixture. Every file was restored after its own probe; failures are not baseline failures.
- Four previously SAFE candidates were removed **together only in a separate scratch clone**. After removal: acceptance 689/689 (27/27); five route modules 126/126; documentation 7/7; standalone pinned EP2 rebuild PASS, 19,633,404 bytes, SHA-256 `05b3d4266481a1e1ee9cdd79476f34033e067dd630caf672c441ea238d4e40a4`, 34 historical entries identical, one pre-existing gap. These tests do not establish that external/manual discovery does not use the files. The untouched baseline acceptance passed as above.

## Reclassification of all 82 UNSURE

**USED: 35; NEEDED: 47; UNUSED-CANDIDATE: 0.** USED means a selected fixture/acceptance/documentation dependency with positive evidence, not a claim that real silver used it. NEEDED means a current registry, package or pin obligation, even where actual silver use is unproven. No file was reclassified as unused based on a trace gap.

| Path | Class | Evidence |
| --- | --- | --- |
| `TOOLCHAIN/RULES/audio-workflow.md` | NEEDED | Runtime pin group audio and package/source inventory retain this path; not proof that the silver route consumed it. Non-ledger text reference: `TOOLCHAIN/RULES/production-readiness.md`. |
| `TOOLCHAIN/RULES/brand.md` | NEEDED | Runtime pin group common and package/source inventory retain this path; not proof that the silver route consumed it. |
| `TOOLCHAIN/RULES/delivery.md` | NEEDED | Runtime pin group common and package/source inventory retain this path; not proof that the silver route consumed it. |
| `TOOLCHAIN/RULES/identity.md` | NEEDED | Runtime pin group common and package/source inventory retain this path; not proof that the silver route consumed it. |
| `TOOLCHAIN/RULES/motion-routing.md` | NEEDED | Runtime pin group common and package/source inventory retain this path; not proof that the silver route consumed it. |
| `TOOLCHAIN/RULES/policies.md` | NEEDED | Runtime pin group common and package/source inventory retain this path; not proof that the silver route consumed it. |
| `TOOLCHAIN/RULES/production-readiness.md` | NEEDED | Runtime pin group common and package/source inventory retain this path; not proof that the silver route consumed it. |
| `TOOLCHAIN/RULES/production.md` | NEEDED | Runtime pin group common and package/source inventory retain this path; not proof that the silver route consumed it. |
| `TOOLCHAIN/RULES/reference/production/CHANNEL_PROFILE.md` | NEEDED | Runtime pin group render and package/source inventory retain this path; not proof that the silver route consumed it. |
| `TOOLCHAIN/RULES/reference/production/VISUAL_SIGNATURE.md` | NEEDED | Runtime pin group render and package/source inventory retain this path; not proof that the silver route consumed it. |
| `TOOLCHAIN/RULES/reference/research/CHANNEL_PROFILE.md` | NEEDED | Runtime pin group research and package/source inventory retain this path; not proof that the silver route consumed it. |
| `TOOLCHAIN/RULES/reference/research/Deep_Research.md` | NEEDED | Runtime pin group research and package/source inventory retain this path; not proof that the silver route consumed it. |
| `TOOLCHAIN/RULES/reference/research/QUERY_ARCHITECT_PROMPT.md` | NEEDED | Runtime pin group research and package/source inventory retain this path; not proof that the silver route consumed it. |
| `TOOLCHAIN/RULES/reference/research/TOOLS/Universal_System-v1.3.2/YouTube-Gap-Deep-Research-v1.1.3.md` | NEEDED | Runtime pin group research and package/source inventory retain this path; not proof that the silver route consumed it. |
| `TOOLCHAIN/RULES/reference/research/VISUAL_SIGNATURE.md` | NEEDED | Runtime pin group research and package/source inventory retain this path; not proof that the silver route consumed it. |
| `TOOLCHAIN/RULES/reference/shared/skills/CHANNEL_CONSTRAINTS.md` | NEEDED | Runtime pin group common and package/source inventory retain this path; not proof that the silver route consumed it. |
| `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion-kit/README.md` | NEEDED | Runtime pin group common and package/source inventory retain this path; not proof that the silver route consumed it. |
| `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/icon-roles.md` | NEEDED | Runtime pin group common and package/source inventory retain this path; not proof that the silver route consumed it. |
| `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/runtime.md` | NEEDED | Runtime pin group common and package/source inventory retain this path; not proof that the silver route consumed it. |
| `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/semantic-asset-provider.md` | NEEDED | Runtime pin group common and package/source inventory retain this path; not proof that the silver route consumed it. |
| `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/tool-adoption-contract.md` | NEEDED | Runtime pin group common and package/source inventory retain this path; not proof that the silver route consumed it. |
| `TOOLCHAIN/RULES/reference/shared/skills/typography-kit/README.md` | NEEDED | Runtime pin group common and package/source inventory retain this path; not proof that the silver route consumed it. |
| `TOOLCHAIN/RULES/review/final-qa.md` | NEEDED | Runtime pin group common and package/source inventory retain this path; not proof that the silver route consumed it. |
| `TOOLCHAIN/RULES/scene-templates.md` | NEEDED | Runtime pin group scenes and package/source inventory retain this path; not proof that the silver route consumed it. |
| `TOOLCHAIN/RULES/style-brief.md` | NEEDED | Runtime pin group common and package/source inventory retain this path; not proof that the silver route consumed it. |
| `TOOLCHAIN/RULES/svg-layout.md` | NEEDED | Runtime pin group common and package/source inventory retain this path; not proof that the silver route consumed it. |
| `TOOLCHAIN/RULES/typography.md` | NEEDED | Runtime pin group common and package/source inventory retain this path; not proof that the silver route consumed it. |
| `TOOLCHAIN/tests/test_adaptive_duration_v17.py` | NEEDED | Full legacy selection has 36 active cases; not a Phase 1 selected suite. Retain the registered suite. Non-ledger text reference: `docs/PHASE1_ISOLATION_REPORT.md`. |
| `TOOLCHAIN/tests/test_audioflow.py` | NEEDED | Full legacy selection has 86 active cases; not a Phase 1 selected suite. Retain the registered suite. Non-ledger text reference: `docs/PHASE1_ISOLATION_REPORT.md`. |
| `TOOLCHAIN/tests/test_audioflow_candidate.py` | NEEDED | Full legacy selection has 97 active cases; not a Phase 1 selected suite. Retain the registered suite. Non-ledger text reference: `docs/PHASE1_ISOLATION_REPORT.md`. |
| `TOOLCHAIN/tests/test_bounded_execution.py` | NEEDED | Full legacy selection has 13 active cases; not a Phase 1 selected suite. Retain the registered suite. Non-ledger text reference: `docs/PHASE1_ISOLATION_REPORT.md`. |
| `TOOLCHAIN/tests/test_current_consent_v22.py` | NEEDED | Full legacy selection has 26 active cases; not a Phase 1 selected suite. Retain the registered suite. Non-ledger text reference: `docs/PHASE1_ISOLATION_REPORT.md`. |
| `TOOLCHAIN/tests/test_discovery_remediation.py` | NEEDED | Full legacy selection has 35 active cases; not a Phase 1 selected suite. Retain the registered suite. Non-ledger text reference: `docs/PHASE1_ISOLATION_REPORT.md`. |
| `TOOLCHAIN/tests/test_hygiene_v30_2.py` | NEEDED | Full legacy selection has 8 active cases; not a Phase 1 selected suite. Retain the registered suite. Non-ledger text reference: `docs/PHASE1_ISOLATION_REPORT.md`. |
| `TOOLCHAIN/tests/test_importer_safety_local3.py` | NEEDED | Full legacy selection has 7 active cases; not a Phase 1 selected suite. Retain the registered suite. Non-ledger text reference: `docs/PHASE1_ISOLATION_REPORT.md`. |
| `TOOLCHAIN/tests/test_listen_headerless_lr01.py` | NEEDED | Full legacy selection has 23 active cases; not a Phase 1 selected suite. Retain the registered suite. Non-ledger text reference: `docs/PHASE1_ISOLATION_REPORT.md`. |
| `TOOLCHAIN/tests/test_offline_authoring.py` | NEEDED | Full legacy selection has 80 active cases; not a Phase 1 selected suite. Retain the registered suite. Non-ledger text reference: `docs/PHASE1_ISOLATION_REPORT.md`. |
| `TOOLCHAIN/tests/test_owner_audio_v30_2.py` | NEEDED | Full legacy selection has 23 active cases; not a Phase 1 selected suite. Retain the registered suite. Non-ledger text reference: `docs/PHASE1_ISOLATION_REPORT.md`. |
| `TOOLCHAIN/tests/test_owner_subtitle_stop_v16.py` | NEEDED | Full legacy selection has 37 active cases; not a Phase 1 selected suite. Retain the registered suite. Non-ledger text reference: `docs/PHASE1_ISOLATION_REPORT.md`. |
| `TOOLCHAIN/tests/test_rc10_audio_replay.py` | NEEDED | Full legacy selection has 32 active cases; not a Phase 1 selected suite. Retain the registered suite. Non-ledger text reference: `docs/PHASE1_ISOLATION_REPORT.md`. |
| `TOOLCHAIN/tests/test_research_autonomy.py` | NEEDED | Full legacy selection has 15 active cases; not a Phase 1 selected suite. Retain the registered suite. Non-ledger text reference: `docs/PHASE1_ISOLATION_REPORT.md`. |
| `TOOLCHAIN/tests/test_research_bridge.py` | USED | Imported by selected milestone-2 tests; Python exec observed; also in full legacy registry. Non-ledger text reference: `docs/PHASE1_ISOLATION_REPORT.md`. |
| `TOOLCHAIN/tests/test_research_pack_status_v22_3.py` | NEEDED | Full legacy selection has 7 active cases; not a Phase 1 selected suite. Retain the registered suite. Non-ledger text reference: `docs/PHASE1_ISOLATION_REPORT.md`. |
| `TOOLCHAIN/tests/test_research_reuse.py` | NEEDED | Full legacy selection has 9 active cases; not a Phase 1 selected suite. Retain the registered suite. Non-ledger text reference: `docs/PHASE1_ISOLATION_REPORT.md`. |
| `TOOLCHAIN/tests/test_research_stop.py` | NEEDED | Full legacy selection has 7 active cases; not a Phase 1 selected suite. Retain the registered suite. Non-ledger text reference: `docs/PHASE1_ISOLATION_REPORT.md`. |
| `TOOLCHAIN/tests/test_restore_runlog_v30_2_2.py` | NEEDED | Full legacy selection has 21 active cases; not a Phase 1 selected suite. Retain the registered suite. Non-ledger text reference: `docs/PHASE1_ISOLATION_REPORT.md`. |
| `TOOLCHAIN/tests/test_restore_script_v30_2_3.py` | NEEDED | Full legacy selection has 25 active cases; not a Phase 1 selected suite. Retain the registered suite. Non-ledger text reference: `docs/PHASE1_ISOLATION_REPORT.md`. |
| `docs/audit/cleanup-regressions.txt` | USED | Selected documentation test explicitly classifies and requires this file. |
| `tests/fixtures/ep2/.ledger/reviews/d4cc01a285af5e7c57c976fd267a7b836505478ad58cdf44695ee84271b79c18.json` | USED | Individual scratch removal blocked pinned EP2 doctor/rebuild; file restored; see probe log. Non-ledger text reference: `docs/CLEANUP.md`. |
| `tests/fixtures/ep2/FRONT/PORTABLE_BINDINGS.json` | USED | Individual scratch removal blocked pinned EP2 doctor/rebuild; file restored; see probe log. Non-ledger text reference: `docs/CLEANUP.md`. |
| `tests/fixtures/ep2/FRONT/draft-EP2_R2a/OWNER_REVIEW_PACKET.json` | USED | Individual scratch removal blocked pinned EP2 doctor/rebuild; file restored; see probe log. Non-ledger text reference: `docs/CLEANUP.md`. |
| `tests/fixtures/ep2/FRONT/draft-EP2_R2a/RETENTION_REPORT.json` | USED | Individual scratch removal blocked pinned EP2 doctor/rebuild; file restored; see probe log. Non-ledger text reference: `docs/CLEANUP.md`. |
| `tests/fixtures/ep2/FRONT/ledger-9d3e695a9c41a4f5/claims.csv` | USED | Individual scratch removal blocked pinned EP2 doctor/rebuild; file restored; see probe log. Non-ledger text reference: `docs/CLEANUP.md`. |
| `tests/fixtures/ep2/FRONT/ledger-9d3e695a9c41a4f5/claims.json` | USED | Individual scratch removal blocked pinned EP2 doctor/rebuild; file restored; see probe log. Non-ledger text reference: `docs/CLEANUP.md`. |
| `tests/fixtures/ep2/FRONT/research-e8e38ced661516b58c79/EpisodePack.zip` | USED | Individual scratch removal blocked pinned EP2 doctor/rebuild; file restored; see probe log. Non-ledger text reference: `docs/CLEANUP.md`. |
| `tests/fixtures/ep2/FRONT/reviews/7f83183b92488e9d3e1d709bb7f5c40fb031ec455220662dcba230002aa6f493/review.json` | USED | Individual scratch removal blocked pinned EP2 doctor/rebuild; file restored; see probe log. Non-ledger text reference: `docs/CLEANUP.md`. |
| `tests/fixtures/ep2/research/owner/editorial_exception.json` | USED | Individual scratch removal blocked pinned EP2 doctor/rebuild; file restored; see probe log. Non-ledger text reference: `APPROVALS.md`. |
| `tests/fixtures/handoffs/EP2_HANDOFF_PRE_K25.zip` | USED | Selected directing fixture verifies this historical bundle; see `test_directing_inputs.py`. Non-ledger text reference: `HANDOFF_SPEC.md`. |
| `tests/fixtures/ctc_review_axes/annotations.json` | USED | Selected existing-audio ReviewAxes tests read or verify this fixture; see `test_audioflow_existing_audio.py`. Non-ledger text reference: `docs/CLEANUP.md`. |
| `tests/fixtures/ctc_review_axes/retained_notes.json` | USED | Selected existing-audio ReviewAxes tests read or verify this fixture; see `test_audioflow_existing_audio.py`. Non-ledger text reference: `docs/CLEANUP.md`. |
| `tests/fixtures/ctc_review_axes/saved_report.json` | USED | Selected existing-audio ReviewAxes tests read or verify this fixture; see `test_audioflow_existing_audio.py`. Non-ledger text reference: `docs/CLEANUP.md`. |
| `tests/fixtures/kreuger/01_SCRIPT.duration-plan.json` | USED | Individual scratch removal blocked selected Kreuger v1 handoff fixture; file restored; see probe log. Non-ledger text reference: `docs/CLEANUP.md`. |
| `tests/fixtures/kreuger/01_SCRIPT.md` | USED | Individual scratch removal blocked selected Kreuger v1 handoff fixture; file restored; see probe log. Non-ledger text reference: `docs/CLEANUP.md`. |
| `tests/fixtures/kreuger/01_SCRIPT.text-lock.json` | USED | Individual scratch removal blocked selected Kreuger v1 handoff fixture; file restored; see probe log. Non-ledger text reference: `docs/CLEANUP.md`. |
| `tests/fixtures/kreuger/04_REMOTION_EPISODE/out/owner-listening/LISTENING_CHECKPOINTS.json` | USED | Individual scratch removal blocked selected Kreuger v1 handoff fixture; file restored; see probe log. Non-ledger text reference: `docs/CLEANUP.md`. |
| `tests/fixtures/kreuger/04_REMOTION_EPISODE/out/owner-listening/RECORD.json` | USED | Individual scratch removal blocked selected Kreuger v1 handoff fixture; file restored; see probe log. Non-ledger text reference: `docs/CLEANUP.md`. |
| `tests/fixtures/kreuger/04_REMOTION_EPISODE/out/owner-listening/timing_report.imported.json` | USED | Individual scratch removal blocked selected Kreuger v1 handoff fixture; file restored; see probe log. Non-ledger text reference: `docs/CLEANUP.md`. |
| `tests/fixtures/kreuger/04_REMOTION_EPISODE/src/data/timing.json` | USED | Individual scratch removal blocked selected Kreuger v1 handoff fixture; file restored; see probe log. Non-ledger text reference: `docs/CLEANUP.md`. |
| `tests/fixtures/kreuger/04_REMOTION_EPISODE/src/data/words.json` | USED | Individual scratch removal blocked selected Kreuger v1 handoff fixture; file restored; see probe log. Non-ledger text reference: `docs/CLEANUP.md`. |
| `tests/fixtures/kreuger/AUDIO_HANDOFF/NARRATION_EXPORT.json` | USED | Individual scratch removal blocked selected Kreuger v1 handoff fixture; file restored; see probe log. Non-ledger text reference: `docs/CLEANUP.md`. |
| `tests/fixtures/kreuger/AUDIO_HANDOFF/NARRATION_SCRIPT.txt` | USED | Individual scratch removal blocked selected Kreuger v1 handoff fixture; file restored; see probe log. Non-ledger text reference: `docs/CLEANUP.md`. |
| `tests/fixtures/kreuger/AUDIO_HANDOFF/spans.json` | USED | Individual scratch removal blocked selected Kreuger v1 handoff fixture; file restored; see probe log. Non-ledger text reference: `docs/CLEANUP.md`. |
| `tests/fixtures/kreuger/Episode_Claim_Ledger_KREUGER_R3.csv` | USED | Individual scratch removal blocked selected Kreuger v1 handoff fixture; file restored; see probe log. Non-ledger text reference: `docs/CLEANUP.md`. |
| `tests/fixtures/kreuger/PROJECT.json` | USED | Individual scratch removal blocked selected Kreuger v1 handoff fixture; file restored; see probe log. Non-ledger text reference: `docs/CLEANUP.md`. |
| `tests/fixtures/kreuger/STATE.json` | USED | Individual scratch removal blocked selected Kreuger v1 handoff fixture; file restored; see probe log. Non-ledger text reference: `docs/CLEANUP.md`. |
| `tests/fixtures/kreuger/audio/AUDIO_INTAKE_RECEIPT.json` | USED | Individual scratch removal blocked selected Kreuger v1 handoff fixture; file restored; see probe log. Non-ledger text reference: `docs/CLEANUP.md`. |
| `tests/fixtures/kreuger/audio/owner/narration_master.wav` | USED | Individual scratch removal blocked selected Kreuger v1 handoff fixture; file restored; see probe log. Non-ledger text reference: `docs/CLEANUP.md`. |
| `tests/fixtures/kreuger/audio/owner/timing.json` | USED | Individual scratch removal blocked selected Kreuger v1 handoff fixture; file restored; see probe log. Non-ledger text reference: `docs/CLEANUP.md`. |
| `tests/fixtures/kreuger/reviews/CHECKPOINT_B_OWNER_HUMAN_R3.json` | USED | Individual scratch removal blocked selected Kreuger v1 handoff fixture; file restored; see probe log. Non-ledger text reference: `docs/CLEANUP.md`. |
| `docs/TEST_RUN.txt` | USED | Selected documentation test explicitly classifies and requires this file. |
| `CHANNEL_CONCEPT_EN.txt` | USED | Selected documentation test explicitly classifies and requires this file; also runtime-pinned. Non-ledger text reference: `AGENTS.md`. |
| `TOOLCHAIN/RULES/channel-concept-en.txt` | NEEDED | Runtime pin group common and package/source inventory retain this path; not proof that the silver route consumed it. |

## Historical four-file proposal — superseded by the current decision above

These four were already classified SAFE relative to checked routes, and the new combined scratch proof passed. They are not selected by the current acceptance or full legacy test registry, runtime pins or source inventory. Historical `docs/STUDIO_TEST_DEPENDENCIES.md` names them as restored untraced tests; this reference is historical, not a direct Markdown link. Deletion would remove **45 manually discoverable test methods**, and unknown external callers or future manual test discovery could still depend on them. Preserve them unless the owner accepts that trade-off.

| File | Test methods | SHA-256 |
| --- | ---: | --- |
| `TOOLCHAIN/tests/test_front_ku1.py` | 19 | `3a26494c25ef76d355ac1c3937cf6905a95bce45f81cb4f2229cf17f3b0804e7` |
| `TOOLCHAIN/tests/test_front_ku2.py` | 16 | `f2daed7c4b0e4cd26f13c25e6712c00794676f8ffaf6371216c692460067be95` |
| `TOOLCHAIN/tests/test_front_ku2_simple.py` | 5 | `c011f1fb7c5cae10d1948cfe9cfa5854955970687d8683419bcfa0f2b10f66a0` |
| `TOOLCHAIN/tests/test_ku3_research_policy.py` | 5 | `92b7daa5c51c1bb33d2a633d105306cea7579a00d75f00b6851aa7c148974f94` |

The prior four-file approval sentence is superseded. The passing K-U1 suite is retained; only the three files identified in the current decision above remain proposed.
