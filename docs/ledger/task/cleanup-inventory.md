# Cleanup inventory

## Resume here

Inventory only. No deletion is authorized outside an isolated scratch copy. Discovery found four historically untraced test files with no in-scope named references; they are provisional candidates, not SAFE until the isolated removal and unchanged-count proof pass. Other legacy guidance is pinned; registered tests and historical evidence cannot be presumed unused. Complete per-file inventory and scratch proof, compare against main `5a4e9377baedc60c9814dfa2a033088aaec0e3f0`, and resolve the PROJECT.md versus ledger-only scope question before merge. Stop for owner approval before any real deletion.

## Setup

- Sandbox restored an older checkout at `2778f94`; fetched and fast-forwarded clean main to `5a4e937`. Previous comment-collection merge is present. Bootstrap initially failed because restored ignored dependency symlinks and activation referred to the former sandbox mount. Preserved those three old items outside the checkout, restored the bootstrap-managed links and activation for the current canonical workspace, and bootstrap passed. No token contents were displayed.


## Discovery in progress

- Stage 6 did not establish any deletion candidates. Its `docs/audit/cleanup-regressions.txt` example is now explicitly required by `TOOLCHAIN/tests/test_rules_docs.py` (classification and missing-file check), as well as historical evidence; absence of an old literal reference is stale. `docs/TEST_RUN.txt` is also classified and is referenced by historical test documentation.
- `docs/CLEANUP.md` lists 222 previously removed paths; at main `5a4e937` none of those exact paths is tracked. It separately documents 56 retained relocations, all still tracked, including 33 under the EP2 fixture. A `copytree` open alone does not prove semantic use. Do not classify earlier already-removed paths as removable today or equate a history label with disuse.
- Reachable history contains 27 commits marking legacy guidance. Each current corresponding file is present and listed by the runtime pins and `modules.json`; several also occur in role-byte locks. All 27 current file hashes differ from their listed runtime pin; see the discrepancy below. Twenty earlier quarantined/mixed suites remain; current boundary records are being checked, not treated as removable merely because historically quarantined.
- The four tests named as originally untraced in `docs/STUDIO_TEST_DEPENDENCIES.md:53` are currently tracked and not selected by either current acceptance or legacy registry. Literal full paths, module names, basenames and SHA-256s were scanned across tracked text including source, tests, all three pin lists, contracts and runbook; only the historical documentation names these test files. Generic direct invocation or external discovery and the value of their regression coverage remain limitations. Scratch removal and the requested tests are still pending; none has been removed from a shared branch.
- Scope conflict raised to the owner: C42 requires a new backlog item in `PROJECT.md`, while the request says to merge a ledger-only change. Continue safe, non-destructive discovery while awaiting the choice; do not silently change the roadmap or merge.


## Per-file inventory (provisional until scratch proof)

Scope is the current tracked checkout at main `5a4e937`, not every historical object or ignored cache. `NEEDED-BY-EP2` below means the current offline rebuild itself binds the input or compares the archive, not merely that a `copytree` opened it. `UNSURE` means not established removable; pinned, selected-test, retained fixture and historical evidence are deliberately not equated with EP2 dependence. Four unselected regression-test candidates remain UNSURE pending the combined scratch proof. The table is not authority to delete.

