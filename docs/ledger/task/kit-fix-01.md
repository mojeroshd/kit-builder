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

### Test inventory and topic-check investigation
- [All 91 baseline identities and dispositions](kit-fix-01-test-inventory.md) are listed individually. Nineteen entries name active tests with explicit scope or partial-coverage limitations; 72 have no exact equivalent identified. A setup-class or import identity may mask more than one assertion. No deletion has been made or approved; a named partial test is not proof of safe deletion.
- Topic-check root cause: `on_topic()` requires each operator-supplied semicolon group to match anywhere across the title plus the first 300 description characters, and `run()` aggregates every matching row as on-topic; it cannot establish the video's primary subject. The captured 2008 match uses `2008|2007|great recession|subprime;housing|mortgage|financial crisis`. Example `2z6qhHOZ_NE` is titled “Waiting for Ohio Housing to Crash? What You Should Know”; its cached description leads with present Ohio data and includes “Why Central Ohio Didn't See A 2008-Style Inventory Flood”. A historical comparison in that description plus housing in the title passes the lexical rule and enters the 60 recent count, although the primary subject is current Ohio housing. The 60 is not a verified count of primary-topic videos; the OPEN verdict is likewise contaminated.
- Proposal only: retain the cheap lexical matcher as a candidate filter, but require a recorded primary-subject relevance review of the captured candidate rows before aggregation into counts and verdict, with exclusions and uncertain rows visible and the result marked insufficient where evidence cannot establish relevance. Recompute offline from captured metadata. Do not infer relevance solely from a title, change the gate semantics, or implement without the owner's decision. No provider call is needed for this proposal.
- An attempted read-only SQLite inspection at an assumed database path produced `sqlite3.OperationalError: unable to open database file` (friction search: none); located the recorded actual project database and inspected its cached response read-only.
