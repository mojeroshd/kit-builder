# Craft reading route

## Goal

Route each Kit Builder step to its existing craft guides without restating them, and link the same table from the advisor entry point.

## Plan

- Check each target and the Studio Visual direction row.
- Add the routing table and advisor link; leave Studio unchanged.
- Run docs tests and the applicable merge checks against the same main baseline.

## Completed

- Confirmed the linked files, the standing-goal heading, and the Visual direction row exist.
- Confirmed Studio AGENTS.md already says to read that row before design or render work.
- Reused the existing guides and catalog; no guide contents were copied.
- `test_rules_docs.py`: 12 tests, OK. Targeted path, heading and Studio row checks: PASS.
- Default acceptance: 873 tests, 0 failures, 0 errors, 37/37 suites; offline handoff comparison PASS.
- Same-main baseline `c38017f25a956193e608ea739c1bd7b249d01e87` and task extended: each ran 1513 tests, 2 failures and 88 errors; 90 failure identities each, no new or removed identities. Selected counts matched.
- Experience-journal search found L213 and L263, but neither records step-specific routing for writing guides.

## Resume here

Commit and push this passing routing step. Capture the reusable routing lesson, verify the final task revision and merge only if the applicable criteria still pass.