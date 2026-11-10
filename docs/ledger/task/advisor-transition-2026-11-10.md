# Advisor transition — 2026-11-10

Step: PROJECT.md Stage 4, advisor transition for kit stabilisation.
Reuse: `docs/ledger/task/advisor-transition-a09.md`, `docs/ADVISOR_HANDOFF.md`, `PROJECT.md`, `docs/FRICTION_LOG.md`, `scripts/append_lesson.py`, Studio availability and recovered-style ledgers, and journal search.

## Goal and plan

Leave a concise, current repository-only advisor handoff without restarting the paused 1929 episode. Reconcile roadmap and existing stop records, append only genuinely missing reusable lessons using the guarded script, test documentation and acceptance and compare the full active selection against the same main before C40 merge. Do not touch the 1929 episode branch, call providers, render, publish or modify a gate.

## Resume here

If `task/advisor-transition-2026-11-10` is unmerged, finish the lesson append, test and same-main comparison, push passing work, merge under C40 and delete the task branch. If merged, this transition is complete; follow the advisor handoff and roadmap without restarting the episode. Base main: `b74d44171fe2bde01f3f8486f4402421d50402f6`.

## Today's completed work before this transition

- Routine five-gate Part 1: `759380ffc0f6692693506d13163733b5819f58e9`; root consolidation: `ecd939afded0304cabb9e791b16b71f737789709`; S50 amendment: `62925af7e7b1768e566105962c92e7bda44e2f87`; ledger closeout: `5627b186dc348aa98d539242638d2caff08d5ccb`; A15 and review wording: `b74d44171fe2bde01f3f8486f4402421d50402f6`. See their task ledgers for tests and limitations.
- Studio fetched `origin/main` `baa9ae18b2aeb890585c5f3c399eef5fe94641b1` read-only; its recovered-style and 1929 second-pass ledgers are linked from the handoff. The sample verdict and approved 1929 brief are owner-reported in this transition, not independently recovered from a private message.
- Existing friction 84, 155 and 156 already record the ASR bound and handoff-start adjustment and resolutions. New friction 157–162 record the remaining six distinct categories without duplicating those rows.
- Documentation draft initially failed its stage-line `Done criterion:` and literal scope-header checks; exact friction searches found no prior matches. Restored the existing required structure without weakening tests; 12/12 documentation tests passed.
- Studio merge evidence: availability-aware adapter `2fbc860200910c1c38eb1eb02916eace1c94f3d3`, 1929 first availability `943d3cd896c0a8e655d1105b654f811833c6d845`, second availability `04d4b5434e801faa2375ac726f17d1e243e7a7bb`; the recovered-style delivery is present on Studio main `baa9ae18b2aeb890585c5f3c399eef5fe94641b1`. Those are historical references, not fresh owner acceptance or source clearance.
- Appended only L263–L266 by `scripts/append_lesson.py`, commit `64c0465fc390f968ae1d610a90a136a8f72787ec`; previous 262 entries byte-identical, derived index and pins updated together, append and history proofs PASS. Earlier L57 and L202 are preserved as historical guidance; the new lessons cover craft-name search and the later safe five-gate decision, not a retroactive rewrite.
- The sandbox was remounted from `/vercel/sandbox/data` to `/data`; old generated dependency links and activation paths made the first acceptance run fail (`ran=675 failures=2 errors=22 skipped=1`) despite a matching EP2. Friction 114 records this class. Repaired only those generated links, activation file and the comparison worktree Git binding, then bootstrap verified the locked dependencies. No provider was called and no test was weakened.
- At `64c0465fc390f968ae1d610a90a136a8f72787ec`, documentation `Ran 12 tests ... OK`; acceptance `ran=811 failures=0 errors=0 skipped=0`, 34/34 suites; frozen EP2 PASS, SHA-256 `05b3d4266481a1e1ee9cdd79476f34033e067dd630caf672c441ea238d4e40a4`, 19,633,404 bytes, 34 identical historical entries, one pre-existing gap. Extended, same-main `b74d44171fe2bde01f3f8486f4402421d50402f6` and task HEAD: each `ran=1444 failures=2 errors=89 skipped=0`, 34/54 suites; 91 suite-qualified failure identities matched exactly, none added or removed. Extended itself is failing. The later closeout changes only this ledger.
