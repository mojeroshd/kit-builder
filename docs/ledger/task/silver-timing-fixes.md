# Silver timing fixes — isolated transfer

Step: transfer the two owner-approved silver timing fixes to main, without merging the episode branch.

Reuse: isolated commits `fc0a01b` and `302881d`, their tests, frozen EP2, friction rows 84, 155 and 156, and `docs/ledger/task/silver-publication-package.md`. Source branch `task/first-episode-silver-research` remains untouched. Starting main `1d1eb093f43e8fcee9f8c58eecd52f581fa01c8a`. The owner explicitly approved the transfer in the current chat, followed by the instruction to merge these two fixes and tests.

Plan: transplant only the v3 one-third-second start-order bound and v3.1 handoff-only projection with the original tests; retain strict legacy v2, exact grant bindings, and unchanged source audio/timing. Run focused tests, docs and acceptance including pinned EP2, update related friction resolutions, and merge under C40.

- Transplanted only the source code and tests from `fc0a01b` and `302881d`; no episode ledger was copied. Main lacked the earlier strict-v2 test, so it was retained alongside the three new v3 tests. The legacy validator and v2 handoff source remain byte-unchanged. `tolerant_v3.py` differs from `tolerant.py` only in the approved bound, disclosure and adjacent-word start tracking. The projection requires the exact existing project/epoch/input-bound owner grant and does not alter accepted source words.
- Focused offline tests: Groq acquisition `Ran 16 tests / OK`; v3.1 handoff `Ran 9 tests / OK`; projection `Ran 7 tests / OK`. New tests were run explicitly; the pre-existing accepted suite registry was not changed. No modified timing source files occur in the current runtime pin manifest.

- Exact-byte comparisons PASS for all seven transplanted source/test files; frozen `tolerant.py` and `front_handoff_v2.py` match starting main. Documentation 7/7 PASS; acceptance 673/673, 26/26 suites PASS; EP2 rebuild PASS, 19,633,404 bytes, SHA-256 `05b3d4266481a1e1ee9cdd79476f34033e067dd630caf672c441ea238d4e40a4`; historical comparison PASS, 34 identical entries.
- The three related friction resolution columns now point to the implementation and this ledger. The new focused tests are not included in the existing fixed-identity acceptance selection; they passed when run explicitly. No suite selection or approval gate was weakened.

## Resume here

Checks passed. If this task branch is still unmerged, push it and merge under C40, then delete only this task branch; otherwise await the separately sent cleanup task. Keep the rest of the episode branch unmerged. No render or public action.
