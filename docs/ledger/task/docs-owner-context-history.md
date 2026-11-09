# Preserved documentation context before consolidation

Historical source text moved from the active roadmap, advisor handoff and runbook. It records past states, not current instructions. See the [rehearsal handoff ledger](rehearsal-03-handoff.md), [research ledger](rehearsal-03-research.md), and [silver publication ledger](silver-publication-package.md).

## PROJECT.md stages and current step

`````markdown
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
4. **IN PROGRESS — First episode pipeline test and private publication draft.** Hunt brothers silver was run as a silver pipeline test: the verified private handoff and Studio private render are complete; the owner rejected the render's visuals. The owner stopped publication work at a private text-only draft; no thumbnail images or final package were created, and no upload or public action is approved. The real first episode is still pending a demand-proven topic. Done criterion: the owner has a publish-ready file plus three title/thumbnail pairings. Record repository file access during this run without changing behavior or adding a gate; use it for [Repository cleanup](#backlog). Evidence: [advisor handoff](docs/ADVISOR_HANDOFF.md#current-step), [K24 and approval rules](docs/RULES.md), and [Decisions](docs/ADVISOR_HANDOFF.md). A package is not acceptance of the test video or permission to publish it.
5. **LATER — Routine production.** Follow the same path for each episode; fewer owner stops only with a safe design (L202). Done criterion: the same path is repeatable per episode without bypassing approvals. Evidence: [experience journal, L202](TOOLCHAIN/RULES/experience-journal.jsonl) and [Decisions](docs/ADVISOR_HANDOFF.md).

6. **DONE — Repository hygiene (meta).** Done criterion: inventory Markdown and text guidance, classify it with checks, and preserve protected files without deletion. Evidence: [hygiene task ledger](docs/ledger/task/doc-hygiene.md) and [historical guidance notice](docs/TOOLCHAIN_HISTORY.md).

## Current step

4 — The silver publication work is closed as a private text-only draft. The two owner-approved isolated timing fixes are complete. Repository cleanup retained and registered the passing K-U1 suite; the owner approved the three-file deletion, tracked in the [cleanup ledger](docs/ledger/task/approved-obsolete-test-deletion.md). The owner rejected the test render's visuals; the real first episode still needs a demand-proven topic. Keep public publication unapproved. See [advisor handoff](docs/ADVISOR_HANDOFF.md#next-action) and the [publication task ledger](docs/ledger/task/silver-publication-package.md).

Historical stage 3 — Rehearsal 03: Text Lock was issued and the locked narration exported; stage checkpoints were uploaded and hash-verified privately. Both provider models-list checks returned HTTP 200 through the shared transport. The owner stated both associated provider accounts are free with no payment method. The restored checkpoint started a new consent epoch; the former 2,000-request audio plan and its approval are superseded. The owner separately approved the exact 10-request plan after restore. The documented automatic run completed once: Gemini synthesis and Groq ASR returned HTTP 200, alignment passed at 100% coverage, and the resulting private checkpoint was uploaded and hash-verified. The owner listened and approved all six actual listening checkpoints; that result was recorded and privately checkpointed. The owner separately approved a private v3.1 handoff with six disclosed quotation gaps; it was independently verified and privately released. Future ledger creation rejects SUPPORTED claims without a nonempty exact-quote marker; the approved handoff remains unchanged. Studio rendered and privately released [test-rehearsal-03-map3](https://github.com/mojeroshd/studio/releases/tag/test-rehearsal-03-map3); the owner accepted and locked that full test as the then-final Rehearsal 03 result; the later owner-locked audio2 release is the current render baseline, as recorded in [Decisions](docs/ADVISOR_HANDOFF.md). Stages 2 and 3 are DONE based on the owner’s acceptance; Gemini acceptance is not recorded. Further work starts only after the owner’s yes; public publication is not approved. See the [handoff task ledger](docs/ledger/task/rehearsal-03-handoff.md), [Studio acceptance and follow-ups](https://github.com/mojeroshd/studio/blob/63d70e3bc113d48c9d4dee1b9433b5345d2b76db/docs/ledger/task/rehearsal-03-timeline.md) and [Decisions](docs/ADVISOR_HANDOFF.md).
`````

## ADVISOR_HANDOFF.md prior text

