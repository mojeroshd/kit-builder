# Reuse-first rules — task ledger

## Goal and plan

Make reuse-before-build a standing, checkable duty, with the owner's exact C41 wording and advisor entry/prompt updates. Owner complaint, verbatim in translation: "One of the biggest problems of the advisor and the agents is constant rework. They repeat work that was already done without a small search to see what we have and what we don't."

Base `8b0b480eb70fb9ae7c5acbdabf4e4ebaf85b1c89`; checkout realpath `/vercel/sandbox/data/kit-sandbox/kit-builder`. Branch `task/rules-reuse-first` created and pushed before edits. Plan: update rules and advisor entry, run the documentation test, EP2 rebuild, acceptance and same-main legacy failure-ID comparison; merge and delete only after checks pass and the required Studio catalog is available on Studio main.

## Reuse and discovery

Reuse: Studio `task/catalog` at `60aa1359fa1c80dc79b330efa7d2feff7f465150`, `docs/CATALOG.md`; Kit Builder `docs/RULES.md` C20, A03, A16, S30; `docs/ADVISOR_START.md`; journal L213. Searched both repository trees for reuse, rework and catalog, and all 5 Kit Builder and 12 Studio release metadata records for catalog/reuse/rework; none of those releases matched. Studio catalog was present on the in-progress task branch, not Studio main, at first inspection. The catalog's examples and rows remain subject to their stated old-path and licence limitations.

C20 keeps maintenance, licence checks and the canonical-source requirement; A16 retains adoption and building only uncovered work; S30 retains search priority and preference for ready templates plus real assets. The old search reminders now refer to C41. No reusable visual or tool is changed, so no catalog row needs changing. No tracked reference to the old hashes of the two changed docs was found.

Main legacy baseline: `ran=1268 failures=2 errors=89 skipped=0 suites=44 suites_passed=24`; compare exact failure IDs after edits. This baseline is not a passing legacy suite.
