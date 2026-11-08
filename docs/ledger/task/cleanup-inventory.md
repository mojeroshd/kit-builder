# Cleanup inventory

## Resume here

The owner accepted this inventory as final for now and directed that nothing be deleted. Revisit after the first real episode, when actual usage is known; any real deletion needs a separate owner decision. Stage 6 remains closed. The inventory and scratch proof against main `5a4e9377baedc60c9814dfa2a033088aaec0e3f0` found four SAFE under the stated checked-route definition, 25 NEEDED-BY-EP2 and 82 UNSURE. The four are unregistered regression-test files and deleting them would discard 45 manually discoverable test methods. The separate backlog item records 27 historical guide hash mismatches without changing locks. Post-roadmap verification passed; merge under C40. After merge, revisit only after the first real episode; real deletion still requires a separate owner decision.

## Setup

- Sandbox restored an older checkout at `2778f94`; fetched and fast-forwarded clean main to `5a4e937`. Previous comment-collection merge is present. Bootstrap initially failed because restored ignored dependency symlinks and activation referred to the former sandbox mount. Preserved those three old items outside the checkout, restored the bootstrap-managed links and activation for the current canonical workspace, and bootstrap passed. No token contents were displayed.


## Discovery (historical observations)

- Stage 6 did not establish any deletion candidates. Its `docs/audit/cleanup-regressions.txt` example is now explicitly required by `TOOLCHAIN/tests/test_rules_docs.py` (classification and missing-file check), as well as historical evidence; absence of an old literal reference is stale. `docs/TEST_RUN.txt` is also classified and is referenced by historical test documentation.
- `docs/CLEANUP.md` lists 222 previously removed paths; at main `5a4e937` none of those exact paths is tracked. It separately documents 56 retained relocations, all still tracked, including 33 under the EP2 fixture. A `copytree` open alone does not prove semantic use. Do not classify earlier already-removed paths as removable today or equate a history label with disuse.
- Reachable history contains 27 commits marking legacy guidance. Each current corresponding file is present and listed by the runtime pins and `modules.json`; several also occur in role-byte locks. All 27 current file hashes differ from their listed runtime pin; see the discrepancy below. Twenty earlier quarantined/mixed suites remain; current boundary records are being checked, not treated as removable merely because historically quarantined.
- The four tests named as originally untraced in `docs/STUDIO_TEST_DEPENDENCIES.md:53` are currently tracked and not selected by either current acceptance or legacy registry. Literal full paths, module names, basenames and SHA-256s were scanned across tracked text including source, tests, all three pin lists, contracts and runbook; only the historical documentation names these test files. Generic direct invocation or external discovery and the value of their regression coverage remain limitations. Scratch removal and the requested tests are still pending; none has been removed from a shared branch.
- Scope conflict raised to the owner: C42 requires a new backlog item in `PROJECT.md`, while the request says to merge a ledger-only change. Continue safe, non-destructive discovery while awaiting the choice; do not silently change the roadmap or merge.


## Per-file inventory (fixture-only proof)

Scope is the current tracked checkout at main `5a4e937`, not every historical object or ignored cache. `NEEDED-BY-EP2` below means the current offline rebuild itself binds the input or compares the archive, not merely that a `copytree` opened it. `UNSURE` means not established removable; pinned, selected-test, retained fixture and historical evidence are deliberately not equated with EP2 dependence. The four SAFE regression-test files are safe only relative to the stated, verified routes and tests, not guaranteed unused by external/manual test discovery; their lost coverage is disclosed below. The table is not authority to delete.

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
| `TOOLCHAIN/tests/test_front_ku1.py` | SAFE | Historically untraced and absent from current acceptance/legacy selections; no in-scope named reference found; combined scratch proof below passed. Manual test coverage would be lost. |
| `TOOLCHAIN/tests/test_front_ku2.py` | SAFE | Historically untraced and absent from current acceptance/legacy selections; no in-scope named reference found; combined scratch proof below passed. Manual test coverage would be lost. |
| `TOOLCHAIN/tests/test_front_ku2_simple.py` | SAFE | Historically untraced and absent from current acceptance/legacy selections; no in-scope named reference found; combined scratch proof below passed. Manual test coverage would be lost. |
| `TOOLCHAIN/tests/test_hygiene_v30_2.py` | UNSURE | Historical legacy/mixed suite, but current full legacy registry selects 8 active cases. |
| `TOOLCHAIN/tests/test_importer_safety_local3.py` | UNSURE | Historical legacy/mixed suite, but current full legacy registry selects 7 active cases. |
| `TOOLCHAIN/tests/test_ku3_research_policy.py` | SAFE | Historically untraced and absent from current acceptance/legacy selections; no in-scope named reference found; combined scratch proof below passed. Manual test coverage would be lost. |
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


