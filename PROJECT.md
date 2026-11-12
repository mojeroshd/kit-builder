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

Stabilisation precedes further episode production. Follow the ordered current actions and bounded episode evidence in the [advisor handoff](docs/ADVISOR_HANDOFF.md); retain the original silver private text-only publication draft and do not infer public approval. The roadmap Backlog below remains the source of outstanding work.

## Backlog

- **Fix pass — cross-repository C41 merge ordering:** C41 “same merge” is impossible across two repositories. The rule should say: “Kit merges first, and the Studio row merges within the same task.” Owner-directed advisor decision; deferred, not an implemented rule change. [Evidence](docs/ledger/task/2008-resume-20261112.md).

- **Fix pass — verifier sentences for all gated actions:** The verifier must print an accepted sentence for every consent-gated action, including offline alignment after restore. Preserve action-specific scope and existing gates; do not represent permission for synthesis or ASR as alignment-only permission. Owner-directed; not implemented in this pass. [Evidence](docs/ledger/task/2008-resume-20261112.md).

- **Fix pass — latest full checkpoint selection:** Every `Resume here` must name the newest full checkpoint; the RUNBOOK new-chat route must pick the newest checkpoint of the latest stage from the private release, not blindly trust a stale ledger string. Preserve hash and ZIP verification and existing restore/consent gates. [Observed mismatch and recovery](docs/ledger/task/2008-resume-20261112.md). Deferred, not implemented in this recovery.

- **P1 — Known debt: 90 historical extended-test failure identities.** A bounded suite-level inventory found 4 identities in 4 ALIVE-BROKEN suites and left 86 identities in 16 suites unresolved; none is an approved deletion. Four masked identities cover multiple methods. Keep the missing pinned runtime recipe and lock outside the search scope. [Inventory and limits](docs/ledger/task/test-inventory-02.md); [machine-readable suite table](docs/ledger/task/test-inventory-02-suite-table.json).

- **P1 — Verifier-generated owner consent sentences:** Implemented in fixture-tested restored-epoch review packets; default and same-main acceptance checked; pending C41-coordinated merge. Preserve the actual owner reply and all narrower approved limits. [Friction 193](docs/FRICTION_LOG.md); [task ledger](docs/ledger/task/kit-fix-01.md).

**Harm pass merged:** P0 witness-capture consistency and frozen-master checkpoint protection, and P1 restore-lock and receipt-bound topic-check fixes were merged after final acceptance and the same-main comparison. Synthetic cache reuse and mixed-state recovery have passing fixture evidence; historical identity clusters are classified with explicit coverage limits. See the [harm-pass ledger](docs/ledger/task/harm-triage-pass.md). The current-epoch topic packet was approved for its disclosed scope; see the [decision register](docs/DECISIONS.md).

