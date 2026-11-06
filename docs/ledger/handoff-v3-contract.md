# Handoff v3 contract — task ledger

Branch: `handoff-v3-contract`, created and pushed from `606c148`. Owner scope: v2 frozen for published v2 releases; new handoffs use v3, no plate catalogue; do not change v2 rules or fixtures, releases, tags, Teapot Dome locked assets or Studio. Do not export the Teapot Dome handoff in this task.

## Red check

A proposed minimal synthetic v3 payload with per-shot visual intent and no catalogue, routed to the existing v2 verifier, was rejected before any new v3 logic existed. Unittest summary: `Ran 1 test in 0.003s`, `FAILED (errors=1)`; exact failure: `ValueError: Unsupported handoff schema`. The exact red scaffold and output are retained in `docs/evidence/handoff-v3-red/`, outside the formal test suites; the candidate is minimal and is not proof of a complete v3 contract. A full valid-v3 fixture and green regression are still required.

## Frozen v2 README conflict

The owner simultaneously requested an explicit marker in `TOOLCHAIN/SYSTEM/contracts/handoff-v2/README.md` and no change to v2 rules or its baseline. `front_handoff_v2.py` embeds that README into the v2 ZIP and its verifier requires the embedded bytes to match the current README (apart from a pinned pre-K25 exception). In a disposable contract copy, prepending `v2 only` led the unchanged verifier to reject an otherwise passing pinned baseline: `V2 README or gap appendix changed`. The actual v2 file was not changed. An external v2-only marker would preserve the bytes; alternatively a preservation-aware v2 verifier change would alter a frozen v2 rule. The owner must choose which scope takes precedence.

## State

The owner-corrected asset rule is recorded in AGENTS.md, the withdrawn fallback is removed from active instructions and the friction history, and the existing v2 specification is explicitly labelled frozen without changing its text. `docs/BASELINES.md` identifies the v3 transition as in progress. No v3 validator, successful sidecar, Teapot Dome export, release, tag, or merge is claimed. Waiting for resolution of the README conflict before editing the frozen file or its verifier.

## Verification at stop

- Acceptance: 594 tests, 0 failures, 0 errors, 0 skipped; 19/19 suites PASS.
- Legacy: 1224 tests, 2 failures, 89 errors, 0 skipped; 0 new failure/error IDs versus main.
- V2 baseline: PASS; SHA-256 and size match the pinned document-only baseline.
- Withdrawn fallback phrase search across tracked repository: 0 matches. V2 specification body, v2 README and the two v2 rule files are byte-identical to `606c148`.
- Main was not merged. The v3 implementation, production-valid fixture, green regression and v3 contract README remain unfinished.
