# ProjectAuthority consolidation and legacy branch audit

## Scope and baseline
- Kit main baseline `50c8c9575c2a3e8b809e4767bfce9484a6ba2e19`; Studio handoff anchor `d229f23`.
- Add an opt-in offline diagnostic combining the existing consent, restore and route boundaries. Existing CLI enforcement remains unchanged; no approval is created and no provider or media work is authorized.
- Archive validation restores a snapshot into a disposable isolated project/channel directory through the native front restore, including any required detached research archive. It requires matching project ID and run key, and a native verified recognized embedded master. It does not prove source provenance, listening acceptance, or an authentic owner identity.
- Existing operation-scoped project grant must match the supplied actual standing-decision message, reference and quota. A missing or doctor-only grant fails; the caller must re-record real owner intent using existing mechanisms. A checkpoint cannot itself transfer consent. Current-chat records are cooperative, not signatures.
- Synthetic fixtures test relocation and fresh restoration, wrong project and payload, absent master, scoped-only grants and invalid routes. These fixtures do not represent actual owner consent.
- Branch ancestry audited against baseline; only ancestor branches are eligible for expected-SHA lease deletion. Results and verification will be recorded after execution.

## Remote branch audit

All refs below were checked with `git merge-base --is-ancestor` against the exact baseline. A single atomic push deleted only ancestor refs with individual expected-SHA leases. No branch was merged in this cleanup; ancestry of `ep2-nd01-fix` is not proof that the frozen EP2/ND-01 debt is resolved.

### Deleted ancestors

- `advisor-durable` `67a7ac3d1d957cd64a8d5e86b59eaffdaaa75476`
- `advisor-state-sync` `b19291f86124ec843d53b29e625faf6e14636be6`
- `auto-audio-route` `5e41d8908930ccae97643c8f5e47e598fa8eaafc`
- `docs-handoff-2` `78d52d4ffa5f4ec01e0b497735af711a66570186`
- `docs-handoff-2026-11-05` `2d75a7ae1f911f75226e43815b53cf8c09c03acd`
- `ep2-nd01-fix` `c1ead7524965b2d47ec7d717313e5e962ba2052b`
- `groq-whisper-provider` `70eec5e44bd9222b7e8b84139f7e937385fea53a`
- `handoff-v3-contract` `976e76fba1d094102aa962d2950f73e57545d8cb`
- `kit-rehearsal-setup` `617c30ebe4a86c8b9f83c2768294eca30a7d9554`
- `rehearsal-teapot-dome-resume` `606c1486cdd3c1a43dd880470a3170debc74f3b3`
- `transcript-intake` `97a7475a321e34ef3ff1c8e03f9b79a992c74a23`

### Retained non-ancestors

- `rehearsal-teapot-dome` `2da6d36ff1faecbc7002c8c0ef40dfe3cfbb2799`
- `task/2008-angle-2-research` `c0c728d27f5becba0358247df906ac813e2c56e3`
- `task/2008-question-research` `91f3289a198735f5eba150f72d535195a6e63912`
- `task/advisor-skill-source-of-truth` `daf6f757b94cf79ec9e663480ebcad8ce6d7cc46`
- `task/content-approvals` `7d5c64ec1b9a772ec138a421c936d90dd4fbdaa6`
- `task/first-episode-1929-research` `569279be6132a2d5f9685825842c446aebf4a86e`
- `task/first-episode-silver-research` `9e7c1a3911f0bd1d738eee0db41d266457968353`
- `task/lessons-stage4-text-fit` `648622b205451f8dd5bf1f519ff62fc474f9314a`
- `task/lessons-stage4-text-fit-2` `3042ab602171fb636e5c99fe012bdd6037e78a2f`
- `task/sample-first-review-2008` `6b5d5cb756f06a62aff37a5e5666930401578ddf`

## Implementation checkpoint

- Code, handoff, initial report and five passing focused fixture tests committed as `e6033c5`.
- All 19 producer-hashed paths compared byte-for-byte by SHA-256 with the initial baseline: unchanged.
- No issue edits, provider calls, media, Chromium, npm install or render. No owner gate was advanced.
- C34: no new reusable lesson; the test-first import failure was expected, and existing lessons cover these boundaries.

## Verification and completion

- `PYTHONUSERBASE=/data/journal-python python3 -B scripts/test_project_authority.py`: 6/6 passed in 1.114 s, including missing/wrong/correct detached research archive (`2dfc13b`).
- `PYTHONUSERBASE=/data/journal-python python3 -B TOOLCHAIN/tests/test_rules_docs.py`: 12/12 passed; advisor handoff is 30 lines.
- `PYTHONUSERBASE=/data/journal-python python3 -B TOOLCHAIN/run.py test`: 873/873, 37/37 suites passed, 0 failures, errors or skips. The suite's document-only handoff comparison passed with one previously reported export gap.
- Test logs were local to this sandbox; no real project, live restore, provider, render or owner approval was exercised. Existing action-specific guards remain authoritative.
- The branch audit was committed in `98ab889`; all other task refs were non-ancestors and retained. The pending merge is a fast-forward subject to current remote main remaining at the audited baseline.
