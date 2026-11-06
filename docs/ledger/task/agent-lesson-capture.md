# Agent lesson capture — task ledger

- Goal: give agents direct append-only lesson capture, add a standalone integrity proof to the documentation checks, harvest reusable Kit Builder lessons, then merge.
- Plan: push the task branch; establish a failing proof test; implement and validate the proof; document the authorization and rules; harvest and deduplicate journal lessons; run documentation, acceptance and legacy comparisons; merge and delete the branch.
- Started at main `8c9329a3efadfc9829b31cfbb132c011b2d85f0e`; created and pushed `task/agent-lesson-capture` before changes.
- Discovery: the current documentation gate `TOOLCHAIN/tests/test_rules_docs.py::RulesDocumentation.test_lessons_index_matches_journal` requires the tracked generated index `LESSONS.md` to match every journal entry. Updating only the journal and all three journal-hash locations cannot satisfy that gate without also updating the index.
- A disposable detached-worktree fixture appended a synthetic entry without changing previous bytes and refreshed the journal pins in `TOOLCHAIN/SYSTEM/config/shared/RUNTIME_INPUT_PINS.json`, `TOOLCHAIN/SYSTEM/modules.json`, and `TOOLCHAIN/tests/role-byte-locks.json`. Result: `Fixture append-only and all journal hash pins: PASS`; documentation gate: `FAIL: test_lessons_index_matches_journal` / `Ran 3 tests in 0.038s` / `FAILED (failures=1)`. The fixture was removed; no synthetic entry was committed.
- Conflict requiring owner decision: the requested Studio permission forbids changing anything except the journal and its pin, while it also requires the existing documentation gate to pass. The existing gate requires a changed `LESSONS.md`; current C25 also requires all relevant journal hashes to be refreshed in the same commit. Do not weaken the gate, invent a successful proof, or treat the index as already synchronized.
- Read-only discovery found six tracked ledger Markdown files and 56 friction-log entries. No harvest, rule edit, standalone proof implementation, test-selection change, or merge has been performed yet.
- Owner resolved the conflict by authorizing one script to generate the journal, index, and all pins as one transaction; direct hand edits remain forbidden. Red-first test before implementation: `Ran 4 tests in 0.037s` / `FAILED (failures=1)` (script absent). The implementation rejects previous-byte tampering, split-pin commits, and unrelated tracked changes in isolated fixtures; the accepted documentation test set grows from 3 to 5, not a reduction.
- Invocation error: the first commit attempt lacked a Git author identity in this sandbox; reused the repository's previous `Notion AI <notion-ai@users.noreply.github.com>` identity for the retry.

## Harvest and deduplication

- Compared all 56 FRICTION_LOG rows and the seven tracked ledger Markdown files, including this task ledger, against the existing 151 journal entries. IDs below are the new entries in append commit `5b83c5a1d08f2e521225959d02082588b24ed688`; related observations from multiple sources are combined rather than repeated.
- L152 | Guessed paths, glob patterns, database columns, or a missing working directory repeatedly made repository inspection fail. | docs/FRICTION_LOG.md entries 2, 5, 10, 18, 19, 28, 32, 43
- L153 | A documentation commit failed because the fresh sandbox had no Git author identity. | docs/FRICTION_LOG.md entry 4; docs/ledger/task/agent-lesson-capture.md, efce999
- L154 | A targeted unittest invocation accidentally discovered an imported legacy TestCase class and surfaced four unrelated missing-asset errors. | docs/FRICTION_LOG.md entry 16
- L155 | A main-baseline test stopped before execution because dependencies were linked in the wrong directory. | docs/FRICTION_LOG.md entry 21
- L156 | Research-pack validation rejected a draft lacking its mandatory Risk tier footer. | docs/FRICTION_LOG.md entry 23
- L157 | Direct source access returned HTTP 403 while a separate web extraction had succeeded; document loading also timed out. | docs/FRICTION_LOG.md entries 9, 11, 27
- L158 | A convenience review helper could not retain an expanded explicit approval together with a no-change quality finding. | docs/FRICTION_LOG.md entry 33
- L159 | A linked sandbox path caused a restore to be refused, and a later sandbox remount changed the canonical workspace location. | docs/FRICTION_LOG.md entries 41, 48; docs/ledger/rehearsal-01-handoff-v3.md
- L160 | Checking out an existing task branch failed after a single-branch clone because the remote-tracking branch was missing. | docs/FRICTION_LOG.md entry 42
- L161 | A blocked front doctor invocation created AUDIO_POLICY.json despite being treated as a read-only diagnostic. | docs/FRICTION_LOG.md entry 45; docs/ledger/rehearsal-01-handoff-v3.md
- L162 | The v3 exporter presents --ledger as optional but inspect failed on a real project without it. | docs/FRICTION_LOG.md entries 46, 47; docs/ledger/rehearsal-01-handoff-v3.md
- L163 | Pushing a branch failed after a tag with the same name was created. | docs/FRICTION_LOG.md entry 50; docs/ledger/rehearsal-01-handoff-v3.md
- L164 | A report comparison raised KeyError for suites after printing the legacy comparison. | docs/FRICTION_LOG.md entry 52; docs/ledger/rehearsal-01-handoff-v3.md
- L165 | Updating role-output journal pins failed with KeyError, and the shell continued to amend. | docs/FRICTION_LOG.md entry 54
- L166 | A journal-only append with refreshed journal pins still failed the documentation test. | docs/ledger/task/agent-lesson-capture.md, bceddfc and efce999
- L167 | Appending journal lessons exposes a legacy workflow application-coverage mismatch if the validator reaches that check. | docs/FRICTION_LOG.md entries 55, 56; docs/ledger/task/single-rule-source.md
- L168 | A historical inventory listed hundreds of paths missing on both main and the task branch. | docs/FRICTION_LOG.md entry 53
- L169 | Quota records aggregated by endpoint and day could not reconstruct every earlier HTTP outcome. | docs/FRICTION_LOG.md entry 14
- L170 | Documented EP2 ledger and draft example paths were absent in the checkout. | docs/FRICTION_LOG.md entry 22
- L171 | The project CLI lacked a dedicated owner research-brief approval scope even though the README required actual approval. | docs/FRICTION_LOG.md entry 26
- L172 | A source-backed narration could blur separate transactions and imply an unsupported relationship. | docs/FRICTION_LOG.md entry 29
- L173 | An independent verifier defense-in-depth test could be mistaken for proof that the unmodified verifier accepted a malformed manifest. | docs/ledger/handoff-v3-contract.md, Independent verifier coverage section

