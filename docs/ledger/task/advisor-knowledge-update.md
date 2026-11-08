# Advisor knowledge update

Step: PROJECT.md Backlog: advisor knowledge update (L105).
Reuse: `docs/RUNBOOK.md` Video review; `docs/ADVISOR_HANDOFF.md` Decisions; Studio ledgers `rehearsal-03-captions2` and `rehearsal-03-motion1`; C39 task ledger.

## Goal and plan

Add the advisor-supplied exact review observation to the runbook introduction and the exact graphics-method bullet to Decisions; preserve the fixed review prompt, skill pointer, rules and gates. Run documentation, acceptance and same-main legacy comparison; merge only after the checks pass.

## Evidence and baseline

Main at start: `002c9ba`. `rehearsal-03-captions2` reports no layout shift in sampled frames or 98 fixture transitions and compares displayed frames with rounded review estimates, not measured speech onsets. The reported 0.3–0.4 s perceptual delay remains unresolved without listening. Studio `rehearsal-03-motion1` at `d9a977c` records owner-supplied textless backgrounds for that private test; provenance and artwork clearances remain separate. No provider calls.

Fresh main legacy: ran 1303, failures 2, errors 89, skipped 0, 26/46 suites passed; existing failures are not a passing suite. Fresh main acceptance: ran 673, failures 0, errors 0, skipped 0, 26/26 suites passed; pinned EP2 rebuild and historical comparison PASS, SHA-256 `05b3d4266481a1e1ee9cdd79476f34033e067dd630caf672c441ea238d4e40a4`.

## Resume here

Implementation commit `732fc384d92551d1400b525d53018e07d8eb1015` is pushed. Byte comparison against main confirms all other bytes of both target files, including the fixed prompt, are unchanged; `docs/ADVISOR_SKILL.md` is unchanged. Documentation: `Ran 7 tests` / `OK`; `git diff --check` PASS. Acceptance on the implementation commit matches main: ran 673, failures 0, errors 0, skipped 0, 26/26 suites; pinned EP2 and historical comparison PASS. Legacy on main and branch: ran 1303, failures 2, errors 89, skipped 0, 26/46 suites; suite-qualified failure IDs 91 vs 91, 0 new, 0 removed. Legacy is not passing. After this ledger update, rerun the documentation test, push, confirm main remains unchanged and merge under C40. No new reusable lesson: existing L105, L152, L183, L190 and L238 cover the relevant issues.