- **P1-next — Audit 8, number readings:** A fixture-tested, per-sentence owner-review proposal now uses the existing spoken-form converter, without altering locked text or gates; default and same-main acceptance checked; pending C41-coordinated merge. Actual pronunciation still requires listening. [Evidence](docs/ledger/task/harm-triage-pass.md#current-harm-ranked-continuation-incomplete); [audit](docs/ledger/task/external-static-audit.md).
- **P2 — Channel policy file writer:** Offline front checkpoint `front_safety.attach_cap` calls `workflow_state.policy()` without `LEDGER_CHANNEL_DIR` and can create untracked `TimeLedger_CHANNEL/AUDIO_POLICY.json`. Investigate explicit channel isolation in later work; preserve the existing file and do not delete it. [Evidence](docs/ledger/task/harm-triage-pass.md#resume-here).
- **P2 — checkpoint concurrent mutation (identity 18):** The advisor deferred the proposed additional regression: this is a single-operator sandbox and RUNBOOK requires processes closed before capture. The active checkpoint checks source bytes before commit, and restore-lock tests cover related lock changes, but do not directly test all concurrent mutation. No defect is claimed; no new test in this pass. [Evidence](docs/ledger/task/harm-triage-pass.md#root-cause-cluster-dispositions).
- **Backlog — cross-project consent test coverage:** v3.1 topic/listening code explicitly checks project identity; no direct active wrong-project negative test was identified while legacy identity 8 cannot import. This is a test-coverage gap, not a demonstrated bypass. Do not add tests in this pass. [Evidence](docs/ledger/task/harm-triage-pass.md#root-cause-cluster-dispositions).
- **Historical extended identities:** cluster dispositions and explicit coverage limits are in the [harm-pass ledger](docs/ledger/task/harm-triage-pass.md#root-cause-cluster-dispositions). K12 ideas without a recorded failure remain P2.

- **DONE — Route visibility:** read-only doctor route and diagnostics; see the [task ledger](docs/ledger/task/route-visibility.md).

- **DONE — Docs single-source:** owner-approved consolidation of active docs and regression checks; see the [task ledger](docs/ledger/task/docs-owner-single-source.md).

- **Topic notes:** The bounded pre-topic discovery run and candidate evidence are recorded in the [task ledger](docs/ledger/task/topic-discovery-route.md#discovery-results--2026-11-10); the owner selected the 2008 US housing-crash candidate; the current-epoch gate-1 topic packet was approved for its disclosed scope. See [decisions](docs/DECISIONS.md).

Listing and prioritizing these items needs no new approval; starting work outside the roadmap still follows C42.

- **DONE — Episode runbook:** [Operational guide](docs/RUNBOOK.md), based on the Rehearsal 02 and 03 ledgers. It documents the observed comment route and its limits; this does not establish a reproducible, tested collection command for future episodes.
- **DONE (fixtures), audit 5 live route unverified** ([audit ledger](docs/ledger/task/external-static-audit.md)) — Future comment collection: The official one-page route, scoped consent, shared quota and HTTP-status accounting, stop behavior and 30-day retention are fixture-tested and documented in the [runbook](docs/RUNBOOK.md#topic-check-and-comment-evidence); see the [task ledger](docs/ledger/task/comment-collection.md). Innertube is not an approved alternative. One separately approved first-page request succeeded during first-episode research; this is one limited live sample, not general proof across videos. Use the applicable [runbook route](docs/RUNBOOK.md#topic-check-and-comment-evidence): current v3.1 topic-bound authorization or the legacy exact-plan/batch-manifest route; stop if verified current-episode evidence is unavailable.
- **DONE — Research-stage asset-availability check:** Studio merged the pre-Text Lock command in [d26ac08](https://github.com/mojeroshd/studio/commit/d26ac08968d84b9a88bd3f4252c4028014095d8d); follow the [runbook](docs/RUNBOOK.md#pre-text-lock-asset-availability). Availability is not independent clearance.
  - Future topic choice must require free real visuals for about half the sentences; apply this to the existing pre-Text Lock asset-availability work, not as clearance.
  - Follow-up: the place-detection correction was tested only on recorded data, not rerun live after the fix.
  - Follow-up: the National Archives holding record and the specific repayment page were not independently verified; check both before relying on that candidate. [Studio evidence and limits](https://github.com/mojeroshd/studio/blob/d26ac08968d84b9a88bd3f4252c4028014095d8d/docs/ledger/task/asset-availability-check.md).
- **DONE — Phase 1 approval-chain review:** the scoped five-gate design and its evidence are in the [five-gate ledger](docs/ledger/task/routine-five-gates-part1.md); legacy approvals and restore boundaries retain their documented scope.
- Archival video scene type: develop for periods with suitable footage, with licensing and source clearance.
- Studio closeout follow-ups from the [timeline ledger](https://github.com/mojeroshd/studio/blob/63d70e3bc113d48c9d4dee1b9433b5345d2b76db/docs/ledger/task/rehearsal-03-timeline.md); deferred, not permission to change the accepted video or add gates:
  - **DONE — Fixed video-review procedure:** the owner supplied the exact prompt, now in the [runbook](docs/RUNBOOK.md#video-review-every-render). The prior advisor prompt was not found; no Gemini acceptance is recorded.
  - Review exact speech alignment if needed: owner-accepted word times are estimates, not measured boundaries; audio was not listened to in the Studio render review.
  - **Audit 6 — quotation representation** ([audit ledger](docs/ledger/task/external-static-audit.md)): separately review the six disclosed quotation gaps and underlying claims; Studio did not independently reverify them. A compatible typed quote/locator schema and evidence-preserving migration remain future work; the new-claim marker guard does not repair historical gaps.
  - Address shot 4’s context risk in future: the Chinese-worker photo is from California while the narration names Utah.
  - Revisit map geographic precision if required: present-day water geometry, raster approximation and widened display waterways do not verify the 1869 shoreline, docks or exact historic navigation.

- **Silver test visual findings:** Owner-reported: no per-shot plan before render, background-only graphic shots, late highlight, and chart easing. Review for future work; this does not authorize changes to the rejected test. Related earlier chart review items remain in the captions round 2 row below; see the [private render ledger](https://github.com/mojeroshd/studio/blob/350a8dc/docs/ledger/task/first-episode-silver-render.md).
- **DONE — silver timing fixes:** The owner approved transferring only the isolated one-third-second start-order bound and handoff start adjustment, with their tests, to main. The rest of the episode branch remains unmerged. See the [timing transfer ledger](docs/ledger/task/silver-timing-fixes.md).

- Studio review items deferred from captions round 2; reported observations, not independently verified. Review only when separately authorized; this does not reopen the accepted video or authorize changes to it. [Studio ledger at c5d6495](https://github.com/mojeroshd/studio/blob/c5d6495804a47833cfe08fa8c08f92fd66ea8603/docs/ledger/task/rehearsal-03-captions2.md):
  - Dissolve duration and ghosting. Future reference ideas, to revisit after the first real episode only against a recorded failure (K12): cut directly within a topic, use a brief dissolve when the topic changes, and fade through black for about 1 s at major section breaks.
  - Caption box on dark graphics.
  - Bar-chart value reveal timing.
  - Shot 4 framing.
  - End silence.
  - Missing room tone.

- Background music for episodes: use the YouTube Audio Library and save licence proof (RED_LINES_CHECKLIST item 23). Owner approved recording this item; implementation is not authorized here.

- Future reference ideas, to revisit after the first real episode only against a recorded failure (K12): transcribe the final rendered audio and compare it with locked narration; for scene variety, consider at most three successive scenes of one type and splitting shots longer than about 10 s; connect script sections through cause or contrast (such as “therefore” or “but”) rather than mere sequence.
- Future reference ideas, to revisit after the first real episode only against a recorded failure (K12): hold a completed chart for 3–5 s; aim for captions of at most two lines and roughly 42 characters per line; consider 1–3 s pauses after key reveals in scripts.
- **Chart reveals — script-stage pause:** Plan a short pause after key chart reveals during script development; owner observed the round-4 chart hold was too short in the [private sample](https://github.com/mojeroshd/studio/releases/tag/test-silver-v31-chosen-style-04). Backlog only; not implemented by this Studio render task.

- **DONE — Graphic timing and stability rules:** The advisor’s owner-approved additions are in S50’s closed list; see the [task ledger](docs/ledger/task/permanent-rule-lessons.md) and friction 152–153. Automatic renderer checks remain unimplemented and need separate Studio work.
- Photo template polish, only if the owner asks: shot 5 interest line sits behind the caption until its fade; shot 4 tilts past the stamp grids; shot 2 bottom words behind the caption; caption text hard-swaps mid-dissolve. Shot 3 band photo only partly matches its sentence; a better 1917-1918 Liberty Loan advertising or sales image would fit.
- **Audit 18 — Studio findings** ([audit ledger](docs/ledger/task/external-static-audit.md)): owner-reported historical `npm ci` finding of 12 high vulnerabilities is not independently re-audited here; do not run `npm audit fix`. Renderer checks and other owner-reported visual findings above remain separate Studio work.
- **DONE — Minimal private publication draft:** Offline draft and validation exist; full-episode SRT and chapters await a real render. Owner-created thumbnails follow the [current policy](TOOLCHAIN/RULES/thumbnail-policy.md). The historic pack route remains missing; no publication is approved. See the [task ledger](docs/ledger/task/publication-step-01.md).
- **Repository cleanup — completed:** The [reclassification and proposal](docs/ledger/task/cleanup-deletion-proposal.md) records 35 USED, 47 NEEDED and no deletion candidates among the 82 UNSURE files. The passing K-U1 suite was retained and registered; the owner approved deletion of three non-runnable test files, tracked in the [cleanup ledger](docs/ledger/task/approved-obsolete-test-deletion.md). Retain the frozen EP2 dependencies and stated tracing limits.
- **Historical guide hash mismatches:** Investigate the 27 recorded mismatches between current historical guidance and its listed hashes; no lock changes were made. See the [inventory ledger](docs/ledger/task/cleanup-inventory.md#pin-discrepancy-discovered-not-changed).
- Extended active test baseline: on main `11c34125200153bdf1f553ca85ca62bdacf44352`, 2 failures and 89 errors (91 total) across the full active selection; historical `docs/TEST_RUN.txt` is a different snapshot with 2 failures and 87 errors (89 total). See [audit finding 4](docs/ledger/task/external-static-audit.md); do not compare counts without the named revision, selection and full failure IDs.
- The 25-cent thrift-stamp claim remains unverified; do not treat it as established.
- If Kit Builder must change code shared with the frozen EP2 producer, first isolate that producer (L194–L198, L204).
- **Audit 1 — consent and quota:** the v3.1 route binds free-tier provider actions to the actual topic or Text Lock receipt, current consent epoch, exact plan and code caps; legacy research retains its numeric reservation grant ([audit ledger](docs/ledger/task/external-static-audit.md)). Continue auditing provider accounting and unchanged platform gates. Unknown remaining account quota alone is not a gate. Never infer an account balance; stop and report quota, rate-limit or billing errors verbatim.
- **DONE — Research binding conflict:** historical evidence and limitations are in the [rehearsal research ledger](docs/ledger/task/rehearsal-03-research.md) and [preserved context](docs/ledger/task/docs-owner-context-history.md).
- **Audit 7 — duplicated editorial decision** ([audit ledger](docs/ledger/task/external-static-audit.md)): the topic-choice step should show each candidate’s demand-test result, and the owner’s informed topic choice should be recorded as the editorial decision, so it is not asked twice. This is a proposed future change, not an implemented bypass of current approval gates.
- **Audit 4 — reproducible test reports:** bind each report to source revision, dirty state, registry hash, environment and exact selection, and reconcile historical failure counts; see [audit ledger](docs/ledger/task/external-static-audit.md).
- **Audit 9 — restore summary:** distinguish verified embedded, verified external and absent master audio using the manifest and actual hash; see [audit ledger](docs/ledger/task/external-static-audit.md).
- **Audit 13 — release identity:** define one current manifest distinguishing product, source, schema and retained legacy versions; preserve historical labels. See [audit ledger](docs/ledger/task/external-static-audit.md).
- **Audit 14 — journal startup cost:** investigate an indexed retrieval route that preserves the append-only journal and active C26; any rule change is for the advisor. See [audit ledger](docs/ledger/task/external-static-audit.md).
- **Audit 15 — real-episode acceptance:** define evidence and ownership for the cross-repository publish-ready milestone without conflating a Phase 1 handoff with a Studio render or publication; see [audit ledger](docs/ledger/task/external-static-audit.md).
- **Audit 16 — entry-point hierarchy:** clarify universal versus role-specific reading routes without duplicating active rules; see [audit ledger](docs/ledger/task/external-static-audit.md).
- **Stage checkpoints — local creation implemented:** stage-specific archives, embedded master and separated research database are created and integrity-checked; the [runbook](docs/RUNBOOK.md#checkpoint-and-private-upload-every-completed-or-failed-stage) documents operator-driven private upload, re-download and SHA verification, restore and fresh consent. Remote transfer is not automated. Any future transfer automation is unimplemented; see [audit findings 10 and 17](docs/ledger/task/external-static-audit.md).