`````markdown
> Scope: status. Active rules: docs/RULES.md.

# Advisor handoff

Decisions and current context. For live heads, branches and releases, check GitHub. Active rules are in `docs/RULES.md`; the lesson journal is `TOOLCHAIN/RULES/experience-journal.jsonl`.

Roadmap and ordered work: [PROJECT.md](../PROJECT.md).

## Current step

Advisor transition: the next advisor starts at [ADVISOR_START.md](ADVISOR_START.md), follows its ordered readings, then the [RUNBOOK](RUNBOOK.md). The owner explicitly approved this transition. The repository is the source of status; check actual Git heads before acting.

- **Rehearsal 03:** locked final Studio `test-rehearsal-03-audio2`, with word-timed captions, motion graphics and YouTube Audio Library music, at approximately −14 LUFS. The motion/audio templates are owner-accepted. Stages 2 and 3 are closed; no public release is approved.
- **Stage 4:** Hunt brothers silver E1_R3 was a pipeline test: its text-locked, listening-approved private handoff and Studio private render are complete. The owner rejected the render's visuals. The owner stopped publication work at a private text-only draft, with no thumbnail images or final package; no public publication is approved. The real first episode remains pending a demand-proven topic. The ten handoff-only start adjustments are disclosed and timings remain reviewed estimates. The episode branch remains unmerged. See the [publication task ledger](ledger/task/silver-publication-package.md) and [private render](https://github.com/mojeroshd/studio/releases/tag/test-first-episode-silver-private).
- **Studio asset report:** the episode ledger records independent checks of 17 distinct source/PDF-page anchors from Studio main `5f5190b`; this is not complete-sentence visual inspection or rights clearance, and no photos were cleared. Studio owns asset sourcing and clearance.
- **Built today:** the official paged comment route with replies and its 403 stop fix, hash-bound consent manifest for one-sentence approval of multiple exact plans, and new S50 early-reveal and text-stability checks. Studio-related details here are owner-reported and not independently checked in this transition; no rule or gate changes follow.
- **Restore:** see the [episode ledger](https://github.com/mojeroshd/kit-builder/blob/9e7c1a3911f0bd1d738eee0db41d266457968353/docs/ledger/task/silver-E1/README.md#L191-L206) for the verified final handoff checkpoint and research archive. Verify both before restoration; a restored epoch requires fresh scoped consent.

### Next action

Standing duties for this stage: record which repository files are read or executed without changing behavior or adding a gate; explicitly review number-reading proposals and listen to the generated audio until the improvement in [Backlog](../PROJECT.md#backlog) is implemented.

Next: complete the approved three-file [repository cleanup deletion](ledger/task/approved-obsolete-test-deletion.md); the passing K-U1 tests are retained and registered. Fixture evidence reclassified the 82 UNSURE files and retains the tracing gaps. The two owner-approved isolated timing fixes and their tests are complete; the rest of the episode branch remains unmerged. The silver publication work is closed as a text-only draft; the legacy pack route is superseded/missing. See the [publication task ledger](ledger/task/silver-publication-package.md).

## Decisions

- Owner standing decision, verbatim, 2026-11-08: «تصمیم ثابت: همهٔ رونوشت‌هایی که من می‌فرستم را با اسکریپت شخصی خودم از زیرنویس عمومی همان ویدئوی یوتیوب گرفته‌ام و بدون تغییر می‌فرستم.» For K04, record these as `owner_supplied`, obtained with the owner's personal script from the same video's public YouTube captions, and supplied unmodified. Cite this standing owner decision rather than asking again about transcript provenance. It does not establish original download dates, completeness, authenticity, or waive any other gate. Source: current owner chat.
- Owner decision for topic research: weight evidence of an audience gap equally with demand in final ranking; neither criterion replaces the other. See [topic research ledger](ledger/task/first-episode-topic-research.md).
- Owner decision on comment approvals: the owner-reported chat relay blocks bursts of messages, so use the implemented hash-bound consent manifest to approve multiple exact per-video plans in one sentence. This supersedes the older separate-message procedure below for that manifest route, not individual plan scope, request caps, 403 stops, or any other gate. See [friction log](FRICTION_LOG.md) and the topic research ledger.

- Owner decision, verbatim, 2026-11-08: «برای من مصرف کامل سهمیهٔ رایگان روزانه اشکالی ندارد؛ کیفیت پژوهش از صرفه‌جویی در سهمیه مهم‌تر است. این را در تصمیم‌ها ثبت کنید. هنوز موضوعی انتخاب نمی‌کنم.» Source: current owner chat. Free-tier limits and the existing scoped-consent, quota, no-retry and other gates remain in force; this preference is not approval of a particular research or comment plan.
- Owner decision, verbatim, 2026-11-08: «تأییدهای جداگانه برای نظرهای هر ویدئو را می‌پذیرم.» This accepts the procedure, not any individual video request. Advisor direction: complete expanded metadata research first; then show each actual single-video, one-request plan separately for individual owner approvals.

- Owner decision, verbatim, 2026-11-08: «معیار بسته شدن مرحلهٔ ۲ پذیرش من است، نه پذیرش Gemini؛ نظر Gemini فقط شاهد بررسی است. با پذیرشی که برای test-rehearsal-03-map3 دادم، مرحلهٔ ۲ بسته است.» Acceptance evidence: [Studio timeline ledger at 63d70e3](https://github.com/mojeroshd/studio/blob/63d70e3bc113d48c9d4dee1b9433b5345d2b76db/docs/ledger/task/rehearsal-03-timeline.md). No Gemini acceptance is asserted.

- Advisor transition, Rehearsal 03: the owner approved the exact six-sentence script and the episode-specific `EDITORIAL_TEST` decision together. Those approvals do not waive other gates. The platform review previously blocked ambiguous transcript provenance; the clarified route now records the proven supply date and the owner-stated unknown download date. The owner separately approved the research brief and limitations, and then approved the corrected ledger and unchanged text for Text Lock. Real EpisodePack validation and research binding passed; the full new owner-review packet matched the preview and the fresh review passed. Text Lock has been issued, narration exported, and an exact audio plan prepared. The owner declared both associated provider accounts free without payment methods. The former 2,000-request audio plan and its approval are superseded. After restore, the owner separately approved the 10-request plan and the documented auto-run completed once: one Gemini synthesis and one Groq ASR call returned HTTP 200, alignment passed with 100% coverage, and the resulting private checkpoint was uploaded and hash-verified. The owner explicitly confirmed all six actual listening checkpoints; the native confirmation and private checkpoint were verified. The owner separately approved private v3.1 handoff with six disclosed quotation gaps; the real nine-member package passed independent verification as EXPORTED_WITH_GAPS and was privately released. Studio received scoped approval to render and privately release the corrected video and did so as [test-rehearsal-03-map3](https://github.com/mojeroshd/studio/releases/tag/test-rehearsal-03-map3). The owner accepted and locked that exact version as the then-final result, as verified in [Studio main’s timeline ledger](https://github.com/mojeroshd/studio/blob/63d70e3bc113d48c9d4dee1b9433b5345d2b76db/docs/ledger/task/rehearsal-03-timeline.md); stage 3 is DONE. Studio locked the map, comparison and timeline catalog rows. The owner’s acceptance closes stage 2; Gemini acceptance is not recorded and is not the criterion. The owner deferred the remaining issues to later work, not changes to the accepted video or new gates. Public publication remains unapproved. See the [handoff task ledger](ledger/task/rehearsal-03-handoff.md). Evidence and verified private checkpoints are in the [research task ledger](ledger/task/rehearsal-03-research.md) and [audio task ledger](ledger/task/rehearsal-03-audio-plan.md).
- MVP findings and proposed fixes are in [Backlog](../PROJECT.md#backlog): derive the numeric quota grant from recorded standing approval and verified limits; combine the informed topic choice and editorial decision without dropping the demand test; and protect local artifacts with stage-bound verified private checkpoints. None of those fixes has been implemented or waives a gate. See [friction on the research branch](https://github.com/mojeroshd/kit-builder/blob/b2492f9e4836a5d503f46193b6b0c3adbf1e56d6/docs/FRICTION_LOG.md).
- Owner communication: short, plain spoken Persian, with reports beginning with a three-line maximum `برای صاحب کار` section; Gemini’s entire analysis must be in one plain code block. The owner-selected map look remains test-v9. The editorial demand filter remains in force; the approved `EDITORIAL_TEST` is specific to this unpublished episode and is not a waiver of research or other gates. See [audience selection](../TOOLCHAIN/RULES/audience-selection.md).

- On 2026-11-07 the owner chose the money behind the Transcontinental Railroad for Rehearsal 03 and stated, translated verbatim: "The test video must be a short MVP so the process is checked. This video will never be published. Our goal is to find possible bugs and fix them, to build a stable, repeatable path for the main videos in future." The requested script is about six sentences and 30–45 seconds; this is test-only scope, not permission to publish or a waiver of the existing gates.

- On 2026-11-07 the owner chose to build map, timeline/date and comparison scenes inside Rehearsal 03, one at a time on real source-supported handoff sentences, starting from Studio catalog rows; the owner chose the test-v9 route-map look. Rehearsals 01 and 02 are too short to carry all three scene types. Studio’s [map discovery](https://github.com/mojeroshd/studio/blob/b8a6f3d054871fb9163e105c9ec2539d4eb7b4e9/docs/ledger/task/lean-map.md) found no sentence in either handoff naming movement between two places: the closest, B2_C2, says “The bond lots were purchased by the New York agency of the Dominion Bank of Canada.” It names no destination, so a route would be unsupported. The Rehearsal 03 topic has been chosen; never add sentences without source support (K03).
- The lean document scene is locked at Studio main 2eac77551e7a22880c265b8fd449f4252b2a8be7 (private test-rehearsal-01-lean-doc3): full-width cover, vertical tilt, scanner edges cropped, 0.88 caption box on documents, gold C highlight 0.65 over the complete clause, abutting bands, soft bottom fade. Accepted by the owner on 2026-11-07.
- The lean photo template is locked at Studio main 62a01ff1ba0d50487e623fee5dde39c2aaa70f4a (private test-rehearsal-02-lean4): full-frame cover; text-heavy posters at cover scale with vertical tilt only; photos keep their round 3 moves; one fixed lower-third caption; 0.5 s dissolves; static 3 s institution end card; source URLs in release notes. Owner and Gemini accepted it on 2026-11-07. Change it only for a new owner complaint.
- Ready sources to search first before designing any scene (A16, S30): calesthio/OpenMontage (AGPL-3.0; documentary-montage pipeline, adopted for the photo template); Vincentwei1021/video-talkcraft (licence unclear, ideas only); Remocn/remocn (MIT; transitions, backgrounds, scenes); iart-ai/motion-skills (MIT; data-viz and explainer skills); zhuyansen/awesome-claude-video-skills (curated list); JuneYaooo/rea-video (reverse-engineers a reference video; paid-provider need unverified). Read at most three per round and render within the round.
- Owner-supplied Gemini review of lean4: "This now looks and feels like a professional historical documentary"; remaining items are "minor polish only". Owner decision, verbatim in translation: "In my view it is good. I trust you and Gemini; I agree with whatever you decide. Always tell Gemini to deliver its analysis inside a simple plain code block."
- Phase 1 completed an end-to-end new-topic rehearsal: the private `rehearsal-02-handoff-v3` release contains the verified v3 handoff. This is evidence for that rehearsal, not a guarantee for all future topics.
- Phase 2 uses the isolated lean render path for v3 handoffs (S50): ready Remotion templates, four delivery checks, and owner plus Gemini review after each video round. The private first result is `test-rehearsal-02-lean`. Owner-reported feedback: "Almost everything is good, but it keeps doing repeated zooms. It has no transitions either."
- Historical, owner-reported: round 2 was sent to Studio as `task/lean-render-2`, requesting varied motion, cross-dissolves, cropped scanner borders, smaller captions, a static end card naming institutions, and URLs in release notes. At the earlier verification, no `test-rehearsal-02-lean2` release or remote `task/lean-render-2` branch was found; the later lean3 and lean4 results supersede that status.
- The four separate hash-chained Phase 1 owner approvals remain: Text Lock, exact audio plan, listening and exact export hashes. The content-derived approval design was stopped: Kit Builder `task/content-approvals` remains unmerged history; lessons L203–L205 describe the gaps.
- The owner stated verbatim: “روی حساب‌های Gemini و Groq مربوط به این دو کلید هیچ کارت بانکی یا روش پرداختی وصل نیست و هر دو رایگان‌اند. ادامه بده.” This is the owner-declared free-tier basis for these keys; it is not an independently verified billing record, and it does not carry consent across a restore.
- Owner-reported free-tier decision, provided verbatim in translation: "I always use free plans and I am never charged. If the daily maximum is used up, it does not matter to me; I have credit again the next day." Provider use is free tiers only; request caps remain in code because the platform review declined removing them. The agent uses the kit's documented per-run caps (README) without asking the owner, never above that provider's free-tier daily limit. The actual account-specific limits and existing default values have not been verified to match; do not assume a free-tier setting guarantees no charges.
- Owner-reported licensing preference, provided verbatim in translation: "I work alone; do not worry so much about licences." It does not waive the active asset and tool licence rules. Image source URLs remain recorded for credits and release notes.
- Studio `task/photo-template` is unmerged history at `630ed3f`: the label-gate approach did not produce a video. Its last recorded blocker was rejection of a valid institutional record URL before rendering.

- Owner method for graphics (2026-11-08): owner-made textless AI images may serve as graphic backgrounds/props only; all text, numbers, charts and labels are rendered by code; historical photos and documents stay real archival. In the video-review Context line, describe graphic backgrounds accordingly.
`````

