> Scope: task ledger. Active rules: docs/RULES.md.

# Single-source stop resolutions

- Step: Stage 4 first episode, single-source docs (owner: no scattered information).
- Reuse: main `0dc18834a963028ef4e5b8a607a676c8567749d0`; `docs/FRICTION_LOG.md` 84, 155, 156; L248; Rehearsal 02 and silver E1 ledgers; prior RUNBOOK known-stops text; Studio catalog documentation tools.
- Goal and plan: retain one error-search instruction in RUNBOOK, move approved scoped resolutions to the friction log, preserve L248 and all gates, then run documentation and acceptance tests and merge only this docs task under C40.
- Sandbox bootstrap: `/vercel/sandbox/data/kit-sandbox/kit-builder`, starting branch `main`, HEAD `0dc18834a963028ef4e5b8a607a676c8567749d0`. The owner token is stored outside the checkout with owner-only permissions. Authenticated task branch `task/single-source-stops` was pushed before edits. An initial unauthenticated clone failed because the private repository needs credentials; authenticated bootstrap completed. No token was printed.
- Baseline before edits: documentation `Ran 7 tests in 4.896s` / `OK`; acceptance `ran=673 failures=0 errors=0 skipped=0 suites=26 suites_passed=26`, handoff `PASS`, historical comparison `PASS`, 34 identical entries.
- Rows 155 and 156 exist on the unmerged episode branch but not main; copied their original stop, cause and owner-needed columns and replaced only the fix column using the pinned episode ledger. Row 84 retains the original stop and unknown first-response cause, and records both the Rehearsal 02 and distinct silver E1 fixes for the same error. Historical approvals are scope-limited. L248 is unchanged and retains its historical reference to the now-removed table; search the friction log instead.
- File access: direct reads/executions include `AGENTS.md`, `docs/RULES.md`, `TOOLCHAIN/RULES/experience-journal.jsonl`, `docs/ADVISOR_HANDOFF.md`, `README.md`, `PROJECT.md`, `docs/RUNBOOK.md`, `docs/FRICTION_LOG.md`, `docs/ledger/task/known-stops-repeat-prevention.md`, `docs/ledger/task/rehearsal-02.md`, the episode branch versions of the friction log and silver ledger, `TOOLCHAIN/tests/test_rules_docs.py`, `TOOLCHAIN/run.py`, `scripts/bootstrap_sandbox.py`, pin files, and Studio `docs/CATALOG.md`. Git inspected merge history/diffs and tests execute further files; shell/native and automated test file reads were not comprehensively traced. This list is not evidence of non-use. No file reclassification or deletion.
- Verification: row 84 and 155–156 retain every non-resolution column, previous friction log text is preserved, RUNBOOK contains exactly the requested single pointer and no Known stops table, journal unchanged, `git diff --check` PASS. Documentation test `Ran 7 tests` / `OK`; acceptance `ran=673 failures=0 errors=0 skipped=0 suites=26 suites_passed=26`, handoff `PASS`, historical comparison `PASS`, 34 identical entries. Counts match the same-main baseline.
- No provider requests, episode-branch changes, render, publication, gate edits or new lesson: setup/auth recovery is already covered by L193 and L200.

## Resume here

The requested docs changes and checks pass. Push this task, confirm main and episode refs, then merge under C40 and delete only this task branch. Never merge or modify the episode branch.
