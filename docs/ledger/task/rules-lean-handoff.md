# Rules and advisor handoff: blocked discovery

## Goal and plan

Apply the owner-approved lean-render and advisor rule changes, reconcile provider budget wording and update the advisor handoff. Branch from `main`, push first, run the documentation test and EP2 rebuild before every commit and push, then run acceptance and compare legacy failure IDs to main before any merge.

## Discovery and blocker

- Fresh bootstrap passed. Kit Builder `main` was fast-forwarded to `638686000d41b70bff3a82905481356a313848b9`; checkout realpath `/data/kit-sandbox/kit-builder`.
- Branch `task/rules-lean-handoff` was created from that main and pushed first. EP2 offline rebuild matched `05b3d4266481a1e1ee9cdd79476f34033e067dd630caf672c441ea238d4e40a4`.
- The current owner explicitly approved the S50 rule, advisor rules and removing per-run provider caps. The existing Phase 1 code requires bounded consent and request ceilings: `front_audio.py` requires a positive ASR maximum and refuses a plan exceeding it; `front_research.py` requires a fresh quota-unit grant covering its configured reservation. README directs the operator to obtain bounded consent.
- Previously, platform review declined changing a provider request maximum to `None`; that change was not executed. The prior task ledger on the retained `task/content-approvals` branch records the decision: `docs/ledger/task/content-approvals.md`, section containing “Platform review declined”. Journal L205 also records the block. Do not bypass the declined boundary through a different implementation or silently document unbounded operation as working.
- The new request and prior platform decision require a compatible, platform-permitted design before unbounded provider behavior can be implemented. No provider requests were made. No rule, handoff, runtime or consent-control changes were made, and this branch is not ready to merge.
- Main legacy baseline: 1268 tests, 2 failures, 89 errors, 0 skipped; no branch comparison has yet been made.

## Next step

Resolve the platform boundary without bypassing it; then perform the requested rule and handoff work, preserve the four separate Phase 1 approvals and K06 synthesis limit, run all requested tests and merge only after the full definition of done passes.

## Continuation after owner decision

The owner kept provider caps in code and supplied exact new provider, S50 and advisor rule wording. No provider or consent code was changed. `front consent --quota-units` and `front_research.run` still require a numeric quota grant covering the run reservation; `front_audio.auto_plan` still includes a positive ASR ceiling in the exact owner-approved plan. These paths are recorded as open work in the handoff rather than changed in this task. Default caps and account-specific provider free-tier daily limits were not independently verified as equal.

Research and verification: Kit Builder's private `rehearsal-02-handoff-v3` and Studio's private `test-rehearsal-02-lean` releases exist. No `test-rehearsal-02-lean2` release or remote `task/lean-render-2` branch was found; the round-2 prompt and owner feedback are owner-reported. Studio `task/photo-template` is at `630ed3f`, not an ancestor of main, and records a source-label blocker without a video release. Kit Builder `task/content-approvals` is not an ancestor of main. The current lean URL check verifies video credits; the first release notes do list sources, but checking the notes remains an S50 delivery gap. The handoff records this without changing Studio code.

Documentation step: the exact advisor and S50 text was added, the conflicting old-path clauses were marked, C15 and C30 were replaced with the exact standing-provider wording, and K06 remains unchanged. Documentation test: 6 tests, OK. Marker/text check: PASS. EP2 offline rebuild: PASS, SHA-256 `05b3d4266481a1e1ee9cdd79476f34033e067dd630caf672c441ea238d4e40a4`. Acceptance and legacy comparison still required before merge.

The README's older instruction to request a quota approval was reconciled with the standing provider decision without changing the executable gate: the agent chooses the numeric value, and the README explicitly says to stop rather than bypass an incompatible existing approval requirement. The handoff names the four approvals and labels the translated owner preferences as owner-reported. Initial full checks at `9782d64`: acceptance 638 tests, 0 failures, 0 errors, 0 skipped; main and branch legacy each 1268 tests, 2 failures, 89 errors, 0 skipped, 91 failure IDs, 0 new IDs. Final checks follow these documentation-only edits.

## Final verification

- Documentation/rules handoff changes: `6918f41`; append-only lesson L208: `9782d64`; README and handoff clarification: `30b24c9`.
- Exact A14, A15, A16 and S50 text, exact provider wording in C15/C30, unchanged K06 synthesis limit and old-path markers: PASS. No provider or consent code changed.
- Documentation test: 6 tests OK. EP2 offline rebuild: PASS; SHA-256 `05b3d4266481a1e1ee9cdd79476f34033e067dd630caf672c441ea238d4e40a4`.
- Final acceptance on `30b24c9`: 638 tests, 0 failures, 0 errors, 0 skipped; 24/24 suites; pinned EP2 rebuild PASS.
- Full legacy comparison with unchanged main `6386860`: 1268 tests, 2 failures, 89 errors, 0 skipped on both; 91 failure IDs on each; 0 new or resolved IDs. One suite-level import error is compared as a suite-level failure ID.
- Release notes source-URL gate mismatch, actual account free-tier limits, numeric grant interface and second lean video remain open as stated in the handoff. No live provider call, render, publication or licence determination was performed.