## RUNBOOK.md historical topic-check observation

`````markdown
Keep `topic_check.csv`, its video detail and manifest as bounded evidence; an `INSUFFICIENT` result is not proof of demand. Rehearsal 03 used the normal native `front research run` and native topic-check, then a separately called `commentThreads.list` request for one relevance-ordered first page: 100 top-level comments, more available, no replies or further pages. All 57 audited YouTube requests returned HTTP 200; the single comment request was accounted separately from the native database. The recovery repeated that bounded route with 57 requests, all HTTP 200, again reserving one unit separately for comments. See [Rehearsal 03 research ledger](ledger/task/rehearsal-03-research.md), “Key supplied, research performed, preliminary review” and “Recovery after owner approval”. These observations do not prove a complete comment sample, current account quota, or a reusable exact comment command: that command was not recorded.
`````

## RUNBOOK.md historical video-review examples

`````markdown
The advisor gives the owner this fixed prompt; only the Context line changes per round. The owner returns Gemini's answer, one still per shot from the release (shot-1 ... shot-N) and his own opinion. Acceptance is the owner's decision; Gemini is evidence only. Verify every claim against the stills, word timings and decoded audio before acting; Gemini has reported present features as absent (document highlight) and mis-measured dissolves (1.0 s vs measured 0.5 s); in the Rehearsal 03 caption rounds it also reported a caption layout shift and a 0.3-0.4 s number delay that frame measurement did not confirm. For features verified present, add "verify before reporting otherwise" to Context. When only polish, flip-flops or test artifacts remain, lock (S50).
`````

