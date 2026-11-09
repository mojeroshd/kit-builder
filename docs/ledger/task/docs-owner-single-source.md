# Docs single-source consolidation

Step: PROJECT.md Backlog “Docs single-source”.

Reuse: `docs/ledger/task/single-rule-source.md`, `docs/ledger/task/docs-single-source.md`, C20, C33, C38, C42, A09 and `TOOLCHAIN/tests/test_rules_docs.py`. Starting main `3155ff3a2f58aeda3f7f9c52ee536a17904aaf0a`; branch `task/docs-owner-single-source`. The owner approved the task in the current chat.

Plan: preserve old-path rules as frozen history; move historical narratives to ledgers; centralize active document ownership and reconcile the comment, quota, video-review and Stage 4 language; add regression checks; run documentation, acceptance and pinned EP2 before C40 merge. Do not weaken gates, erase historical evidence, edit frozen runtime inputs or make provider calls.

Discovery: existing documentation has repeated operational cap numbers, while `front_comments.py` enforces a numeric cap in code and historical ledgers and the append-only journal preserve numbers as evidence. The owner was asked whether “all files except README” includes code and immutable historical records; independent work continues without changing them.

## Completed independent work

- `06c8b52de99f89f608d07de4e0d9a3e6793a35ea`: preserved exact old-path rule text in [frozen history](frozen-studio-old-path-rules.md), linked S50, retained mixed-rule active portions, and pointed A15 to the canonical runbook prompt. Documentation 7/7 and EP2 passed.
- Moved prior roadmap and handoff context plus specific runbook historical observations to [preserved context](docs-owner-context-history.md), leaving links. Roadmap has one line per stage; handoff is 21 lines. Clarified batch-manifest versus single-plan consent and linked quota conflict to friction 107 and Backlog without changing a gate.
- Added stage-line, handoff-line-limit and unique rule-definition tests with negative fixtures. Before the restructure, the new structure test failed on the old multi-line stages and long handoff; after, documentation passed 9/9.
- On checkpoint `c6bd5a4fb4b63c3d479b3658809acf4e5d41c20f`, full acceptance passed 708/708 tests and 28/28 suites; pinned EP2 matched with its one pre-existing gap.
- Consolidated the active runbook’s audio and comment-route cap literals into README, retaining old operational text in the [context history](docs-owner-context-history.md). Runbook uses named variables populated from README; code and historic records remain unchanged. Documentation 9/9. The owner clarified in the [task chat](https://app.notion.com/chat?t=4136d1a593ca800985ab00a964680095) that the cap check covers active operational docs only (rules, runbook, project, handoff and agent/start pointers); code, tests, frozen contracts, ledgers and other history retain literals. README is the single documentation source and must match code values.

## Resume here

Active-document cap consolidation was pushed at `7852127aa90a6706a323b31c0255de65a8a02491`. Implement the clarified active-doc cap check and code parity, register all new regression tests in acceptance, then run documentation, acceptance and pinned EP2; push and merge under C40 only when complete. Preserve runtime gates and historical records.
