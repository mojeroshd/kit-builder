# Cleanup test registration and narrowed proposal

Step: PROJECT.md Backlog “Repository cleanup”; owner-directed check before any deletion.

Reuse: [prior reclassification and proposal](cleanup-deletion-proposal.md), fixed acceptance registry and `front_acceptance.py`, current `front_text`, `front_research`, `audioflow.owner_audio`, pinned EP2 and the four previously proposed test files. Starting main `2b20c67c98e4e3e19acdc3d48728a71e9276d333`; branch `task/cleanup-test-registration`. No real deletion.

Plan: run each existing test file on current main, offline; register all passing current-code tests without dropping existing selections; document precise failures and target code; run documentation and acceptance including pinned EP2; merge under C40; ask one owner decision only for the resulting obsolete-file proposal.

- `test_front_ku1.py`: 19/19 PASS, zero skips; directly exercises current draft, owner review, text lock/export and research stop code with synthetic fixtures. All 19 original test methods are appended to the active boundary; fixed suite identity count/digest `19` / `02125065e046aa95134952c1f8620fcb195605ffcf4dd40ae1d302a3656efdbb`. Every prior boundary row and non-test field is unchanged. Keep the file.
- `test_front_ku2.py`, `test_front_ku2_simple.py`, `test_ku3_research_policy.py`: each fails at import with `ModuleNotFoundError: No module named 'front_ku2'`; no individual test method ran. They contain 16, 5 and 5 methods respectively. The second also imports `front_ku2_simple`; the third references `SYSTEM/config/research/ku3_discovery.yaml`; all three dependencies are absent from current tracked main. Search of reachable history did not establish when or whether those modules were removed. These are obsolete as runnable tests, not proof that their policy concepts are obsolete or covered by the current code. Full offline logs preserved locally under `/data/cleanup-test-registration/`; per-file details and three-file proposal are recorded in the updated proposal.
- Initial standalone EP2 rebuild PASS: SHA-256 `05b3d4266481a1e1ee9cdd79476f34033e067dd630caf672c441ea238d4e40a4`, 19,633,404 bytes and 34 identical historical entries. Test-run network was disabled with the standard acceptance runner's Python socket guard; no provider calls.

- Documentation test PASS: 7/7. Full acceptance PASS: 708/708 tests, 28/28 suites, including all 19 newly registered K-U1 tests. Acceptance EP2 rebuild PASS with the pinned SHA-256 above, 34 identical historical entries and one pre-existing gap.

## Resume here

Registration evidence is pushed, and L250 records the tested lesson on checking unselected tests. Rerun documentation and acceptance including EP2, then merge under C40 and delete the task branch. Request the owner's decision only on the three-file proposal; do not delete a proposed file without a separate actual approval. No silver project replay or public action.