## Scratch proof and owner decision boundary

Two independent local clones were checked out at exactly `5a4e9377baedc60c9814dfa2a033088aaec0e3f0`. In the scratch clone only, removed exactly the four SAFE test files together; the baseline clone remained unchanged. Both used the same locked external dependencies, isolated channel/checkpoint paths and the existing network-blocking test runner. No code, test registry, gate, pin, contract or EP2 source/output on a shared branch was changed.

- Documentation: 7 tests / OK in both. Acceptance: 673 tests, 0 failures, 0 errors, 0 skipped, 26/26 suites in each; suite-by-suite counts and outcome summaries are identical.
- Pinned offline EP2 rebuild: PASS in both, SHA-256 `05b3d4266481a1e1ee9cdd79476f34033e067dd630caf672c441ea238d4e40a4`, 19,633,404 bytes; historical comparison PASS, 34 identical entries, one pre-existing export gap. A separate baseline rebuild produced the same result and was inspected for actual manifest inputs.
- Legacy: 1,303 tests, 2 failures, 89 errors, 0 skips, 26/46 suites pass in each. L183 full suite-qualified identifiers: 91 vs 91, 0 new and 0 removed; per-suite counts and outcomes identical. Legacy is not passing.
- These four files total 16,921 bytes and contain 45 statically counted `test_` methods: `test_front_ku1.py` 19; `test_front_ku2.py` 16; `test_front_ku2_simple.py` 5; `test_ku3_research_policy.py` 5. They can still be invoked directly or found by a general test-discovery command. Their absence from the checked suites does not prove they have no value to a human, external tool or unrecorded workflow.
- SHA-256 of the four current files, in the same order: `3a26494c25ef76d355ac1c3937cf6905a95bce45f81cb4f2229cf17f3b0804e7`, `f2daed7c4b0e4cd26f13c25e6712c00794676f8ffaf6371216c692460067be95`, `c011f1fb7c5cae10d1948cfe9cfa5854955970687d8683419bcfa0f2b10f66a0`, `92b7daa5c51c1bb33d2a633d105306cea7579a00d75f00b6851aa7c148974f94`. Deletion was tested together, not one by one; unchanged result is joint evidence, not proof of every individual path's usefulness or absence of unobserved consumers.
- A future deletion needs a separate owner decision explicitly considering the lost regression coverage; this task authorizes no deletion on main or shared branches. No provider requests, transcript downloads or real project changes. Existing L155, L182, L183, L185 and L200 cover the reused sandbox, evidence, comparison and stale-pin patterns; no duplicate lesson appended.


## Owner decision — inventory final for now

The owner directed: “Add one new PROJECT.md Backlog line for this cleanup (Stage 6 is closed; do not reopen it). Record the inventory as final for now: delete nothing. Note in the line: revisit after the first real episode, when actual usage is known. Also add one Backlog line for the 27 historical guide hash mismatches (record only, no lock changes). Then merge under C40 and report.” The roadmap now records both follow-ups and keeps Stage 6 DONE. This resolves the earlier scope question. No real deletion or lock changes are authorized. After the sandbox rolled back to `2778f94`, fetched the pushed branch and unchanged main `5a4e937`; restored broken ignored dependency links and activation while preserving their prior values outside the checkout, and bootstrap passed.


## Post-roadmap verification

After the owner decision and the two `PROJECT.md` lines, documentation passed 7/7, acceptance passed 673 tests with 0 failures, errors or skips (26/26 suites), and the pinned offline EP2 rebuild in acceptance passed with the same SHA-256 `05b3d4266481a1e1ee9cdd79476f34033e067dd630caf672c441ea238d4e40a4` and 34 historical entries identical. The same-main full legacy baseline and branch each ran 1,303 tests with 2 failures and 89 errors; L183 comparison found 91 vs 91 full suite-qualified failure IDs, 0 new and 0 removed. Legacy remains non-passing. No provider requests, real deletions or lock changes were made.
