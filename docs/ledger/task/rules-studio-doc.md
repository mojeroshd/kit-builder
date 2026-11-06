# Studio document rules — task ledger

- Goal: document the owner's document-shot rules, seven missing Studio rules and the C13 credential precedence; no Studio or runtime code changes.
- Planned: push task branch first; verify the README conflict read-only; add rules; run documentation and acceptance tests; merge and delete the task branch.
- Started from main `959b289cda3f19b8869ed770f6ac9d03c09cfe58`; created and pushed `task/rules-studio-doc` first.
- Read Studio `README.md` on main via GitHub HTTP 200. Its setup text says to supply the token in the environment without putting it in a file. The owner's newer C13 decision takes precedence: Studio README must be brought into line with C13; Studio was not modified in this documentation-only task.
- Added S31–S35 for document shots and automatic-check requirements, S36–S42 for the seven Studio rules and S43 for README credential consistency; clarified S01 precedence. Rules require future automatic enforcement but this documentation task does not implement or verify those Studio checks.
- Rules commit `bde226b`; rule IDs and credential precedence checks PASS. No test change was needed because the documentation test does not count rules.
- Documentation check: `Ran 3 tests in 0.024s` / `OK`.
- Acceptance: `{"scope": "Owner-approved Phase 1 acceptance", "ran": 626, "failures": 0, "errors": 0, "skipped": 0, "successful": true, "suites": 22, "suites_passed": 22, "handoff": {"status": "PASS", "comparison": "SHA-256 and size match the pinned document-only baseline", "sha256": "05b3d4266481a1e1ee9cdd79476f34033e067dd630caf672c441ea238d4e40a4", "bytes": 19633404, "export_status": "EXPORTED_WITH_GAPS", "gap_count": 1, "historical_comparison": "PASS", "historical_identical_entries": 34}, "report": "/data/rules-studio-doc-acceptance.json"}`
- Legacy ID comparison: main=91 branch=91 new=0 removed=0; each side ran 1256 tests with 2 failures and 89 errors, all pre-existing on main.
- Studio README and automatic document-shot enforcement were not changed or verified; this task records the rule and the C13 precedence only.
