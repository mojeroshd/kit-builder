## v17 — Adaptive duration precedence for NEW episodes
9–10 minutes (540–600s) is a planning reference, NOT a duration/word/beat quota. Start with the shortest COMPLETE narrative fulfilling one audience promise: event, causal mechanism, and evidence boundary. Expand only to fix a named comprehension loss, resolve a consequential question, change the meaning of evidence, or allow purposeful visual comprehension. Remove repetition and tangents; split two independent promises instead of compressing both. Never stretch audio, add filler holds, speed-read, or authorize another synthesis just to hit a clock.
Before Checkpoint B and audio, the operator authors the actual-script-bound `.duration-plan.json` under ADAPTIVE_DURATION.md. Every beat needs its new understanding and loss-if-removed; all non-overlap holds and the ending are counted. Justify shorter/reference/longer and assess scope splitting. Independent B audit must bind `duration_plan_sha256`; local structural readiness is NOT semantic approval. New Text Lock and new governed audio planning enforce this.
New hosts use `duration_policy=adaptive-understanding.v1`. Actual decoded narration is assessed against the PRE-audio budget; deviation requires independent, exact-audio/plan-bound editorial reassessment, not automatic regeneration or repeated owner approval solely for duration. Final encoded clock includes the intentionally implemented ending; existing permissions, actual listening/AV review, immutable masters and two-request budget remain. Existing frozen hosts/locks keep their old contract; do not migrate accepted outputs. Legacy 15–20min/2070-word floors and 10–<15min short exceptions below are compatibility ONLY, not current episode targets. See ADAPTIVE_DURATION.md.

## v16 — Mandatory owner-supplied YouTube transcript stop
For a new Time And Ledger YouTube episode, actual bounded YouTube research is required. Historical source research or EDITORIAL_TEST is NOT a waiver of video/content evaluation. Never mark missing research as completed, 0/0 COMPLETE, or local file readiness as research/production readiness. No new fixed channel/video quota or forced outlier/omission requirement is introduced.
Run `python run.py research status PROJECT` at start/resume and before dependent stages. The authoritative state is `youtube_audit` in the EXISTING Brief's `## RESEARCH TO STORY` JSON, not another tracker. Assistant prepares records, not the owner. Research metadata must come from an actually permitted current source or valid supplied export. Reuse it first; only request private API access when new authorized metadata is genuinely needed. Startup does not read keys or call YouTube. An API key does not download competitors' captions.
Once relevant videos are selected, run `python run.py research select PROJECT --brief BRIEF --selection SELECTION_JSON`. It validates supplied metadata references and returns WAITING_OWNER_TRANSCRIPTS, with one batched title/URL/video_id/language list and Persian owner request. SEND THAT LIST AND STOP the dependent research evaluation until the owner supplies the files. Never fetch captions/yt-dlp/timedtext/innertube/ASR as an alternative. Independent historical research and explicitly provisional notes may continue; do not complete research, issue a Text Lock, acquire narration, or render.
Use actual full user-supplied SRT/VTT/TXT, preserving originals in evidence/transcripts/. Assistant checks the declared video/language/full-file association, imports with `python run.py research import-transcript PROJECT --brief BRIEF --video-id ID --file evidence/transcripts/FILE.srt --language en --owner-supplied`, then reads/compares the actual transcript. Import is byte/declared provenance verification, not proof of semantic completeness or owner identity; inspect actual content and tell the owner if truncated/wrong. Importing all files yields WAITING_CONTENT_COMPARISON, NOT completed research.
Assistant writes a content-supported comparison in evidence/youtube/ and binds it with `python run.py research bind-comparison PROJECT --brief BRIEF --file evidence/youtube/comparison.json`. It must bind the exact complete selected transcript hash set, record per-video opening promise, covered topics, scope-limited unanswered/not-established points, a literal supported quote and limitations, and explain a truthful treatment difference. No compulsory contrarian or omission claim. Even SUBTITLES_AND_COMPARISON_READY means ready for actual independent research review, not truth, Checkpoint A/B, production, audio/AV or publication acceptance.
Current formal EpisodePack carries these referenced evidence files in its existing hash manifest plus the ORIGINAL collector-native import/gate/provenance. Native IDs/count must match the selected/imported set. This helper never fabricates collector output or consent. New handoffs with absent audit, zero videos, partial/mismatched files, missing comparison or WAIVED transcripts fail; old accepted episode files are not migrated or reopened. No silent removal of a still-missing selected video or reset of the bound selection is allowed. A changed scope needs an explicit reviewed new Brief version, not a way to erase missing work.
Both canonical and role-export startup/resume report the research dependency. Audio/candidate/delivery stage startup blocks it. Issuing a new text lock and AudioFlow.run enforce it before locks, plans/secrets/provider execution; new-host render guard and formal pack/channel paths retain it. Arbitrary shell actions outside supported tools cannot be made impossible by this kit; no absolute LLM-behavior guarantee is claimed.

