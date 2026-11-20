# Reconcile gate rules with the full-autonomy directive

Goal: rewrite every standing rule passage that conflicts with the owner's full-autonomy directive (DECISIONS 2026-11-19, refined 2026-11-20) so owner-approval gates read as internal quality checks; keep the sensitive list (deletions; unsolvable blockers) and the daily publication cap explicit; change no pipeline code and weaken no technical quality gate.

Plan:
1. Read the directive and the flagged-conflicts list in the 2026-11-19 full-autonomy DECISIONS entry.
2. Grep both repos for siblings (owner approval / acceptance / witness preconditions on a production stage or an upload).
3. Rewrite the conflicting passages in kit docs/RULES.md, docs/RUNBOOK.md, docs/CHANNEL.md and Studio lean-render/README.md + AGENTS.md.
4. Record one DECISIONS entry listing each change; note deliberately unchanged passages with reasons.
5. Run the rules-docs tests, commit, merge to main per C40/C41 (kit first), push, verify with ls-remote.

Completed steps and results:
- Kit docs/RULES.md: C06, C16, C17, S29, A05, A15, C38, K06, K25 rewritten (see the 2026-11-20 DECISIONS entry "Gate rules reconciled with the full-autonomy directive" for the per-rule summary).
- Kit docs/RUNBOOK.md: full-render paragraph, Gate 2 view, Gate 4 view, Gate 5 view rewritten.
- Kit docs/CHANNEL.md: operations render clause rewritten.
- Studio lean-render/README.md: render-round intro, steps 1/3/4, layout-geometry note, full-stage dry run, chunked-render opening, chunked step 6, Owner review method section rewritten.
- Studio AGENTS.md: "scoped approvals" line rewritten; pre-1080p review pointer aligned.
- Left unchanged with reasons recorded in the same DECISIONS entry: the register's historical owner-acceptance lines (append-only, C43), C42 backlog scope rule, RUNBOOK witness/consent mechanics and comment-collection scoped grants (pipeline code; asserted by the docs tests), S50 (1) check-list governance, C29/K02 restore mechanics, C35, ADVISOR_HANDOFF status snapshot, Studio CATALOG verdict register.
- Tests: `python3 -B TOOLCHAIN/tests/test_rules_docs.py` — 12 tests, OK (run on the reconciled tree, including after the DECISIONS entry was appended). No test encoded an old conflicting rule; no test changed. Studio has no documentation test; grep confirms no Studio code or test asserts the replaced approval strings.
- Step: roadmap maintenance (documentation consistency). Reuse: the 2026-11-19 flagged-conflicts list as the worklist; existing rule format and numbering preserved.
