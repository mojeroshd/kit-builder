# Advisor review-template wording alignment

Step: PROJECT.md Stage 4, fixed video-review procedure. Reuse: existing `docs/RULES.md` S50 (2), `docs/RUNBOOK.md` video-review prompt and Studio catalog timeline and motion-graphics rows.

## Goal and plan

Align A15 and item 9 of the existing review prompt with the advisor's exact wording, with all other prompt and rule text unchanged. Verify exact whole-file replacements and run documentation, acceptance and same-main extended non-regression checks before merging under C40. No video render, provider call, owner consent or episode-branch change is in scope.

## Resume here

If `task/review-template-wording` is unmerged, verify the final committed HEAD against main and finish the recorded test gates before merging. If it is merged, the two-wording documentation task is complete. The initial branch base is `5627b186dc348aa98d539242638d2caff08d5ccb`.

## Completed checks

- Replaced only the two advisor-supplied strings; byte-for-byte comparison to base showed every other byte in both files unchanged.
- Documentation suite: `Ran 12 tests ... OK`. Full default acceptance and the same-main extended failure-identity comparison remain to be run at the committed HEAD.
- Existing review guidance and Studio catalog were reused; no new reusable lesson was found, no gates were changed, and no render or provider request was made.
