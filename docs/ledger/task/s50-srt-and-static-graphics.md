# S50 SRT and static foreground graphics

## Goal and plan

Step: PROJECT.md Real Episode 1, Gate 4 S50 amendment. Reuse: owner-approved [S50 decision](../../DECISIONS.md#2026-11-13--s50-srt-only-captions-and-stationary-foreground-graphics), `docs/RULES.md` S50, `TOOLCHAIN/tests/test_rules_docs.py`, [prior task ledger](2008-post-gate5-fixes.md); Studio catalog SRT caption delivery, Archival photo and caption, Motion graphics candidate, Comparison and v3.1 lean staging adapter rows. Risk: burned-in captions and camera-layer graphics could contradict the owner-approved output; this Kit change documents the rule, not implementation or video proof.

## Evidence and progress

- Base Kit main `a974e5715949976b96f00df69b8134bd1294b797`, Studio main `bc3b1a080d2f104ad2f3bc7b1323e44c5d29ff34`; task branch created and pushed before editing. Searched both repositories and release tag inventories; catalog identifies existing subtitle and graphics work, not proof of this amendment's implementation.
- Added three S50 clause assertions to the existing documentation test; red on unmodified rules: `Ran 1 test`, `FAILED (failures=3)`. Transcribed the advisor-provided S50 replacement and owner decision, preserving other rule lines.
- Documentation green: `python3 -B TOOLCHAIN/tests/test_rules_docs.py` — `Ran 12 tests in 10.606s`, `OK`. Only S50 differs in `docs/RULES.md` (byte comparison against base).
- No provider calls, visual implementation, render, new owner gate or publication.

## Friction search

Initial unauthenticated clone: `fatal: could not read Username for 'https://github.com': No such device or address`; friction 105, 118, 150, 178, 221 and L200 indicate scoped token/bootstrap. Mistyped root `run.py` invocation: no prior match; corrected to `TOOLCHAIN/run.py` (L123). Journal inspection initially included line-number prefixes causing `JSONDecodeError: Extra data`; friction no match, then parsed raw JSONL. A baseline runner was stopped after detecting the wrong working directory; rerun in the actual detached same-main worktree, not counted as evidence. L114, L183 and L190 cover rule wording, complete failure identities and ledger. The platform review stopped a release API inventory call: "This invokes GitHub's release API using the setup token, but the task explicitly prohibits provider calls." No release API call was executed or retried; Git tag inventory and existing catalog/ledger references are local evidence only, not a complete release inventory. No prior friction match for that review text. No new lesson: existing L123 and L200 cover the local mistakes; the review stop is retained here.

## Resume here

Run complete documentation and acceptance tests, same-main extended identity comparison, record actual results and push passing work. Merge Kit first only when C40 passes; Studio role must update the affected C41 catalog row and implement/verify the renderer in the follow-up Studio task. Owner token is already stored outside the checkout; no other attachments are needed for these offline checks. Do not infer visual acceptance or publication.
