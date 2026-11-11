# Kit fix 01 — real 2008 run

- Step: PROJECT Stage 4, kit fixes from the real 2008 run.
- Reuse: 2026-11-10 merge and cleanup decisions, friction 105/179/181/186 and the 2008 task branch friction 193/195, Audit 8, harm-triage dispositions, RUNBOOK, existing verifier and packet implementations.
- Goal: make resume repeatable; print accepted verifier sentences without changing acceptance; propose auditable numeric readings without changing locked text; inventory all 91 dead-test identities and protections without deleting anything; investigate topic-check contamination only.
- Plan: inventory existing behavior and tests, reproduce implementation gaps with red fixtures, fix minimally and run green checks; produce exact dead-test mapping and one batched owner decision; fixtures only, full default acceptance and extended same-main identity comparison. Do not use provider calls, delete tests, edit frozen EP2 or publish. Merge only after all applicable criteria pass.

## Resume here

Started from main `4676571` on `task/kit-fix-01`; pushed the branch before work. The episode task remains separately at `task/2008-angle-2-research`; restoration started a fresh epoch and the narrow read is waiting for a fresh owner reply. No episode pack finalization or script is permitted. This kit task does not authorize any provider calls. `Token.txt` is needed for bootstrap; never print or hash it.

### Audit 8 — numeric owner-review proposal
- Red: new synthetic fixture reported the missing `number_readings` function and missing packet field; friction searches found no prior matches.
- Green: 11 focused tests pass. The v3.1 shot-review packet now contains per-sentence original text, character spans, recognized spoken suggestions and unresolved suggestions from the existing deterministic converter. It is explicitly a proposal, not applied to the script. Existing packets remain readable; a present proposal must match the current text at verification.
- Friction rows 193–195 are copied from the episode branch so the P1 reference and subsequent observations survive the independent kit branch.

### Restored-epoch exact consent
- Red: three synthetic restored-epoch tests failed because `v31-consent-packet` was absent; friction search for its invalid-choice error returned none. Green: all three fixtures pass, rejecting an agent-composed extra word and accepting the exact verifier-supplied sentence. The complete v3.1 gate suite passed 62 tests; no providers called.
- The read-only packet carries the verified underlying review, exact receipt-bound sentence and a request-only notice. Topic v1 stays planning-only; v2, audio and handoff keep their existing exact equality and scopes. No approvals are created or accepted differently.
- RUNBOOK documents the packet and one-message resume template; standing authorization remains an unapproved proposal.
- Documentation fixture initially rejected a dynamic enum placeholder, friction search found none; replaced it with the valid literal `topic` example without changing behavior.
