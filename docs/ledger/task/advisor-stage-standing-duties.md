# Stage 4 advisor continuity

Step: PROJECT.md Stage 4 — first episode, advisor continuity (A09, C42).

Reuse: PROJECT.md Stage 4 and Backlog, docs/ADVISOR_HANDOFF.md Next action, L246, scripts/append_lesson.py, TOOLCHAIN/tests/test_rules_docs.py; Studio docs/CATALOG.md reviewed (no visual or reusable tool changed).

Goal: keep continuing Stage 4 duties visible to the advisor across a handoff without changing rules, gates, the episode branch, or Backlog text.

Plan: append the requested lesson using the existing guarded transaction; surface file-access recording on the active stage and both file-access and number-reading duties at Next action; run the documentation test and acceptance; merge docs-only under C40.

Lesson: L247, append-only commit `d1669368d7fd76b54bd2377e30e806ff6177dc31`; prior journal bytes and derived pins proved by the append script. The omitted-prompt symptom is owner-reported; the instruction does not establish that the practice prevents future omissions.

## Results and checks

- Added the file-access duty to the active Stage 4 line with a Backlog pointer; added it and the existing number-reading proposal review and listening duty to Next action. Kept the Backlog text unchanged. No rule text or gates changed.
- The first acceptance attempt failed (537 tests; 1 failure, 7 errors, 1 skip; 22/26 suites) because this separate worktree lacked the bootstrap-provided `test-deps` link: Python research dependencies and pytest were unavailable to isolated test processes. Linked this worktree to the same preinstalled external dependency directory used by the prepared checkout; no package download or repository code change. `front setup --verify` then passed with 0 skips.
- Git invocation correction: the credentialed helper runs in the primary checkout, so pushes using `HEAD` accidentally created remote `task/advisor-stage-standing-duties` at the unchanged episode head `3012d3cca24023a2b2df937fdbdb04d658fa08c0`, not this docs worktree. The attempted main push using `HEAD` was rejected (non-fast-forward). Kept that remote ref untouched; use explicit full source refs and a new docs task branch for the corrected push. The episode branch was not changed.
- Documentation test: 7/7 PASS. Documented `python3 -B TOOLCHAIN/run.py test`: 673/673 PASS, 26/26 suites, 0 failures/errors/skips. Offline EP2 rebuild matches pinned SHA-256 `05b3d4266481a1e1ee9cdd79476f34033e067dd630caf672c441ea238d4e40a4` and size 19,633,404 bytes; historical comparison PASS. No provider request, episode change, or publication.

## Resume here

If interrupted before merge, verify the pushed branch and latest main and merge under C40 only if checks still apply. After merge, continue Stage 4 from the episode branch’s current ledger; this documentation task did not change its gates. No provider requests were made.