## RUNBOOK.md previous Restore and fresh consent

`````markdown
Restore starts a new epoch. The actual fresh owner reply must name the action it authorizes; record it using `front consent` in the relevant section. The following historical planning-only message was genuinely given for Rehearsal 03; substitute the actual episode and verified cap in the request, and wait for the owner's own response. It does not permit synthesis or any provider request:

> اجازه می‌دهم پس از این بازیابی، برای تمرین سوم برنامهٔ صدا با همان متن قفل‌شده، صدا و لحن، و حداکثر ۱۰ درخواست Groq ساخته شود. در این مرحله هیچ درخواست سرویسی مجاز نیست؛ ساخت صدا فقط بعد از تأیید جداگانهٔ هش برنامه.

The generic consent file does not mechanically enforce the planning-only scope. An advisor clarified this exact route for Rehearsal 03; that did not change the code or grant a general exemption from platform review. Respect the actual message and do not run audio without the separate exact-plan approval. If review blocks the consent call, stop and quote it verbatim; never rephrase or bypass it (L225; friction 139–142). An embedded master can exist even if the generic restore summary says it was not supplied; check the manifest and hash, not the summary alone (friction 148).
`````

## RUNBOOK.md previous Paged comments route

`````markdown
For an explicitly approved paged scope, use `front comments plan "$PROJECT" --config "$CONFIG" --video-id "$VIDEO_ID" --max-requests 50`. This creates a fresh v2 plan binding both official endpoints, the 50-request per-video cap, per-page costs, parameters, output and config/tool identity. For a single-plan approval, show the exact video, cap and plan hash; record a fresh grant covering its `quota_units`, then use `comments run --confirm-plan`. Do not reuse a v1 approval. The v2 route fetches a relevance-ordered thread page, then its reply pages, before advancing to the next thread page. Every thread or reply page consumes one of the shared 50 per-video slots. It stops at the last page, the cap or the first error; at most 100 items per page is an upper bound, not a promise of 5,000 comments or a complete census. A partial failure preserves collected pages and statuses; the front command attempts a failure checkpoint. Never automatically retry. The same no-caption, free-tier, quota, retention and fresh-consent controls apply. The 1-page v1 route remains available for explicitly scoped legacy plans.
`````

