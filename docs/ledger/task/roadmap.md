# Roadmap — task ledger

Goal: make `PROJECT.md` the single roadmap, preserving every open item and backlog item. Base `cd46057c000ed149472ea6f7ec2ba74ac1f3fe13`; branch `task/roadmap` was pushed before edits; checkout realpath `/data/handoff-words-work/kit-sandbox/kit-builder`.

Step: roadmap creation. Reuse: `PROJECT.md`, `docs/ADVISOR_HANDOFF.md` ordered work and backlog, `docs/ADVISOR_START.md`, A03/C41, and Studio catalog rows for Lean document, Archival photo, Route map, Timeline, Date and number, Comparison. Searched both repository trees and release metadata; matched the existing private rehearsal-02 v3, lean4 and lean-doc3 releases. No reusable visual or tool changes; Studio catalog does not need a row update.

Plan: preserve the existing pointer line; place all stages, current step and backlog in `PROJECT.md`; keep handoff Decisions and point to the roadmap; add the requested C42/A03 and advisor-entry changes; reconcile obsolete active pointers under C33; update the documentation classification without weakening its checks. Run the documentation test, EP2 rebuild, acceptance and same-main legacy failure-ID comparison before merge.

Reconciled active pointers in `README.md`, `STATUS.md`, and A09 under C33; the required original pointer line in `PROJECT.md` is preserved and the handoff now points back to the roadmap. The four backlog bullets and two off-stage open items were checked verbatim; Decisions were checked unchanged. Ordered items for templates, Rehearsal 03/v3.1 and licensing were mapped to stages 2–4. No new lesson: L184 already covers documentation category/scope invariants. The documentation test initially failed because `PROJECT.md` was still classified as a short pointer; it is now classified as the one active roadmap and the test checks its structure and routing. An initial acceptance invocation used an unsupported `--report` option and exited before running tests; the correct `--out` invocation is used below.

## Results

- Implementation commit `a27e3b4` and wording correction `4e7d3c1` were pushed. Documentation test: 6 PASS; the new stage-evidence assertion first caught an unlabeled evidence link and was corrected by explicitly labeling it. The pointer-category failure and this structural fix fall under existing L184; no duplicate lesson.
- EP2 offline rebuild PASS: SHA-256 `05b3d4266481a1e1ee9cdd79476f34033e067dd630caf672c441ea238d4e40a4`, 19,633,404 bytes, historical comparison PASS (34 identical entries), `EXPORTED_WITH_GAPS` with one gap.
- Acceptance on `4e7d3c1`: 646 tests, 0 failures/errors/skips, 25 suites passed. Main versus `4e7d3c1` legacy: 1276 tests on each, 91 failure IDs on each, zero new and zero removed; both have 2 failures and 89 errors. Legacy remains known debt, not a passing suite.
- The only post-test changes will be this results ledger; documentation and EP2 checks are repeated with the final ledger. No provider, real project export, or publication was performed. Studio catalog unchanged: this task changes no reusable visual or tool.