| Path | Classification | Current evidence and reason |
| --- | --- | --- |
| `TOOLCHAIN/RULES/audio-workflow.md` | UNSURE | Legacy-labelled guidance, but listed in `audio` and listed in `SYSTEM/modules.json`; current bytes do not match the recorded hash. |
| `TOOLCHAIN/RULES/brand.md` | UNSURE | Legacy-labelled guidance, but listed in `common` and listed in `SYSTEM/modules.json`; current bytes do not match the recorded hash. |
| `TOOLCHAIN/RULES/delivery.md` | UNSURE | Legacy-labelled guidance, but listed in `common` and listed in `SYSTEM/modules.json`; current bytes do not match the recorded hash. |
| `TOOLCHAIN/RULES/identity.md` | UNSURE | Legacy-labelled guidance, but listed in `common` and listed in `SYSTEM/modules.json`; current bytes do not match the recorded hash. |
| `TOOLCHAIN/RULES/motion-routing.md` | UNSURE | Legacy-labelled guidance, but listed in `common` and listed in `SYSTEM/modules.json`; current bytes do not match the recorded hash. |
| `TOOLCHAIN/RULES/policies.md` | UNSURE | Legacy-labelled guidance, but listed in `common` and listed in `SYSTEM/modules.json`; current bytes do not match the recorded hash. |
| `TOOLCHAIN/RULES/production-readiness.md` | UNSURE | Legacy-labelled guidance, but listed in `common` and listed in `SYSTEM/modules.json`; current bytes do not match the recorded hash. |
| `TOOLCHAIN/RULES/production.md` | UNSURE | Legacy-labelled guidance, but listed in `common` and listed in `SYSTEM/modules.json`; current bytes do not match the recorded hash. |
| `TOOLCHAIN/RULES/reference/production/CHANNEL_PROFILE.md` | UNSURE | Legacy-labelled guidance, but listed in `render` and listed in `SYSTEM/modules.json`; current bytes do not match the recorded hash; role-byte lock also references it. |
| `TOOLCHAIN/RULES/reference/production/VISUAL_SIGNATURE.md` | UNSURE | Legacy-labelled guidance, but listed in `render` and listed in `SYSTEM/modules.json`; current bytes do not match the recorded hash; role-byte lock also references it. |
| `TOOLCHAIN/RULES/reference/research/CHANNEL_PROFILE.md` | UNSURE | Legacy-labelled guidance, but listed in `research` and listed in `SYSTEM/modules.json`; current bytes do not match the recorded hash; role-byte lock also references it. |
| `TOOLCHAIN/RULES/reference/research/Deep_Research.md` | UNSURE | Legacy-labelled guidance, but listed in `research` and listed in `SYSTEM/modules.json`; current bytes do not match the recorded hash; role-byte lock also references it. |
| `TOOLCHAIN/RULES/reference/research/QUERY_ARCHITECT_PROMPT.md` | UNSURE | Legacy-labelled guidance, but listed in `research` and listed in `SYSTEM/modules.json`; current bytes do not match the recorded hash; role-byte lock also references it. |
| `TOOLCHAIN/RULES/reference/research/TOOLS/Universal_System-v1.3.2/YouTube-Gap-Deep-Research-v1.1.3.md` | UNSURE | Legacy-labelled guidance, but listed in `research` and listed in `SYSTEM/modules.json`; current bytes do not match the recorded hash; role-byte lock also references it. |
| `TOOLCHAIN/RULES/reference/research/VISUAL_SIGNATURE.md` | UNSURE | Legacy-labelled guidance, but listed in `research` and listed in `SYSTEM/modules.json`; current bytes do not match the recorded hash; role-byte lock also references it. |
| `TOOLCHAIN/RULES/reference/shared/skills/CHANNEL_CONSTRAINTS.md` | UNSURE | Legacy-labelled guidance, but listed in `common` and listed in `SYSTEM/modules.json`; current bytes do not match the recorded hash; role-byte lock also references it. |
| `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion-kit/README.md` | UNSURE | Legacy-labelled guidance, but listed in `common` and listed in `SYSTEM/modules.json`; current bytes do not match the recorded hash. |
| `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/icon-roles.md` | UNSURE | Legacy-labelled guidance, but listed in `common` and listed in `SYSTEM/modules.json`; current bytes do not match the recorded hash; role-byte lock also references it. |
| `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/runtime.md` | UNSURE | Legacy-labelled guidance, but listed in `common` and listed in `SYSTEM/modules.json`; current bytes do not match the recorded hash. |
| `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/semantic-asset-provider.md` | UNSURE | Legacy-labelled guidance, but listed in `common` and listed in `SYSTEM/modules.json`; current bytes do not match the recorded hash; role-byte lock also references it. |
| `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/tool-adoption-contract.md` | UNSURE | Legacy-labelled guidance, but listed in `common` and listed in `SYSTEM/modules.json`; current bytes do not match the recorded hash; role-byte lock also references it. |
| `TOOLCHAIN/RULES/reference/shared/skills/typography-kit/README.md` | UNSURE | Legacy-labelled guidance, but listed in `common` and listed in `SYSTEM/modules.json`; current bytes do not match the recorded hash. |
| `TOOLCHAIN/RULES/review/final-qa.md` | UNSURE | Legacy-labelled guidance, but listed in `common` and listed in `SYSTEM/modules.json`; current bytes do not match the recorded hash. |
| `TOOLCHAIN/RULES/scene-templates.md` | UNSURE | Legacy-labelled guidance, but listed in `scenes` and listed in `SYSTEM/modules.json`; current bytes do not match the recorded hash. |
| `TOOLCHAIN/RULES/style-brief.md` | UNSURE | Legacy-labelled guidance, but listed in `common` and listed in `SYSTEM/modules.json`; current bytes do not match the recorded hash. |
| `TOOLCHAIN/RULES/svg-layout.md` | UNSURE | Legacy-labelled guidance, but listed in `common` and listed in `SYSTEM/modules.json`; current bytes do not match the recorded hash. |
| `TOOLCHAIN/RULES/typography.md` | UNSURE | Legacy-labelled guidance, but listed in `common` and listed in `SYSTEM/modules.json`; current bytes do not match the recorded hash. |
| `TOOLCHAIN/tests/test_adaptive_duration_v17.py` | UNSURE | Historical legacy/mixed suite, but current full legacy registry selects 36 active cases. |
| `TOOLCHAIN/tests/test_audioflow.py` | UNSURE | Historical legacy/mixed suite, but current full legacy registry selects 86 active cases. |
| `TOOLCHAIN/tests/test_audioflow_candidate.py` | UNSURE | Historical legacy/mixed suite, but current full legacy registry selects 97 active cases. |
| `TOOLCHAIN/tests/test_bounded_execution.py` | UNSURE | Historical legacy/mixed suite, but current full legacy registry selects 13 active cases. |
| `TOOLCHAIN/tests/test_current_consent_v22.py` | UNSURE | Historical legacy/mixed suite, but current full legacy registry selects 26 active cases. |
| `TOOLCHAIN/tests/test_discovery_remediation.py` | UNSURE | Historical legacy/mixed suite, but current full legacy registry selects 35 active cases. |
| `TOOLCHAIN/tests/test_front_ku1.py` | UNSURE | Historically untraced and not in current acceptance/legacy selections; no other named reference found. Scratch proof pending. |
| `TOOLCHAIN/tests/test_front_ku2.py` | UNSURE | Historically untraced and not in current acceptance/legacy selections; no other named reference found. Scratch proof pending. |
| `TOOLCHAIN/tests/test_front_ku2_simple.py` | UNSURE | Historically untraced and not in current acceptance/legacy selections; no other named reference found. Scratch proof pending. |
| `TOOLCHAIN/tests/test_hygiene_v30_2.py` | UNSURE | Historical legacy/mixed suite, but current full legacy registry selects 8 active cases. |
| `TOOLCHAIN/tests/test_importer_safety_local3.py` | UNSURE | Historical legacy/mixed suite, but current full legacy registry selects 7 active cases. |
| `TOOLCHAIN/tests/test_ku3_research_policy.py` | UNSURE | Historically untraced and not in current acceptance/legacy selections; no other named reference found. Scratch proof pending. |
| `TOOLCHAIN/tests/test_listen_headerless_lr01.py` | UNSURE | Historical legacy/mixed suite, but current full legacy registry selects 23 active cases. |
| `TOOLCHAIN/tests/test_offline_authoring.py` | UNSURE | Historical legacy/mixed suite, but current full legacy registry selects 80 active cases. |
| `TOOLCHAIN/tests/test_owner_audio_v30_2.py` | UNSURE | Historical legacy/mixed suite, but current full legacy registry selects 23 active cases. |
| `TOOLCHAIN/tests/test_owner_subtitle_stop_v16.py` | UNSURE | Historical legacy/mixed suite, but current full legacy registry selects 37 active cases. |
| `TOOLCHAIN/tests/test_rc10_audio_replay.py` | UNSURE | Historical legacy/mixed suite, but current full legacy registry selects 32 active cases. |
| `TOOLCHAIN/tests/test_research_autonomy.py` | UNSURE | Historical legacy/mixed suite, but current full legacy registry selects 15 active cases. |
| `TOOLCHAIN/tests/test_research_bridge.py` | UNSURE | Historical legacy/mixed suite, but current full legacy registry selects 98 active cases. |
| `TOOLCHAIN/tests/test_research_pack_status_v22_3.py` | UNSURE | Historical legacy/mixed suite, but current full legacy registry selects 7 active cases. |
| `TOOLCHAIN/tests/test_research_reuse.py` | UNSURE | Historical legacy/mixed suite, but current full legacy registry selects 9 active cases. |
| `TOOLCHAIN/tests/test_research_stop.py` | UNSURE | Historical legacy/mixed suite, but current full legacy registry selects 7 active cases. |
| `TOOLCHAIN/tests/test_restore_runlog_v30_2_2.py` | UNSURE | Historical legacy/mixed suite, but current full legacy registry selects 21 active cases. |
| `TOOLCHAIN/tests/test_restore_script_v30_2_3.py` | UNSURE | Historical legacy/mixed suite, but current full legacy registry selects 25 active cases. |
| `docs/audit/cleanup-regressions.txt` | UNSURE | Historical test output, explicitly required by `test_rules_docs.py` classification. |
| `tests/fixtures/ep2/.ledger/reviews/d4cc01a285af5e7c57c976fd267a7b836505478ad58cdf44695ee84271b79c18.json` | UNSURE | Preserved EP2 fixture; current rebuild reads copied project, but this path is not directly listed in the output manifest. |
| `tests/fixtures/ep2/04_REMOTION_EPISODE/out/owner-listening/LISTENING_CHECKPOINTS.json` | NEEDED-BY-EP2 | Current rebuilt handoff manifest binds `04_REMOTION_EPISODE/out/owner-listening/LISTENING_CHECKPOINTS.json` as an input. |
| `tests/fixtures/ep2/04_REMOTION_EPISODE/out/owner-listening/RECORD.json` | NEEDED-BY-EP2 | Current rebuilt handoff manifest binds `04_REMOTION_EPISODE/out/owner-listening/RECORD.json` as an input. |
| `tests/fixtures/ep2/04_REMOTION_EPISODE/out/owner-listening/timing_report.imported.json` | NEEDED-BY-EP2 | Current rebuilt handoff manifest binds `04_REMOTION_EPISODE/out/owner-listening/timing_report.imported.json` as an input. |
| `tests/fixtures/ep2/04_REMOTION_EPISODE/src/data/timing.json` | NEEDED-BY-EP2 | Current rebuilt handoff manifest binds `04_REMOTION_EPISODE/src/data/timing.json` as an input. |
| `tests/fixtures/ep2/04_REMOTION_EPISODE/src/data/words.json` | NEEDED-BY-EP2 | Current rebuilt handoff manifest binds `04_REMOTION_EPISODE/src/data/words.json` as an input. |
| `tests/fixtures/ep2/AUDIO_HANDOFF/NARRATION_EXPORT.json` | NEEDED-BY-EP2 | Current rebuilt handoff manifest binds `AUDIO_HANDOFF/NARRATION_EXPORT.json` as an input. |
| `tests/fixtures/ep2/AUDIO_HANDOFF/NARRATION_SCRIPT.txt` | NEEDED-BY-EP2 | Current rebuilt handoff manifest binds `AUDIO_HANDOFF/NARRATION_SCRIPT.txt` as an input. |
| `tests/fixtures/ep2/AUDIO_HANDOFF/NARRATION_SHOTS.json` | NEEDED-BY-EP2 | Current rebuilt handoff manifest binds `AUDIO_HANDOFF/NARRATION_SHOTS.json` as an input. |
| `tests/fixtures/ep2/AUDIO_HANDOFF/spans.json` | NEEDED-BY-EP2 | Current rebuilt handoff manifest binds `AUDIO_HANDOFF/spans.json` as an input. |
| `tests/fixtures/ep2/DIRECTING_INPUTS.json` | NEEDED-BY-EP2 | Current rebuilt handoff manifest binds `DIRECTING_INPUTS.json` as an input. |
| `tests/fixtures/ep2/DRAFT_SCRIPT_v2.md` | NEEDED-BY-EP2 | Current rebuilt handoff manifest binds `DRAFT_SCRIPT_v2.md` as an input. |
| `tests/fixtures/ep2/FRONT/PORTABLE_BINDINGS.json` | UNSURE | Preserved EP2 fixture; current rebuild reads copied project, but this path is not directly listed in the output manifest. |
| `tests/fixtures/ep2/FRONT/draft-EP2_R2a/OWNER_REVIEW_PACKET.json` | UNSURE | Preserved EP2 fixture; current rebuild reads copied project, but this path is not directly listed in the output manifest. |
| `tests/fixtures/ep2/FRONT/draft-EP2_R2a/RETENTION_REPORT.json` | UNSURE | Preserved EP2 fixture; current rebuild reads copied project, but this path is not directly listed in the output manifest. |
| `tests/fixtures/ep2/FRONT/draft-EP2_R2a/script.audit.json` | NEEDED-BY-EP2 | Current rebuilt handoff manifest binds `FRONT/draft-EP2_R2a/script.audit.json` as an input. |
| `tests/fixtures/ep2/FRONT/draft-EP2_R2a/script.duration-plan.json` | NEEDED-BY-EP2 | Current rebuilt handoff manifest binds `FRONT/draft-EP2_R2a/script.duration-plan.json` as an input. |
| `tests/fixtures/ep2/FRONT/draft-EP2_R2a/script.md` | NEEDED-BY-EP2 | Current rebuilt handoff manifest binds `FRONT/draft-EP2_R2a/script.md` as an input. |
| `tests/fixtures/ep2/FRONT/draft-EP2_R2a/script.text-lock.json` | NEEDED-BY-EP2 | Current rebuilt handoff manifest binds `FRONT/draft-EP2_R2a/script.text-lock.json` as an input. |
| `tests/fixtures/ep2/FRONT/draft-EP2_R2a/spec.json` | NEEDED-BY-EP2 | Current rebuilt handoff manifest binds `FRONT/draft-EP2_R2a/spec.json` as an input. |
| `tests/fixtures/ep2/FRONT/handoff-ledger-72fcb523e38fd62a78c0e6a8fd29326a6ac1f75a580b4898b26743f1d65d1bb0/claims.csv` | NEEDED-BY-EP2 | Current rebuilt handoff manifest binds `FRONT/handoff-ledger-72fcb523e38fd62a78c0e6a8fd29326a6ac1f75a580b4898b26743f1d65d1bb0/claims.csv` as an input. |
| `tests/fixtures/ep2/FRONT/ledger-9d3e695a9c41a4f5/claims.csv` | UNSURE | Preserved EP2 fixture; current rebuild reads copied project, but this path is not directly listed in the output manifest. |
| `tests/fixtures/ep2/FRONT/ledger-9d3e695a9c41a4f5/claims.json` | UNSURE | Preserved EP2 fixture; current rebuild reads copied project, but this path is not directly listed in the output manifest. |
| `tests/fixtures/ep2/FRONT/research-e8e38ced661516b58c79/EpisodePack.zip` | UNSURE | Preserved EP2 fixture; current rebuild reads copied project, but this path is not directly listed in the output manifest. |
| `tests/fixtures/ep2/FRONT/reviews/7f83183b92488e9d3e1d709bb7f5c40fb031ec455220662dcba230002aa6f493/review.json` | UNSURE | Preserved EP2 fixture; current rebuild reads copied project, but this path is not directly listed in the output manifest. |
| `tests/fixtures/ep2/K25_OWNER_REQUEST.txt` | NEEDED-BY-EP2 | Current rebuilt handoff manifest binds `K25_OWNER_REQUEST.txt` as an input. |
| `tests/fixtures/ep2/PLATE_CATALOG.txt` | NEEDED-BY-EP2 | Current rebuilt handoff manifest binds `PLATE_CATALOG.txt` as an input. |
| `tests/fixtures/ep2/PROJECT.json` | NEEDED-BY-EP2 | Current rebuilt handoff manifest binds `PROJECT.json` as an input. |
| `tests/fixtures/ep2/STATE.json` | NEEDED-BY-EP2 | Current rebuilt handoff manifest binds `STATE.json` as an input. |
| `tests/fixtures/ep2/audio/AUDIO_INTAKE_RECEIPT.json` | NEEDED-BY-EP2 | Current rebuilt handoff manifest binds `audio/AUDIO_INTAKE_RECEIPT.json` as an input. |
| `tests/fixtures/ep2/audio/owner/narration_master.wav` | NEEDED-BY-EP2 | Current rebuilt handoff manifest binds `audio/owner/narration_master.wav` as an input. |
| `tests/fixtures/ep2/audio/owner/timing.json` | NEEDED-BY-EP2 | Current rebuilt handoff manifest binds `audio/owner/timing.json` as an input. |
| `tests/fixtures/ep2/research/owner/editorial_exception.json` | UNSURE | Preserved EP2 fixture; current rebuild reads copied project, but this path is not directly listed in the output manifest. |
| `tests/fixtures/handoffs/EP2_HANDOFF_PRE_K25.zip` | UNSURE | Preserved historical handoff regression archive; see `tests/fixtures/README.md`. |
| `tests/fixtures/ctc_review_axes/annotations.json` | UNSURE | Preserved review-axis test fixture; see `tests/fixtures/README.md`. |
| `tests/fixtures/ctc_review_axes/retained_notes.json` | UNSURE | Preserved review-axis test fixture; see `tests/fixtures/README.md`. |
| `tests/fixtures/ctc_review_axes/saved_report.json` | UNSURE | Preserved review-axis test fixture; see `tests/fixtures/README.md`. |
| `tests/fixtures/handoffs/EP2_HANDOFF_K25.zip` | NEEDED-BY-EP2 | Current `acceptance_rebuild.py` compares rebuilt EP2 against this original archive. |
| `tests/fixtures/kreuger/01_SCRIPT.duration-plan.json` | UNSURE | Preserved Kreuger fixture; `fixture_support.py` copies that project for current tests. |
| `tests/fixtures/kreuger/01_SCRIPT.md` | UNSURE | Preserved Kreuger fixture; `fixture_support.py` copies that project for current tests. |
| `tests/fixtures/kreuger/01_SCRIPT.text-lock.json` | UNSURE | Preserved Kreuger fixture; `fixture_support.py` copies that project for current tests. |
| `tests/fixtures/kreuger/04_REMOTION_EPISODE/out/owner-listening/LISTENING_CHECKPOINTS.json` | UNSURE | Preserved Kreuger fixture; `fixture_support.py` copies that project for current tests. |
| `tests/fixtures/kreuger/04_REMOTION_EPISODE/out/owner-listening/RECORD.json` | UNSURE | Preserved Kreuger fixture; `fixture_support.py` copies that project for current tests. |
| `tests/fixtures/kreuger/04_REMOTION_EPISODE/out/owner-listening/timing_report.imported.json` | UNSURE | Preserved Kreuger fixture; `fixture_support.py` copies that project for current tests. |
| `tests/fixtures/kreuger/04_REMOTION_EPISODE/src/data/timing.json` | UNSURE | Preserved Kreuger fixture; `fixture_support.py` copies that project for current tests. |
| `tests/fixtures/kreuger/04_REMOTION_EPISODE/src/data/words.json` | UNSURE | Preserved Kreuger fixture; `fixture_support.py` copies that project for current tests. |
| `tests/fixtures/kreuger/AUDIO_HANDOFF/NARRATION_EXPORT.json` | UNSURE | Preserved Kreuger fixture; `fixture_support.py` copies that project for current tests. |
| `tests/fixtures/kreuger/AUDIO_HANDOFF/NARRATION_SCRIPT.txt` | UNSURE | Preserved Kreuger fixture; `fixture_support.py` copies that project for current tests. |
| `tests/fixtures/kreuger/AUDIO_HANDOFF/spans.json` | UNSURE | Preserved Kreuger fixture; `fixture_support.py` copies that project for current tests. |
| `tests/fixtures/kreuger/Episode_Claim_Ledger_KREUGER_R3.csv` | UNSURE | Preserved Kreuger fixture; `fixture_support.py` copies that project for current tests. |
| `tests/fixtures/kreuger/PROJECT.json` | UNSURE | Preserved Kreuger fixture; `fixture_support.py` copies that project for current tests. |
| `tests/fixtures/kreuger/STATE.json` | UNSURE | Preserved Kreuger fixture; `fixture_support.py` copies that project for current tests. |
| `tests/fixtures/kreuger/audio/AUDIO_INTAKE_RECEIPT.json` | UNSURE | Preserved Kreuger fixture; `fixture_support.py` copies that project for current tests. |
| `tests/fixtures/kreuger/audio/owner/narration_master.wav` | UNSURE | Preserved Kreuger fixture; `fixture_support.py` copies that project for current tests. |
| `tests/fixtures/kreuger/audio/owner/timing.json` | UNSURE | Preserved Kreuger fixture; `fixture_support.py` copies that project for current tests. |
| `tests/fixtures/kreuger/reviews/CHECKPOINT_B_OWNER_HUMAN_R3.json` | UNSURE | Preserved Kreuger fixture; `fixture_support.py` copies that project for current tests. |
| `docs/TEST_RUN.txt` | UNSURE | Explicitly required by documentation classification and referenced by legacy test evidence. |
| `CHANNEL_CONCEPT_EN.txt` | UNSURE | Protected package member and runtime-pinned; documentation test classifies it. |
| `TOOLCHAIN/RULES/channel-concept-en.txt` | UNSURE | Historical concept copy; runtime-pinned and included in module inventory. |