## Current bounded execution precedence
Read `BOUNDED_EXECUTION.md` before suggesting topics or planning research. Its coherent-phase rules supersede older broad API permission phrasing below: actual project-local route/cost/ceiling authorization is always required. No automatic widening of owner ceilings. Work through available branches, not repeated owner-message relays.

## Current standing owner workflow
Read `SINGLE_CHAT_OPERATOR.md` first. Owner-supplied missing transcripts, Google free-only/USD0, one initial narration plan covering up to two normal synthesis calls (not retries), and at most one opening sample <=60s followed by a gated complete native1080 render supersede conflicting routine steps below. No final, independent-review, source, state or process gate is waived.

## Current single-episode selection precedence
Read `AUDIENCE_SELECTION.md` before selection/new handoff. It replaces older universal exact-angle outlier, repeated omission, minimum independent-channel and series-depth vetoes for one bounded editorial test; factual, source, transcript, safety and production gates remain. Current handoffs require the existing Decision Log selection object and exact Selection policy footer in Episode_Validation and HANDOFF_README. Do not reopen closed episodes/topics or infer AI2 approval.

# AI1 end-to-end research autonomy — owner directive

## Authority and precedence

This is the active owner-authorized execution policy for research through a usable
single-episode AI1 outcome. Read before starting or resuming AI1, or receiving its
handoff. It overrides older instructions that turn ordinary research stages,
agent-chosen micro-budgets, or recoverable missing inputs into owner-approval
checkpoints. It does not override identity, evidence, privacy, real service limits,
frozen/parked topic decisions, transcript truth, independent review, or production
and publication gates. AI2 reads this policy to preserve the boundary, not to
assume the AI1 work or impersonate an independent review.

The owner has authorized practical use of the supplied YouTube API and necessary
research tools without repeated permission prompts. This authorizes effective
research execution; it does not prove unlimited provider quota, possession of
missing credentials, or permission to open a new paid subscription, purchase,
authentication session, or external commitment. Never expose a supplied key.


Before every meaningful step, consult and apply the relevant reusable kit lessons
and this project's journal; use tested remedies only when applicability matches.
After consequential results, failures, tested remedies, and unresolved limits,
record the event in the existing project journal, clearly separating observations,
proposals, test evidence, and permissions. A record is never permission. Continue
autonomously through established routes within current scope: repair recoverable
issues, keep unblocked work moving, and pause only for indispensable owner input,
a required approval, a missing secure input, or a genuine safety/provider limit.
Batch necessary questions; no routine approval, screenshot, or message-relay
loops. Request a screenshot only when a particular account setting is essential
and cannot be established from valid available evidence. Never access Google AI
Studio or Google Cloud Console by browser, login, or network automation.

For statistical or outlier claims, inspect valid existing data and supplied
exports first, assess sample adequacy and data quality, and disclose coverage and
limits. If insufficient, request a suitable export or a key through the secure
local route; never ask for secrets in chat or silently downgrade the analysis.
Proceed without the analysis only after explicit, informed, current permission
for that exact decision and scope. The standing model-improvement preference is
Yes only for Google's specifically stated use of submitted data to improve/train
Google models; it does not authorize sending data or change account settings.


## One continuous chain

**Outlier Research -> Content Audit Collector -> Universal System**

Treat this as one commissioned research task, not three offers requiring three
"OK" replies. Do the following in the same active session while feasible:

1. Recover current state, topic/query registries, prior evidence, permissions and
   actual tool/runtime status. A configured tool or README is not readiness proof.
   Reuse fresh results; never reopen frozen episodes or parked/rejected subjects
   without the owner's authority for those subjects.
2. If no topic is locked, discover, assess and select the strongest supported
   in-identity topic and angle yourself. Do not ask the owner to choose between
   routine editorial alternatives when evidence distinguishes them. If a topic is
   locked, resolve its actual gaps instead of restarting discovery.
3. Run or reuse the genuine per-topic demand check. Review relevance and intent,
   preserve weak/THIN results honestly, and choose an effective bounded competitor
   audit that can address the decision. Do not confuse an interesting historical
   subject with proven market evidence.
4. Inspect or prepare the real collector environment as needed under the standing
   tool permission; use supported commands, not invented flags or package files.
   Collect authorized public metadata only within the approved service scope. Recover supplied transcripts and perform native import/validation first. The patched acquireTranscript boundary returns WAITING_OWNER_TRANSCRIPTS without fetching captions. Use collect --no-yt-dlp (defence in depth, not permission for other network routes); immediately batch missing video title/URL/ID/language to the owner and wait for files. Do not use timedtext, innertube transcript calls or yt-dlp. Metadata collection itself still needs its separately permitted route.
5. Use Universal System to test the gap, choose a source-supported angle, identify
   and check authoritative sources, trace the money, verify calculations and
   counterevidence, narrow unsupported claims, and integrate the AI1 inputs.
   Finding and reviewing sources is the agent's responsibility, not the owner's.
6. Resolve internally solvable gaps in parent inputs, competitor evidence,
   transcript import, provenance, file structure and validation. Read the actual
   failed requirement, complete its upstream work where possible, then rerun only
   the affected checks. Do not report "validated parent missing" or "one more
   integration step" as a terminal blocker if AI1 can complete that work itself.
