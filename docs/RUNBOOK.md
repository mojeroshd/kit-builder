> Scope: episode operations. Active rules: docs/RULES.md.

# Episode runbook

## Current route (2026-11-22)

- **Production route: Frozen Format** (docs/FROZEN_FORMAT_V1.md). Episodes are JSON shot lists against the frozen template library, sealed stage by stage in the episode's `episode-state.json`. The v3.1/lean route documented below is **legacy/reference** — it produced E1–E5 and is not the production route; where its code paths call a stage gate, they delegate to the kit episode-state module (Studio's lean-render gate included, audit 2026-11-22 item L).
- **Autonomy:** full autonomy was restored by the owner on 2026-11-23 and governs production: the five gates are internal quality checks, not owner approvals, and no stage waits for an owner stop (docs/RULES.md [C16]–[C17]). The owner-stop lines in the legacy route below are legacy-route history; they do not bind the Frozen Format production route.
- **Captions:** delivered as a separate `captions.srt` whose word stream must equal the locked narration, uploaded with the video and verified by read-back (the uploader enforces the read-back); captions are never burned into the picture.
- **State habit:** the episode-state record is committed and pushed with each stage's own commit — a stage that exists only in a local checkout does not exist.
- **Sound:** narration + music only (all sound effects removed 2026-11-21; the horn motif is banned forever); music at the settled v3 bed ratio (docs/DECISIONS.md, 2026-11-21) and the bed covers the whole film — when a track ends, the next rotation track is placed on the timeline (owner rule, 2026-12-10).
- **Release decision (flip, 2026-12-10):** from Episode 18 the six release categories decide, recomputed on the exact film bytes with an independent cold pass and the owner's approval bound to the film hash; the nineteen former blockers are advisory (they run and report, they do not block) and the old seal decides nothing new (docs/RULES.md C03; docs/DECISIONS.md, THE FLIP). Pre-flip closed packets keep hash-only verification.
- **Cadence:** three long videos per week (Tuesday, Thursday, Saturday, 16:00 America/New_York) plus one Short every day at 16:20 America/New_York; no one-video-per-day cap (docs/RULES.md C16).
- **Repo visibility:** public only while the GitHub Actions quota requires it, private again when the quota resets (owner ruling, 2026-12-10); while public, the K09 never-list — credentials/tokens/keys, owner personal data, unreleased episode film/narration audio/script packages — never enters a release or the repo.
- **Render privacy while public (owner, 2026-12-10):** the Actions render route necessarily exposes the inputs prerelease and film artifacts publicly, so exposure is bounded to the render window — artifacts retain 1 day, `render.yml`'s cleanup job deletes the inputs prerelease when the join ends (any outcome; a re-run re-uploads inputs), and the agent deletes the run's artifacts immediately after pulling the film locally and verifies count 0. Audit packs are exempt by design. Personal account addresses never enter repo docs (role names only; addresses live in agent memory/vault) — history before 2026-12-10 still contains them until the repo is private or history is rewritten.

## Recovery — credentials, tokens and review access

Locations only; values are never written in any repo, log or chat.

- **GitHub + API keys:** the protected directory `~/workspace/user/files/` (mode 0600): `Token-Github.txt` (working copy `~/workspace/studio-work/.setup-token`), `API-Gemini*.txt` (four distinct projects; owner rule (2026-12-10): rotate Gemini keys without asking — after 10 whole-take attempts rotate to the next key (docs/RULES.md K06); a quota/rate-limit error on synthesis stops that attempt and is reported verbatim, rotation to the next project key proceeds without waiting for approval), `API-Groq.txt`, `API-YouTube.txt`.
- **YouTube OAuth:** the app is published **In production** (2026-11-20) and the token at `~/workspace/user/files/YouTube-OAuth-Token.json` is **permanent** — no weekly expiry; it persists unless revoked or unused for six months. Any older DECISIONS text about a weekly Testing-mode fallback is superseded by this section. Never click "Submit for verification" / "Verify Branding". On the account-picker screen always choose "What's going on?" first (it binds Time And Ledger); the token bound to Sir Papion is set aside as `YouTube-OAuth-Token-SirPapion-backup.json` and must never be used for uploads. Verify the channel with channels.list before any upload — the uploader now enforces the binding, the cadence slot and the state record itself.
- **Cold-review access:** the independent cold pass on the exact delivered file is required (docs/RULES.md A15); no named external web route is mandatory — any independent reviewer route the agent can actually run counts, its route and triage are recorded with the stage record, and a re-render invalidates the pass. Any reviewer login lives in the Secure Vault, never in files or chat; the agent signs in itself and asks the owner only for a one-time code. If a chosen route is down, run another independent route and record the substitution in the triage — the evidence bar does not drop.
- **Seal key:** the episode-state seal is an HMAC keyed from `~/workspace/user/files/Seal-HMAC-Key.txt` (mode 0600, inside the protected directory; the `TAL_SEAL_HMAC_KEY_FILE` environment variable overrides the location). Without it, sealing new stage entries is refused and keyed records cannot be verified — an absent key is a refusal, never a fallback. Recovery: restore the protected directory first (restore order step 1 below), before any stage work. The key's value is never written in any repo, log or chat.
- **Git hooks:** the sandbox bootstrap sets `core.hooksPath` in the kit clone (`scripts/hooks`, whose pre-push runs the gate suites). This binds only clones on machines where the bootstrap or the config ran; free private repos have no branch protection. GitHub Actions CI (`.github/workflows/ci.yml`) runs the same gate-suite command list server-side on every push to main, plus the rules-docs suite, the ledger self-check and the edge grid; the hook is the local tripwire, CI is the server-side run — neither replaces the other. CI is the verdict source for suite results: no committed test-run verdict files (a stale `docs/TEST_RUN.txt` recording failures=2 errors=87 against green CI was deleted 2026-12-10; a verdict file in the tree goes stale the next commit and then contradicts the real run).
- **Restore order after a sandbox loss:** (1) the protected directory; (2) clone kit-builder and run the sandbox bootstrap; (3) verify every episode record: inventory them with `find docs/ledger -name episode-state.json`, then run `python3 -B scripts/episode_state.py status <record>` on each and `python3 -B scripts/episode_state.py check <record> <stage>` for each stage the record carries (the record count changes as episodes land — never trust a hard-coded count); (4) read docs/ADVISOR_HANDOFF.md and this runbook's current-route block before any stage work.

## Route at a glance

0. **Pre-topic discovery — candidate evidence only.** Create a private v3.1 project and a metadata-only config inside it; set retries to zero and captions off, retain the real quota ledger and account conservatively for outside usage. With the actual scoped owner message recorded in the current epoch, run the offline `front research discovery-plan "$PROJECT" --config "$CONFIG"` and use its returned hash in `front research run "$PROJECT" --discovery-plan "$DISCOVERY_PLAN_SHA256"`. Set the YouTube key in the process environment only. Allowed requests are `search`, `videos`, `channels`, and `playlistItems`; comments, captions, transcripts, automatic retries, paid calls, and a topic choice are excluded. Inspect every recorded HTTP status and stop on an unrecoverable authentication or rate-limit error. Estimates are not account balances. Review relevance, sources and S06 visual availability; approximate half-shot coverage cannot be certified before actual shots exist. The owner still chooses the topic at gate 1.