The 222 previously deleted exact paths are listed individually in `docs/CLEANUP.md` (Removed paths) and none is tracked at this main; they are not current candidates. K-U3's `ARCHIVE/`, `VERIFY_PACKAGE.py` and `VERIFY_M2_CHECKPOINT.py` paths are not in the current tracked tree; the historical note alone does not establish any present deletion. Reachable-history search used `git log --all -G` for unused, obsolete, unreferenced, deletion-candidate and removable variants plus history subjects, and current tracked-text path, basename and SHA-256 search. Search cannot establish absent dynamic, external or human consumers.

The rebuilt EP2 manifest directly lists 25 input paths; one is the disposable narration alias materialized from the canonical master. The 24 relocated source paths in that manifest are marked NEEDED-BY-EP2; the original K25 archive is independently read by `acceptance_rebuild.py` for comparison. A separate Python audit-hook read observation after `copy_project` reported all 33 relocated EP2 paths opened, but an open or whole-tree copy alone is not proof that every byte affects output, so the remaining nine are conservatively UNSURE. The single test-output gap in the prior Stage 6 search is no longer unreferenced: `test_rules_docs.py` requires it.


## Pin discrepancy discovered, not changed

All 27 guidance files in the legacy-marking commits have current SHA-256/size different from the corresponding `RUNTIME_INPUT_PINS.json` entry. For each, the stored `modules.json` release hash agrees with that stored runtime hash, not with current bytes. For 22, the stored hash equals the exact bytes immediately before its legacy-marking commit; for the other five this immediate-preimage comparison does not explain the mismatch. This does not establish that the mismatch caused a particular legacy failure, nor that these files are safe to remove. The current acceptance uses the separately verified Phase 1 research recipe, not a blanket validation of these historical inputs. No file, pin or gate was altered to address the discrepancy; it needs a separately scoped investigation preserving EP2.