## RUNBOOK.md previous Narration and listening

`````markdown
### 4. **Narration and listening — OWNER INPUT; free tiers only.** The default
   route is Gemini TTS (`gemini-3.8-flash-tts`, Charon, `Investigative,
   conversational`) followed by Groq Whisper, selected before synthesis. After
   Text Lock/export, record the actual current owner consent, inspect the plan,
   and use its exact `consent_sha256`. The agent uses the documented per-run ASR
   cap without asking the owner, never above the provider's free-tier daily limit.
   The existing exact-plan approval includes that ceiling; its interaction with
   the standing decision is tracked in the `PROJECT.md` Backlog. Do not bypass
   the existing gate. At most two TTS requests are permitted;
   no automatic retry, paid call, or provider/manual fallback is authorized.
   Put the API keys in the environment only for the authorized command.

```sh
python3 -B TOOLCHAIN/run.py front consent "$PROJECT" --message "$AUDIO_CONSENT_MESSAGE" --intent-ref "$AUDIO_INTENT_REF" --quota-units 0
python3 -B TOOLCHAIN/run.py front audio "$PROJECT" auto-plan --asr-max-requests 10
# After the actual exact-plan reply, record it, set PLAN_HASH to its consent_sha256, then run once.
python3 -B TOOLCHAIN/run.py front consent "$PROJECT" --message "$PLAN_REPLY" --intent-ref "$PLAN_INTENT_REF" --quota-units 0
python3 -B TOOLCHAIN/run.py front audio "$PROJECT" auto-run --asr-max-requests 10 --confirm-plan "$PLAN_HASH"
```

   The two separate owner messages are mandatory: first the planning-only message in Restore (or an actual fresh equivalent); after the new plan is shown, ask for the historically accepted exact response `تأیید طرح <PLAN_HASH>`. Wait for the actual reply, check the exact current `consent_sha256`, record that reply again through `front consent --quota-units 0` with the current-chat intent, then run once. Preserve the exact plan and checkpoint privately before the stop. `auto-run` includes synthesis and alignment; upload its actual success or automatic failure checkpoint immediately, not a fabricated intermediate stop. Log each provider request and exact HTTP status; on ASR/alignment rejection retain raw response and stop (L225; friction 145). Do not edit raw timestamps, weaken checks, or automatically retry. Any subsequent recovery must comply with active rules and its actual scoped owner approval. The run cap is 10 Groq requests only if within the current free daily limit; at most two TTS chunks, and the exact plan may specify fewer.
`````

## RUNBOOK listening example

`````markdown
   Send the master audio and the generated listening checkpoints to the owner. The Rehearsal 03 owner actually replied `هر شش بخش صدا را شنیدم و تأیید می‌کنم`; use only a count matching the current checkpoints, and do not infer an all-pass reply from general listening (friction 92). Wait for the real reply. Privately verify the timing checkpoint.
`````

## RUNBOOK Studio closeout

`````markdown
The Rehearsal 03 accepted closeout is Studio `docs/ledger/task/rehearsal-03-timeline.md` at main commit `63d70e3bc113d48c9d4dee1b9433b5345d2b76db`.
`````

## HANDOFF previous current-context summary

`````markdown
- The silver pipeline test and private render are complete; the owner rejected the visuals, and publication stopped at a private text-only draft. The real first episode is pending a demand-proven topic. See the [silver ledger](ledger/task/silver-publication-package.md).
`````

## PROJECT research binding closeout

`````markdown
- Research binding source-reference conflict (friction 119): resolved for Rehearsal 03 with tested fail-fast and source-only rebind, real verified binding, identical preview/real packet and fresh owner review. The prior ledger and review remain preserved; no approval was carried.
`````