- Skipped 19 duplicate friction-log entries (counted per row): #1→L60; #3→L113; #12–13→L106; #15, #17, #20→L107; #24→L101; #25→L119; #34→L136; #35→L101; #36→L128; #37→L142; #38→L120/L142; #39→L126; #40→L128; #44→L149; #49→L125; #51→L134. Existing lessons cover the reusable principle; operationally distinct recoveries were not suppressed.
- The remaining friction rows #6, #7, #8, #30 and #31 describe a scoped stop, pending owner decision, or proposed/unimplemented improvement, not a verified reusable fix. The same incidents in ledgers were cross-references, not extra duplicate entries. The v3 contract ledger also supplied L173; this task ledger supplied L166.
- Friction coverage: 32 rows represented by harvested entries, 19 duplicate rows, 5 not harvested, 0 unaccounted. This row count is not the count of new lessons: multiple rows can support one lesson.
- Fresh proof of immutable prior bytes: intentional in-memory corruption returned `append-only proof: FAIL; Prior journal bytes changed or nothing was appended`; the unmodified committed transaction returned `append-only proof: PASS; previous_entries=151 added=22`. Commit proof: `append-only proof: PASS; commit=5b83c5a1d08f2e521225959d02082588b24ed688 previous_entries=151 added=22`.
- Sandbox setup: `/data` was a symlink, so used canonical `/vercel/sandbox/data`; full clone preserved the existing remote task ref. Installed pinned dependencies outside the repository and linked them separately in both worktrees. Fresh `test-deps` was not ignored by default; a local Git exclude fixed the initial `git check-ignore` exit 1 without changing tracked files. Relevant general lessons: L155 and L159.
- Documentation test after harvest: `Ran 5 tests in 1.266s` / `OK`.

## Untracked-file guard

- Inspection found that the append guard ignored unrelated untracked files because it used `git status --untracked-files=no`. A new isolated assertion reproduced the missing protection: `AssertionError: 0 == 0 : Unrelated untracked file was accepted` / `Ran 1 test in 1.243s` / `FAILED (failures=1)`.
- Guard fix and test committed as `c2db32b`: enumerate non-ignored untracked files, reject any unrelated dirty state, and preserve the existing tracked-file and previous-byte tests. Green: `Ran 5 tests in 1.444s` / `OK`.
- This task's newly observed reusable lesson is L174, appended by the same script in commit `65ef0e99b9d46d69c38b9a8273ad24f52085489a`. Script output: `append-only proof: PASS; previous_entries=173 added=1; all derived outputs staged together`; committed proof: `append-only proof: PASS; commit=65ef0e99b9d46d69c38b9a8273ad24f52085489a previous_entries=173 added=1`.

## Final verification

- Tested source head `aa6d8c1fa5de0dc5bd0bfaaf95556719e863f4a3`. Documentation: `Ran 5 tests in 1.836s` / `OK`; `append-only history: PASS; append_commits=2`. Both append commits verified individually against their parents.
- Acceptance: `{"scope":"Owner-approved Phase 1 acceptance","ran":628,"failures":0,"errors":0,"skipped":0,"successful":true,"suites":22,"suites_passed":22,"handoff":"PASS"}`. Pinned handoff SHA-256 `05b3d4266481a1e1ee9cdd79476f34033e067dd630caf672c441ea238d4e40a4`, 19633404 bytes, historical comparison PASS.
- Legacy main at `8c9329a`: 1256 tests, 2 failures, 89 errors, 0 skipped, 22/42 suites passed. Branch: 1258 tests, 2 failures, 89 errors, 0 skipped, 22/42 suites passed. `Legacy ID comparison: baseline=91, branch=91, new=0, removed=0`; import failures count as suite IDs. Two extra documentation tests explain the increase; legacy is not a passing suite.
- Verification invocation correction: one local proof call contained a mistyped commit hash and suppressed its diagnostic. Repeated with the exact commit hashes and verified both successfully; future checks must not suppress failures. L165 already captures fail-fast handling.
