# Sweet-Spot runtime alignment

Step: Stage 5, routine production; repair existing project restore and route diagnostics.
Reuse: owner-accepted 1987 route-test closeout; Studio catalog Kit route view, Kit checkpoint and restore, Kit v3.1 consent packets; existing checkpoint, current-consent and native Text Lock validators. Searched both repositories and Kit releases for consent, checkpoint, restore and route; no new dependency.

## Goal and plan
Repair portability, checkpoint audio reporting, v3.1 Text Lock binding, and command discovery without altering the 19 producer-bound files or inventing owner approvals. Synthetic fixtures only; no provider, render or publication.

## Friction search
`run.py friction` searched `Expired current consent record`, `Fresh bounded owner consent required after restore/rebuild`, `invalid front command`, `master audio NOT supplied`, and the synthetic test import error. Relevant prior records 211 and 148; lessons L293, L301–L303 and L307. Guard the existing exact receipt and audio evidence; never infer a new approval. A focused first run reproduced stale-epoch rejection, missing front policy/master, missing v3.1 binding, and a missing route target; direct legacy consent module import was unavailable in the unbuilt role tree, so coverage was placed in the active front test instead.

## Implementation
- Project and exact payload bind existing unauthenticated cooperative consent; paths and elapsed 24-hour dispatch window do not invalidate it. Record structure, project creation time, future-time rejection and action/artifact checks remain.
- Front grants with valid project identity and original scope survive epoch change when present; restore status distinguishes retained grants from absent grants. Front-stage checkpoint archives intentionally exclude `.front-runtime`; a new destination with no grant still needs the standing decision recorded. Receipt-specific epoch checks in protected files remain unchanged; no extra approval or provider permission is inferred.
- General front checkpoints include recognized master WAVs and set `front_policy`; restored audio reports only archive-hash-verified bytes or separately supplied hash-bound bytes; contradictory master bindings are not described as verified. Non-front legacy exclusions remain. Native Text Lock verification also applies to v3.1 projects with an export.
- Route parser substitutes shell variable placeholders and checks v3.1 dispatch targets, including the scope-specific consent-packet implementation.
- Current consent's existing runtime and role pins were stale at baseline (`0ef029...` vs source `3b36d8...`); updated only touched-source pins to the new bytes, including corresponding module hashes and applicable role locks.

## Verification
- Focused regression: `python3 -B -m unittest TOOLCHAIN.tests.test_front_milestone2.FrontM2.test_fresh_consent_after_restore TOOLCHAIN.tests.test_front_milestone2.FrontM2.test_checkpoint_same_state_deterministic TOOLCHAIN.tests.test_front_route.RouteView.test_documented_command_resolves_actual_dispatch_target TOOLCHAIN.tests.test_restore_script_v30_2_3.RestoreScript.test_reconstructs_from_export_not_filename_guess` — `Ran 4 tests ... OK`.
- `python3 -B -m unittest TOOLCHAIN.tests.test_rules_docs` — `Ran 12 tests ... OK` (before lesson append).
- `python3 -B TOOLCHAIN/run.py test` — `ran: 873, failures: 0, errors: 0, skipped: 0, successful: true; suites: 37/37; handoff: PASS`; a final rerun is required because edits overlapped that run.
- Additional direct module run accidentally included two quarantined tests: `Ran 141 tests`, 1 failure and 1 error. The existing reset fixture reported `BLOCKED_RECIPE_DRIFT` for missing `SYSTEM/assets/production/runtime-profiles/proven-svg-4.0.534/package.json`; the byte-lock fixture `tests/fixtures/restorefix/protected-v3021.json` was absent. Neither was the requested active acceptance suite. Searched both verbatim friction messages; no matches. The focused v3.1 binding test passed independently.
- Protected producer files: 19/19 unchanged versus `38a6d3e9a97cbdd47a83ebbb165a0d5197a10c19` (`git diff --exit-code`); no protected source touched.
- Lesson `L310`: `python3 -B scripts/append_lesson.py append --input ...` and `python3 -B scripts/append_lesson.py verify --commit c101a8ce5aedbc34a6a999ea37be85498069ebbc` — `append-only proof: PASS; previous_entries=309 added=1`. History verification: `append-only history: PASS; append_commits=103` before this append.
- Implementation commits: `45537642c653178830b925506f152f891711a006`, `db207a1` (conflicting embedded/external audio binding), `96f0a45` (retained-grant status). The post-lesson active run at `db207a1` returned `ran=873 failures=0 errors=0 skipped=0 successful=true; 37/37 suites; handoff PASS`. The later retained-grant focused test: `Ran 1 test ... OK`. Final active and documentation checks below were run against the later code; the subsequent change records their results only.
- No owner gate was executed or newly approved; all four relevant implementation paths were tested offline with synthetic data.

## Final tests on implementation and lesson commits

`python3 -B -m unittest TOOLCHAIN.tests.test_rules_docs`:

```text
............
----------------------------------------------------------------------
Ran 12 tests in 10.117s

OK
```

`python3 -B TOOLCHAIN/run.py test`:

```json
{"scope": "Owner-approved Phase 1 default acceptance", "selected_registry_tests": 756, "selected_research_tests": 117, "ran": 873, "failures": 0, "errors": 0, "skipped": 0, "successful": true, "suites": 37, "suites_passed": 37, "handoff": {"status": "PASS", "comparison": "SHA-256 and size match the pinned document-only baseline", "sha256": "05b3d4266481a1e1ee9cdd79476f34033e067dd630caf672c441ea238d4e40a4", "bytes": 19633404, "export_status": "EXPORTED_WITH_GAPS", "gap_count": 1, "historical_comparison": "PASS", "historical_identical_entries": 34}, "report": "/vercel/sandbox/data/kit-sandbox/kit-builder/TOOLCHAIN/.build/front-test-results/20261114T073407002607Z.json"}
```

The only subsequent change was this ledger evidence; the documentation check was rerun on the completed ledger before merge. The default handoff rebuild reports one documented gap, not production acceptance. No new releases or project assets were created.

## Not checked / risks
No live provider calls, real owner decisions, public publication, production restore, or extended legacy suite. Runtime grants are not transferred inside front-stage checkpoints; the agent must re-record missing grants from the standing decision, and separate pinned receipt-specific checks still apply. Consent records are cooperative and unauthenticated, not cryptographic signatures.

## Source integrity

`current_consent.py` `7f2b672c247298e847bfe16f02993617c93bcdbcaa6a2980bb1144ba278941f3` (8288 bytes); `front_safety.py` `f82b88d67c9bf774d4a0eb4e4e48a12a47ebb97b35e8c7dd1f3dc5dd0404a0e3` (16758 bytes); `checkpoint.py` `568691975d42e6cbb8c0f45329049c008c20a9feccee7f7a50e9234a61f6aaef` (20862 bytes); `front_route.py` `16b560570c788d9f6de405e45acd1b48dad157f0dfe47a87ead682e55e56007e` (15426 bytes).
