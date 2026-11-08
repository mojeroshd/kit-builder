# Graphic timing and stability rules

Step: PROJECT.md Backlog: two permanent rules, owner-approved in chat today.
Reuse: C35 route for permanent rules; `scripts/append_lesson.py`.

## Resume here

BLOCKED: C35 reserves additions to `docs/RULES.md` to the advisor; the named Kit Builder role cannot add the rules. S50 also says visual feedback changes template parameters only and never adds gates, while the requested exact rules add release-blocking checks; S50 requires reconciliation by the advisor and this task prohibits changing any other rule or gate. Owner approval is already stated; do not write approval on the owner's behalf. The two owner-reported lessons L239 and L240 were appended at `6e9885eb110ce2b4e13f88cba0dee054d829b991`; proposed checks were not tested or implemented. No merge until the task definition is met; the branch is pushed.

## Requested exact rules (proposals only, not active)

1. "No number, year, name or label in any graphic, map, chart, timeline or caption may become visible before its word is spoken, using the same word timings as captions (one-frame lead allowed). Each renderer must enforce this with an automatic pre-render check; a failure blocks the release."
2. "Text and numbers in any graphic must not jitter, shimmer or drift unless the motion is intended: text sits on its own layer outside scaling/drifting camera layers, on whole-pixel positions, with tabular digits for changing numbers. Each renderer must enforce this with an automatic frame check; a failure blocks the release."

The owner attributes repeated defects across rounds to scene-local fixes with no rule or check. Both lessons explicitly mark recurrence and root cause as owner-reported and not independently verified; the Studio caption fixture passed for its sampled bounds and is not evidence of every graphic. Studio's accepted word times may be estimates, not measured onsets. The requested one-frame lead is an explicit exception to a literal never-before-spoken interpretation; do not silently remove it.

## Setup and evidence

Main after rollback and fetch: `c44292019b3c1bfbeb3065f91d386e0ebaa4d6f8`. Preserved the stale ignored dependency links and activation outside the checkout and reran bootstrap successfully. Created and pushed `task/permanent-rule-lessons` before edits. Appended two records with the mandated script; append-only and derived-pins proof passed, prior 238 journal entries preserved. Documentation: 7/7 PASS after the append. Source evidence: [Studio caption-timeline ledger](https://github.com/mojeroshd/studio/blob/45d5ebf/docs/ledger/task/rehearsal-03-captions-timeline.md), [Studio captions2 ledger](https://github.com/mojeroshd/studio/blob/2599136/docs/ledger/task/rehearsal-03-captions2.md), and the owner's current chat. No provider requests.

## Verification of the partial branch

After the lesson and proposed-backlog commits, documentation passed 7/7; acceptance ran 673 with 0 failures, 0 errors, 0 skips and 26/26 suites; pinned offline EP2 rebuild PASS with SHA-256 `05b3d4266481a1e1ee9cdd79476f34033e067dd630caf672c441ea238d4e40a4`. Same-main full legacy comparison against `c44292019b3c1bfbeb3065f91d386e0ebaa4d6f8`: each ran 1,303 with 2 failures and 89 errors; L183 suite-qualified IDs 91 versus 91, 0 new and 0 removed. Legacy remains non-passing known debt. These tests do not implement or validate the proposed renderer checks, and they do not resolve the C35/S50 blockers.
