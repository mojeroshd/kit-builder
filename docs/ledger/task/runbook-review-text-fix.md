# Runbook review text fix

- Step: PROJECT.md Backlog, episode runbook (follow-up).
- Reuse: `docs/RUNBOOK.md` Video review section at main `d583d9d4ad9631b346b42e4063a61d66fd9198f6`; L105 and L183.
- Goal: make the fixed review prompt match the owner's supplied corrections exactly; only the specified runbook section changes, plus this mandatory task ledger (C12/C39).
- Plan: insert the specified evidence instruction, replace the final sentence, and wrap the prompt in a plain fence long enough to contain the literal triple backticks. Compare against the base; run doc tests, acceptance and same-main legacy comparison, then merge per C40 if passing.
- Branch `task/runbook-review-text-fix` created from the requested main and pushed before edits. No provider calls, renders, code, gate or rule changes.

## Resume here

- `b36533c` adds the requested line, replaces the last line and wraps the prompt with a four-backtick plain fence so its literal triple backticks remain inside. A base-to-current reconstruction verified the three edits exactly and all other runbook bytes unchanged.
- Fresh tests at `b36533c`: documentation `Ran 7 tests ... OK`; acceptance `ran=665 failures=0 errors=0 skipped=0 suites=25 suites_passed=25 successful=true`; pinned rebuild `PASS` with SHA-256 `05b3d4266481a1e1ee9cdd79476f34033e067dd630caf672c441ea238d4e40a4`, 19,633,404 bytes, historical comparison `PASS` with 34 identical entries and one existing export gap.
- Same-main legacy against `d583d9d4ad9631b346b42e4063a61d66fd9198f6`: both sides `ran=1295 failures=2 errors=89 skipped=0 suites=45 suites_passed=25`; full identifiers including import-only fallback `91 vs 91; 0 new; 0 removed`. Legacy is not passing. Append-only history `PASS; append_commits=46`. No new lesson: L105 and L183 already cover repository guidance and failure-ID comparison.
- If this ledger is on main, the task has been merged; inspect Git history for the merge commit. If still on the task branch, push this ledger-only results update after the documentation check, verify unchanged main and merge/delete per C40. No review, provider call, render or publication was performed.
