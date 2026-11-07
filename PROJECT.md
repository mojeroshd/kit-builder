> Scope: roadmap. Active rules: docs/RULES.md.

# Project overview

Active rules: [`docs/RULES.md`](docs/RULES.md). Current status and ordered work: [`docs/ADVISOR_HANDOFF.md`](docs/ADVISOR_HANDOFF.md). Setup and operational commands: [`README.md`](README.md). Lessons: `TOOLCHAIN/RULES/experience-journal.jsonl`.

## Destination

A repeatable kit: the owner gives a topic and the four Phase 1 approvals; the kit delivers a private, publish-ready narrated documentary video (investigative US financial history, English, real archival visuals) with three title/thumbnail options (K24). The owner publishes. Every episode follows the same locked path.

## Stages

1. **DONE — Phase 1 topic-to-handoff path.** Done criterion: an end-to-end new-topic rehearsal delivers a verified handoff. Evidence: private [rehearsal-02-handoff-v3](https://github.com/mojeroshd/kit-builder/releases/tag/rehearsal-02-handoff-v3).
2. **IN PROGRESS — Lean visual templates (Studio, S50).** Done criterion: photo and document templates are locked, the v3.1 tools are fixture-tested, and each remaining scene type has an owner- and Gemini-accepted test video. Evidence: [Decisions](docs/ADVISOR_HANDOFF.md) and the [Studio catalog](https://github.com/mojeroshd/studio/blob/2eac77551e7a22880c265b8fd449f4252b2a8be7/docs/CATALOG.md). Search the catalog first; do one scene type at a time.
   - **2a DONE — LOCKED: archival photo.** Done criterion: owner and Gemini accept the test video. Evidence: private [test-rehearsal-02-lean4](https://github.com/mojeroshd/studio/releases/tag/test-rehearsal-02-lean4) and [Decisions](docs/ADVISOR_HANDOFF.md).
   - **2b DONE — LOCKED: document highlight.** Done criterion: owner accepts the test video. Evidence: private [test-rehearsal-01-lean-doc3](https://github.com/mojeroshd/studio/releases/tag/test-rehearsal-01-lean-doc3) and [Decisions](docs/ADVISOR_HANDOFF.md).
   - **2c DONE — v3.1 handoff tools.** Done criterion: accepted word timing and evidence quotations are implemented and the verifier passes fixture tests. Evidence: [v3.1 implementation](https://github.com/mojeroshd/kit-builder/commit/cd46057c000ed149472ea6f7ec2ba74ac1f3fe13) and [task ledger](docs/ledger/task/handoff-words-evidence.md). The first real v3.1 handoff is Rehearsal 03 (stage 3); Studio pins and consumes it then, and updates its catalog when it first consumes it.
   - **2d NEXT — map.** Done criterion: owner and Gemini accept a test video. Evidence to search first: the Route map and map-skill rows in the [Studio catalog](https://github.com/mojeroshd/studio/blob/2eac77551e7a22880c265b8fd449f4252b2a8be7/docs/CATALOG.md); the existing route map is old path only.
   - **2e NEXT — timeline/date.** Done criterion: owner and Gemini accept a test video. Evidence to search first: Timeline and Date and number rows in the [Studio catalog](https://github.com/mojeroshd/studio/blob/2eac77551e7a22880c265b8fd449f4252b2a8be7/docs/CATALOG.md).
   - **2f NEXT — comparison.** Done criterion: owner and Gemini accept a test video. Evidence to search first: Comparison row in the [Studio catalog](https://github.com/mojeroshd/studio/blob/2eac77551e7a22880c265b8fd449f4252b2a8be7/docs/CATALOG.md); the documented ComparisonCard component is absent.
3. **LATER — Rehearsal 03.** A new 60–90 s topic end to end using only locked templates and the first real v3.1 handoff. Done criterion: the owner accepts the full video. Evidence: [v3.1 status](TOOLCHAIN/SYSTEM/contracts/VERSIONS.md) and [Decisions](docs/ADVISOR_HANDOFF.md).
4. **LATER — First public episode.** Confirm the Remotion licence for a single person and obtain owner publication approval. Done criterion: the owner has a publish-ready file plus three title/thumbnail pairings. Evidence: [K24 and approval rules](docs/RULES.md) and [Decisions](docs/ADVISOR_HANDOFF.md). No public publication is authorized here.
5. **LATER — Routine production.** Follow the same path for each episode; fewer owner stops only with a safe design (L202). Done criterion: the same path is repeatable per episode without bypassing approvals. Evidence: [experience journal, L202](TOOLCHAIN/RULES/experience-journal.jsonl) and [Decisions](docs/ADVISOR_HANDOFF.md).

6. **DONE — Repository hygiene (meta).** Done criterion: inventory Markdown and text guidance, classify it with checks, and preserve protected files without deletion. Evidence: [hygiene task ledger](docs/ledger/task/doc-hygiene.md) and [historical guidance notice](docs/TOOLCHAIN_HISTORY.md).

## Current step

2d — Map: search the Studio catalog first, then pursue one owner- and Gemini-reviewed test video.

## Backlog

Nothing here starts without the owner's yes.

- Photo template polish, only if the owner asks: shot 5 interest line sits behind the caption until its fade; shot 4 tilts past the stamp grids; shot 2 bottom words behind the caption; caption text hard-swaps mid-dissolve. Shot 3 band photo only partly matches its sentence; a better 1917-1918 Liberty Loan advertising or sales image would fit.
- Owner-reported historical Studio `npm ci` finding: 12 high npm vulnerabilities; do not run `npm audit fix`. Not independently re-audited here.
- 91 known legacy test failures/errors in the Kit Builder main baseline.
- The 25-cent thrift-stamp claim remains unverified; do not treat it as established.
- If Kit Builder must change code shared with the frozen EP2 producer, first isolate that producer (L194–L198, L204).
- Reconcile the existing per-run consent interface without bypassing platform controls: `front consent` requires a numeric quota grant and research requires it to cover its reservation; the exact audio plan presented for approval also contains an ASR request maximum. The code is unchanged. Verify provider/account free-tier limits before setting caps; never assume the current defaults equal the daily limits.
