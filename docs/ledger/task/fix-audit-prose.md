# fix/audit-prose — audit prose-rules fix (fixer B)

Goal: owner order 2026-12-10, audit findings 3, 4, 7a, 10 (prose rules):
visibility decision + K09/P6/RUNBOOK release rules; six-category flip prose
(C03/C16/A15, STAGE_RULES era gates, F7/F8 mandates removed); cadence
3 long/week + daily Short; batch sweep (voice cap one number, no SFX/horn,
K01/K08 current pipeline, S26 Playfair, PROJECT roadmap, C22/A14 report
form); DECISIONS template 'active wording replaced:' + banned-phrase
fixtures in TOOLCHAIN/tests/test_rules_docs.py.

Plan: sparse worktree off origin/main 345e6615; STAGE_RULES in its own
commit (gate-file integrity); rest in one commit; push branch, no merge
(coordinator merges).

Steps:
- STAGE_RULES era gates to flip reality (own commit, five-move message).
- RULES/CHANNEL/DOCTRINE/ADVISOR_HANDOFF/PROJECT/RUNBOOK/DECISIONS prose.
- test_rules_docs: SUPERSEDED_PHRASES fixtures + voice-cap parity = attempts.
- Verify: targeted unittest methods + classification/cap/superseded checks
  on touched docs (full suite is CI's; sparse worktree lacks most files).
