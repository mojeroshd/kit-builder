# Repository hygiene and five-gate lesson routing

## Goal and plan

Step: PROJECT.md Stage 4 and Stage 6, consolidate the five-gate reading and lesson routes and reconcile the scoped 2008 post-Gate-5 status. Reuse: [owner consolidation decision](../../DECISIONS.md#2026-11-13--repository-hygiene-and-five-gate-lesson-routing), `AGENTS.md`, `docs/ADVISOR_START.md`, `docs/CHANNEL.md`, `docs/RULES.md`, `docs/RUNBOOK.md`, `PROJECT.md`, `docs/ADVISOR_HANDOFF.md`, `TOOLCHAIN/tests/test_rules_docs.py`, Studio catalog rows Visual direction, Sample review duration, Paper evidence and Kit v3.1 consent packets, and the Studio 2008 ledger. Both repositories and release inventories were searched; no render or provider call.

The owner requested removal of the redundant `docs/ADVISOR_SKILL.md` pointer; `docs/ADVISOR_START.md` remains the advisor entry. Historical references to the removed pointer remain historical, not active links. S23 and S25 use the advisor-supplied exact replacement text, with no other rule text authored. The approved scope is documentation consolidation, not a new full-video, topic, provider or public-publication approval.

## Evidence and progress

- Initial Kit main was verified at `aa2c7fb0a2d06644df2b4f7640db1a45537f1c0d`; Studio main was verified at `a3653cca0d9f4af6097dce0a58bb3bdb2c20b5f4`, a merge of the Studio fix branch. Its ledger and catalog record the exact scoped owner approval, 85-shot staging and sample; no new full render is claimed.
- The five-gate routing regression was added before the edits. Red: `Ran 1 test in 0.001s` / `FAILED (failures=1)`, missing Gate 1 route. The remaining implementation and tests are recorded in the following commits.
- A restored sandbox still had dependency links to `/vercel/sandbox/data/kit-sandbox`; bootstrap reported `No such file or directory`. Friction search returned 114, 144 and 205 among others; preserved old bindings at `kit-sandbox/relocation-hygiene-20261113`, rebound to canonical `/data` and bootstrap passed. No token value was printed or hashed.
- The first default acceptance at `3c6a13011ebc699a93408c7802841ac014041157` refused `Unregistered test method: test_rules_docs.RulesDocumentation.test_five_gate_lesson_and_visual_policy_routing` before running tests. Friction search had no exact match; existing L255 covers method-level registry inventory. The same red/green assertions were moved into the existing registered agent-entry test; no test assertion, registry entry or test was deleted or skipped. Rerun fresh acceptance and same-main comparison on the updated revision.
- The first target-test run after the edits caught the new test expecting lowercase `distribute` where the channel sentence starts `Distribute` (`not found in`); friction search found no matching entry. Corrected the test to match the requested sentence; no policy was weakened.
- The attempted `bootstrap_sandbox.py gh ...` invocation produced `unrecognized arguments`; friction search returned 129. The documented command-scoped `GH_TOKEN` form worked for release listing; no credential was exported.
- The pinned reference `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/SKILL.md` describes a 30–60 second adoption/restyle sample. Its relationship to the owner's standing three 20-second episode samples is not resolved here; it is not silently changed or used as authority to replace the current sample requirement.

## Resume here

Complete the owner-requested documentation changes, run the documentation and default tests and compare extended failure identities against same-main `aa2c7fb0a2d06644df2b4f7640db1a45537f1c0d`; merge under C40 only if all criteria pass and delete the merged branch after verifying the main push. Record actual results, tested revision and known debt. No attachments are required for offline checks; the setup credential already exists outside the checkouts. No rendering, provider calls or public publication are authorized by this task.
