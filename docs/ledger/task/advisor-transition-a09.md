# A09 advisor transition

Step: PROJECT.md Stage 4 — first episode; advisor transition.

Reuse: `docs/ADVISOR_START.md`, `docs/RUNBOOK.md`, existing handoff Decisions and topic-research ledger; episode branch `task/first-episode-silver-research` and its `docs/ledger/task/silver-E1/` mapping/draft; journal L19 and L238; owner-reported Studio `test-rehearsal-03-audio2`, `d3059c1` and asset report at `5f5190b`. Studio was not accessed under the existing boundary.

Goal: a new advisor can continue from the repository without repeating completed work. Owner authorized A09 transition and C40 merge of handoff/docs only; episode branch stays unmerged. No rule, gate, provider research/model request, Text Lock, audio, or publication authorization is implied.

Plan and results: replace handoff status, retain existing Decisions and add the three missing standing decisions, record the exact next-action prompt, and reconcile stale PROJECT active status. Preserve the underlying approved brief and episode branch. Record missing lessons only with `scripts/append_lesson.py` on independent branch: L245 YouTube search quota (owner-reported June 2026 timing; not independently checked here) and L246 advisor reads file before edit prompts; existing L19 and L238 cover the two other requested lessons. Lessons commit `ab47fc050c7a5d5ca7f37cf72fa6434bec58f91a`.

Verification: `python3 -B -m unittest TOOLCHAIN.tests.test_rules_docs`: 7/7 OK; `PYTHONPATH=/data/test-deps python3 -B TOOLCHAIN/run.py test`: 673/673 PASS, 26 suites; handoff baseline SHA-256 and size unchanged. Full `--legacy`: 1,303 run, 2 failures and 89 errors; suite-qualified failure IDs versus same-main baseline 91 vs 91, none added or removed (including import-only fallback). The lessons branch likewise matched its own same-main baseline 91 vs 91 and passed acceptance. Documentation-only changes; no gate changed. Python test dependencies were installed from the package registry in the reset sandbox; no research or model provider was called. The Studio report and the reported S50 checks were not independently verified in this task.
