# Advisor handoff 2

- Step: PROJECT.md Backlog (2) closeout and advisor transition.
- Reuse: Studio merge `d26ac08968d84b9a88bd3f4252c4028014095d8d`, its `docs/ledger/task/asset-availability-check.md`, Studio README and catalog pre-lock availability row; `docs/RUNBOOK.md`, `docs/ADVISOR_HANDOFF.md`, L233.
- Goal: record the verified Studio route and its limits, close the roadmap item, and make the next advisor's ordered start and remaining work available from docs.
- Base kit main `3f7e99fa879d524ed74d793c097786788e79ef1d`; Studio main `d26ac08968d84b9a88bd3f4252c4028014095d8d`; branch `task/advisor-handoff-2` created and pushed before edits. Plan: targeted documentation edits; doc tests, acceptance, same-main legacy ID comparison; merge after tests pass.
- Sandbox path changed from `/vercel/sandbox/data` to `/data`; first bootstrap returned `[Errno 2] No such file or directory: '/vercel/sandbox/data/kit-sandbox'`. Preserved old dependency links and activation outside checkouts, reran the unchanged bootstrap successfully (L43/L159/L200). No new lesson for this recurring setup issue.
- The geographic correction was tested on recorded responses only; no second live run is asserted. The National Archives holding record and repayment page were not independently verified. No provider request, render, publication, code, gate or rule change.

## Resume here

- `df0743f` records the pre-lock step and advisor transition, closes the availability item, and preserves follow-ups. The command matches the Studio README verbatim; the runbook keeps source support and fresh review, and distinguishes preliminary availability from clearance.
- Fresh verification at `df0743f`: documentation `Ran 7 tests ... OK`; acceptance `ran=665 failures=0 errors=0 skipped=0 suites=25 suites_passed=25 successful=true`; pinned EP2 rebuild `PASS`, SHA-256 `05b3d4266481a1e1ee9cdd79476f34033e067dd630caf672c441ea238d4e40a4`, 19,633,404 bytes, historical comparison `PASS` (34 identical entries and one existing export gap).
- Same-main legacy against `3f7e99fa879d524ed74d793c097786788e79ef1d`: both `ran=1295 failures=2 errors=89 skipped=0 suites=45 suites_passed=25`; full suite-qualified identifiers including import-only fallback `91 vs 91; 0 new; 0 removed`. Legacy is not passing. Append-only history `PASS; append_commits=47`. Existing L183 and L233 cover the relevant test comparison and geographic parsing; no new lesson added.
- If this ledger is on main, the task has been merged; inspect Git history for the merge commit. If still on the task branch, push this ledger-only update after the doc check, verify unchanged main, and merge/delete per C40. No asset-availability provider call, render or publication was performed in this task.
