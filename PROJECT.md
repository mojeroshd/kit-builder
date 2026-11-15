> Scope: roadmap. Active rules: docs/RULES.md.

[Project goal (standing)](docs/DECISIONS.md#project-goal-standing)

# Project overview

Active rules: [`docs/RULES.md`](docs/RULES.md). Current status and ordered work: [`docs/ADVISOR_HANDOFF.md`](docs/ADVISOR_HANDOFF.md). Setup and operational commands: [`README.md`](README.md). Lessons: `TOOLCHAIN/RULES/experience-journal.jsonl`.

## Destination

A repeatable kit: the owner makes the five scoped decisions from topic choice through publication; the kit delivers a private, publish-ready narrated documentary video (investigative US financial history, English, real archival visuals) with three title/thumbnail options (K24). The owner publishes. Every episode follows the same locked path.

## Stages

1. **DONE — Phase 1 topic-to-handoff path.** Done criterion: verified new-topic handoff. Evidence: [rehearsal ledger](docs/ledger/task/rehearsal-03-handoff.md).
2. **DONE — Lean visual templates.** Done criterion: owner accepts the final test with the required scene types. Evidence: [Studio timeline](https://github.com/mojeroshd/studio/blob/63d70e3bc113d48c9d4dee1b9433b5345d2b76db/docs/ledger/task/rehearsal-03-timeline.md).
3. **DONE — Rehearsal 03.** Done criterion: owner accepts the full private test. Evidence: [rehearsal ledger](docs/ledger/task/rehearsal-03-handoff.md).
4. **IN PROGRESS — Improve the kit after its launch test.** The route was demonstrated through an MVP-accepted opening and private publication draft; the owner closed 1929 as a kit-launch test. The next focus is attractive topics and presentation quality, not completing that episode. General text-fit overflow and stretched/cropped text backgrounds remain open: [Studio evidence](https://github.com/mojeroshd/studio/blob/1910a9c9f927d40b6ac3567c17c53a1cbd168524/docs/ledger/task/1929-opening-render-02.md#2026-11-10--gate-4-and-advisor-disposition). This is not commercial-quality or publication acceptance. Done criterion: improve topic attractiveness and presentation quality, address harmful audit work, and demonstrate a repeatable private publish-ready episode without bypassing gates. Evidence: [owner decisions](docs/DECISIONS.md) and [advisor handoff](docs/ADVISOR_HANDOFF.md).
5. **IN PROGRESS — Routine production.** The five-gate front path is implemented; end-to-end routine production is not yet proven. Done criterion: repeat the locked episode path without bypassing approvals. Evidence: [five-gate ledger](docs/ledger/task/routine-five-gates-part1.md).
6. **DONE — Repository hygiene.** Done criterion: classify guidance and preserve protected files. Evidence: [hygiene ledger](docs/ledger/task/doc-hygiene.md).

## Current step

**Real Episode 2 — awaiting owner transcripts:** Gate 1 and the THIN editorial-test route were authorized; official bounded metadata and comments were collected. Supply full English transcript files for the two selected videos; the 1835 debt accounting tension and historical causal questions remain open. No Text Lock or publication is authorized. See the [decision](docs/DECISIONS.md#2026-11-15--real-episode-2-gate-1-approval-and-editorial-test-route) and [research ledger](docs/ledger/task/episode-1837-research.md).

The owner closed the private 2008 end-to-end MVP route test without authorizing publication; see the [decision](docs/DECISIONS.md#2026-11-13--2008-gate-5-route-test-closeout). The post-Gate-5 fix pass is complete across both repositories: Kit merged first at `aa2c7fb0a2d06644df2b4f7640db1a45537f1c0d`; Studio merged its scoped visual fixes and C41 catalog update at `a3653cca0d9f4af6097dce0a58bb3bdb2c20b5f4`. See the [Kit ledger](docs/ledger/task/2008-post-gate5-fixes.md), [Studio ledger](https://github.com/mojeroshd/studio/blob/main/docs/ledger/task/2008-gate4-full.md#post-gate-5-owner-approval--2026-11-13) and [advisor handoff](docs/ADVISOR_HANDOFF.md). This is not full-video commercial acceptance or public publication. Retain the original silver private text-only publication draft. Open backlog items are summarized below.

**Stage 4 — reusable explainer delivery sync:** Studio merged the reusable `ruled-list`, `bar-compare`, `money-flow` and `unit-grid` sample work at `568c7f1453b963cdaf6bc5099ea8365c473d19ba`; Studio main at that earlier delivery was `bc3b1a080d2f104ad2f3bc7b1323e44c5d29ff34`. The corrected 20-second sample awaits owner visual/audio review and acceptance; do not infer acceptance or public publication. The nine-frame hold is sample-only. See the [Studio task ledger](https://github.com/mojeroshd/studio/blob/bc3b1a080d2f104ad2f3bc7b1323e44c5d29ff34/docs/ledger/task/reusable-explainer-templates.md) and [catalog](https://github.com/mojeroshd/studio/blob/bc3b1a080d2f104ad2f3bc7b1323e44c5d29ff34/docs/CATALOG.md); [Kit sync ledger](docs/ledger/task/studio-delivery-sync.md) records tests and limits.

**Real Episode 1 — Gates 4 and 5 MVP route-test closeout:** The owner closed Gate 4 on the specified three samples and onset-validation video, and accepted the private handoff-timed Gate 5 draft as the end of the route test. Studio Gate 4 closed at `0398666d25fb68008b09bbce47d6382842bb2911`; Kit Gate 5 draft at `051c4e7a2b787b1a3e0be94140a468599203c42f`. Neither full 1080p video acceptance nor public publication is implied. The handoff retains the CP02 timestamp defect, ten estimated handoff-only projections and 10:27.32 master duration. See the [owner decision](docs/DECISIONS.md#2026-11-13--1987-gate-5-route-test-closeout-and-studio-asset-bank), [handoff ledger](docs/ledger/task/episode-1987-gate3-and-handoff.md), and [Gate 5 ledger](docs/ledger/task/episode-1987-gate5-publication.md).

## Backlog

The 2026-11-14 [owner decision](docs/DECISIONS.md#2026-11-14--sweet-spot--optimum-workflow-simplification) simplifies the policy; see the [task ledger](docs/ledger/task/sweet-spot-simplification.md) for the distinction between policy and unchanged runtime behavior. The prior backlog is preserved in the preceding Git revision and linked historical ledgers, not deleted from history.

- **P2 — 1987 listening checkpoint zero timestamp:** investigate the `EXTRA_HEARD_WORD` CP02 display defect without changing the accepted packet or producer fingerprint. [Evidence](docs/ledger/task/episode-1987-gate2-lock-and-audio.md#recorded-work).
- **Runtime alignment:** project-bound records are portable and non-expiring, and retained front grants survive epoch changes. Front-stage checkpoint archives still omit runtime grants; receipt-bound v3.1 gates and automatic re-recording remain separate work. See the [runtime ledger](docs/ledger/task/sweet-spot-runtime-alignment.md) and [five-gate ledger](docs/ledger/task/routine-five-gates-part1.md).
- **Audio and timing:** review ASR response recovery and projected cue-clock interoperability without fabricating timing. [Evidence](docs/ledger/task/2008-resume-20261112.md#offline-asr-reconciliation-implementation--2026-11-12).
- **Channel isolation and checkpoint behavior:** investigate the policy-file writer and deferred concurrency coverage. [Evidence](docs/ledger/task/harm-triage-pass.md#root-cause-cluster-dispositions).
- **Visual quality:** retain recorded text overflow, crop, chart-reveal and contextual-photo findings for future scoped Studio work. [Evidence](docs/ledger/task/external-static-audit.md) and [Studio ledger](https://github.com/mojeroshd/studio/blob/350a8dc/docs/ledger/task/first-episode-silver-render.md).
- **Source and historical audit items:** quotation gaps, pin mismatches, frozen EP2 isolation and open audit work remain documented in [audit](docs/ledger/task/external-static-audit.md), [inventory](docs/ledger/task/cleanup-inventory.md#pin-discrepancy-discovered-not-changed), and [harm triage](docs/ledger/task/harm-triage-pass.md). No old tests were deleted.
