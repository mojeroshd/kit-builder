# Runbook video review

- Step: PROJECT.md Backlog, episode runbook (follow-up).
- Reuse: `docs/RUNBOOK.md`, `docs/ADVISOR_SKILL.md` pointer, A15, S50, L105, Studio catalog and Rehearsal 03 timeline ledger. The earlier referenced advisor prompt was not found; the owner supplied the exact text for this task.
- Goal: put the owner-supplied fixed video-review procedure in the repository unchanged, without changes to rules, gates or code.
- Base main `66d5594c1a40a41a24429b46e4f9708e903aaf61`; branch `task/runbook-video-review` created and pushed before edits. Plan: add exact section, retain the skill as a pointer, update the roadmap follow-up, run documentation, acceptance and same-main legacy comparison, and merge after passing.
- No render, Gemini review, provider call, new delivery check, or public release authorized or performed. Owner acceptance remains the decision.

## Resume here

- `6afdfd3` adds the exact owner-supplied section and the advisor pointer, and updates the roadmap follow-up; exact-text comparison PASS. No code, rules or gates changed.
- Fresh results on `6afdfd3`: documentation `Ran 7 tests ... OK`; acceptance `ran=665 failures=0 errors=0 skipped=0 suites=25 suites_passed=25 successful=true`; pinned EP2 rebuild `PASS`, SHA-256 `05b3d4266481a1e1ee9cdd79476f34033e067dd630caf672c441ea238d4e40a4`, 19,633,404 bytes, historical comparison `PASS` (34 identical entries, one existing export gap).
- Same-main legacy comparison against `66d5594c1a40a41a24429b46e4f9708e903aaf61`: main and branch each `ran=1295 failures=2 errors=89 skipped=0 suites=45 suites_passed=25`; 91 vs 91 suite-qualified failure IDs including import-only fallback, 0 new, 0 removed. Legacy is not passing. Append-only history `PASS; append_commits=46`.
- No new lesson: the repository-resident advisor guidance principle is already L105; L183 covers complete failure-ID comparison. No provider call, video review, render or public release was performed.
- If this ledger is on main, the task has been merged; check Git history for the merge commit. If still on the task branch, push this ledger-only update after the doc check, verify main is unchanged, and merge/delete per C40. The known legacy failures and existing comment-collection gap remain.