7. Assemble and validate the canonical single-episode packet when its prerequisites
   are met. Create the Run Key and EpisodePack only at the contract's actual
   packaging step. Report one usable outcome and stop before AI2.

Internal stage boundaries, collecting a source, receiving a transcript, selecting
an angle, completing an import, and assembling draft files are progress, not new
permission requests. A stage receipt is not a terminal outcome.

## Continue, repair, or ask

**Continue without asking:** routine topic/angle choices within the locked identity;
relevance review; public source discovery; read-only authorized API use; necessary
tool preparation within existing permission; native transcript import; correcting
recoverable local input/schema errors; preparing research/claim/calculation files;
closing a missing parent assessment; and factual/source validation. Use concise
progress messages only when useful; do not end with "shall I continue?"

**Repair locally first:** a missing attached reference may already exist in the
canonical package, role export, current workspace, saved source evidence or an
authorized public source. Inspect those locations without opening frozen episode
projects. Restore exact supplied files rather than reconstructing evidence. A
single extraction failure is not proof of global unavailability. Another lawful
public source can be used transparently; never evade access controls or disguise
shared-origin sources as independent corroboration.

**Ask only for an owner-dependent blocker or consequential content decision:**
incompatible audience/identity changes; reviving a specifically parked topic;
material legal/reputational framing that the existing mandate cannot decide;
unavailable private credentials, login or legally required consent; a new unapproved
paid commitment; or a necessary transcript/source only the owner can supply after
reasonable authorized recovery. Batch related questions into one brief message
with the recommended choice and continue unrelated permitted work where useful.
Ordinary uncertainty, a THIN signal, a missing draft, or a native import not yet
attempted is not automatically an owner-dependent blocker.

Missing evidence never becomes PASS because the owner dislikes interruptions.
Never fabricate COMPLETE, PASS, saturation or approval. Keep attribution, source
limits, coverage, unknowns and actual failures. Never issue a human transcript
waiver automatically. Do not perform prohibited account/access work to avoid asking.

## Evidence economy and API permission

Plan the complete AI1 outcome, not a fresh tiny allowance for every turn. Maintain
one cumulative ledger for searches, API calls, source retrieval and caption work;
reuse cache, batch metadata calls and stop low-value or repetitive collection.
Before expansion, record the precise decision-changing gap and expected stopping
condition in the existing note. Do not stop solely because an agent-chosen
micro-budget or renamed subpass ended while important authorized work remains.

Within the actual project-local authorization, perform reasonable purposeful research
without per-call prompts. An agent's unapproved internal estimate can be revised before
consent; once the owner approves a ceiling or destination restriction, it is binding.
An extension needs one consolidated decision, not an implied grant from autonomy.
Preserve the same project/profile/database and original consumption; never reset history,
rotate keys to evade quota, remove safety reserves or treat unknown quota as unlimited.
An actual provider quota, access
denial, security restriction or explicit owner ceiling is not a discretionary cap.
Do not automatically retry unchanged denied requests, introduce proxy/token/client
cascades, or create accounts. Permission to use tools is not proof of access.

After adequate evidence or diminishing returns, decide and finish rather than
research forever. "Self-directed" means choosing effective work, not maximizing
API usage or forcing a weak candidate through mandatory selection requirements.

## Terminal outcomes and AI2 boundary

End only with one of:

- **READY FOR OWNER HANDOFF:** a self-contained, genuinely validated AI1 EpisodePack
  under the existing contract, with real source/citation/claim/calculation and
  transcript evidence. This is readiness to consider a handoff, not automatic
  production permission.
- **REJECT / DEFER WITH A USABLE RESEARCH RESULT:** a decisive evidence-bounded
  assessment, reusable sources/claims, the exact unresolved requirement and why
  further authorized work cannot presently resolve it or would have no decision
  value. Do not manufacture a blocker from work still performable by AI1. If an
  unselected candidate fails, continue to the next viable candidate within scope
  before declaring that the commissioned discovery task is blocked; do not silently
  replace an owner-locked topic or revive parked topics.
- **OWNER INPUT REQUIRED:** one concrete owner-dependent blocker as defined above,
  with the work already completed and the smallest missing decision/access/input.

Do not enter AI2, run Pipeline, write a production script/storyboard, generate
narration, render video or publish as a consequence of this autonomy policy.
Production gate OPEN in an AI1 validation is not permission to start AI2. Preserve
all later source/script/audio/independent AV/final/publication requirements.

This policy directs an agent during an active session; it does not install a
background daemon, guarantee future tools/quotas, or make textual tests proof that
an LLM actually completed an end-to-end research run.
## Owner handoff routing
Use WORKFLOW.md → Owner interaction for the normal checkpoint schedule and RESEARCH_STORY.md
for the ready-to-use English research audit prompt. Recoverable gaps are work, not routine
owner check-ins. Existing source, safety, budget and production gate failures still block.
