> Scope: roadmap. Active rules: docs/RULES.md.

# Project overview

Active rules: [`docs/RULES.md`](docs/RULES.md). Current status and ordered work: [`docs/ADVISOR_HANDOFF.md`](docs/ADVISOR_HANDOFF.md). Setup and operational commands: [`README.md`](README.md). Lessons: `TOOLCHAIN/RULES/experience-journal.jsonl`.

## Destination

A repeatable kit: the owner gives a topic and the four Phase 1 approvals; the kit delivers a private, publish-ready narrated documentary video (investigative US financial history, English, real archival visuals) with three title/thumbnail options (K24). The owner publishes. Every episode follows the same locked path.

## Stages

1. **DONE — Phase 1 topic-to-handoff path.** Done criterion: an end-to-end new-topic rehearsal delivers a verified handoff. Evidence: private [rehearsal-02-handoff-v3](https://github.com/mojeroshd/kit-builder/releases/tag/rehearsal-02-handoff-v3).
2. **IN PROGRESS — Lean visual templates (Studio, S50).** Done criterion: photo and document templates are locked, the v3.1 tools are fixture-tested, and each remaining scene type has an owner- and Gemini-accepted test video. Evidence: [Decisions](docs/ADVISOR_HANDOFF.md) and the [Studio catalog](https://github.com/mojeroshd/studio/blob/b8a6f3d054871fb9163e105c9ec2539d4eb7b4e9/docs/CATALOG.md). Search the catalog first; do one scene type at a time.
   - **2a DONE — LOCKED: archival photo.** Done criterion: owner and Gemini accept the test video. Evidence: private [test-rehearsal-02-lean4](https://github.com/mojeroshd/studio/releases/tag/test-rehearsal-02-lean4) and [Decisions](docs/ADVISOR_HANDOFF.md).
   - **2b DONE — LOCKED: document highlight.** Done criterion: owner accepts the test video. Evidence: private [test-rehearsal-01-lean-doc3](https://github.com/mojeroshd/studio/releases/tag/test-rehearsal-01-lean-doc3) and [Decisions](docs/ADVISOR_HANDOFF.md).
   - **2c DONE — v3.1 handoff tools.** Done criterion: accepted word timing and evidence quotations are implemented and the verifier passes fixture tests. Evidence: [v3.1 implementation](https://github.com/mojeroshd/kit-builder/commit/cd46057c000ed149472ea6f7ec2ba74ac1f3fe13) and [task ledger](docs/ledger/task/handoff-words-evidence.md). The first real v3.1 handoff is Rehearsal 03 (stage 3); Studio pins and consumes it then, and updates its catalog when it first consumes it.
   Map, timeline/date and comparison scenes are built inside Rehearsal 03, one at a time, each on a real sentence of its handoff, each from docs/CATALOG.md rows first (owner chose the test-v9 route-map look), each done when owner plus Gemini accept its test video. Evidence: [Studio map discovery](https://github.com/mojeroshd/studio/blob/b8a6f3d054871fb9163e105c9ec2539d4eb7b4e9/docs/ledger/task/lean-map.md) and [Studio catalog](https://github.com/mojeroshd/studio/blob/b8a6f3d054871fb9163e105c9ec2539d4eb7b4e9/docs/CATALOG.md).
3. **IN PROGRESS — Rehearsal 03.** A short 30–45 s test using locked templates, the remaining scene types developed one at a time as described in stage 2, and the first real v3.1 handoff. Test only, never published; goal: find and fix pipeline bugs for a stable, repeatable path. Done criterion: the owner accepts the full test video. Evidence: [v3.1 status](TOOLCHAIN/SYSTEM/contracts/VERSIONS.md) and [Decisions](docs/ADVISOR_HANDOFF.md).
   - Owner decision (translated verbatim): "The test video must be a short MVP so the process is checked. This video will never be published. Our goal is to find possible bugs and fix them, to build a stable, repeatable path for the main videos in future."
   - Topic chosen by the owner: the money behind the Transcontinental Railroad. Source-backed material must naturally support movement between two named places, a dated sequence and a two-quantity comparison; never add sentences without source support (K03).
4. **LATER — First public episode.** Confirm the Remotion licence for a single person and obtain owner publication approval. Done criterion: the owner has a publish-ready file plus three title/thumbnail pairings. Evidence: [K24 and approval rules](docs/RULES.md) and [Decisions](docs/ADVISOR_HANDOFF.md). No public publication is authorized here.
5. **LATER — Routine production.** Follow the same path for each episode; fewer owner stops only with a safe design (L202). Done criterion: the same path is repeatable per episode without bypassing approvals. Evidence: [experience journal, L202](TOOLCHAIN/RULES/experience-journal.jsonl) and [Decisions](docs/ADVISOR_HANDOFF.md).

6. **DONE — Repository hygiene (meta).** Done criterion: inventory Markdown and text guidance, classify it with checks, and preserve protected files without deletion. Evidence: [hygiene task ledger](docs/ledger/task/doc-hygiene.md) and [historical guidance notice](docs/TOOLCHAIN_HISTORY.md).

## Current step

3 — Rehearsal 03: Text Lock was issued and the locked narration exported; stage checkpoints were uploaded and hash-verified privately. Both provider models-list checks returned HTTP 200 through the shared transport. The owner stated both associated provider accounts are free with no payment method. The restored checkpoint started a new consent epoch; the former 2,000-request audio plan and its approval are superseded. The owner separately approved the exact 10-request plan after restore. The documented automatic run completed once: Gemini synthesis and Groq ASR returned HTTP 200, alignment passed at 100% coverage, and the resulting private checkpoint was uploaded and hash-verified. The owner listened and approved all six actual listening checkpoints; that result was recorded and privately checkpointed. Export and publication remain separate decisions and have not been approved. See the [audio task ledger](docs/ledger/task/rehearsal-03-audio-plan.md) and [Decisions](docs/ADVISOR_HANDOFF.md).

## Backlog

Nothing here starts without the owner's yes.

- Photo template polish, only if the owner asks: shot 5 interest line sits behind the caption until its fade; shot 4 tilts past the stamp grids; shot 2 bottom words behind the caption; caption text hard-swaps mid-dissolve. Shot 3 band photo only partly matches its sentence; a better 1917-1918 Liberty Loan advertising or sales image would fit.
- Owner-reported historical Studio `npm ci` finding: 12 high npm vulnerabilities; do not run `npm audit fix`. Not independently re-audited here.
- 91 known legacy test failures/errors in the Kit Builder main baseline.
- The 25-cent thrift-stamp claim remains unverified; do not treat it as established.
- If Kit Builder must change code shared with the frozen EP2 producer, first isolate that producer (L194–L198, L204).
- Reconcile the existing per-run consent interface without bypassing platform controls: `front consent` requires a numeric quota grant and research requires it to cover its full configured reservation even when a smaller bounded run is estimated; the exact audio plan presented for approval also contains an ASR request maximum. Proposed root fix, not implemented: derive a run-bound grant from the actual recorded standing approval and verified provider/account limits, with request accounting and unchanged safety and platform gates. Verify provider/account free-tier limits before setting caps; never assume defaults equal remaining account quota.
- Research binding source-reference conflict (friction 119): resolved for Rehearsal 03 with tested fail-fast and source-only rebind, real verified binding, identical preview/real packet and fresh owner review. The prior ledger and review remain preserved; no approval was carried.
- After Rehearsal 03, fix the duplicated editorial decision: the topic-choice step should show each candidate’s demand-test result, and the owner’s informed topic choice should be recorded as the editorial decision, so it is not asked twice. This is a proposed future change, not an implemented bypass of current approval gates.
- The active v31 audio export does not generate the historical number-readings report and sends numeric source text verbatim to TTS; aliases normalize ASR, not TTS pronunciation. Improve auditable number-reading proposals and pronunciation handling without changing locked text or weakening gates; until then, explicitly review proposals and listen to the generated audio.
- Prevent loss of local rehearsal artifacts after sandbox rollback: propose stage-bound private checkpoints, including the research database, verified after upload and before restore, with secrets excluded and consent re-established where required (K02, K09). This is a proposed future improvement, not a code change or permission to bypass gates.
