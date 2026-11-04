# Test ownership and selection — V30.1

## Current release route
`python -B run.py test` calls `test_unified_workflow.py`. It is an inspected **selected** offline route, not recursive discovery of all retained modules. Source classes are enumerated inside main(); `AdaptiveDuration` remains selected there. Capability modules are exactly `CAPABILITY_SUITES` plus `test_full_workflow_v25_js.mjs`. V30.1 adds the audit-fix, technical speech and LR01 suites to that capability list. No prior selected suite was removed.

`test_technical_speech_local4.py` owns isolated shared-audio-core tests. Its research-preservation fixture is provisional channel work, not generic AudioFlow. The V30.1 suite separately checks provisional/adopted/generic routing; native research consumers remain unchanged. `test_listen_headerless_lr01.py` owns 23 LR01 cases; its imported duration fixture is now a module alias, so it no longer accidentally discovers 40 unrelated duration tests. Those tests remain selected by the official source route. LT01 can be run separately using `python -B tests/test_limited_timing_transition_lt01.py`; it is not silently described as part of the default command.

## Historical/focused/legacy routes
`python -B run.py legacy-test` remains the retained compatibility sequence declared by `SYSTEM.manager.CANONICAL_TEST_SUITES`; that name does not make it the unified release gate or all-file discovery. Literal-routing and old full-load pointer expectations are preserved but explicitly superseded by current functional route/negative tests. The source report's `superseded_tests_unchanged_not_run` explains that selection. No claim is made that all retained legacy modules are currently green. Full legacy/media/provider/model workloads are NOT_RUN here.

Focused scripts may be invoked independently as documented in their headers. Do not total static `test_*` definitions as executed tests or count a separate repeat as new coverage. Imported `TestCase` names can affect unittest module discovery. For conditional prerequisites distinguish selected methods, actually executed methods, class setup errors, skipped methods, and NOT_RUN methods. A setUpClass import error is not eleven individually executed failures. Do not synthesize a green report when a dependency is absent.

## Prerequisites and evidence
Stdlib source tests plus existing local Node, FFmpeg/ffprobe and OpenSSL are used by inspected synthetic fixtures. Some demand/topic tests additionally need declared Python packages (including langdetect); native outlier pytest tests additionally need the tool's declared test extra and typer. Missing packages are NOT_RUN; installation is a separate action, never an automatic test fallback. No offline pass establishes account availability, actual ASR accuracy, human consent, actual viewing/listening or commercial quality.

The historical V30 report used pytest 9.2.0 while the bundled tool declares pytest>=8,<9. That exact historical environment is **not** the supported-range validation. Original logs and dependency bounds remain unchanged. This release does not claim to validate either pytest major in the current environment; see QUALITY/AUDIT_FIX_V30_1/VALIDATION_SUMMARY.json.

Current results: release.verification.report; current preservation: release.verification.preservation. All earlier QUALITY reports stay historical and byte-preserved. Expected deliberate negative tripwire errors are not live provider calls.
