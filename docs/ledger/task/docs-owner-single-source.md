# Docs single-source consolidation

Step: PROJECT.md Backlog “Docs single-source”.

Reuse: `docs/ledger/task/single-rule-source.md`, `docs/ledger/task/docs-single-source.md`, C20, C33, C38, C42, A09 and `TOOLCHAIN/tests/test_rules_docs.py`. Starting main `3155ff3a2f58aeda3f7f9c52ee536a17904aaf0a`; branch `task/docs-owner-single-source`. The owner approved the task in the current chat.

Plan: preserve old-path rules as frozen history; move historical narratives to ledgers; centralize active document ownership and reconcile the comment, quota, video-review and Stage 4 language; add regression checks; run documentation, acceptance and pinned EP2 before C40 merge. Do not weaken gates, erase historical evidence, edit frozen runtime inputs or make provider calls.

Discovery: existing documentation has repeated operational cap numbers, while `front_comments.py` enforces a numeric cap in code and historical ledgers and the append-only journal preserve numbers as evidence. The owner was asked whether “all files except README” includes code and immutable historical records; independent work continues without changing them.

## Resume here

Finish safe consolidation and regression tests. Resolve the cap-scope question before claiming the requested literal-only invariant; preserve runtime gates and history. Run all required checks, push each passing step and merge under C40 only when complete.
