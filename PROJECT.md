> Scope: roadmap. Active rules: docs/RULES.md.

# Project overview

Active rules: [`docs/RULES.md`](docs/RULES.md). Current status and ordered work: [`docs/ADVISOR_HANDOFF.md`](docs/ADVISOR_HANDOFF.md). Setup and operational commands: [`README.md`](README.md). Lessons: `TOOLCHAIN/RULES/experience-journal.jsonl`.

## Destination

A repeatable kit: the owner gives a topic and the four Phase 1 approvals; the kit delivers a private, publish-ready narrated documentary video (investigative US financial history, English, real archival visuals) with three title/thumbnail options (K24). The owner publishes. Every episode follows the same locked path.

## Stages

1. **DONE — Phase 1 topic-to-handoff path.** Done criterion: an end-to-end new-topic rehearsal delivers a verified handoff. Evidence: private [rehearsal-02-handoff-v3](https://github.com/mojeroshd/kit-builder/releases/tag/rehearsal-02-handoff-v3).
2. **DONE — Lean visual templates (Studio, S50).** Done criterion: photo and document templates are locked, the v3.1 tools are fixture-tested, and the owner accepts the final test covering the remaining scene types. Gemini review is supporting evidence, not an acceptance requirement. Evidence: [Decisions](docs/ADVISOR_HANDOFF.md) and the [Studio catalog](https://github.com/mojeroshd/studio/blob/b8a6f3d054871fb9163e105c9ec2539d4eb7b4e9/docs/CATALOG.md). Search the catalog first; do one scene type at a time.
   - **2a DONE — LOCKED: archival photo.** Done criterion: owner accepts the test video; Gemini review is supporting evidence. Evidence: private [test-rehearsal-02-lean4](https://github.com/mojeroshd/studio/releases/tag/test-rehearsal-02-lean4) and [Decisions](docs/ADVISOR_HANDOFF.md).
   - **2b DONE — LOCKED: document highlight.** Done criterion: owner accepts the test video. Evidence: private [test-rehearsal-01-lean-doc3](https://github.com/mojeroshd/studio/releases/tag/test-rehearsal-01-lean-doc3) and [Decisions](docs/ADVISOR_HANDOFF.md).
   - **2c DONE — v3.1 handoff tools.** Done criterion: accepted word timing and evidence quotations are implemented and the verifier passes fixture tests. Evidence: [v3.1 implementation](https://github.com/mojeroshd/kit-builder/commit/cd46057c000ed149472ea6f7ec2ba74ac1f3fe13) and [task ledger](docs/ledger/task/handoff-words-evidence.md). The first real v3.1 handoff is the private Rehearsal 03 release (stage 3), with six disclosed quotation gaps; Studio consumed it and updated its catalog.
   Map, timeline/date and comparison scenes were built inside Rehearsal 03 on real handoff sentences; the owner accepted the final test and Studio locked their catalog rows at map3. The owner’s acceptance closes stage 2; Gemini acceptance is not recorded and is not the criterion. Evidence: [Studio timeline ledger](https://github.com/mojeroshd/studio/blob/63d70e3bc113d48c9d4dee1b9433b5345d2b76db/docs/ledger/task/rehearsal-03-timeline.md) and [Studio catalog](https://github.com/mojeroshd/studio/blob/63d70e3bc113d48c9d4dee1b9433b5345d2b76db/docs/CATALOG.md).
3. **DONE — Rehearsal 03.** A short 30–45 s private test using locked templates, scene types developed as described in stage 2, and the first real v3.1 handoff. Test only, never publicly published; goal: find and fix pipeline bugs for a stable, repeatable path. Done criterion: the owner accepts the full test video. Evidence: private [test-rehearsal-03-map3](https://github.com/mojeroshd/studio/releases/tag/test-rehearsal-03-map3) and [recorded owner acceptance](https://github.com/mojeroshd/studio/blob/63d70e3bc113d48c9d4dee1b9433b5345d2b76db/docs/ledger/task/rehearsal-03-timeline.md).
   - Owner decision (translated verbatim): "The test video must be a short MVP so the process is checked. This video will never be published. Our goal is to find possible bugs and fix them, to build a stable, repeatable path for the main videos in future."
   - Topic chosen by the owner: the money behind the Transcontinental Railroad. Source-backed material must naturally support movement between two named places, a dated sequence and a two-quantity comparison; never add sentences without source support (K03).
4. **LATER — First public episode.** Confirm the Remotion licence for a single person and obtain owner publication approval. Done criterion: the owner has a publish-ready file plus three title/thumbnail pairings. Evidence: [K24 and approval rules](docs/RULES.md) and [Decisions](docs/ADVISOR_HANDOFF.md). No public publication is authorized here.
5. **LATER — Routine production.** Follow the same path for each episode; fewer owner stops only with a safe design (L202). Done criterion: the same path is repeatable per episode without bypassing approvals. Evidence: [experience journal, L202](TOOLCHAIN/RULES/experience-journal.jsonl) and [Decisions](docs/ADVISOR_HANDOFF.md).

6. **DONE — Repository hygiene (meta).** Done criterion: inventory Markdown and text guidance, classify it with checks, and preserve protected files without deletion. Evidence: [hygiene task ledger](docs/ledger/task/doc-hygiene.md) and [historical guidance notice](docs/TOOLCHAIN_HISTORY.md).

## Current step

3 — Rehearsal 03: Text Lock was issued and the locked narration exported; stage checkpoints were uploaded and hash-verified privately. Both provider models-list checks returned HTTP 200 through the shared transport. The owner stated both associated provider accounts are free with no payment method. The restored checkpoint started a new consent epoch; the former 2,000-request audio plan and its approval are superseded. The owner separately approved the exact 10-request plan after restore. The documented automatic run completed once: Gemini synthesis and Groq ASR returned HTTP 200, alignment passed at 100% coverage, and the resulting private checkpoint was uploaded and hash-verified. The owner listened and approved all six actual listening checkpoints; that result was recorded and privately checkpointed. The owner separately approved a private v3.1 handoff with six disclosed quotation gaps; it was independently verified and privately released. Future ledger creation rejects SUPPORTED claims without a nonempty exact-quote marker; the approved handoff remains unchanged. Studio rendered and privately released [test-rehearsal-03-map3](https://github.com/mojeroshd/studio/releases/tag/test-rehearsal-03-map3); the owner accepted and locked the full test as the final Rehearsal 03 result. Stages 2 and 3 are DONE based on the owner’s acceptance; Gemini acceptance is not recorded. Further work starts only after the owner’s yes; public publication is not approved. See the [handoff task ledger](docs/ledger/task/rehearsal-03-handoff.md), [Studio acceptance and follow-ups](https://github.com/mojeroshd/studio/blob/63d70e3bc113d48c9d4dee1b9433b5345d2b76db/docs/ledger/task/rehearsal-03-timeline.md) and [Decisions](docs/ADVISOR_HANDOFF.md).

## Backlog

Nothing here starts without the owner's yes.

- **DONE — Episode runbook:** [Operational guide](docs/RUNBOOK.md), based on the Rehearsal 02 and 03 ledgers. It documents the observed comment route and its limits; this does not establish a reproducible, tested collection command for future episodes.
- **DONE (fixtures) — Future comment collection:** The official one-page route, scoped consent, shared quota and HTTP-status accounting, stop behavior and 30-day retention are fixture-tested and documented in the [runbook](docs/RUNBOOK.md#topic-check-and-comment-evidence); see the [task ledger](docs/ledger/task/comment-collection.md). Innertube is not an approved alternative. No live proof has been made: a future live request requires the owner’s separate approval of its exact free-tier request count; stop if verified current-episode evidence is unavailable.
- **DONE — Research-stage asset-availability check:** Studio merged the pre-Text Lock command in [d26ac08](https://github.com/mojeroshd/studio/commit/d26ac08968d84b9a88bd3f4252c4028014095d8d); follow the [runbook](docs/RUNBOOK.md#pre-text-lock-asset-availability). Availability is not independent clearance.
  - Follow-up: the place-detection correction was tested only on recorded data, not rerun live after the fix.
  - Follow-up: the National Archives holding record and the specific repayment page were not independently verified; check both before relying on that candidate. [Studio evidence and limits](https://github.com/mojeroshd/studio/blob/d26ac08968d84b9a88bd3f4252c4028014095d8d/docs/ledger/task/asset-availability-check.md).
- Phase 1 approval-chain review: identify steps that could be safely merged, subject to L202; retain the four existing separate hash-bound approvals and gates unless a safe design and its evidence are established.
- Archival video scene type: develop for periods with suitable footage, with licensing and source clearance.
- Studio closeout follow-ups from the [timeline ledger](https://github.com/mojeroshd/studio/blob/63d70e3bc113d48c9d4dee1b9433b5345d2b76db/docs/ledger/task/rehearsal-03-timeline.md); deferred, not permission to change the accepted video or add gates:
  - **DONE — Fixed video-review procedure:** the owner supplied the exact prompt, now in the [runbook](docs/RUNBOOK.md#video-review-every-render). The prior advisor prompt was not found; no Gemini acceptance is recorded.
  - Review exact speech alignment if needed: owner-accepted word times are estimates, not measured boundaries; audio was not listened to in the Studio render review.
  - Separately review the six disclosed quotation gaps and underlying claims; Studio did not independently reverify them.
  - Address shot 4’s context risk in future: the Chinese-worker photo is from California while the narration names Utah.
  - Revisit map geographic precision if required: present-day water geometry, raster approximation and widened display waterways do not verify the 1869 shoreline, docks or exact historic navigation.

- Studio review items deferred from captions round 2; reported observations, not independently verified. Review only when separately authorized; this does not reopen the accepted video or authorize changes to it. [Studio ledger at c5d6495](https://github.com/mojeroshd/studio/blob/c5d6495804a47833cfe08fa8c08f92fd66ea8603/docs/ledger/task/rehearsal-03-captions2.md):
  - Dissolve duration and ghosting.
  - Caption box on dark graphics.
  - Bar-chart value reveal timing.
  - Shot 4 framing.
  - End silence.
  - Missing room tone.

- Background music for episodes: use the YouTube Audio Library and save licence proof (RED_LINES_CHECKLIST item 23). Owner approved recording this item; implementation is not authorized here.

- **DONE — Graphic timing and stability rules:** The advisor’s owner-approved additions are in S50’s closed list; see the [task ledger](docs/ledger/task/permanent-rule-lessons.md) and friction 152–153. Automatic renderer checks remain unimplemented and need separate Studio work.
- Photo template polish, only if the owner asks: shot 5 interest line sits behind the caption until its fade; shot 4 tilts past the stamp grids; shot 2 bottom words behind the caption; caption text hard-swaps mid-dissolve. Shot 3 band photo only partly matches its sentence; a better 1917-1918 Liberty Loan advertising or sales image would fit.
- Owner-reported historical Studio `npm ci` finding: 12 high npm vulnerabilities; do not run `npm audit fix`. Not independently re-audited here.
- **DONE (inventory only) — Repository cleanup:** Keep the [inventory](docs/ledger/task/cleanup-inventory.md) as final for now; delete nothing. Revisit after the first real episode, when actual usage is known.
- **Historical guide hash mismatches:** Investigate the 27 recorded mismatches between current historical guidance and its listed hashes; no lock changes were made. See the [inventory ledger](docs/ledger/task/cleanup-inventory.md#pin-discrepancy-discovered-not-changed).
- 91 known legacy test failures/errors in the Kit Builder main baseline.
- The 25-cent thrift-stamp claim remains unverified; do not treat it as established.
- If Kit Builder must change code shared with the frozen EP2 producer, first isolate that producer (L194–L198, L204).
- Reconcile the existing per-run consent interface without bypassing platform controls: `front consent` requires a numeric quota grant and research requires it to cover its full configured reservation even when a smaller bounded run is estimated; the exact audio plan presented for approval also contains an ASR request maximum. Proposed root fix, not implemented: derive a run-bound grant from the actual recorded standing approval and verified provider/account limits, with request accounting and unchanged safety and platform gates. Verify provider/account free-tier limits before setting caps; never assume defaults equal remaining account quota.
- Research binding source-reference conflict (friction 119): resolved for Rehearsal 03 with tested fail-fast and source-only rebind, real verified binding, identical preview/real packet and fresh owner review. The prior ledger and review remain preserved; no approval was carried.
- After Rehearsal 03, fix the duplicated editorial decision: the topic-choice step should show each candidate’s demand-test result, and the owner’s informed topic choice should be recorded as the editorial decision, so it is not asked twice. This is a proposed future change, not an implemented bypass of current approval gates.
- The active v31 audio export does not generate the historical number-readings report and sends numeric source text verbatim to TTS; aliases normalize ASR, not TTS pronunciation. Improve auditable number-reading proposals and pronunciation handling without changing locked text or weakening gates; until then, explicitly review proposals and listen to the generated audio.
- Prevent loss of local rehearsal artifacts after sandbox rollback: propose stage-bound private checkpoints, including the research database, verified after upload and before restore, with secrets excluded and consent re-established where required (K02, K09). This is a proposed future improvement, not a code change or permission to bypass gates.