1. **Topic and brief — owner stop: yes.** Select a supported topic and approve its scoped research packet: [v3.1 topic gate](#new-project-v31-gates).
2. **Research and claims — owner stop: no additional stop.** Execute only within that receipt and caps, then bind evidence: [v3.1 route](#new-project-v31-gates).
3. **Studio availability — owner stop: no.** Check real visual candidates and rights before script review: [pre-Text Lock](#pre-text-lock-asset-availability).
4. **Script and Text Lock — owner stop: yes.** Review the exact narration, intents, sources and scope: [v3.1 gates](#new-project-v31-gates).
5. **Audio and listening — owner stop: yes, for listening.** Run only the approved bounded plan and review the actual sound: [v3.1 gates](#new-project-v31-gates).
6. **Verified private handoff — owner stop: no additional stop.** Export under the actual listening receipt: [v3.1 gates](#new-project-v31-gates).
7. **Studio render and final video — owner stop: yes, for that exact video.** Follow [Studio](#studio) and its linked render route; review the actual output: [video review](#video-review-every-render).
8. **Private final package — owner stop: yes, for acceptance.** Use actual accepted video, captions and evidence: [Studio and publication](#studio) and [owner-message formats](#owner-message-formats).

Attachments, only when needed and unavailable: setup token, Gemini and Groq key files for approved provider work, and the applicable owner-supplied media and private receipts. See [checkpoint and restore](#restore-and-fresh-consent) and [Studio](#studio); never record credential fingerprints.

On any stop, search docs/FRICTION_LOG.md by the verbatim error first.

Run the route view at episode start and before every owner gate.

```sh
python3 -B TOOLCHAIN/run.py front doctor "$PROJECT" --route
```

The view is read-only and diagnostic, not an approval or a new gate. A missing or unverified record does not prove that an external Studio step was never done; verify it in Studio. Under the owner's Sweet-Spot decision, re-record the actual approved gate decision after restore without asking again; current CLI checks remain as described below.

Run `python3 -B TOOLCHAIN/run.py friction "<verbatim error>"` to list matching rows and their recorded resolutions. A matching message does not establish the same cause or transfer an approval.

Use this after the ordered readings in [Main-agent entry](ADVISOR_START.md); this is the first operational read. The command route is Phase 1; video review is the owner's own review (see [Video review](#video-review-every-render)). Set every capitalized shell variable to the real, current episode value; never use example hashes, fixtures, past replies or guessed IDs as current evidence. Use canonical absolute paths (C09). Keep a task ledger with the state, commands, exact HTTP statuses, checkpoint hashes, actual owner-message references and evidence. No automatic retry; free tiers only. On an unrecoverable quota, rate-limit or authentication error report its verbatim message (C18). Stop on review/platform blocks or failed gates; preserve raw responses and failure checkpoints. An owner reply never implies approval outside the scope shown to them.

## Operational recovery and consent invariants

After every actual owner reply and every provider step, including a failed step, capture the current project checkpoint and privately upload and verify it using [Checkpoint and private upload](#checkpoint-and-private-upload-every-completed-or-failed-stage). If the identical asset already exists, verify its bytes rather than overwrite it.

On every stop or error, run `python3 -B TOOLCHAIN/run.py friction "<verbatim error>"` and search the experience journal for the relevant lesson before diagnosing a new cause.

Restore only when the project is missing or fails verification; do not restore a valid existing project merely because a chat or epoch changed. Front-stage checkpoints carry the epoch and project-bound consent (see [Restore and fresh consent](#restore-and-fresh-consent)); a restore of an archive without that carry opens a new epoch: automatically re-record the owner's existing gate approval from DECISIONS.md under C16 and K02. Existing project-bound current-consent records survive relocation; their recorded 24-hour window is enforced when one would authorize a new dispatch — record a fresh record from the owner's actual recorded decision instead of reusing an expired one. Separate receipt-specific checks may still require re-recording; never fabricate an owner message or bypass a refusal.

For a verifier-controlled consent sentence, show and copy the sentence from the current verifier output; do not compose or alter it. This does not change what the verifier accepts: where a legacy verifier prints an example but accepts other qualifying wording, that example is not a new exact-match rule. Other reply forms, including standalone Text Lock approval, remain as specified for their gates.

## Working conventions (adopted 2026-11-19)

Practices adopted at documentation level from a survey of external agent-skill repositories (docs/DECISIONS.md, 2026-11-19). They bind how work is done, not what the gates check; no command in this section is a gate step.

- **Post-mortem before retry.** After any failed or burned run — a step that failed, a round consumed without its result, work that went off-pipeline — the task ledger first records a short post-mortem: what happened, the evidence (exact errors, statuses, hashes), the root cause, and the verified fix. No retry of that step begins before the post-mortem is written. A friction-log entry records the error; the post-mortem records the run. (From obra/superpowers' diagnosing practice.)
- **Two-stage review of delegated work.** Work produced by a subagent or executor is reviewed in two separate passes, in this order: first spec compliance — the result does exactly what the brief required, nothing missing and nothing extra; then quality — it is correct, clean and consistent with the repository's rules. A pass in one stage does not substitute for the other, and findings are fixed and re-reviewed in the stage that raised them. (From obra/superpowers.)
- **Skill anatomy.** Any new or revised skill document carries four sections: Process (the steps), Rationalizations (the excuses for skipping steps, each with its rebuttal), Red Flags (observable signs the skill is being misapplied — stop conditions), and Verification (the evidence that must exist before the work may be called done; "seems right" is never sufficient). The story-craft review sheet in TOOLCHAIN/RULES/story_craft.md is the worked example. (From addyosmani/agent-skills.)
- **`shortcut:` debt markers.** A deliberate in-code deferral — a simplification taken on purpose, to be revisited — is marked at the site with a `shortcut:` comment naming what was deferred and why, and is harvested into the current task ledger in the same change. An unmarked deferral is a defect; a marked one is tracked debt that cannot silently become permanent. (From DietrichGebert/ponytail.)
- **Packet CSVs are written LF-only.** Any CSV that becomes hash-bound packet content (claim-ledger.csv, asset-pool.csv, the FRONT ledger CSVs) must be written with LF line endings — Python's csv module defaults to CRLF, and git's LF normalization then changes the bytes and breaks the hash binding (lab F-PROC-3, v2.10). In code: every csv writer carries `lineterminator='\n'` (guarded by scripts/test_fix3_packet_csv.py); in packet-authoring tools and one-off scripts, set it explicitly or write the rows with plain text joins.

## New chat resume

The owner works with one main agent in one ongoing conversation (2026-11-18); work is not handed between chats, and this heading is kept as a stable anchor. When a session must resume cold, the repositories are the source of truth — no copied prompt is needed:

1. Read AGENTS.md (Step 0), ADVISOR_START.md, DECISIONS, RULES, this RUNBOOK and the current task ledger, including its Resume here. Reuse the recorded branch and commit, project checkpoint and SHA-256, bound database archive and SHA-256 if any, and release tag from that ledger.
2. List all required owner attachments through the next owner stop, as named in the ledger's Resume here; attach only those not already available, without exposing credentials. Reconcile newer task ledgers and release assets before selecting the newest full checkpoint of the latest stage; upload order alone does not establish checkpoint creation order.
3. Check for rollback first. If setup is missing, bootstrap per AGENTS.md Step 0; never print, log or hash the setup token.
4. Check the release is private, download the exact recorded checkpoint and bound database archive, verify each SHA-256 and ZIP integrity, then restore using this RUNBOOK only if the project is missing or fails verification. A current checkpoint carries its epoch and consent (see [Restore and fresh consent](#restore-and-fresh-consent)); for an older archive, automatically re-record the actual gate approval from DECISIONS.md using the required CLI receipt, without asking again; do not fabricate the owner message or bypass an existing verifier refusal.
5. Resume only the recorded task and its existing scope. Run `python3 -B TOOLCHAIN/tests/test_rules_docs.py` and `python3 -B TOOLCHAIN/run.py test` only; do not run `--extended`. Merge each repository independently when its own active checks pass. Push each passing step and keep Resume here current. Report real blockers and the exact next step.

Routine work and automatic re-recording of existing gate approvals follow the [Sweet-Spot decision](DECISIONS.md#2026-11-14--sweet-spot--optimum-workflow-simplification).

## New-project v3.1 gates

New projects created by `front init` use the v3.1 witness model. The numbered Phase 1 command sequence below describes the **pre-v3.1 legacy route**, not a runnable sequence for a v3.1 project: do not use its old planning, audio confirmation or export-consent commands on a marked project. Kit Builder front owns gates 1–3; Studio render owns gate 4 and the publication step owns gate 5. The front tests do not certify the latter two. Official research and comment execution after gate 1 is bound to the topic receipt and code caps; planning-only packets never authorize execution.

The standalone v2 exporter is legacy, EP2 reproduction only; not an approved route for new projects. The [Backlog](../PROJECT.md#backlog) retains the frozen-producer isolation work.

### Owner-message formats

These are requests, not approvals. Show the complete actual packet and its hash before asking, retain the real reply and reference in a private project outside Git, and bind each decision to the exact shown inputs. Do not fabricate a reply or assume a request was approved. A changed approved input requires that gate again; following restore, the owner directs automatic re-recording of the recorded approval in the new epoch. Private test renders do not authorize publication.

1. **Topic choice:** Show the actual topic, research brief and limitations in the v3.1 topic packet. Ask the owner to select that topic and approve the packet's disclosed free-tier official research and comment planning and execution scope. A standalone `تأیید` or `approve` is accepted only in response to the packet actually shown. Each candidate's brief also cites, alongside its primary sources, what the existing asset inventory can actually illustrate (channel asset-bank plates and music, owner backgrounds, and photo pools already held in the repos and releases), so topic choice accounts for visual coverage before research begins; this is an input to the packet, not a new gate (workflow audit 01, step 3).
2. **Text Lock:** Show the generated full narration, sentence-level visual intents, sources and review packet, including its explicit free-tier synthesis and ASR scope and code caps. Review the per-sentence numeric reading proposals and unresolved forms; they are suggestions, not changes to locked text. Ask for approval of that exact packet and Text Lock. Record the actual positive reply and reference; a change request is not approval. No paid service, retry, artwork or publication is included.
3. **Listening acceptance:** Present the audio, every listening checkpoint, the v3.1 listening packet and its disclosed word projections and private handoff scope. Ask whether every checkpoint passes and whether the disclosed private handoff is approved. A standalone `تأیید` or `approve` is accepted only after that exact scope is shown. If any checkpoint fails, do not mark all-pass.
4. **Final-video acceptance:** Show the exact private rendered file and its SHA-256, evidence and limitations. Ask for acceptance of that specific video. Preserve the actual message, reference and file hash privately; no publication is implied. This is not a front-path gate.
5. **Final package acceptance:** Show the owner the exact private package, its contents, hashes and limitations; preserve the actual acceptance and reference. This is not a front-path gate.


Suggested owner-facing requests (replace placeholders only with actual values; these are not replies):

- Topic: «موضوع، طرح پژوهش و محدودیت‌های بستهٔ `<TOPIC_PACKET_SHA256>` را برای انتخاب موضوع و برنامه‌ریزی و اجرای پژوهش و دریافت نظرها فقط از مسیر رسمی رایگان در سقف کد و بدون تلاش خودکار دوباره بررسی و در صورت موافقت تأیید کنید.»
- Text Lock: «متن، منابع و قصد تصویری هر جمله در بستهٔ `<TEXT_PACKET_SHA256>` را بررسی کنید. آیا قفل متن و تبدیل گفتار و تشخیص گفتار در سقف رایگانِ نشان‌داده‌شده را تأیید می‌کنید؟»
- Listening: «صدا، همهٔ نقاط شنیداری و اصلاح‌های زمانیِ افشاشده در بستهٔ `<LISTENING_PACKET_SHA256>` را بررسی کنید. آیا همهٔ نقاط را قبول دارید و تحویل خصوصیِ توصیف‌شده را تأیید می‌کنید؟»
- Final video: «آیا نسخهٔ خصوصیِ ارائه‌شده با اثرانگشت `<VIDEO_SHA256>` را با محدودیت‌های نشان‌داده‌شده به‌عنوان ویدیوی نهایی قبول می‌کنید؟ این درخواست اجازهٔ انتشار نیست.»
- Final package: «آیا بستهٔ نهاییِ خصوصیِ ارائه‌شده با ویدیوی `<VIDEO_SHA256>`، عنوان، توضیحات و تصویر بندانگشتیِ نشان‌داده‌شده را تأیید می‌کنید؟»

For v3.1, use real project-relative topic, brief and limitations files and a private actual owner reply file. Show the complete generated packet and scope before obtaining the real reply; capture the returned packet and receipt hashes and actual reference, not examples. Record the same reply and reference in the current epoch. These commands do not create an approval:

```sh
python3 -B TOOLCHAIN/run.py front v31-topic prepare "$PROJECT" --topic "$TOPIC_REL" --brief "$BRIEF_REL" --limitations "$LIMITATIONS_REL"
python3 -B TOOLCHAIN/run.py front v31-topic accept "$PROJECT" --packet-sha256 "$TOPIC_PACKET_SHA256" --message-file "$TOPIC_REPLY_FILE" --intent-ref "$TOPIC_INTENT_REF"
python3 -B TOOLCHAIN/run.py front consent "$PROJECT" --message "$(cat "$TOPIC_REPLY_FILE")" --intent-ref "$TOPIC_INTENT_REF" --quota-units 0
python3 -B TOOLCHAIN/run.py front research v31-plan "$PROJECT" --config "$CONFIG" --topic-receipt "$TOPIC_RECEIPT_SHA256"
python3 -B TOOLCHAIN/run.py front research run "$PROJECT" --topic-receipt "$TOPIC_RECEIPT_SHA256"
# For MARKET_LED topic-check, prepare a real project-local topics CSV and new output path.
python3 -B TOOLCHAIN/run.py front research v31-topic-check-plan "$PROJECT" --config "$CONFIG" --topics "$TOPICS" --output "$TOPIC_OUT" --topic-receipt "$TOPIC_RECEIPT_SHA256"
python3 -B TOOLCHAIN/run.py front research v31-topic-check-run "$PROJECT" --topic-receipt "$TOPIC_RECEIPT_SHA256" --topic-check-plan "$TOPIC_CHECK_PLAN_SHA256"
python3 -B TOOLCHAIN/run.py front comments v31-plan "$PROJECT" --config "$CONFIG" --video-id "$VIDEO_ID" --topic-receipt "$TOPIC_RECEIPT_SHA256" --max-requests "$COMMENT_MAX_REQUESTS"
python3 -B TOOLCHAIN/run.py front comments run "$PROJECT" --confirm-plan "$COMMENT_PLAN_SHA256" --topic-receipt "$TOPIC_RECEIPT_SHA256"
```

After the native topic-check capture, keyword matches are candidates only: the initial summary is `INSUFFICIENT` while any candidate awaits review. Examine each candidate's captured title and description in `relevance_review_input.json`, and fill each row of `relevance_review_template.json` with a Boolean `on_topic` and one-line reason; retain its topic, video ID and metadata hash. Save as a new decisions JSON. Finalize offline into a **new** directory using the pinned native research tool (the captured files remain unchanged):

```sh
TOOL_SRC="$(python3 -B -c 'import sys;sys.path.insert(0,"TOOLCHAIN/SYSTEM/scripts/python");from front_research import tool;print(tool()[0]/"src")')"
PYTHONPATH="$TOOL_SRC:$PYTHONPATH" python3 -B -m yt_outlier.cli topic-check-review "$TOPIC_OUT/relevance_review_input.json" "$DECISIONS_JSON" --out "$REVIEWED_TOPIC_OUT"
```

The first command resolves `TOOL_SRC` from the verified pinned research build. Missing, duplicate or metadata-mismatched judgments stop finalization. Use the reviewed CSVs and dated manifest for subsequent selection; this is metadata judgment, not proof of content or audience demand. Record the review and checkpoint. The unreviewed legacy capture is not a reviewed result.

Plans are offline. Topic-check runs the native 180-day window in the project working directory, with the same project database, and only permits search, videos and channels; its exact topic CSV, configuration, output path, receipt and epoch are bound. A failed or unfinished plan is not retried automatically. Retain the native summary, videos CSV, dated manifest and recorded HTTP statuses. Research and official comments verify the topic, brief, limitations, current epoch and exact plan before execution and before each provider request. Use the same native quota database and configured code caps; no automatic retries. After restore re-record the existing actual gate decision in the new epoch and regenerate each plan; current verifier checks still apply. Old planning-only packets require a new topic review, not a retroactive expansion. Comment plans must be individually topic-bound; the legacy manifest path is not a v3.1 route. Capture and privately verify each returned checkpoint.

For Text Lock, run `front v31-shots` before `front prepare-review`, `front review`, and `front text-lock`. In the same epoch, record the **same actual Text Lock reply and reference** with `front consent "$PROJECT" --message "$(cat "$TEXT_REPLY_FILE")" --intent-ref "$REVIEW_INTENT_REF" --quota-units 0`; this records the already given gate-2 decision, not an additional approval. Then use `front audio "$PROJECT" v31-plan` and `front audio "$PROJECT" v31-run`, with the same explicit `--asr-max-requests` if needed. After listening, use `front v31-listening prepare` and `confirm` with the actual reply and reference, then `front handoff-v31 --listening-receipt` with its actual receipt. Observe each command's checks and checkpoints; these summaries do not replace its exact arguments or the remaining approval requirements.

Unknown remaining account quota alone is not a gate. Apply the code caps; report unrecoverable quota, rate-limit or authentication errors verbatim, preserving evidence without automatic retry. Do not infer an account balance. This does not remove a code-enforced grant or extend an owner's approval scope.

After a restore, generate the complete current consent packet and use the actual verified receipt and applicable scope (`topic`, `audio`, or `handoff`); the example selects `topic`. The owner directs automatic re-recording, but the current verifier still enforces its existing sentence and epoch checks:

```sh
python3 -B TOOLCHAIN/run.py front v31-consent-packet "$PROJECT" --scope topic --receipt "$RECEIPT_SHA256"
```

The verifier supplies `accepted_sentence` with the actual receipt hash and the reviewed packet. Legacy research and audio plan command output likewise includes the exact plan sentence from the legacy verifier; it does not change the plan bytes or accepted approval. Legacy comment plan and manifest output also includes a verifier-generated accepted example; that older verifier accepts other qualifying wordings too, so the example is not a new exact-match rule. It is a request, not consent. Record only the owner's real reply and reference. This does not expand the old review scope, override stricter owner caps, or permit provider calls without a valid fresh grant.

## Doctor state map

Run `front setup --verify` and `front doctor` in the steps below. Doctor's missing checks are independent and may appear together, not a single linear state. Resolve each in dependency order; checkpoint and privately verify after each accepted stage and after any failure. A diagnostic status is not owner consent.

| Doctor result/check | Next operation and owner stop |
| --- | --- |
| `project` | Initialize a new project (§1); no owner-message template needed. |
| `structured_claims` | Create the sourced claim ledger (§2); SUPPORTED means an exact-quote locator. |
| `original_research` | Plan, approve and run research; select and import owner transcripts, build/check/bind EpisodePack (§1–2). |
| `draft_mechanical` | Draft from the approved pack (§2); fix the real reported defect, not the gate. |
| `owner_text_review` | Show the actual packet and get the actual owner review (§3). |
| `Text_Lock` | Only after genuine script approval and bound research, issue Text Lock and export narration (§3–4). |
| `handoff_claim_mapping` | Resolve the actual claim-to-source mapping in the EpisodePack (§2); if a reviewed ledger changes, re-review using the source-rebind route; never transfer approval. |
| `fresh_consent` | The current verifier requires a current-epoch scoped record. Front checkpoints carry that record with the epoch, so restore reinstates it; only a checkpoint without carried consent needs the existing gate decision re-recorded (§Restore). |
| `accepted_timing` | For v3.1, use the Text Lock-bound audio plan, one run, alignment and the actual listening receipt; legacy §4 retains its exact-plan approval. |
| `BLOCKED` | Read the missing list and resolve the actual blockers above; not permission to act. |
| `RESTORE_CHECK_PASS` / `DRY_RUN_CHECK_PASS` | Narrow diagnostic-only permission; neither allows production or provider calls. Obtain the actual appropriate fresh permission. |
| `READY_FOR_HANDOFF` | For a v3.1 witnessed project, verify the listening receipt and export privately with `handoff-v31 --listening-receipt`; the separate export grant in §5 applies only to pre-v3.1 projects. |

`RESEARCH_IN_PROGRESS` uses §1–2. Audio workflow state may additionally read `TEXT_LOCKED`, `NARRATION_EXPORT_BLOCKED`, `AUDIO_PLAN_PENDING`, `WAITING_OWNER_AUDIO`, `AUDIO_ACCEPTED`, `ALIGNMENT_CORRECTION_ROUND`, `LISTENING_REVIEW_PENDING`, `LISTENING_SHOTS_BLOCKED`, or `TIMING_ACCEPTED`: use §3–5 and the actual gate output, not the status name as evidence of acceptance. Later Studio scene/render states belong to Studio's own docs (§Studio).

## Checkpoint and private upload (every completed or failed stage)

Most native stage commands return an automatic checkpoint; use that returned exact path and SHA-256, including an automatic failure checkpoint. If no checkpoint exists, create one explicitly using the correct stage (`init`, `research`, `draft`, `review`, `text-lock`, `audio`, `timing`, `handoff`, or `manual`):

```sh
python3 -B TOOLCHAIN/run.py front checkpoint "$PROJECT" --stage "$STAGE"
```

Close research processes before capture so SQLite has no active WAL; never delete WAL or local evidence. Check the ZIP integrity and secret screening, record `sha256sum`, and upload the separate `research_archive` too when reported. Follow K09: while the repo is public (quota expedient, owner ruling 2026-12-10) every release asset is public — screen the asset against the K09 never-list first (credentials/tokens/keys, owner personal data, unreleased episode film/narration audio/script packages; a checkpoint containing any of those stays local until the repo is private again); check release/tag absence before first creation, distinguish 404 from authentication errors, and never overwrite an existing asset. Use the owner-only bootstrap token without printing it; for each asset, set its exact local path and basename, use a new empty verification directory, and run:

```sh
# Visibility is recorded, not gated (K09, owner ruling 2026-12-10):
gh api repos/mojeroshd/kit-builder --jq .private  # true/false goes in the ledger; the K09 never-list screening above is the gate
GH_TOKEN="$(cat "$WORKSPACE/.kit-builder-secrets/setup-token")" gh api "repos/mojeroshd/kit-builder/releases/tags/$TAG" --include
python3 -B scripts/bootstrap_sandbox.py git --workspace "$WORKSPACE" --repo kit-builder -- ls-remote --tags origin "refs/tags/$TAG"
```

Create a release only after observing a release 404 and an absent tag. A 200 means inspect the existing release and skip creation; any other result stops. Do not run the creation command on an existing tag:

```sh
GH_TOKEN="$(cat "$WORKSPACE/.kit-builder-secrets/setup-token")" gh release create "$TAG" --repo mojeroshd/kit-builder --target "$PIN" --prerelease --title "$TAG" --notes 'Private project recovery checkpoint.'
```

Once the release exists, the asset name is absent and the K09 never-list screening has passed, upload and verify each asset once:

```sh
GH_TOKEN="$(cat "$WORKSPACE/.kit-builder-secrets/setup-token")" gh release upload "$TAG" "$ASSET" --repo mojeroshd/kit-builder
GH_TOKEN="$(cat "$WORKSPACE/.kit-builder-secrets/setup-token")" gh release download "$TAG" --repo mojeroshd/kit-builder --pattern "$ASSET_NAME" --dir "$VERIFY_DIR"
test "$(sha256sum "$ASSET" | cut -d' ' -f1)" = "$(sha256sum "$VERIFY_DIR/$ASSET_NAME" | cut -d' ' -f1)"
```

`TAG` is `project-<run_key>`; `PIN` is the recorded producer commit. Existing project release: inspect it first and skip creation; if an asset name exists, do not overwrite, compare its bytes and stop on mismatch. Upload each asset once, re-download and verify SHA-256; document outcomes, exact HTTP statuses when available, local paths and hashes. Do not claim a checkpoint uploaded until verified (L60/L200, friction 113/145). An upload failure is not a reason to discard or regenerate local evidence.

## Offline reconciliation of preserved ASR

Only for a real unresolved ASR attempt with an intact frozen master and an actual fresh epoch-scoped offline grant: `front_offline_asr.py` checks the original v3.1 plan and Text Lock against current inputs, verifies the request identity, then reads the complete private release checkpoint inventory. It adopts a saved successful response only when its body matches the journaled hash or a matching sidecar in the earliest post-attempt uploaded checkpoint, and every post-attempt checkpoint containing the body agrees. Each ZIP is checked against its private release SHA-256 and integrity; the selected asset name and digest are recorded. Release upload time is an upper bound on when the bytes existed, not the archive creation time or independent proof of receipt-time bytes. The attempt-end timestamp must be established from the real provider run log; do not guess it or use the ZIP timestamp. No synthesis, ASR transport, retry or body edit occurs. Nonmatching inputs stop closed. Only after this step use the existing intake, K26 alignment and listening packet gates; the offline grant is not listening acceptance or publication approval.

```sh
GH_TOKEN="$(cat "$WORKSPACE/.kit-builder-secrets/setup-token")" python3 -B TOOLCHAIN/SYSTEM/scripts/python/front_offline_asr.py --project "$PROJECT" --plan-file "$ORIGINAL_V31_PLAN" --journal "$ASR_JOURNAL" --reply-file "$ACTUAL_OFFLINE_REPLY" --repo mojeroshd/kit-builder --cache "$PRIVATE_CHECKPOINT_CACHE" --attempt-end "$VERIFIED_ATTEMPT_END_UTC"
```

Never use this to convert a retry authorization into an offline grant, or to omit an unresolved request. Keep all checkpoints and the original body. Checkpoint and privately verify the resulting project and bound database archive after each completed or failed stage.

## Restore and fresh consent

Only if the project is missing or fails verification, download the exact checkpoint and, if its manifest binds one, the separate database archive. Verify both against recorded hashes before restoring to a new destination. Omit `--research-db` only if the checkpoint has no research archive.

```sh
python3 -B TOOLCHAIN/run.py front restore "$CHECKPOINT" --into "$PROJECT" --research-db "$RESEARCH_ARCHIVE"
python3 -B TOOLCHAIN/run.py front doctor "$PROJECT"
```

A front checkpoint carries the epoch and the consent recorded under it (manifest `consent_transfer: true`, bound to the project identity and run key), and restore reinstates both exactly: the epoch does not change, the recorded grant verifies in the new directory, and epoch-bound review packets remain valid. This is transport of an already-recorded approval, not a new approval; restore never creates consent where none was recorded, and a checkpoint whose consent belongs to a different project is refused. Only a checkpoint without carried consent (an older archive) starts a new epoch on restore; for those, under C16 and K02, automatically re-record the owner's latest actual gate approval from the [decision register](DECISIONS.md) with `front consent` or the required `editorial-test-route` record; no new owner stop is intended. Do not forge a reply or bypass an explicit verifier or platform refusal.

These are requests, not owner replies; preserve the actual response and reference, and do not fabricate it. A legacy v1 topic packet is planning-only and uses its original planning-only phrase, never execution. For planning-only consent, show the actual episode and the verified ASR cap from [README](../README.md), then wait for the owner's own response. It does not permit synthesis or a provider request. The accepted historical example is in the [audio ledger](ledger/task/rehearsal-03-audio-plan.md).

The generic consent file does not mechanically enforce planning-only scope. Respect the actual message; the separate exact-plan approval below applies to pre-v3.1 audio, while v3.1 audio requires the action-scoped Text Lock receipt — carried unchanged by a checkpoint restore — or, when the epoch has changed or no consent was carried, fresh scoped post-restore consent. If review blocks the consent call, stop and quote it verbatim; never rephrase or bypass it (L225; friction 139–142). An embedded master can exist even if the generic restore summary says it was not supplied; check the manifest and hash, not the summary alone (friction 148).

## Phase 1 commands — pre-v3.1 legacy projects only

The following legacy commands and their exact receipt checks document existing runtime behavior, not extra owner-stop policy. For a legacy checkpoint without carried consent, re-record the existing approval as described under [Restore and fresh consent](#restore-and-fresh-consent); do not invent a reply or bypass verifier refusals.



Current implementation note: numeric quota grants and the audio plan request ceiling
are still required by code. Their interaction with the standing provider decision is
backlog in `PROJECT.md`; do not bypass the existing controls.

Run from the repository root. Replace every example variable and prepare the
actual input files; these are not commands that invent research, reviews, or
consent. Each shot matches one sentence and each timed span is at most 30 seconds. Inspect `python3 -B TOOLCHAIN/run.py --help`, `python3 -B
TOOLCHAIN/run.py front --help`, and `python3 -B TOOLCHAIN/run.py front
SUBCOMMAND --help`. `front init` needs a new empty directory; never reuse or
relabel EP2. Each owner decision below must be an actual current message, not an
assumed approval. On a failed check, follow C04–C06: continue safe discovery without bypassing any gate, and stop at a real refusal or denial.

```sh
WORKSPACE="$(realpath /data)"            # use the canonical actual workspace
PROJECT="$WORKSPACE/NEW_EPISODE"       # new, empty or nonexistent canonical directory
SLUG="new-topic"                        # lowercase letters/digits and hyphens
EPISODE=3                              # positive episode number
python3 -B TOOLCHAIN/run.py front init "$PROJECT" --slug "$SLUG" --episode "$EPISODE"
python3 -B TOOLCHAIN/run.py front setup --verify
```

### 1. **Research scope and quota — OWNER INPUT; free-tier external API only.**
   Prepare a topic-specific YouTube metadata-only config inside the project,
   including its database and export paths inside the project; set `runtime.max_retries: 0` before planning (the example defaults to 5), disable caption acquisition, and store the API
   key in the environment or a private `.env` beside that config, never in a
   checkpoint. Planning is offline. Obtain the required current approval of the
   research scope and exact SHA-256 of `FRONT/RESEARCH_PLAN.json`; the historical exact-plan response is `تأیید طرح <PLAN_HASH>`. This is a request, never an owner response. The agent uses the kit's documented per-run caps without
   asking the owner, never above the provider's free-tier daily limit. The current code still
   requires a numeric grant covering the reservation; if its approval gate cannot
   be satisfied without asking the owner to approve that amount, stop and see
   [friction 107](FRICTION_LOG.md) and the [Backlog](../PROJECT.md#backlog). Do not bypass the gate or retry automatically.

```sh
CONFIG="$PROJECT/research/config.yaml" # author from TOOLCHAIN/SYSTEM/config/research/TOOLS/youtube-outlier-research-v1.10.1/config.example.yaml
python3 -B TOOLCHAIN/run.py front research plan "$PROJECT" --config "$CONFIG"
# After the actual owner approval; set QUOTA_UNITS, OWNER_MESSAGE, INTENT_REF.
python3 -B TOOLCHAIN/run.py front consent "$PROJECT" --message "$OWNER_MESSAGE" --intent-ref "$INTENT_REF" --quota-units "$QUOTA_UNITS"
python3 -B TOOLCHAIN/run.py front research run "$PROJECT"
python3 -B TOOLCHAIN/run.py front research status "$PROJECT"
python3 -B TOOLCHAIN/run.py front research reference "$PROJECT"
```

### Topic-check and comment evidence

Create `TOPICS` from `TOOLCHAIN/SYSTEM/assets/research/TOOLS/youtube-outlier-research-v1.10.1/topics.example.csv` using the actual topic, query, match and exclusions. `front research plan` has already prepared the pinned native tool. Preserve the activated dependency `PYTHONPATH`; run from the project directory so the configured project database and quota ledger are not split (friction 61–62):

```sh
KIT="$(pwd -P)"
TOOL="$(python3 -B -c 'import sys; sys.path.insert(0,"TOOLCHAIN/SYSTEM/scripts/python"); from front_research import tool; print(tool()[0])')"
(cd "$PROJECT" && PYTHONPATH="$TOOL/src:$PYTHONPATH" python3 -B -m yt_outlier topic-check "$TOPICS" --config "$CONFIG" --plan)
```

The estimate is not an account balance and does not authorize execution. Check that the actual current consent, configured project database, free-tier cap and remaining conservative accounting cover the topic-check and separately budgeted comment calls. Only then execute once (the documented 180-day window):

```sh
(cd "$PROJECT" && PYTHONPATH="$TOOL/src:$PYTHONPATH" python3 -B -m yt_outlier topic-check "$TOPICS" --config "$CONFIG" --days 180 --out "$TOPIC_OUT" --yes)
```

Keep `topic_check.csv`, its video detail and manifest as bounded evidence; an `INSUFFICIENT` result is not proof of demand. Historical rehearsal observations and limitations are in the [research ledger](ledger/task/rehearsal-03-research.md) and [preserved context](ledger/task/docs-owner-context-history.md).

The fixture-tested route is one official `commentThreads.list` request: one relevance-ordered first page of up to 100 top-level comments, no replies or pagination. It is not a complete census. The shared transport reserves the configured cost against the native project quota database before the request and records every HTTP response status there. The [Google quota calculator](https://developers.google.com/youtube/data/determine_quota_cost) lists one unit for `commentThreads.list`; a configured higher cost is reserved conservatively. HTTP redirects are not followed. No live proof has been made for this command.

Use the actual current episode's selected video ID, the same config, API profile and quota database as its native research (do not split accounting), and `runtime.max_retries: 0` with caption acquisition disabled. If the research plan is stale after a tool or config update, run its offline plan again. Account conservatively for any known calls outside that database and check remaining free-tier quota; the estimate is not an account balance. The plan binds the exact video, one request, config, tool and output. Its `consent_sha256` and `quota_units` are printed by the plan:

```sh
python3 -B TOOLCHAIN/run.py front research plan "$PROJECT" --config "$CONFIG"
python3 -B TOOLCHAIN/run.py front comments plan "$PROJECT" --config "$CONFIG" --video-id "$VIDEO_ID"
# Show the actual plan, its hash and exactly one free-tier request to the owner.
# STOP until the owner explicitly approves this exact single plan and count; for a batch, use the manifest route below.
# Set COMMENT_PLAN_SHA256, COMMENT_QUOTA_UNITS, OWNER_MESSAGE and INTENT_REF from the actual plan and real reply.
python3 -B TOOLCHAIN/run.py front consent "$PROJECT" --message "$OWNER_MESSAGE" --intent-ref "$INTENT_REF" --quota-units "$COMMENT_QUOTA_UNITS"
python3 -B TOOLCHAIN/run.py front comments run "$PROJECT" --confirm-plan "$COMMENT_PLAN_SHA256"
```

The operator must verify that the actual owner reply approves this exact scope and one request; the mechanical checks for an approval word, count and hash do not interpret every possible natural-language qualification. Never use fixture messages as consent. This comment command rejects a previously used comment plan or grant and a grant already used for research, including after a failure; do not retry automatically. Do not reuse its grant for research or any other operation: the generic consent record does not enforce its prose scope in other commands. On quota, rate, billing or authorization failure stop, preserve the failure checkpoint and report the provider's message (credentials redacted). The output `comments.json` and `manifest.json` record `native_collection`, request parameters through the bound plan, response status, response hash, observation and expiry; `next_page_available` does not authorize a second request. A zero-comment page returns `NO_COMMENT_EVIDENCE`; stop rather than treat it as comment evidence. Successful runs create a checkpoint. Keep the checkpoint private and verify it under the normal procedure.

For an explicitly approved paged scope, set `COMMENT_MAX_REQUESTS` to the applicable per-video route limit in [README](../README.md), subject to the actual approved plan and free-tier quota; use `front comments plan "$PROJECT" --config "$CONFIG" --video-id "$VIDEO_ID" --max-requests "$COMMENT_MAX_REQUESTS"`. This creates a fresh v2 plan binding both official endpoints, the per-video cap, per-page costs, parameters, output and config/tool identity. For a single-plan approval, show the exact video, cap and plan hash; record a fresh grant covering its `quota_units`, then use `comments run --confirm-plan`. Do not reuse a v1 approval. The v2 route fetches a relevance-ordered thread page, then its reply pages, before advancing to the next thread page. Every thread or reply page consumes one of the shared per-video slots. It stops at the last page, the cap or the first error; per-page capacity is an upper bound, not a promise of a complete census. A partial failure preserves collected pages and statuses; the front command attempts a failure checkpoint. Never automatically retry. The same no-caption, free-tier, quota, retention and fresh-consent controls apply. The one-page v1 route remains available for explicitly scoped legacy plans.

For one owner approval covering several exact v2 plans, first save their native snapshots and an index inside the project. Each index entry must contain the project-relative `path`, exact `plan_file_sha256`, `video_id` and native `plan_hash`. Choose a `TOTAL_REQUESTS` no larger than the sum of the individual caps, then run the offline command:

```sh
python3 -B TOOLCHAIN/run.py front comments manifest "$PROJECT" --plans-index "$INDEX" --total-requests "$TOTAL_REQUESTS"
```

Show the owner every listed video, each per-video cap within the README limit, the total cap, exact manifest SHA-256 and free-tier/stop-on-first-error scope. Show the verifier-generated accepted example from the manifest output; do not compose it. This is a proposed sentence, not approval. Record the owner's actual explicit message with `front consent` and the manifest's `quota_units`; do not forge individual messages. After approval, for each listed video restore its exact saved snapshot to `FRONT/COMMENTS_PLAN.json`, verify its hash and quota, then call `front comments run "$PROJECT" --confirm-plan "$PLAN_SHA256" --manifest-hash "$MANIFEST_SHA256"`. The same manifest grant may cover its listed plans only; each plan is one attempt. Every run rechecks the manifest's exact file hash, epoch, project, every snapshot, configuration and both caps. A changed manifest, unlisted or modified plan, changed epoch, prior failed/incomplete attempt or exhausted total cap blocks the run. A failure stops the whole collection; do not retry or continue with another plan. A restored project needs a new epoch-bound manifest and fresh real owner approval. Preserve and privately verify the checkpoint after each owner reply and provider step.

Stored API data expires after 30 days. The existing native `purge-expired` plan includes expired `comment_check_*` folders and API cache entries; inspect its dry-run before executing the existing deletion route. Check and handle copies, private checkpoints, database backups and archives separately before expiry; they are not automatically deleted by that purge. Preserve quota/status history without comment content. Do not treat the fixture pass as a live quota or provider-compliance proof. See [comment-collection ledger](ledger/task/comment-collection.md).

**Comment collection order:** Use the official YouTube Data API route first; on any official API failure, stop, preserve evidence and report the error (C18), never switch automatically. Keep the existing GitHub-based fallback as a separate candidate: it may run only after fresh owner approval for that exact run and only if policy permission, shared quota accounting, bounded failure behavior and all other gates are established. The bundled v1.3.1 Innertube collector is not currently cleared: its identity as the requested fallback is unverified, it does not use the shared quota ledger and it can continue after network failure. YouTube's [Developer Policies](https://developers.google.com/youtube/terms/developer-policies) prohibit undocumented APIs without express permission, which has not been established here. Decision 2026-12-10 (dead-cluster round): the Innertube comments route is deleted as a route — do not run the collector's comments mode as a fallback; the official `commentThreads.list` route is the standing comments route (docs/CAPABILITIES.md). The collector package itself stays only because its transcript-import/native-gate half is wired into the front research bridge and distribution inventories; removing the package is a separate, larger change. Transcripts follow K25 as amended (agent retrieval is the default since the owner decision of 2026-11-19; owner supply only when retrieval fails); that transcript rule does not authorize any comment route. If no compliant scoped route can run or verified current-episode evidence is unavailable, stop; never treat titles as comments.

### 2. **Topic and sources — OWNER INPUT.** Show candidates and have the owner
   select the topic and approve the research brief and limitations. Run the
   uncapped competitor audit (DECISIONS 2026-12-10, competitor audit shape):
   the competitor set is the top competitor videos for the exact target
   query, sized by the query's real competition — there is no three-video
   cap — with the bounded request count recorded in the audit. Fetch their
   full transcripts yourself (K25 as amended 2026-11-19: yt-dlp from
   YouTube or another working method), labelling them `agent_fetched` with
   method, retrieval date and exact-file SHA-256, read their top comments,
   and build the content-gap table from the spoken content. Only when agent
   retrieval actually fails, send the owner one message with their URLs,
   titles, channels and durations and wait for their full transcript files,
   labelled `owner_supplied`. Do not treat video titles as proof. If demand is not established, an
   `EDITORIAL_TEST` needs its own explicit owner permission. For that route,
   prepare a project-relative episode-specific JSON decision file (`EDITORIAL_DECISION`) with `run_key`, `scope` =
   `editorial-test-route`, `decision` = `ALLOW_EDITORIAL_TEST`,
   `topic_check_topic`, `exception`, and the real `owner_message_reference`
   beginning `current-chat:`; after the owner approves that exact document:

```sh
# Only for an owner-approved EDITORIAL_TEST; use the actual document and reference.
python3 -B TOOLCHAIN/run.py project record "$PROJECT" --file "$EDITORIAL_DECISION" --role user --scope editorial-test-route --intent-ref "$EDITORIAL_INTENT_REF"
```

   After research, use the real brief and selections with the native stage; all paths and selection JSON must come from the current project. Fetch the selected transcripts first (above); pass `--owner-supplied` on import only for files the owner actually supplied:

```sh
python3 -B TOOLCHAIN/run.py research status "$PROJECT" --brief "$BRIEF"
python3 -B TOOLCHAIN/run.py research select "$PROJECT" --brief "$BRIEF" --selection "$SELECTION_JSON"
python3 -B TOOLCHAIN/run.py research import-transcript "$PROJECT" --brief "$BRIEF" --video-id "$VIDEO_ID" --file "$TRANSCRIPT" --language en --owner-supplied
python3 -B TOOLCHAIN/run.py research bind-comparison "$PROJECT" --brief "$BRIEF" --file "$COMPARISON"
```

   Show the actual research brief and limitations and bind its SHA-256. For any verifier-controlled request sentence, use the current verifier output rather than reconstructing the historical wording. Wait for the real reply and store its current-chat reference; the past reply is not consent for the current packet (rehearsal-03-research ledger). Checkpoint `research` and privately verify it.

   Use the returned record path/hash in the decision log. Build actual native
   topic-check evidence, transcript evidence, and an EpisodePack input directory;
   include the original summary, dated manifest and `topic_check_videos.csv` with exact
   hashes in `selection.topic_check_evidence`. Each witness video ID, channel and
   views must match the selected topic's recorded rows, not present-day counts; absent
   or inconsistent capture blocks the pack. The required pack files are defined in `research_bridge.py` and
   `evidence_tools.py`; the saved EpisodePack in `tests/fixtures/ep2/FRONT/`
   is test evidence, not reusable evidence or approval. Use the original native
   gate and provenance when actually available, or the explicit transcript
   provenance route below for the actual origin. Never fabricate or relabel a native gate.
   For owner-supplied files, after the transcript comparison is bound, record the actual
   owner-declared retrieval method and supply date (when the owner gave the file to the kit, not the original download date); for agent-fetched files, the method, retrieval date and hashes recorded at import are the provenance and no owner-provenance call is made:

```sh
python3 -B TOOLCHAIN/run.py research owner-provenance "$PROJECT" --brief "$BRIEF" --supply-date "$SUPPLY_DATE" --retrieval-method "$ACTUAL_RETRIEVAL_METHOD"
```

   For owner-supplied competitor `.srt`, `.vtt`, or `.txt` files, follow the [standing owner declaration](DECISIONS.md#2026-11-15--standing-subtitle-provenance-and-1837-gate-2-preparation): use `--retrieval-method "DownSub.com (owner-declared)" --original-download-date "unknown (owner-stated)"` by default, with the actual UTC supply date; never ask again how they were downloaded. If the owner provides a more specific original download date, record it instead. Do not infer independent authentication. The legacy `--date` option is an alias for supply date.
   Carry `evidence/transcripts/OWNER_TRANSCRIPT_PROVENANCE.json` and the referenced
   exact transcript files into the pack. Put `Transcript origin: owner_supplied`
   or `Transcript origin: agent_fetched`, matching the actual origin,
   in Validation and HANDOFF_README. The manifest binds the declared origin,
   selected video identities, dates and exact file SHA-256; it authenticates neither
   the owner nor transcript completeness. Other evidence and approval gates remain.
   The decision log must use the project-specific
   UNKNOWN accounting reference printed above, not invented zero history.
   Prepare topic-specific claims and draft JSON using the shapes illustrated by
   `tests/fixtures/ep2/FRONT/ledger-9d3e695a9c41a4f5/claims.json` and
   `tests/fixtures/ep2/FRONT/draft-EP2_R2a/spec.json`; source
   wording/status/limitations must match the pack ledger. Every SUPPORTED claim
   needs a source ID and a source locator containing `exact quote: ` followed by
   non-whitespace quotation text; bind a valid EpisodePack with eligible captured sources
   before creating a draft or recording its review. Pack destination must
   be new and outside the input directory.

```sh
CLAIMS="$PROJECT/research/claims.json"; DRAFT="$PROJECT/research/draft.json"
PACK_INPUTS="$PROJECT/research/pack_inputs"; PACK="$PROJECT/research/EpisodePack.zip"
python3 -B TOOLCHAIN/run.py front ledger create "$PROJECT" --spec "$CLAIMS"
python3 -B TOOLCHAIN/SYSTEM/scripts/python/research_bridge.py pack "$PACK_INPUTS" "$PACK" --project "$PROJECT"
python3 -B TOOLCHAIN/SYSTEM/scripts/python/evidence_tools.py episode-check "$PACK" --project "$PROJECT"
python3 -B TOOLCHAIN/run.py front research bind "$PROJECT" --pack "$PACK"
python3 -B TOOLCHAIN/run.py front draft "$PROJECT" --spec "$DRAFT"
```

If only a previously reviewed claim ledger’s source fields were corrected, keep the old ledger and approvals unchanged, bind the corrected pack, and use the actual project-relative `OLD_LEDGER`:

```sh
python3 -B TOOLCHAIN/run.py front draft "$PROJECT" --spec "$DRAFT" --source-rebind-from "$OLD_LEDGER"
```

This creates a fresh full owner-review packet while preserving the exact script; no prior review is carried.

### Pre-Text Lock: asset availability

Before script review and Text Lock, prepare the current draft sentences, visual intents and scene types as the Studio input, then run the command from the Studio checkout as written in the [Studio README](https://github.com/mojeroshd/studio/blob/d26ac08968d84b9a88bd3f4252c4028014095d8d/README.md#pre-text-lock-asset-availability-research): `python3 -B scripts/asset_availability.py draft.json [--rights-evidence existing-assets.json]`. The square brackets denote an optional argument, not literal shell characters; use the current draft and, if applicable, the actual rights-evidence file. Do not put secrets in search terms.

For `NOT_FOUND`, the availability finding is also resolved when Studio’s availability report records direct verification of the source URL, page, exact quoted span, resolution and licence evidence. For a photograph, record page and quoted span as not applicable rather than inventing them. Otherwise change that shot’s scene type or sentence before Text Lock and reassess the revised shot. For a place/year warning, change that shot’s scene type or sentence before Text Lock, then reassess the revised shot. Preserve source support and obtain the required fresh review for changes. `NOT_FOUND` is bounded-search evidence, not proof of absence; a candidate is not clearance, and Studio retains asset sourcing and clearance. The corrected place detector has only recorded-data tests, not a new live verification; see the [Studio task ledger](https://github.com/mojeroshd/studio/blob/d26ac08968d84b9a88bd3f4252c4028014095d8d/docs/ledger/task/asset-availability-check.md).

### 3. **Script review — OWNER INPUT.** Send the generated `OWNER_REVIEW_PACKET.json`,
   script, sources and retention report to the owner. Save their actual verbatim
   reply in a project-relative UTF-8 file; use the real reviewer identity (not
   the producer) and current message reference. A requested change is not an
   approval: revise and request review again. Only a genuine approval permits
   Text Lock. Successful rehearsals used the owner's actual `تأیید` after showing the exact packet, script and scope; send those first and wait for the real reply (rehearsal-02 ledger). Privately verify the returned draft, review, text-lock and audio-export checkpoints.

```sh
python3 -B TOOLCHAIN/run.py front prepare-review "$PROJECT" --message-file owner-reply.txt --reviewer-id "$OWNER_ID" --intent-ref "$REVIEW_INTENT_REF" --out owner-answer.json
python3 -B TOOLCHAIN/run.py front review "$PROJECT" --answer "$PROJECT/owner-answer.json"
python3 -B TOOLCHAIN/run.py front text-lock "$PROJECT"
python3 -B TOOLCHAIN/run.py front audio "$PROJECT" export
```

### 4. **Narration and listening — OWNER INPUT; free tiers only.** The default
   route is Gemini TTS (`gemini-3.8-flash-tts`, Charon, `Investigative,
   conversational`) followed by Groq Whisper, selected before synthesis. After
   Text Lock/export, record the actual current owner consent, inspect the plan,
   and use its exact `consent_sha256`. The agent uses the documented per-run ASR
   cap without asking the owner, never above the provider's free-tier daily limit.
   The existing exact-plan approval includes that ceiling; its interaction with
   the standing decision is tracked in the `PROJECT.md` Backlog. Do not bypass
   the existing gate. The TTS limit is in [README](../README.md);
   no automatic retry, paid call, or provider/manual fallback is authorized.
   Set `ASR_MAX_REQUESTS` to the applicable limit from [README](../README.md), subject to the exact approved plan and provider free-tier daily limit. Put the API keys in the environment only for the authorized command.

```sh
python3 -B TOOLCHAIN/run.py front consent "$PROJECT" --message "$AUDIO_CONSENT_MESSAGE" --intent-ref "$AUDIO_INTENT_REF" --quota-units 0
python3 -B TOOLCHAIN/run.py front audio "$PROJECT" auto-plan --asr-max-requests "$ASR_MAX_REQUESTS"
# After the actual exact-plan reply, record it, set PLAN_HASH to its consent_sha256, then run once.
python3 -B TOOLCHAIN/run.py front consent "$PROJECT" --message "$PLAN_REPLY" --intent-ref "$PLAN_INTENT_REF" --quota-units 0
python3 -B TOOLCHAIN/run.py front audio "$PROJECT" auto-run --asr-max-requests "$ASR_MAX_REQUESTS" --confirm-plan "$PLAN_HASH"
```

   The two separate owner messages are mandatory: first the planning-only message in Restore (or an actual fresh equivalent); after the new plan is shown, ask for the exact sentence printed by its verifier; do not compose it from a historical example. Wait for the actual reply, check the exact current `consent_sha256`, record that reply again through `front consent --quota-units 0` with the current-chat intent, then run once. Preserve the exact plan and checkpoint privately before the stop. `auto-run` includes synthesis and alignment; upload its actual success or automatic failure checkpoint immediately, not a fabricated intermediate stop. Log each provider request and exact HTTP status; on ASR/alignment rejection retain raw response and stop (L225; friction 145). Do not edit raw timestamps, weaken checks, or automatically retry. Any subsequent recovery must comply with active rules and its actual scoped owner approval. Apply the [README](../README.md) caps only within the current free daily limit; the exact plan may specify fewer.

   The explicit owner-selected alternative is the following; supply the real `OWNER_AUDIO/narration_master.wav`, `timing.json`, and `words.json`. It is never a fallback after an API failure:

```sh
python3 -B TOOLCHAIN/run.py front audio "$PROJECT" export --route owner_manual
python3 -B TOOLCHAIN/run.py front audio "$PROJECT" intake --package "$OWNER_AUDIO"
python3 -B TOOLCHAIN/run.py front audio "$PROJECT" align
```

   Send the master audio to the owner and privately verify the timing checkpoint. The historical listening reply is preserved in the [audio ledger](ledger/task/rehearsal-03-audio-plan.md); never infer an all-pass reply from general listening (friction 92).

   Send the generated listening checkpoints to the owner. Only if they actually
   confirm every checkpoint passed, use `--all-pass` with their verbatim message;
   otherwise use `--results` with actual per-checkpoint results and resolve
   failures before proceeding. Never fabricate a listening pass.

```sh
python3 -B TOOLCHAIN/run.py front audio "$PROJECT" confirm --message "$ACTUAL_LISTENING_MESSAGE" --all-pass
```

### 5. **Directing and export.** Phase 1 supplies an exact sentence-matched
   `visual_intent` for each shot; Studio alone sources, clears and verifies
   assets. Never ask for or prepare an image or asset list. Use the current v3.1
   exporter and verifier described by the handoff specification and follow
   `docs/RULES.md` for consent and asset responsibilities.

Send a verified ZIP and its checksum to Studio, never a private key. Gaps and owner-reviewed timing remain explicit; export does not approve factual claims, artwork, render or publication. After restoration/rebuild, re-record the actual owner gate decision in the new epoch under C16; the existing verifier may still enforce its older consent checks.



Use `--results "$RESULTS"` instead of `--all-pass` only for the actual per-checkpoint outcomes; do not fabricate passing results:

```sh
python3 -B TOOLCHAIN/run.py front audio "$PROJECT" confirm --message "$ACTUAL_LISTENING_MESSAGE" --results "$RESULTS"
```

### Exact v3.1 export and release

Once `front doctor` reports `READY_FOR_HANDOFF`, make the sentence-matched directing inputs and inspect the six actual bindings. After restore, re-record the relevant existing decision; the current verifier may still require its legacy epoch-bound receipt. `LEDGER_CSV` must be the project's currently bound actual handoff ledger, not a guessed path (friction 100). `OUT` must be new.

```sh
LEDGER_CSV="$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["front_handoff_ledger"]["file"])' "$PROJECT/PROJECT.json")"
BINDINGS=$(python3 -B TOOLCHAIN/SYSTEM/scripts/python/front_handoff_v31_export.py inspect --project "$PROJECT" --ledger "$LEDGER_CSV")
printf '%s\n' "$BINDINGS"
```

Retain the exact returned bindings JSON as `BINDINGS`; independently examine projected gaps with the read-only source projection (no export or grant):

```sh
python3 -B -c 'import sys,json; sys.path.insert(0,"TOOLCHAIN/SYSTEM/scripts/python"); from front_handoff_v31_export import prepare; from front_common import decode; _,files,_=prepare(sys.argv[1],sys.argv[2]); print(json.dumps(decode(files["GAPS.json"]),ensure_ascii=False,indent=2))' "$PROJECT" "$LEDGER_CSV"
```

 Show script, master, source timing, shots, words and quotes hashes and any gaps. The actual Rehearsal 03 accepted message below explicitly disclosed six empty quotes. Adapt only the actual six input hashes and actual gap count/description; if that wording does not accurately describe the current gaps, do not claim it does or invent approval. Export is private Studio handoff only, not render/publication:

> اجازه می‌دهم تحویل خصوصی به استودیو با شش نقل‌قول خالی و این ورودی‌ها انجام شود، بدون ساخت ویدیو یا انتشار: متن <SCRIPT_HASH>، صدا <MASTER_HASH>، زمان‌بندی <TIMING_HASH>، صحنه‌ها <SHOTS_HASH>، کلمات <WORDS_HASH> و نقل‌قول‌ها <QUOTES_HASH>.

Wait for the owner's actual message. Record that exact message and current-chat reference using both native routes, then export once and independently verify:

```sh
python3 -B TOOLCHAIN/run.py front consent "$PROJECT" --message "$EXPORT_REPLY" --intent-ref "$EXPORT_INTENT_REF" --quota-units 0
python3 -B TOOLCHAIN/SYSTEM/scripts/python/front_handoff_v31_export.py consent --project "$PROJECT" --ledger "$LEDGER_CSV" --bindings "$BINDINGS" --message "$EXPORT_REPLY" --intent-ref "$EXPORT_INTENT_REF"
python3 -B TOOLCHAIN/run.py front handoff-v31 "$PROJECT" --out "$OUT"
python3 -B TOOLCHAIN/SYSTEM/scripts/python/front_handoff_verify.py verify "$OUT/HANDOFF_V31.zip"
(cd "$OUT" && sha256sum -c CHECKSUMS.sha256)
```

Follow `HANDOFF_SPEC.md` Consumer verification and producer baseline procedure. Verify a new private prerelease's repository privacy and absent tag first; upload `HANDOFF_V31.zip` and `CHECKSUMS.sha256` once, re-download both, compare their SHA-256 values, and verify the downloaded bundle. Record producer baseline and privately verify the returned handoff checkpoint and any research archive as above. Quote projection only recognizes a nonempty `exact quote: ` marker; never silently repair an owner-approved ledger or claim null quotes are present (L226/L228; friction 147).

## Studio

Render private samples and authorized videos through the guarded render path without a pre-render appearance-description stop (S11). The current `scripts/publication_step.py` creates a private draft only; the historical pack route remains missing. Full-episode SRT and chapters require a real render for public release; when the owner closes Gate 4 as an unrendered MVP route test, a handoff-timed full-episode SRT and chapters labeled as an unrendered route-test fixture may be used for the private Gate 5 draft, and neither video acceptance nor public publication is implied. See the [publication task ledger](ledger/task/publication-step-01.md).

Pass the verified release (K09-screened while the repo is public) and explicit gaps to Studio; read Studio `AGENTS.md`, `README.md`, and `docs/CATALOG.md` on its current main. Studio owns asset sourcing, clearance and rendering; no copied Studio commands or implied render/publication approval here. The historical closeout is linked from the [rehearsal ledger](ledger/task/rehearsal-03-handoff.md).

**Sample-time full-set staging (workflow audit 01, F4/F5):** before samples are shown to the owner, Studio stages the complete episode once and runs the full stage test set, so selection-scoped guards (contained-image resolution exemption, layout-diversity share) are evaluated on the full set while fixing is still cheap. The Studio lean-render README carries the exact commands.

**Full render — the chunked path is the official path (workflow audit 01, F11):** a full private render (internal gate-4 check under the full-autonomy directive, C17/S29 — no owner permission) is rendered as timeline chunks that each satisfy the selection-scoped guards, in per-chunk output directories; each chunk is verified, moved, hashed and uploaded to a private prerelease before the next begins; chunks are joined by stream-copy concatenation; the global SRT is built from the per-chunk SRT exports offset to global time, clamping each cue start to the previous cue's end at the seams (a 1 ms seam overlap failed the E2 Gate 5 draft closed, see the implementation ledger); loudness is measured once on the assembled file. The Studio lean-render README carries the detailed procedure.

**Wikimedia Commons photo downloads — the working recipe (researched 2026-11-19; L348).** Episode photo pools download 50–150 public-domain files from Commons. HTTP 429 from `upload.wikimedia.org` is almost always self-caused, not a quota wall: a generic or empty User-Agent (library defaults such as `python-requests`, `curl`, `Python-urllib`) makes the traffic "unidentified" — the 2026 gateway class of 10 requests/min for APIs — and Wikimedia progressively rate-limits, then blocks, non-compliant User-Agents at the CDN edge, media hosts included (Phabricator T400119). Non-standard thumbnail widths are a second, separate CDN trigger. The official media rules (Wikimedia Robot Policy, verified live 2026-11-19) are: concurrency at most 2, at most 25 Mbps over 10 s, originals or standard thumbnail sizes only, thumbnails preferred. The recipe, in order:

1. **Identity first.** Send this exact descriptive User-Agent on EVERY request, API and binary alike: `TimeAndLedgerStudio/1.0 (https://www.youtube.com/@TimeAndLedger; the owner Google account)` followed by the HTTP library name/version (format: `<client>/<version> (<contact>) <library>/<version>`). Never a library default, never a browser string.
2. **Metadata in bulk.** Resolve every file in batched `imageinfo` calls — 50 titles per call (`action=query&prop=imageinfo&iiprop=url|size|mime|extmetadata|sha1&iiurlwidth=<width>&format=json&maxlag=5` on `commons.wikimedia.org/w/api.php`); ~100 files = 2–3 calls. Keep the returned `url`, `thumburl` and SHA-1 for every file.
3. **Sizes.** Download standard thumbnail widths ONLY: 20, 40, 60, 120, 250, 330, 500, 960, 1280, 1920, 3840 px — prefer the 1280 or 1920 thumbnail; fetch an original only when the shot genuinely needs it. Never invent widths (400/640/800/1024 are rate-limited/rejected).
4. **Pacing.** Concurrency 1 (policy max 2), at least 1 s between request starts. ~100 thumbnails take ≈2–5 minutes at this pace.
5. **On 429/503.** Stop and honour `Retry-After`; if the header is absent, back off 5 → 15 → 45 → 120 s. Never retry in a tight loop.
6. **Verify and cache.** Check every downloaded file against its `imageinfo` SHA-1; cache everything locally so a re-run makes zero Wikimedia requests for files already on disk.
7. **Legitimate original-source splitting.** If a file still fails on Commons, map it back to its holding institution (file-page `{{Information|source=}}`, LOC/NARA templates, `imageinfo` extmetadata, or Structured Data P7482) and download there instead: Library of Congress (`loc.gov/item/{id}/?fo=json`, files on `tile.loc.gov/storage-services`; at least 3 s between API calls, burst 20/min triggers a block), NARA (`catalog.archives.gov` API v2, free key, 10,000 queries/month default), Smithsonian Open Access API (free key, ~1,000 requests/hour, CC0-flagged media only), Internet Archive (`archive.org/download/{identifier}/{file}`, descriptive User-Agent, honour 429). The API and `Special:FilePath` do NOT bypass the media limit — they return or redirect to the same `upload.wikimedia.org` URLs.
8. **Never evade.** No rotating proxies, IPs or User-Agents, no browser-User-Agent spoofing, no ignoring `Retry-After`, no concurrency above 2, no non-standard widths, no throwaway accounts — the Robot Policy blocks clients that try to get around the limits. Wikimedia Enterprise is article content, not a Commons binary CDN, and is not a route for photo pools. Full evidence: the research report in the workspace (`research_notes/wikimedia-commons-rate-limit-workarounds-20261120-0159/report.md`).

**YouTube private-draft upload (owner decisions, 2026-11-19 and 2026-11-25; v2.11 item 43).**

Upload and publication are two separate acts with two separate commands. **Viewing first:** the finished video is uploaded to the owner's channel as a **private draft** through the official YouTube Data API v3 by the `upload` command, for the owner's viewing, BEFORE any approval exists — the command takes no approval input at all. **Publication second:** only after the owner's Gate 5 acceptance, the `set-visibility` command changes the video's visibility (publish now, or schedule), and its approval is not a flag — it re-verifies the episode's sealed final_package state record against the exact video file before the single `videos.update` call. The owner may still publish himself from YouTube Studio instead. The tool is `scripts/youtube_upload.py` (implementation: `TOOLCHAIN/SYSTEM/scripts/python/youtube_upload.py`, standard library only). `privacyStatus` is forced to `private` in the insert call itself — there is no option, flag or metadata field that can change it, the insert body carries no `publishAt`, and the tool refuses any other status (or a smuggled publishAt) before the first request. Tests: `python3 -B scripts/test_youtube_upload.py` and `python3 -B scripts/test_v211_batch10.py` (standalone; not yet in the acceptance registry).

**Where the secrets live (never in a repo, never printed):** the protected directory `~/workspace/user/files/` (mode 0600): `Token-Github.txt` (existing setup token), `YouTube-OAuth-Client.json` (the owner's Desktop-app OAuth client), `YouTube-OAuth-Token.json` (created by `auth-exchange`; holds the refresh token).

**One-time owner setup (agent relays these steps; ~10 minutes):** see the task ledger `docs/ledger/task/youtube-upload-e2-thumbnails.md` for the exact owner step list (Google Cloud project → enable YouTube Data API v3 → OAuth consent screen, External, then published to **Production** — see the standing token route below → Credentials → Create OAuth client ID, type **Desktop app** → download the JSON into the protected directory → agent runs `auth-url`, owner opens the link, approves, and returns the full failing-redirect URL containing `code=` → agent runs `auth-exchange`).

**OAuth consent — the delegation-screen pick decides the channel (corrected and verified live 2026-11-20; DECISIONS 2026-11-20; L352).** The consent flow now shows ONE delegation screen, "Choose your account or a brand account", listing the Google account and all brand identities together — the two-step chooser recorded on 2026-11-19 (account entry first, brand list second) no longer exists; do not follow it. On this screen the labels are identity display names, not channel display names: picking **"What's going on?"** binds the token to **Time And Ledger** (`UC60bHFNe0g4hlUEC1dyTdog`), while picking **"Your Money Your Life"** binds it to **"Sir Papion"** (`UCxLUSU0MscxJirp2z3-7a_w`) — both bindings proven by `channels.list` on 2026-11-20. The Sir Papion token sits at `~/workspace/user/files/YouTube-OAuth-Token-SirPapion-backup.json` and is never used for uploads. The tool's auth URL therefore carries `prompt=consent select_account` so the delegation screen always appears. After every `auth-exchange`, verify before any upload that `channels.list` on the new token returns `UC60bHFNe0g4hlUEC1dyTdog`; a token that sees any other channel is set aside, never used — the verification, not the remembered label map, is the authority.

**Standing token route — Production app, permanent token (DECISIONS 2026-11-20; L351, L352).** The OAuth app was published to **Production** on 2026-11-20: Branding completed (application home page `https://github.com/mojeroshd/Studio`, privacy policy `https://github.com/mojeroshd/Studio/blob/main/PRIVACY.md`, authorized domain `github.com` — accepted by the console), Publish app → Confirm, Audience page read "In production", and **no verification was submitted** (never click "Submit for verification" / "Verify Branding" — domain-ownership proof belongs to brand/scope verification, not to publishing). A fresh consent was minted under Production and verified by `channels.list` = `UC60bHFNe0g4hlUEC1dyTdog`; the token is saved at `~/workspace/user/files/YouTube-OAuth-Token.json` and has **no 7-day expiry** — it persists unless revoked or unused for six months. There is no weekly renewal; uploads need no owner consent. Re-mint only if the token is revoked or lapses: owner opens the auth link, picks **"What's going on?"** on the delegation screen (see the picker paragraph above), returns the redirect URL, `auth-exchange` saves the new token, and `channels.list` must verify Time And Ledger before any upload. The earlier weekly Testing fallback (2026-11-19) is retired history — it shipped E2 and E3, and its premise (Production needs an owned domain; no permanent-free route exists) was overturned by the official-docs research in L351. One dead end from that era still stands — do not retry it: **Personal mode** — a Personal-mode client can only ever represent the creator's personal identity and can never act for a brand-account channel: consent failed with `client_user_mismatch` in every variant, including a clean incognito session signed in as the creator.

**Per-episode upload (exact commands, from the kit-builder root):**

```bash
# 1. Check the package parses and see the release (no download, no YouTube call)
python3 -B scripts/youtube_upload.py dry-run --package <publication-package.md> --tag <release-tag>
# 2. Download the approved assets (video + captions.srt + SHA256SUMS), hash-verified
python3 -B scripts/youtube_upload.py download --tag <release-tag> --out <runtime-dir>
# 3. VIEWING upload: a private draft for the owner's viewing. No approval
#    exists yet and none is taken — the printed UPLOAD_RECORD says so.
#    --state is REQUIRED (WS4): it binds the upload to the checked
#    file — the streamed snapshot's SHA-256 must equal the sealed
#    full_render deliverable hash before any network call. Identity,
#    not approval. The unbound upload route is closed; runtime
#    upload-drivers importing the upload call directly refuse.
python3 -B scripts/youtube_upload.py upload --package <publication-package.md> \
  --video <runtime-dir>/<episode>.mp4 --state <episode-dir>/episode-state.json \
  --captions <runtime-dir>/captions.srt \
  --thumbnail <thumbnail.jpg>
# 4. Only after the owner's Gate 5 acceptance: the visibility change.
#    --state is the approval — the sealed record is verified against the
#    exact file before the update call. From episode 18 the WS4
#    release recompute is mandatory in the same invocation:
#    --release <packet>/release.json --verdicts <packet>/<verdicts>.json
#    (repeatable) --plan-frames <N> --audio-master <master>
#    --repo <repo> --commit <packet-commit> — categories are
#    recomputed from the packet verdicts at that commit and
#    final_gates re-runs on the exact film bytes; declarations
#    alone never publish. Publish now:
python3 -B scripts/youtube_upload.py set-visibility --video-id <video-id> \
  --video <runtime-dir>/<episode>.mp4 --state <episode-dir>/episode-state.json --publish
#    …or schedule instead (cadence, docs/RULES.md C16: long videos
#    Tue/Thu/Sat 16:00 America/New_York, next free slot): same command with
#    --publish-at <ISO 8601 UTC> instead of --publish.
```

The upload prints the video id, the Studio edit link and the `UPLOAD_RECORD` JSON (purpose `viewing`, `approved: false` — viewing is not approval). The record carries both hashes of the upload-hash binding (migration step 5): `video_sha256`, the file sent, hashed before the upload began, and `checked_sha256`, the sealed full_render deliverable it was bound to (`set-visibility` refuses upload records with no checked hash, a checked hash different from the seal's, or hashes that disagree with each other). The `VISIBILITY_RECORD` likewise carries `checked_sha256` and `uploaded_sha256`, equal, so the publication record itself shows the uploaded bytes are the checked bytes. Captions attach via `captions.insert` (English, not draft) and the thumbnail via `thumbnails.set` when the files are passed. To schedule publication instead of publishing immediately, use `set-visibility --publish-at <ISO 8601 UTC>` — the update body stays `private` with that `publishAt` and YouTube flips it to public at that time; the slot rule is verified against the channel's held slots before the call. **Thumbnail order (programme item (b), from E13): the custom thumbnail is set on the unscheduled private draft BEFORE `publishAt` is set — never after.** E13 set `publishAt` first and `thumbnails.set` then answered HTTP 403 twice, pushing the thumbnail to a manual Studio step. In the tool this is `set-visibility --thumbnail <file>`: the thumbnail is set inside the command, after the caption read-back and before the visibility update, and its SHA-256 is bound into the `VISIBILITY_RECORD`. Where the sealed route cannot run and publication is done by hand (Studio), the hand path follows the same order: upload the thumbnail while the draft is still private and unscheduled, then set the schedule. The resumable upload resumes after interruptions through the 308 Range answers to its chunk PUTs, re-sending the interrupted range until the server's Range re-syncs it; it never sends the protocol's zero-length status query in the standard flow — zero-length requests to Google do not survive this sandbox's egress proxy and are answered 411 Length Required (task ledger post-mortem, 2026-11-19). Never restart a completed upload — a duplicate private draft is the failure mode, so check Studio/`videos.list` state from the printed id before any retry. The tool's HTTP layer honors the standard proxy environment (`http_proxy`/`https_proxy`/`ALL_PROXY`, including proxy authentication from the proxy URL and `no_proxy`) via CONNECT tunneling — required in sandboxes whose egress goes through a proxy; the urllib-based GitHub/token paths honor it automatically.

**Publication verification supplies the channel read-back (catalogue freshness, verifier verdict 2026-12-10).** Internal catalogue consistency compares `docs/series-catalogue.json` to itself only — E15 stayed `scheduled` after it published on 2026-12-10 and no internal check flagged it. At every publication verification (the scheduled-publication check included), read the channel back (`videos.list?part=status` over the catalogue's video ids plus the uploads list: `privacyStatus` public = `published`, private with `publishAt` = `scheduled`, otherwise `private`), build the mapping `{video_id: status}`, move the episode `scheduled` → `published` (with its `video_id`; the publication append removes the scheduled entry in the same write), and judge the catalogue with that mapping: `episode_state.catalogue_consistency_errors(catalogue, channel_read_back={video_id: status, …})` must return no errors, alongside `catalogue_check.compare_catalogue` on the uploads read-back. A channel-published video no published entry claims, a published entry the read-back does not show as published, or a scheduled entry already live on the channel is a catalogue/channel mismatch: fix the catalogue in the same verification, never report publication verified over it. No read-back supplied = freshness not verified, never a pass. Past-dated scheduled entries flag by the calendar alone (verifier item 5, 2026-12-10): `catalogue_consistency_errors` flags a scheduled entry whose `publish_date` is before today (injectable `today=`, default the real today; publishing today is not past-dated; no parseable `publish_date` flags too), with or without a read-back — a scheduled entry still standing the day after its publish date is a stale catalogue even before the channel is read.

**Studio post-upload order: set the base custom thumbnail FIRST, then configure Test & compare (uploading the base thumbnail after configuring the test wipes options 2 and 3 — verify by reopening the edit page); then location United States; recording date on publication day only, after the video goes public (Studio rejects a future recording date — never block the Studio step on it); then the guide comment posted and pinned.** All Studio work is the agent's (editor access, 2026-12-03) — never ask the owner to click these steps.

**Packs in GitHub (owner order 2026-12-10).** Evidence/design packs live in GitHub, never as chat attachments: every pack for external agents is committed into the repo (docs/audit/<pack-name>/), the prompt names the repo path and commit and tells the agents to fetch the files themselves, and pack files or zips are never attached to the owner.

**Publication under a Gate-5 ruling (v2.12 item 6 remainder — the E11/E12 pattern, now coded; pre-flip episodes only — from Episode 18 a ruling cannot substitute for the six-category recompute, docs/DECISIONS.md THE FLIP).** When an episode's publication was hand-executed under a recorded ruling and no sealed final_package exists, `set-visibility` takes `--ruling <gate5-ruling.json>` alongside `--state`: the full_render stage must verify, the video hash must equal the sealed full_render deliverable, and the ruling record must carry the final-package content contract (QC accounting, deliverable binding, rights, repair note) plus a `ruling` block {owner, basis}. The ruling's own SHA-256 is bound into the visibility record (`approval_route: "ruling"`, `ruling_sha256`). The sealed route is unchanged when `--ruling` is absent. **Checker false positives at Gate 5** are released through the named-FAIL adjudication path, never by editing around the seal: build the adjudication record (named check, checker version, film hash, shot, hashed evidence, root cause, regression case, complete sign-off), apply it with `TOOLCHAIN/FROZEN_FORMAT_V1/tools/adjudicate_run_record.py` — which enters the exceptions-register rows and any checker-defect ticket, and re-signs the run record with the release inside it — and apply it BEFORE the full-render record binds the run record's hash (re-signing changes the bytes). A controlled-metric release (highlight, doc_zoom_centre) opens a checker-defect ticket whose fix must land before the next episode's full_render can seal.

**Gemini machine QC (owner decision, 2026-11-20; DECISIONS 2026-11-20, "Gemini multimodal QC adopted").**

Before publication, the checks the agent cannot perform itself — watching the render, listening to the narration — run through the Gemini API with the same AI Studio key as the pipeline's Gemini TTS. The tool is `scripts/gemini_qc.py` (implementation: `TOOLCHAIN/SYSTEM/scripts/python/gemini_qc.py`, standard library only). Tests: `python3 -B scripts/test_gemini_qc.py` (standalone; not yet in the acceptance registry). The key lives only in the protected directory (`~/workspace/user/files/API-Gemini.txt`, mode 0600); it is never printed, logged or written to a report.

Per episode the tool spends a budget of **5 generate requests**, enforced in code before anything is sent (requests/day is the binding free-tier limit, not tokens): one video pass (`gemini-3.8-flash`, Files API upload, high media resolution) hunting clipped/overflowing text, off-slide credits, out-of-frame portrait faces, overlapping document highlights and generic chain labels; one audio pass (`gemini-3.5-flash-lite`) returning a verbatim transcript that the tool diffs locally against the locked script; one batched stills+thumbnails pass (a still may carry a same-name `.txt` sidecar with its shot context — the generic-label check needs the narration line); one text pass checking the script against the episode's **provided sources only** (no search grounding — unavailable on the free successor models). Loudness/silence stay local (ffmpeg) and duplicate detection stays mechanical (the no-repeat audit); the tool never spends requests on them. **HTTP 429 is a hard stop**: no retry — the run aborts with a partial report and exit code 3. If the high-resolution video generate is refused with HTTP 503 (provider capacity — seen twice on 2026-11-20 on both models while every other pass succeeded), the recorded fallback is one run with `--media-resolution default` (~1/3 the tokens; the stills pass remains the fine-text detector), as validated in `docs/ledger/task/gemini-qc-validation-20261120.md`. If the API route stays down (503s, as since E9), the fallback ladder is: Gemini AI Studio (same key family, one 480p ~17 MB review copy) → Gemini web → Qwen on the same copy; one copy for every reviewer, agent uploads, results triaged in the record. No named route is mandatory from Episode 18 (flip).

```bash
# 1. See the exact requests a run would make (offline; no key, no network)
python3 -B scripts/gemini_qc.py plan --video <episode.mp4> --script <narration.md> \
  --sources <source-1> <source-2> --stills <still-1.jpg> <still-2.jpg> --thumbnails <thumb.jpg>
# 2. Run the passes and write the JSON report (verdict PASS / REVIEW / FAIL / INCOMPLETE)
python3 -B scripts/gemini_qc.py run --episode <E#> --video <episode.mp4> --script <narration.md> \
  --sources <source-1> <source-2> --stills <still-1.jpg> <still-2.jpg> --thumbnails <thumb.jpg> \
  --out <runtime-dir>/gemini-qc-report.json
```

## Video review (every render)
The owner reviews every rendered test video directly; the owner's verdict is the acceptance criterion (DECISIONS, 2026-11-08). The fixed prompt below is an optional aid the owner may use with any reviewer (for example Gemini); a reviewer's answer is evidence only, never the criterion. Verify claims against stills, word timings and decoded audio before acting; for features verified present, add 'verify before reporting otherwise' to Context. When only polish, flip-flops or test artifacts remain, lock (S50). Historical review examples: [preserved context](ledger/task/docs-owner-context-history.md).

````
You are a senior documentary film editor and motion designer. Watch the attached video completely, frame by frame where needed, including the audio.
Context: <one line: ...>
Answer in English, precisely and only from what you actually see and hear. If something is not visible or audible, say so; do not guess. Give exact timestamps only for what you can verify.
1. Shot list with timestamps (mm:ss.s): content, camera motion (push in, pull out, pan, tilt, static), start/end framing, speed, hold before moving.
2. Transitions at every cut: timestamp, type, duration; would a viewer notice them?
3. Repetition: is the same motion repeated? How does it feel?
4. Fit: does each image match the narration at that moment? Mismatches with timestamps.
5. Pacing against the narration: rushed, late or dead moments; any audio artifact.
6. Captions and credits: phone legibility, size, position, contrast, line breaks, what they cover. For highlights or labels: readable on a phone, exactly on the words, when they appear relative to the spoken words.
7. Overall: professional documentary or slideshow? What exactly causes that feeling?
8. Top 5 problems ranked by viewer impact, with timestamps.
9. For each, one concrete fix as a parameter or improvement of the existing templates (motion, transition, grain, vignette, framing, highlight, layout, axes, captions). No new tools, AI images or new scene types.
10. Compared with the previous round (if described in the context): what improved, what got worse.
Finally, add a short summary of points 7 and 8 in simple Persian.
Deliver your entire answer, including the Persian summary, inside one single plain code block (``` with no language tag), so it can be copied in one piece.
````

## Friction quick reference

Run the [mandatory gate preflight](../scripts/stage_preflight.py) as the first command before each gate, as specified in [AGENTS.md](../AGENTS.md); supply the canonical existing project path and expected run identity when available. It only checks the inputs it sees and cannot intercept later commands; passing it does not approve a gate. Read the gate-specific journal entries it prints before acting. New journal lessons after L326 are routed automatically by stage tags; unknown or shared tags are surfaced at every gate rather than silently omitted. After errors or workarounds, record the evidence and remedy in the friction log and use `scripts/append_lesson.py` for a durable, evidenced lesson; do not invent independent review.

**Gate 1 — topic/research:** L307 exact owner message/reference; L310 project-bound restore; L312 handoff cap; L319 distinct supply dates; L320 exact quantity strings; L321 preserved patches; L322 fresh unaccepted packet epoch; L323 nested `consent_sha256` is `comments run --confirm-plan`, not the outer file digest. Invoke preflight with `--confirm-plan` immediately before that command; it rejects changed or already-attempted plans. Apply the standing [DownSub.com](DECISIONS.md#2026-11-15--standing-subtitle-provenance-and-1837-gate-2-preparation) declaration, preserving real per-file UTC supply dates and more specific owner-stated acquisition dates.

**Gate 2 — script:** L310 restore; L312 handoff cap; L318 full release target; L320 quantities; L321 history; L324 authored duration, L325 payer pointer and L326 spoken date forms. Rerun preflight on the actual draft with `--review-ready` before review: placeholder plans, unresolved spoken numbers and unsupported payer pointers stop this diagnostic. A cue is not semantic proof. Month-day-year may avoid the converter's unresolved ISO form even when front_text advises ISO; review, do not suppress, advisories. Author the actual-script plan and bind a NEW revision with `python3 -B scripts/prepare_authored_draft.py --project "$PROJECT" --spec "$DRAFT_SPEC" --plan "$AUTHORED_PLAN"`; then run native `front v31-shots` and `--review-ready`. Never rewrite existing draft artifacts. Independent B review and Text Lock are recorded internal gate decisions, not owner approvals (full-autonomy directive).

**Gate 3 — audio/listening:** L310 project/consent/checkpoint identity; L312 handoff cap; L318 full 40-character release target; L321 archive history; L365 join WAV segments with the concat filter on decoded PCM, never the concat protocol (a protocol join silently truncated E1's samples to the first segment while every loudness gate passed). Verify real source-bound receipts, no retry after provider failure, and actual independent plan audit before new audio.

**Gate 4 — Studio:** L304 actor order, L305 word onset, L306 verified dependency links, L308 PDF geometry, L309 caption fixture, L310 restore, L311 full context/real trigger, L312 handoff cap, L313 hidden DOM inventory, L314 camera observations, L315 background motion, L316 glyph ink, L317 measured text fit, L318 full release SHA, L321 archive history, L364 read every image's own printed identity (issuer, subject, date) before it enters the pool — never trust filename or search result, L365 join WAV segments with the concat filter, never the concat protocol, L366 episodes are data against the frozen format library only; bespoke per-episode rendering code is a defect. A full private render runs only after the internal gate-4 checks pass — the recorded scene sample verified against the episode state — and no owner permission is sought for it (docs/RULES.md [C16]–[C17]); the agent's recorded full-video check is the gate-4 criterion, and an owner viewing, when he volunteers one, is recorded and applied to the next episode.

**Gate 5 — final package:** L310 identity/checkpoint, L312 handoff cap, L318 release SHA, L321 exact archival patches. Verify the release and downloaded hashes; do not imply publication. Across all five gates apply the standing [Sweet-Spot](DECISIONS.md#2026-11-14--sweet-spot--optimum-workflow-simplification) decision without bypassing the internal gate checks.

- Missing research inputs or packet after sandbox rollback: restore a hash-verified private checkpoint; never reconstruct owner evidence (L60/L200; friction 113).
- Owner transcript date is not original download date: use actual supply date and declared method (L221; friction 112).
- Source mismatch after review: bind corrected source and use the supported rebind/review flow, not transferred approval (L222; friction 119).
- Planning scope versus generic consent: honor the actual scope and wait for exact-plan hash approval (L225; friction 139–142).
- ASR rejection: retain raw response and checkpoint, stop without retries or edited timestamps (L147–L148; friction 84–87).
- Checkpoint capture is not delivery: privately upload and verify download; preserve local copy (L60; friction 145).
- Six absent v3.1 quote projections: disclose actual gaps; future SUPPORTED claims require the explicit marker (L226/L228; friction 147).
- A restored master may be embedded even when generic summary says absent: verify manifest and hash (L227; friction 148).

- Topic-check witnesses: bind video ID, channel and view counts to dated, hash-verified captures; capture consistency is not topic approval (L290).
- Script drafting: read and apply the step's writing guides before acting; links alone do not prove compliance (L291).
- Handoff output conflict: use a fresh, nonexistent output directory; preserve prior outputs (L292).
- Restore: reconcile latest-stage ledgers and private-release inventory, select and verify the newest full checkpoint; re-record the actual gate decision under C16, subject to current verifier limitations (L293).
- Retained ASR response: use only the documented offline, hash- and identity-bound adoption with the recorded chronology decision (L294).
- Studio marker mapping: supply explicit shot-specific directions; preserve sentence, evidence and rights binding (L295).
- Caption boundary conflict: preserve locked text and source clock; only the documented projected cue clock is estimated, not measured (L296).
- Graphic plan pixel mismatch: use the existing render snap and rerun guarded checks without weakening motion gates (L297).
- Missing selected Studio asset: recover the exact rights-scoped asset and verify its recorded hash before fresh staging (L298).
- Document perspective safety: verify rendered bounds on every frame, preserving thresholds and handling signed tilt (L299).
- Visual review: keep archival text sharp and highlight complete phrases; no owner-artwork on-screen Source credit; distribute cleared photos; checks are not commercial acceptance (L300).
- Restored-epoch consent diagnostics: use the existing verifier's exact sentence only for its tested receipt-bound scope; it is not consent (L301).
- Listening packet compatibility: preserve `v31_listening.py` producer fingerprint bytes; an error-only edit can invalidate packets (L302).
- Handoff CLI: verify the actual listening receipt before displaying the existing sentence; preserve `v31_listening.py` producer fingerprint bytes and all gates (L303).

## Front-route runbook — step-by-step (v3.1, verified on E3 2026-11-19)

Standing owner directive (docs/DECISIONS.md, "Standing directive: record every workflow path step by step", 2026-11-19): execute from this record; do not rediscover. Every `front` command below runs from the kit-builder root as `python3 -B TOOLCHAIN/run.py front …` with the standalone CPython 3.13 interpreter and `PYTHONPATH=<runtime>/kitdeps313` (front_cli.py has no `__main__` guard; invoking the file directly silently does nothing). Secrets live ONLY in `~/workspace/studio-work/.kit-builder-secrets/api-keys.env` (mode 0600, outside both repos): `YOUTUBE_API_KEY`, `GEMINI_API_KEY`, `GROQ_API_KEY`. Source the file; never print a value. Standing API rule (DECISIONS 2026-11-19): no volume limits — raise plan/receipt bounds through re-planning/recording when a quality-improving call needs it; daily free-tier quotas are the only ceiling.

### Stage 0 — environment (before ANY front research/topic-check run)

1. Repo-root `test-deps/` must exist and be populated: run `front setup --fetch` WITHOUT any PYTHONPATH that makes the deps importable from elsewhere, or it reports PASS without installing (lesson L347). The dispatch subprocess builds its own PYTHONPATH (pinned tool src + repo-root `test-deps`) and does NOT inherit the shell env.
2. Smoke-test the dispatch environment before spending a round: `env -i PYTHONPATH=<tool-cache src>:<kit>/test-deps <py313> -c "import yt_outlier.api, requests, typer, langdetect, yaml, dotenv"` must exit 0. A failed research run still consumes the one-shot round (rounds are keyed by topic receipt; a burned receipt can only be superseded by a fresh owner accept of the same packet, never re-run).
3. Trap: with repo-root `test-deps/` present, `TOOLCHAIN/tests/test_rules_docs.py` fails (it classifies test-deps dist-info text as unclassified markdown). Run that suite with `test-deps` temporarily moved aside, then restore it and re-run the smoke test.

### Stage 1 — topic packet, accept, consent (owner gate)

1. Author `FRONT/inputs/topic.md`, `research-brief.md`, `limitations.md` in the project, then prepare the packet. The owner's standalone approval binds to the packet file's SHA-256; approvals never transfer between packets or tracks.
2. Accept with the owner's ACTUAL standalone reply (approve / approved / تایید / تأیید / …) saved to a message file, with a fresh intent_ref per accept; a second accept of the same packet mints a NEW receipt in the same epoch (supersede pattern — the only recovery from a burned round). Then record the SAME reply as consent in the same epoch.
3. Epoch handling: checkpoints carry the epoch hash-bound; restoring a checkpoint reinstates its epoch, never rotates it. Never hand-edit PROJECT.json, receipts or the epoch.

Commands:

```text
python3 -B TOOLCHAIN/run.py front v31-topic prepare PROJ
python3 -B TOOLCHAIN/run.py front v31-topic accept PROJ --packet-sha256 SHA --message-file MSG --intent-ref REF
python3 -B TOOLCHAIN/run.py front consent PROJ --message MSG --intent-ref REF --quota-units 0
python3 -B TOOLCHAIN/run.py front checkpoint PROJ --stage research
python3 -B TOOLCHAIN/run.py front doctor PROJ
```

### Stage 2 — research + topic-check (provider calls; YOUTUBE_API_KEY from the secrets env file)

1. Plan first (offline): the `--config` path must be ABSOLUTE and inside the project, or planning fails ("Keep config inside project for reset recovery"). Planning failures do not consume the round; only `run` does. Config: project-local DB `./research/youtube_outliers.db`, `runtime.max_retries: 0`, captions disabled unless planned.
2. Run research; then verify ground truth DIRECTLY in `FRONT/RESEARCH_ROUNDS.json` and the native DB (`research/youtube_outliers.db`, runs table) — background exec-completion notifications have reported both false FAILED and false COMPLETED states; never trust them. An IN_PROGRESS round blocks new runs: inspect the DB/process list; never auto-retry, never fabricate an outcome.
3. Topic-check: plan (output dir must NOT pre-exist) then run (one-shot per plan hash). A raw capture has `relevance_review: PENDING` and verdict INSUFFICIENT until the offline review is finalized.
4. Offline relevance review (no provider call): judge EVERY candidate in `evidence/topic_check/relevance_review_input.json` on title+description; decisions file = the template rows with `on_topic` (bool) + one-line `reason` added and `metadata_sha256` unchanged. Run the pinned tool's own finalizer into a NEW directory: `env -i PYTHONPATH=<tool-cache src>:<kit>/test-deps <py313> -m yt_outlier topic-check-review <evidence>/relevance_review_input.json <decisions.json> --out <new dir>`. Route consequence: `research_bridge` MARKET_LED requires verdict OPEN; any other verdict needs the editorial route — write `FRONT/editorial-exception.json` (decision ALLOW_EDITORIAL_TEST, truthful exception text, the owner's actual selection message as reference) and record `editorial-test-route` via `project_workflow.record(...)`; never edit the capture to fake OPEN.

```text
python3 -B TOOLCHAIN/run.py front research v31-plan PROJ --topic-receipt RECEIPT --config ABS_CONFIG
python3 -B TOOLCHAIN/run.py front research run PROJ --topic-receipt RECEIPT
python3 -B TOOLCHAIN/run.py front research v31-topic-check-plan PROJ --topic-receipt RECEIPT --config ABS_CONFIG --topics research/topics.csv --output evidence/topic_check
python3 -B TOOLCHAIN/run.py front research v31-topic-check-run PROJ --topic-receipt RECEIPT --topic-check-plan PLAN_SHA256
python3 -B TOOLCHAIN/run.py front research status PROJ
```

### Stage 3 — transcripts (agent-fetched route; owner decision 2026-11-19)

1. Fetch competitor subtitles directly: venv `~/workspace/studio-work/runtime/e3/venv`, `yt-dlp --skip-download --write-subs --write-auto-subs --sub-langs "en.*" --sub-format srt <video url>`. Provenance is recorded as `agent_fetched` with method + retrieval date + SHA-256; owner supply remains the fallback. The comparison itself is mandatory before Text Lock and studies angles, gaps and errors — not tone.
2. In the pack source, drive `research_stage.py` by its CLI: `select` → `import-transcript --agent-fetched` per video → `bind-comparison` → `agent-provenance --retrieval-date YYYY-MM-DD --retrieval-method "yt-dlp subtitle download (agent)"`. Exactly one of `--owner-supplied` / `--agent-fetched` per import; never mix origins in one pack.

```text
python3 -B TOOLCHAIN/SYSTEM/scripts/python/research_stage.py select --packet PACKET_JSON --out AUDIT_JSON --run-key RUN_KEY --topic TOPIC --selected-video VIDEO_ID
python3 -B TOOLCHAIN/SYSTEM/scripts/python/research_stage.py import-transcript --audit AUDIT_JSON --video-id VIDEO_ID --file SRT --agent-fetched
python3 -B TOOLCHAIN/SYSTEM/scripts/python/research_stage.py bind-comparison --audit AUDIT_JSON --comparison COMPARISON_MD
python3 -B TOOLCHAIN/SYSTEM/scripts/python/research_stage.py agent-provenance --audit AUDIT_JSON --retrieval-date YYYY-MM-DD --retrieval-method "yt-dlp subtitle download (agent)"
```

### Stage 4 — EpisodePack build + bind

1. Create the front claim ledger FIRST (`front ledger create` with a spec whose claims carry quantities built by `front_quantities.candidates()` on the claim texts; `source_literal` must be a verbatim substring of the claim text and every numeric token of the claim text must be covered by some quantity literal).
2. Pack source layout: brief JSON (schema `ledger.episode-brief.v1`), the research file, `source-map.md` (verbatim `## S#` headings + `Transcript coverage:` / `Transcript gate:` footers), the validation md (all footers incl. `Compared supplied transcripts: N` or `Transcript origin: agent_fetched`), `HANDOFF_README.md`, the audit JSON + provenance JSON, `evidence/topic_check{,_reviewed}/` (3 files each), and the claim CSV. Traps, all paid for on E3:
   - Pack member filenames must end with `-<slug>-<ep>` from the run_key (e.g. `*_panic-1907_E3.csv`); any other suffix is rejected at pack time.
   - The pack claim CSV is the FRONT ledger format (claim_id, run_key, claim, source_refs `;`-joined, source_urls, source_locator, evidence_status, limitations, quantities_json, quantities_v2_json) PLUS `scope_basis` and `contradictions` — bind compares text/status/limitations/refs/urls/locator against the front ledger exactly; every claim needs a non-empty limitations text.
   - The Decision Log's `current_project_reference` must equal `current_consent.accounting_reference(project)` byte-exactly, and its `topic_check_evidence` must be the REVIEWED capture's three file hashes when a review was finalized.
   - The pack source folder is packed WHOLE: keep only canonical members in it.
3. Pack with `research_bridge.py pack <source> <dest.zip> --project PROJ` (dest must not exist, not inside source), self-check with `research_bridge.py inspect <zip>`, then bind.

```text
python3 -B TOOLCHAIN/run.py front ledger create PROJ --spec LEDGER_SPEC_JSON
python3 -B TOOLCHAIN/SYSTEM/scripts/python/research_bridge.py pack PACK_SOURCE PACK.zip --project PROJ
python3 -B TOOLCHAIN/SYSTEM/scripts/python/research_bridge.py inspect PACK.zip
python3 -B TOOLCHAIN/run.py front research bind PROJ --pack PACK.zip
```

### Stage 5 — draft from a locked narration (STOP conditions)

1. Segment the locked spoken body into sentences; author the spec (fields exactly {revision, title, producer_id, beats, editorial, speech_metadata}; sentence kind ∈ factual/question/explanation/consequence/nonfactual; logic ∈ hook/but/therefore/payoff/rehook/context). `front_text.clean()` strips double quotes and unwraps single-quoted spans — pre-clean spec text; spoken WORDS are unaffected. Prove carriage with a word-level diff: tokens `[A-Za-z0-9]+(?:'[A-Za-z]+)?` of the locked body vs the spec sentences, in order, must be identical (E3: 1,459 = 1,459, zero divergences).
2. NUMERIC GATE (semantics per the owner's option-B decision, DECISIONS 2026-11-19): in a factual sentence, a numeric candidate PASSES when it (a) exactly matches a mapped claim's ledger quantity (values compared as decimals; dates/years as precision strings), or (b) equals a value in that quantity's `declared_spoken_values` — a spoken form declared in the ledger data and mechanically verified at ledger validation: for a numeric quantity the declared value must be the precise value rounded HALF_UP at the quantum fixed by the spoken string's last significant digit (37.6M → "nearly thirty-eight million" passes; "thirty-nine million" and a mere restatement fail), and for a date quantity it must be a valid precision prefix (`YYYY` or `YYYY-MM`) of the date; declared values are forbidden on year/ordinal quantities. A candidate also passes when it matches a quantity the ledger carries for a sourced number the claim text states in prose or by explicit derivation from carried claims (e.g. an age computed from a carried birth date and a carried event date) — such quantities are added to the ledger with their source/derivation, never invented. Anything unmapped or unverifiable still FAILS with the same error text; the anti-fabrication protection is unchanged. Principled non-quantity constructions are not quantity claims: a determiner/pronoun "one" not followed by a unit word (percent/dollar/hundred/thousand/million/billion/trillion), and the established "first" constructions ("first of all", "at first", "first time", the "first name" compound, a sentence-initial enumeration "First,"). Word sequences the number grammar cannot resolve as one cardinal (e.g. "one seventy" for "one seventy-year-old") are never silently reinterpreted: they surface as the warning "ambiguous word reference not machine-verified", not an error and not a pass. A date candidate the parser leaves valueless (quarter conflict) still fails. History: before this decision the gate demanded exact values only and E3's locked narration stopped with 47 errors; the owner chose the root fix (complete the ledger + declared roundings) over rewriting the locked text. Semantics are pinned by `TOOLCHAIN/tests/test_front_numeric_semantics.py`, including fabrication-still-fails cases. If a locked narration still produces assess errors after ledger completion, STOP and escalate with the exact residual errors — do not loosen assess, do not hard-code per-sentence exceptions, do not edit the locked text.
3. With zero assess errors, `prepare_authored_draft.py` also runs the native adaptive-duration validation; then author `DRAFT_SCRIPT_v2.md` at the project root (one shot per sentence, per-sentence visual_intent) and run `v31-shots` — the draft's OWNER_REVIEW_PACKET.json gains the v31 shots binding and becomes READY_FOR_OWNER_REVIEW. STOP there: `prepare-review` and any review answer need a FUTURE owner message; the owner's standalone Text Lock approval binds to packet path + packet-file SHA-256 + shots SHA-256 + epoch, and the same reply is recorded via `front consent` in the same epoch. No TTS/ASR before that approval.

```text
python3 -B TOOLCHAIN/run.py front draft PROJ --spec SPEC_JSON
python3 -B scripts/prepare_authored_draft.py --project PROJ --spec SPEC_JSON --plan DURATION_PLAN_JSON
python3 -B TOOLCHAIN/run.py front v31-shots PROJ
python3 -B TOOLCHAIN/run.py front prepare-review PROJ --message-file MSG --reviewer-id OWNER_ID --intent-ref REF --out ANSWER_JSON
python3 -B TOOLCHAIN/run.py front review PROJ --answer ANSWER_JSON
```

### Stage 6 — episode state record (parallel ledger track; kit scripts/)

One hash-bound record per episode (`scripts/episode_state.py record|verify|status`); stages in order topic → comparison → text_lock → voice → scene_sample → full_render → final_package; hard transitions verify the previous stage's artifact hash. The front project and the state record are two views of the same episode — keep both current; neither replaces the other's gates.

```text
python3 -B scripts/episode_state.py record --state STATE_JSON --stage text_lock --artifact NARRATION_MD --date YYYY-MM-DD
python3 -B scripts/episode_state.py verify --state STATE_JSON --stage voice
python3 -B scripts/episode_state.py status --state STATE_JSON
```

### Stage 7 — audio (only after the front Text Lock approval; separate owner listening gate)

Exercised under the recorded Gate 3 consent: Gemini TTS (voice Charon, free tier; narration text only to Google) and Groq `whisper-large-v3` ASR on a 16 kHz mono FLAC derivative; keys from the secrets env file. Listening acceptance is a separate owner stop — synthesis approval never implies it.

## Tool wiring (workstream 11, owner order 2026-12-10)

- **Image stage:** search Arkivism (arkivism.com) as discovery front-end before archive-by-archive hunting; every pool entry records `arkivism_searched: Y/N`; licence still binds from the original source page, never Arkivism's label.
- **Design authoring:** run `design_precheck.py --shotlist --pool --cues` before scene seal; findings triaged in the scene record.
- **Episode close:** mechanical, not a remembered step (wired 2026-12-10, verifier item 7): recording `final_package` for a packet under `docs/ledger/task/` first rebuilds `docs/ledger/yield-ledger.md` via `build_yield_ledger.py` (records: `docs/ledger/task` + the packet; confirmations: `docs/ledger/yield-confirmations.json`; historical catches included) and a failed rebuild BLOCKS the record — the close cannot skip it. E18 is recorded PENDING in the ledger until its close reconciles its run records. No deletion/demotion without five real exposures + recorded minutes.
- **final_gates advisory additions (shadow first, lean contract; wired 2026-12-10, verifier item 2):** `final_gates.py` invokes `small_speaker_check.py` (inputs `--narration-stem`/`--bed-stem`, forwarded by `render_chunks.py --narration-stem/--bed-stem`) and `unexpected_text_scan.py` (inputs `--text-scan-manifest/-shotlist/-pool/-stills-dir`, forwarded by `render_chunks.py --pool` with its `--shotlist/--manifest/--stills-dir`) and records both verdicts on `advisory:`/`advisory_detail:` output lines (also carried into the join's recorded final_gates detail). Advisory FAIL/INCOMPLETE/NOT_RUN never changes the blocking verdict or exit code; absent inputs record NOT_RUN with the reason, never a silent skip. Promotion after two shadow episodes with calibration. OCR bound: at most 12 stills by default (`--text-scan-max-stills`), evenly sampled across the stills dir — OCR cost measured 2026-12-10: tesseract --psm 11 took 26 s on one contact sheet, and each still takes several passes, so the scan is sampled, never whole-pack, on the render path.
- **Backup-route renders:** when the box/backup route renders, `film_parity_check.py` compares against the main-route film before publication; viewer-visible identity required, byte identity not.
- **conversion_checks promotion:** shadow from 2026-12-10; promotion to blocking only after two shadow episodes (E18, E19) with zero false blocks on shipped-calibration packets, recorded in DECISIONS at promotion.
