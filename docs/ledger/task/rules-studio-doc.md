# Studio document rules — task ledger

- Goal: document the owner's document-shot rules, seven missing Studio rules and the C13 credential precedence; no Studio or runtime code changes.
- Planned: push task branch first; verify the README conflict read-only; add rules; run documentation and acceptance tests; merge and delete the task branch.
- Started from main `959b289cda3f19b8869ed770f6ac9d03c09cfe58`; created and pushed `task/rules-studio-doc` first.
- Read Studio `README.md` on main via GitHub HTTP 200. Its setup text says to supply the token in the environment without putting it in a file. The owner's newer C13 decision takes precedence: Studio README must be brought into line with C13; Studio was not modified in this documentation-only task.
- Added S31–S35 for document shots and automatic-check requirements, S36–S42 for the seven Studio rules and S43 for README credential consistency; clarified S01 precedence. Rules require future automatic enforcement but this documentation task does not implement or verify those Studio checks.
