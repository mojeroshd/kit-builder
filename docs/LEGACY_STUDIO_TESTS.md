> Superseded by docs/ADVISOR_HANDOFF.md for current status and docs/RULES.md for active rules; the observations below are historical.

# Twenty legacy suites pending

The owner-approved acceptance command excludes these suites; no tests were deleted. Several suites mix Phase 1 and Studio checks, so the classification identifies the observed blocker, not every test's purpose. Full traces were in `docs/TEST_RUN.txt`, deleted 2026-12-10 as a stale verdict file (it recorded failures=2 errors=87 against green CI); CI is the verdict source — see docs/RUNBOOK.md. `check.cjs` below means `SYSTEM/runtime/shared/skills/explanatory-motion-examples/filetype-sort/qa/check.cjs`; the production recipe means `SYSTEM/assets/production/runtime-profiles/proven-svg-4.0.534/package.json`.

- `test_adaptive_duration_v17.py` — Phase 1 blocked by legacy inspection — missing AI2 `check` and the shared manager's `check.cjs`.
- `test_audioflow.py` — Studio (mixed suite) — the legacy install-diagnostic test imports missing `audioflow.remotion`.
- `test_audioflow_candidate.py` — Studio (mixed suite) — the diagnostic-install candidate test imports missing `audioflow.remotion`.
- `test_bounded_execution.py` — Studio — the two-role manager build requires missing `check.cjs`.
- `test_current_consent_v22.py` — Phase 1 blocked by legacy inspection — module import requires missing `production_guard`.
- `test_discovery_remediation.py` — Phase 1 blocked by legacy inspection — checkpoint status calls channel inspection, which imports missing `visual_direction`.
- `test_hygiene_v30_2.py` — Phase 1 blocked by legacy inspection — project inspection requires the missing production recipe.
- `test_importer_safety_local3.py` — Studio — two-role manager build requires missing `check.cjs`.
- `test_listen_headerless_lr01.py` — Phase 1 blocked by legacy inspection — the native text-stamp check imports missing AI2 `check`.
- `test_offline_authoring.py` — Phase 1 blocked by legacy inspection — shared role build needs `check.cjs`; other paths need `commercial_motion` and the production recipe.
- `test_owner_audio_v30_2.py` — Phase 1 blocked by legacy inspection — receipt checks require `check_motion_timeline`; project inspection requires the production recipe.
- `test_owner_subtitle_stop_v16.py` — Phase 1 blocked by legacy inspection — legacy project inspection requires the production recipe and two-role build requires `check.cjs`.
- `test_rc10_audio_replay.py` — Phase 1 blocked by legacy inspection — checkpoint inspection imports missing `visual_direction`.
- `test_research_autonomy.py` — Phase 1 blocked by legacy inspection — both-role manager validation requires missing `check.cjs`.
- `test_research_bridge.py` — Phase 1 blocked by legacy inspection — manager validation requires `check.cjs`; visual fixtures import missing `commercial_motion`.
- `test_research_pack_status_v22_3.py` — Studio (mixed suite) — the test of both role archives invokes the two-role build requiring `check.cjs`.
- `test_research_reuse.py` — Phase 1 blocked by legacy inspection — research setup calls the full two-role manager render, which requires `check.cjs`.
- `test_research_stop.py` — Phase 1 blocked by legacy inspection — both-role export checks call the full manager render, which requires `check.cjs`.
- `test_restore_runlog_v30_2_2.py` — Phase 1 blocked by legacy inspection — setup verification exits 2 because the production recipe is missing.
- `test_restore_script_v30_2_3.py` — Phase 1 blocked by legacy inspection — setup verification exits 2 because the production recipe is missing.

Cleanup note (2026-11-04 UTC): unconsumed legacy fixture data and Studio visual binaries were removed from main after tracing the unchanged active acceptance selection. They remain at `cfe9208` in Git history; see `CLEANUP.md`. This does not certify or repair the 20 quarantined suites.
