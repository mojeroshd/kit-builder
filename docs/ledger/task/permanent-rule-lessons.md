# Graphic timing and stability rules

Step: PROJECT.md Backlog: two permanent rules, owner-approved in chat today.
Reuse: C35 route for permanent rules; `scripts/append_lesson.py`.

## Resume here

The advisor supplied the exact S50 closed-list text and resolved C35: Kit Builder commits the advisor-authored text. The owner explicitly approved both checks; the advisor clarified that they enter under S50(1), not feedback under S50(2). Frictions 152 and 153 were recorded first in commit `42fa9d1936d4d521a5bccb124af60a83f63ffcc4`; they link respectively to unchanged lessons L239 and L240. The exact supplied insertion was added to S50 with the rest byte-identical. Documentation, acceptance and same-main legacy comparison passed; merge under C40. After merge, the renderer checks remain separate Studio implementation work. They were not implemented or tested in this documentation task; do not claim enforcement.

## Resolution and limitations

Earlier this branch stopped because C35 reserves additions to the advisor and S50(2) forbids new gates from visual feedback. The advisor's continuation explicitly authored the text and clarified the owner's separate approval under S50(1). The prior separate proposed rules are not retained: S50 is the sole active wording. Friction 152 records the owner-reported early `$48,000` bar; friction 153 records owner-reported graphic text jitter. Neither observation nor the attributed repeated scene-local root cause was independently verified here. Captions' word times may be estimates, not measured onsets. A one-frame lead is explicitly allowed. No accepted render, renderer code, other rule or gate was changed.

## Setup and evidence

Main after rollback and fetch: `c44292019b3c1bfbeb3065f91d386e0ebaa4d6f8`. Preserved the stale ignored dependency links and activation outside the checkout and reran bootstrap successfully. Created and pushed `task/permanent-rule-lessons` before edits. Appended two records with the mandated script; append-only and derived-pins proof passed, prior 238 journal entries preserved. Documentation: 7/7 PASS after the append. Source evidence: [Studio caption-timeline ledger](https://github.com/mojeroshd/studio/blob/45d5ebf/docs/ledger/task/rehearsal-03-captions-timeline.md), [Studio captions2 ledger](https://github.com/mojeroshd/studio/blob/2599136/docs/ledger/task/rehearsal-03-captions2.md), and the owner's current chat. No provider requests.

## Verification of the partial branch

After the lesson and proposed-backlog commits, documentation passed 7/7; acceptance ran 673 with 0 failures, 0 errors, 0 skips and 26/26 suites; pinned offline EP2 rebuild PASS with SHA-256 `05b3d4266481a1e1ee9cdd79476f34033e067dd630caf672c441ea238d4e40a4`. Same-main full legacy comparison against `c44292019b3c1bfbeb3065f91d386e0ebaa4d6f8`: each ran 1,303 with 2 failures and 89 errors; L183 suite-qualified IDs 91 versus 91, 0 new and 0 removed. Legacy remains non-passing known debt. These tests do not implement or validate the proposed renderer checks, and they do not resolve the C35/S50 blockers.

## Final verification

Friction 152–153 were committed first as `42fa9d1936d4d521a5bccb124af60a83f63ffcc4`; S50 insertion and removal of separate draft rule text were committed as `bdcd1638e8ead5dd4d03e6cb813b8b012206e88d`. An exact-byte proof established that removing the advisor-supplied insertion from current `docs/RULES.md` reproduces the pre-edit file. Documentation passed 7/7. Acceptance ran 673 with 0 failures, errors or skips (26/26 suites); pinned offline EP2 rebuild passed with SHA-256 `05b3d4266481a1e1ee9cdd79476f34033e067dd630caf672c441ea238d4e40a4`. Final branch legacy ran 1,303 with 2 failures and 89 errors; compared against the retained same-main `c44292019b3c1bfbeb3065f91d386e0ebaa4d6f8` baseline, 91 versus 91 suite-qualified failure IDs, 0 new and 0 removed. Legacy is not passing. No provider calls or renderer changes were made.
