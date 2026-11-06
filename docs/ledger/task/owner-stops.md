# Owner stops

- Goal: two owner messages for the four separately recorded, hash-bound Text Lock, audio-plan, listening and export scopes; preserve all gates and restore invalidation. Record the owner’s standing merge approval as C40.
- Baseline: main `1337a909699e42b36238e412dbc63f7fb40635ef`; bootstrap in fresh sandbox passed; EP2 rebuild SHA-256 `05b3d4266481a1e1ee9cdd79476f34033e067dd630caf672c441ea238d4e40a4`.
- Cleanup: remote `task/sandbox-bootstrap` at `47154b2ad88246a3c0b847a904df8405557c9f5f` was an ancestor of main and was deleted. New `task/owner-stops` was pushed before work.
- Plan: preserve and test independently scoped records from each actual message, preview exact plan and export inputs before the corresponding approval, reject wrong hashes, maintain restore invalidation; update the README, run documentation and acceptance tests and compare legacy failures with main before merge. Run EP2 rebuild before every push.
- Design risk: the current auto-plan hashes the narration export, which hashes the Text Lock receipt and hence the actual owner review message. A plan hash placed in that same message is circular. Export inspection currently requires accepted listening. Both previews must avoid granting or fabricating approval, and execution must recheck the exact approved inputs.
- Step 1: C40 added verbatim under Common under explicit task authority; documentation test `Ran 6 tests ... OK`. Commit identity: git log for this ledger.
