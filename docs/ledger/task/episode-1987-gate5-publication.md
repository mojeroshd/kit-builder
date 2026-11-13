# 1987 Gate 5 private route-test draft

## Goal and scope

Step: PROJECT.md Real Episode 1, Gate 4 MVP closeout and private Gate 5 draft. Reuse: [owner decision](../../DECISIONS.md#2026-11-13--1987-gate-4-mvp-route-closeout-and-private-gate-5-draft), `scripts/publication_step.py`, `scripts/test_publication_step.py`, thumbnail policy, channel and story guides, [2008 Gate 5 ledger](2008-gate5-publication.md), Studio SRT caption delivery and Kit publication package validator catalog rows, and the private 1987 handoff. Risk: a handoff-timed SRT is not a rendered full-episode subtitle; sample credits and estimated timings cannot establish full-video rights or exact acoustic onset.

## Progress

- Started from Kit main `a075049434c343c9ee2f11709bf68606df023de9`; Studio branch `affe49893158659c443275f7742ce72ccf105aab`. Task branch was pushed before editing. Owner's verbatim route-test closeout and runbook decision were recorded; no full video or public publication is authorized.
- GitHub API independently identified both repositories as private and the handoff as a prerelease; downloaded handoff checksum and ZIP integrity passed. Studio sample release metadata identifies render commit `ece1a534a39429c497d28ddd2fc3c0307bc86c20`; its notes and credits were downloaded and matched SHA256SUMS. The onset-validation hash is owner-supplied and documented by the Studio ledger, not independently downloaded in this task.

## Friction search

Fresh sandbox had no previous checkout or persisted token, so the existing attached file was re-uploaded and the standard bootstrap used. An attachment-upload call first used a mistyped ID and returned `file not found`; the correct ID worked; `run.py friction` found no match. L123 and L200 cover invocation/setup, L69/L237/L296 cover estimated caption timing, L277 covers music credits, and L284 distinct primary claims. No new lesson yet.

## Resume here

Verify the pinned handoff with the producer verifier; prepare a word-for-word 96-cue handoff-clock fixture and supported editorial draft; run the requested publication, documentation, default and same-main extended tests; push passing steps. Merge Kit under C40 only after tests pass and no new extended identities are found. Studio owns its separate 96-shot work and C41 follow-up; never claim a complete render, public rights or publication. The setup token is stored outside the checkout; no provider keys or other owner attachments are needed for this private offline draft.
