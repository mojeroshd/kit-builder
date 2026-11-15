# ExperienceJournal auto-rebind and branch hygiene

Step: Stage 4 kit improvement; architecture consolidation Candidate 5 (ExperienceJournal).
Reuse: Studio catalog's owner-accepted `test-1987-samples-08`; existing `scripts/append_lesson.py`, append-only proof, pin/index regeneration and the two verified 1987 Studio lesson commits.

## Goal and implementation

Base `a401da90fc3f1518054860282d8085ac010ac2a2`; branch `task/deepen-experience-journal`. Colliding lesson IDs and coupled hashes made direct merges unsafe. `bcdf48e2de8c3fad02c01e20bb3eb83d0cfda6b1` adds `rebind --input` for a JSON array of full source commit SHA and source lesson ID, optionally appending an explicit applicability limitation. It verifies each source commit's five-file append proof, only accepts records actually appended by that commit, strips the old ID, preserves other fields, and delegates to the existing current-tail ID allocation, duplicate detection, append-only proof, derived index/pin generation and single five-file staging transaction. The original `append`, `verify`, and `verify-history` CLI forms remain available. This rebind is applied to the current checkout: if main moves, start a new task branch from the new main and rerun; it does not silently fetch or rewrite a pushed branch.

`51dae6a85660349853ee430d9ebe6644091e8d94` preserves the original journal bytes and appends L313/L314 from `70853558f3ed3b69a7c01a65f33547cee28b1d39` L311/L312 and L315 from `95851c17ce00380f2f0f849c3e557808c7f2b9e7` L311. L315 adds that document-kind backgrounds are prohibited and the observation is historical/fallback only. All original fields other than ID and that explicitly extended applicability are equal as decoded values. New IDs: L313–L315; no additional lesson added: the encountered test-registry and missing-dependency issues are already covered by L255/L155 and friction 213/57–58.

All five outputs were staged and committed in one append-only commit; proof: `python3 -B scripts/append_lesson.py verify --commit 51dae6a85660349853ee430d9ebe6644091e8d94` PASS, previous entries 312, added 3. This is an atomic Git commit/index transaction with rollback on caught errors, not a claim that five independent worktree file replacements are power-loss-atomic. All 19 `v31_listening.py:_producer_hashes()` Python paths were compared as Git blob IDs against base and were identical; no producer or frozen contract changed.

## Branch hygiene

Each deletion used an explicit expected-SHA lease. The two original unmerged lesson branches were deleted only after their rebinding was verified and pushed on the task branch: `task/lessons-1987-b1-render` at `70853558f3ed3b69a7c01a65f33547cee28b1d39`; `task/lessons-1987-full-camera` at `95851c17ce00380f2f0f849c3e557808c7f2b9e7`. The source commit hashes are recorded above; the task branch preserves the lesson content independently of those branch refs.

The following were confirmed ancestors of base main before deletion: `task/2008-new-chat-resume` `18c3520ef39565586ef90fd0011b8f7eb5f291be`; `task/kit-fix-01` `377a1e20b10da9a23ab6f613326a74b4950f7148`; `task/lessons-2008-asset-recovery` `11cc5880c0697d2ec09dbf07a683343832c5c88a`; `task/lessons-audio-number-readings` `8dbada9cc24bb54b3dd5063903a88e31c7a81184`; `task/lessons-studio-docs-single-source` `43360cadb2b8ae82390394d0762e8f522f4eb34b`; `task/question-r4-studio-input` `7c229b971a28442c40b24337f6292d88a46ea41f`. All other non-ancestor branches retained.

## Verification and friction

- Focused red-before-green fixture simulates divergent appends, rebinding after an advanced tail, proof and duplicate rejection. `python3 -B scripts/test_append_lesson_rebind.py`: 1 OK. The fixture was moved outside `TOOLCHAIN/tests` at `cdcd51ba72e62aff5cd6deab9654eb5a958dba75` because the initial default run correctly rejected an unregistered new test method; no default suite or producer acceptance registry was weakened.
- `python3 -B TOOLCHAIN/tests/test_rules_docs.py`: 12 OK.
- `python3 -B TOOLCHAIN/run.py test`: 873/873, 37/37 suites, zero failures/errors/skips, offline EP2 handoff PASS, SHA-256 `05b3d4266481a1e1ee9cdd79476f34033e067dd630caf672c441ea238d4e40a4`, 34 historically identical entries. This test took several minutes, so the requested under-60-second target was not achieved.
- The initial acceptance attempt also failed because the fresh sandbox lacked `typer`, `langdetect` and pytest. Installed the pinned lightweight Python dependencies and pytest under `/data/journal-python` (outside the repository) and reran with `PYTHONUSERBASE=/data/journal-python`; no npm, media download, Chromium, render or provider request was made. The setup-verify error created `FRONT_FAILURES.jsonl`, moved to `/data/journal-verification/` outside the checkout. Logs: `/data/journal-verification/`.
- `git diff --check`: PASS. Source and output proof and the 19-file blob comparison PASS. No full video review, live provider or crash/power-loss recovery test was performed.
