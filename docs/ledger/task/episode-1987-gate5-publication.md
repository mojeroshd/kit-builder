# 1987 Gate 5 private route-test draft

## Goal and scope

Step: PROJECT.md Real Episode 1, Gate 4 MVP closeout and private Gate 5 draft. Reuse: [owner decision](../../DECISIONS.md#2026-11-13--1987-gate-4-mvp-route-closeout-and-private-gate-5-draft), `scripts/publication_step.py`, `scripts/test_publication_step.py`, thumbnail policy, channel and story guides, [2008 Gate 5 ledger](2008-gate5-publication.md), Studio SRT caption delivery and Kit publication package validator catalog rows, and the private 1987 handoff. Risk: a handoff-timed SRT is not a rendered full-episode subtitle; sample credits and estimated timings cannot establish full-video rights or exact acoustic onset.

## Progress

- Started from Kit main `a075049434c343c9ee2f11709bf68606df023de9`; Studio branch `affe49893158659c443275f7742ce72ccf105aab`. Task branch was pushed before editing. Owner's verbatim route-test closeout and runbook decision were recorded; no full video or public publication is authorized.
- GitHub API independently identified both repositories as private and the handoff as a prerelease; downloaded handoff checksum and ZIP integrity passed. Studio sample release metadata identifies render commit `ece1a534a39429c497d28ddd2fc3c0307bc86c20`; its notes and credits were downloaded and matched SHA256SUMS. The onset-validation hash is owner-supplied and documented by the Studio ledger, not independently downloaded in this task.

## Private draft evidence

- `front_handoff_verify.py verify` returned `EXPORTED_WITH_GAPS`, 9 files, 96 shots, 10 gaps, directing inputs PASS, and expected handoff SHA-256 `4585a5875f2fab0fc6d2d66df184cf31659ee6ec4e5e4c42a044ba2942892211`. ZIP and release checksums passed. The ten handoff-only projections and CP02 issue remain disclosed.
- Generated a 96-cue UTF-8 SRT from the verified `timing/shots.json` and `timing/timing.json` at 30 fps; independently checked each cue's frame-derived bounds, order, non-overlap and per-shot text, and verified all words against the producer-parsed locked narration. Longest of the at-most-two lines is 66 characters; no per-device legibility or acoustic-onset verification is claimed. SRT SHA-256 `8a8572003990c7ba1ec8726cca71b92877e0e0e856a21278a5300cd5f49cf283`. This is a handoff-clock route-test fixture, not a Studio release asset or a rendered-video subtitle.
- `scripts/publication_step.py --fixture` produced [draft](1987-gate5-publication/draft/draft.md), SRT, SHA256SUMS and manifest: manifest SHA-256 `416e01936a588559fa677f12d069166859a85bd94317d5452ee0ce4a12654aba`; `PRIVATE_FIXTURE`, source provenance `fixture`, 96 cues and no publication authorization. Its generic “synthetic fixture” label indicates non-release provenance; the text and cue clock come from the verified handoff, not invented narration. The listed Studio release identifies the samples, not the source of the generated complete SRT or its local checksum file. The draft explicitly says `تست مسیر بدون رندر کامل`.
- Editorial review selected distinct SUPPORTED primary claims C16, C23 and C26 and paired different protection-loop, stale-prices and funding concepts. The index decline is not every investor's loss, portfolio insurance is not represented as the sole cause, and the Federal Reserve readiness statement is not an amount lent. Chapters use actual B1–B8 shot starts. Credits reflect verified sample notes only: Fed paper author notice/public rights unresolved, NYSE and Greenspan photos contextual, owner background and TORSION music private review only. Full-episode asset usage and rights remain unverified. Three actual thumbnail images were not generated.
- `python3 -B scripts/test_publication_step.py`: `Ran 31 tests` / `OK`; `python3 -B TOOLCHAIN/tests/test_rules_docs.py`: `Ran 12 tests` / `OK`. Separate 96/96 cue-to-shot, clock and text checks passed; these do not establish a full-render match or audible alignment.

## C40 validation

At tested package revision `76d61d59d2223f13f25af782e955c33b49daf65e`, publication tests `Ran 31 tests` / `OK`; documentation tests `Ran 12 tests` / `OK`. Default acceptance selected 756 registry and 117 research, ran 873, failures 0, errors 0, skipped 0, 37/37 suites. The separate frozen document-only handoff and historical comparison PASS, 34 identical entries, one existing export gap. Fresh same-main `a075049434c343c9ee2f11709bf68606df023de9` and task extended each selected 1469 registry and 117 research, ran 1531, failures 2, errors 88, skipped 0, 40/60 suites. Suite-qualified failure/error identities including suite import fallback: 90 vs 90, **0 new, 0 removed**. Extended itself remains failing known debt, not a pass.

## Friction search

Fresh sandbox had no previous checkout or persisted token, so the existing attached file was re-uploaded and the standard bootstrap used. An attachment-upload call first used a mistyped ID and returned `file not found`; the correct ID worked; `run.py friction` found no match. L123 and L200 cover invocation/setup, L69/L237/L296 cover estimated caption timing, L277 covers music credits, and L284 distinct primary claims. No new lesson yet.

## Owner Gate-5 MVP route-test closeout — 2026-11-13

The owner accepted the hash-bound private draft as the end of the 1987 Gate-5 route test, not as public-publication authorization or full-video acceptance; see the [verbatim decision](../../DECISIONS.md#2026-11-13--1987-gate-5-route-test-closeout-and-studio-asset-bank). Gate 4 was closed on the three samples and onset-validation video, with the [Studio closeout](https://github.com/mojeroshd/studio/blob/0398666d25fb68008b09bbce47d6382842bb2911/docs/ledger/task/1987-gate4-samples.md) merged at `0398666d25fb68008b09bbce47d6382842bb2911`. The handoff-timed SRT is still a fixture, not a subtitle checked against a full render; the prior timing and rights limitations above remain.

Studio main `dbab49f08dcdd80aab3e12eb368cedfb3aeacb64` records the permanent private `studio-channel-asset-bank-v1`: nine YouTube Audio Library tracks and nine retained owner backgrounds, excluding 02 and 11 from the bank and future use. The [Studio bank ledger](https://github.com/mojeroshd/studio/blob/dbab49f08dcdd80aab3e12eb368cedfb3aeacb64/docs/ledger/task/channel-asset-bank.md) records prior verification and licence provenance; access and terms must be rechecked before use.

## Resume here

Gates 4 and 5 are closed only as the unrendered, sample-backed route test described above. The prior instruction in this ledger to pursue separate 96-shot Studio work is superseded by the later Studio closeout. A full render, full-video acceptance, rights clearance and public publication are separate and remain unapproved. The private Gate-5 receipt binds the actual owner message to the three accepted files and commit outside Git. The setup token is outside the checkout; no new owner attachments are needed for this documentation sync. A new sandbox requires the existing GitHub setup token for repository access.
