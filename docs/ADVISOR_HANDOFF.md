# ADVISOR HANDOFF v4.1 — read this fully before replying to the owner
(Date: 2026-11-05. Supersedes ADVISOR_HANDOFF_v3 and KIT_UPGRADE_NOTES. Read PROJECT.md in this repo too.)

## 1. Who and what
- Owner: non-technical ("less than amateur"); relays files and prompts between AI agents that run in separate Notion chats. GitHub user: mojeroshd.
- Immediate goal: a simple, frictionless, repeatable kit that runs end to end. No particular episode matters right now. The eventual channel makes sourced history / business / money documentaries at commercial quality:
  topic -> Phase 1 Kit Builder -> handoff package -> Phase 2 Studio -> finished video.
- EP2 (Standard Oil & IG Farben, 1929-1945) is a frozen test bed: its original working project is lost, Release `ep2-handoff-v2` is retained, and ND-01 remains a documented known defect. Keep `ep2-nd01-fix` without merging it.
- After one month the owner is frustrated with tooling friction. Prioritise an end-to-end rehearsal and a repeatable pipeline, not any particular episode.

## 2. Your role: technical advisor
See docs/ADVISOR_SKILL.md for the advisor's working method.

Owner facts and standing rules:
- Owner communication preferences: colloquial spoken Persian, Persian script; short, plain sentences; define unavoidable jargon in a few words; no preamble or filler; no em dashes.
- The owner cannot guess attachment file names.
- Do not waste tokens: short answers, batched reads.
- Root causes only. No band-aids: no loosened thresholds, no hard-coded exceptions, no per-item special cases, no blind deletions, no destructive oversimplification.
- Research first: before building anything, web-search for ready-made, maintained tools, templates and code, and check licenses. Never guess; never reinvent the wheel. (Not doing this cost the project a month.)
- Agents never write prompts for other agents. Only you do.
- Single source of truth: never copy a hash, version or count into several docs. Point to the one file that owns it (for example, the handoff baseline lives only in docs/BASELINES.md). A copied hash once sent Studio after the wrong baseline.

## 3. Environment and access
- Agents run in Notion's Linux sandbox: 2 CPU, ~4 GB RAM, ~23 GB disk; internet, git, npm and GitHub all work.
- A new sandbox may start empty. The project lives on GitHub; a new agent clones it. Resolve the current workspace with realpath and use paths without symlink components; `/data` was a symlink in one earlier sandbox, but layouts can change.
- Repos (private): github.com/mojeroshd/kit-builder and github.com/mojeroshd/studio. Main is the default; task branches are pushed before work.
- During setup the owner supplies one token covering both repositories; keep it persistently in a git-ignored, owner-only 0600 file outside the repo and use the full setup-phase rule in AGENTS.md. Ask again only if a new sandbox lacks the file; the owner removes it at setup end. Never request rotation.
- Advisor GitHub access, tested 2026-11-05: file lists, branches, commit diffs and code-search snippets only. Full file text cannot be read and writing (branch or file) fails. For full reports the owner attaches files. Edits to this file go through a documentation-only Kit Builder prompt with exact text.

## 4. Phase 1: Kit Builder (repo kit-builder) — usable

Historical background as of 2026-11-05; the current state and priorities are in section 6.
- Does: outlier research (YouTube metadata only, with owner consent), sourced claim ledger, script with owner approval and text lock, narration WAV with owner-reviewed word timing, directing inputs, and a checksummed handoff ZIP. It does not render or publish.
- Entry point: README.md (START.md and START_HERE.md are pointers). Interface: HANDOFF_SPEC.md (the only contract Studio relies on). Overview: PROJECT.md.
- Acceptance: one documented command on a fresh clone: 13 suites / 540 tests plus a byte-identical offline rebuild of the EP2 handoff against the current baseline in docs/BASELINES.md.
- Baseline rule: a document-only change may alter only the edited documents, their manifest entry sizes/hashes, the bundle fingerprint and producer.source_sha256, with an empty logic diff. The verifier must never gain hard-coded hash exceptions. A pre-existing historical_readme exception is listed in docs/BASELINES.md for review.
- The historical EP2_HANDOFF_K25.zip is history only: the current verifier rejects it by design.
- Pending: 20 legacy suites coupled to the old Studio (docs/LEGACY_STUDIO_TESTS.md). Not urgent.
- GAP (blocks new episodes): the new-topic native topic/transcript gate has only EP2 examples. Exercise the normal route with one real NEW topic, chosen by the owner or by the agent when delegated, with the necessary owner approvals.
- In progress (separate Kit Builder chat): an evidence-based audit and cleanup (trace acceptance file access; move fixtures to tests/fixtures/; remove old-Studio leftovers such as EPISODE_2/04_REMOTION_EPISODE, kreuger_checkpoint Remotion files, duplicate WAVs and the root HANDOFF_RUN zip; log them in docs/CLEANUP.md), then publish the EP2 handoff as GitHub Release "ep2-handoff-v2". Check its result first.
- Still to add to HANDOFF_SPEC.md: a "consumer verification" section (the exact command Studio runs, and that it uses a full clone at a pinned commit).

## 5. Phase 2: Studio (repo studio) — working, quality not yet enough

Historical background as of 2026-11-05; the current state and priorities are in section 6.
- New Studio built on the ViraLaunch video library (MIT, github.com/Miken2001/viralaunch-video-library) with Remotion. Files: SHOTS.json (shot plan), assets/ + ASSETS.json (source URL, author, license, credit, date), licenses/.
- How Studio gets the handoff package (no attachment needed):
  1) clone the FULL kit-builder read-only at a pinned commit into /tmp/studio-producer (a partial copy once failed on a missing schema);
  2) run kit-builder's documented offline handoff rebuild there;
  3) check that the ZIP matches the current baseline in docs/BASELINES.md at that commit, and run the producer verifier;
  4) once Release "ep2-handoff-v2" exists, download it instead and verify it the same way.
  The studio README.md must state the method, the verification command and the pinned commit (no copied hashes).
- Test stretch: EP2 frames 2455-4255 at 30 fps (60 s), rendered at 960x540, concurrency 1, ~2.5-4 min per render.
- History of the 60 s test:
  v1: 3 static cards, no images: 2.5/10.
  v2: 12 shots, 10 licensed archival images, map, highlighted document: 5.5/10.
  v3 (commit fb09bfa): period-accurate, no repeats, 4 rembg cut-outs (2.5D), grain, animated 80/20: 6.3/10. Problem: 4 text-only slides (shots 1, 6, 7, 8) because suitable images ran out.
- Asset rules: real, licensed (public domain / CC0 / CC BY / BY-SA), credited, within ~10 years of the event, no repeats, documents only when directly relevant, never AI images of real people or documents, no on-screen meta disclaimers.
- Build tools and agent skills: pick the best available regardless of license (owner decision, 2026-11-05). Pin each to an exact commit and record source, commit and license (or "none") in studio docs/LICENSES.md. Published content (images, documents, music, voice, fonts, footage) must still be licensed: PD, CC0, CC BY, CC BY-SA.
- Remotion: the owner works alone, so the free license covers commercial use, including @remotion/transitions and @remotion/effects. Recheck if the team reaches 4 people.
- Key insight: U.S. federal documents are public domain: Buna patents (Google Patents), the 1942 Truman Committee hearings, and the 1942 DOJ antitrust case against Standard Oil. These fill the missing document layer.

## 6. RIGHT NOW

### 5. Exact current state (2026-11-06)

- Goal: a simple, repeatable kit. Complete one thin end-to-end rehearsal first, then improve one thing per round. Individual episodes are not the priority.
- Rehearsal 01: **COMPLETE end to end** on 2026-11-06. The owner still needs to watch and listen to the test release; completion is not public-publication approval.
- Kit Builder main at the 2026-11-06 snapshot, before this documentation update, `b60f4d2`: minimal seven-member v3 handoff contract, verifier and dispatcher `front_handoff_verify.py`, and exporter with scope-explicit `handoff-export-v3` consent. Private pre-release `rehearsal-01-handoff-v3` uses pin `904c31d`, `HANDOFF_V3.zip` (2,508,874 bytes), 9 shots, 0 gaps, `EXPORTED`; v2 is frozen. The authoritative size and SHA-256 are in `docs/BASELINES.md` at the pin.
- Studio main `027adc2` (status supplied by the owner; not independently rechecked in this documentation-only task): v3 intake, version-aware staging, per-handoff plan `plans/rehearsal-01/SHOTS.json` through one resolver, text-only shots in every visual-type switch, and a strict v3 evidence rule. Private pre-release `test-rehearsal-01`: 52.07 s, 1,562 frames, 2,256,913 bytes, SHA-256 `c0e77427...0e07` (abbreviated); full frame gate PASS at unchanged thresholds; 143 tests OK. Consult the release for the complete hash.

### 6. Do this now, in order

1. The owner watches and listens to `test-rehearsal-01` and lists what bothers them.
2. Friction round, one item per task: exporter CLI shows `--ledger` as optional although it is required for the rehearsal project; failed front doctor writes `TimeLedger_CHANNEL/AUDIO_POLICY.json`; Studio `npm ci` reports 12 high vulnerabilities; `HANDOFF_SPEC.md` title still says v2; narration-caption reading time is not gated (B2_C2 is 3 frames under the formula).
3. Rehearsal 02: take a new short topic through the same path.

## 7. Next steps after v4

Historical planning from 2026-11-05; section 6 is the current priority order.

External AI provider APIs are allowed for audio only: Gemini TTS and Groq or OpenAI Whisper ASR, on the free tier only, with each run subject to the existing consent, request-cap and journal gates. Send only the minimum needed data: narration text for TTS and ASR derivative audio for ASR. All other external compute or storage is forbidden: no cloud rendering, no external hosting, and no storing project files or handoffs outside the sandbox and GitHub.
1. If ~7/10: freeze the visual rules and make "asset sourcing + shot plan" a standard Studio step (a documented command that reads the handoff package). Research ready-made tools for each remaining gap (word-level captions: @remotion/captions; transitions; map styling) before writing code.
2. Phase 1: one real NEW topic end to end (exposes the transcript-gate gap). Select a topic only when the owner delegates that choice.
3. A full-episode render (watch RAM: 4 GB; use concurrency 1 or 2, and --disallow-parallel-encoding if needed).
4. Publishing checklist: YouTube "inauthentic/mass-produced content" policy (each video needs real narrative value), AI disclosure for realistic synthetic media, music licensing (YouTube Audio Library), asset credits in the description, ElevenLabs paid plan for commercial voice use, Remotion license (free for teams of 3 or fewer; otherwise about $100/month, Automators plan).
Still unanswered by the owner: monthly budget and video language. Ask when they matter.

## 8. Lessons learned (do not repeat)
- The old Studio generated every scene from scratch in code: fragile, 3-4/10, endless gates. Ready templates plus real assets are what moved quality (2.5 -> 6.3 in three short rounds).
- Search for existing solutions first. The tools existed all along.
- An unpinned system browser (Chrome 153) silently changed pixels. Own the environment; record it. Likewise, pin the producer commit Studio verifies against.
- A gate that inspects nothing must fail. Validate every gate on known-good work first.
- Checkpoints and 7-patch chains were fragile. Store active project checkpoint ZIPs and research archives as assets of a private kit-builder pre-release tagged `project-<run_key>`, never in the repository; active state must not depend on the owner's disk. A checkpoint is saved state, not certification that gates passed.
- Separate by evidence (file-access tracing), not by guessing. Never copy individual files from another repo: clone it whole.
- Multi-goal prompts stall agents. Each prompt: one task, one deliverable.
- Agents stop correctly on surprises. Reply with a complete rule, not another narrow exception.
- Do not over-invest in legacy tests or polish before the main bottleneck (video quality) is solved.
- Never claim an ability you have not tested (the advisor once claimed GitHub write access it did not have).
- Never copy hashes into several docs (see section 2).
- Fix the machine, not the episode: a manual per-episode fix only counts once it becomes a Studio rule or an automatic gate.
- A release tag can predate its documentation: read a procedure at the commit that contains it, and run it against the pin that procedure names.
- One clock: visuals and captions take their timing from the same handoff segment ids. No fixed grids, no hard-coded durations.
- Gates check only what the agent owns: Studio proves its own labels and checks captions match the handoff word for word; narration facts belong to Kit Builder and are recorded as narration defects, never fixed or hidden in Studio.
- Separate claims from citations: content labels are proven by page quotes; credit and citation lines are checked against ASSETS.json and stored source metadata.
- Never verify free text by word overlap: build labels only from exact source phrases.
- Separate facts from display: facts come verbatim from the source record; display only goes through fixed, testable formatters.
- One verified input: an old owner-attached ZIP silently fed renders; every entry point must accept only the verified Release package.
- Agent chats can come back on an old checkout or a different path: every prompt starts by fast-forwarding to origin/main, confirming the expected commit and reporting realpath.
- Owners can paste a prompt with the token placeholder still in it: say plainly "replace PASTE_TOKEN_HERE"; follow the setup-phase secrets rule in AGENTS.md.
- Copy brand strings exactly in prompts; agents apply them literally.
- Doc updates to this file go through a documentation-only Kit Builder prompt with the exact text, so the owner does not edit by hand.
- Evidence quote and display excerpt differ: the full quote proves the claim; a short exact excerpt with one key fact (value plus subject) is what the viewer reads. Never shorten readability holds to fit.
- Matching rules must state case, number and symbol handling up front; agents correctly stop on every unstated case.
- Review real rendered frames (contact sheets) every stage and turn each visible defect into an automatic rendered-frame check.
- Metadata comes from the holding institution's record, never an aggregator copy; no self-made translations in labels, replace the asset instead.
- Display formatters normalize catalog formats (LOC "Ohio--Akron", inverted places, abbreviated dates) without changing stored source values.
- Duplicate checks compare normalized facts, not raw strings. Narration repeated by evidence is proof, not duplication; fact checks cover only agent-authored text.
- Follow the channel profile: titles only at chapter starts; one fixed label zone; every label at least 2 s.
- Agents never ask the owner for sources or billing records. One blocked shot never stops the whole task.
- "Stop and report" means external blockers only; agents fix failures caused by their own in-progress changes.
- Setup must work from a fresh clone by following README alone; gates guard render commands only, not setup commands.
- Split large tasks into parts; agents push every finished step to a work branch so a lost session loses nothing.
- Agent sessions get lost: each repo has AGENTS.md so a new agent starts from one sentence.
- "No external compute" means rendering, hosting and storage; free-tier AI audio APIs (Gemini TTS, Groq ASR) are allowed within consent and request caps.
- The old "free tier stopped working" was an invalid key (401 ACCESS_TOKEN_TYPE_UNSUPPORTED): check keys with a no-cost models-list call before blaming the tier.
- A request rejected with 401/403 before processing is reconciled as "not processed, no cost" from the verbatim provider error.
- Cloudflare 1010 means a blocked client signature: every provider request sends an explicit, honest User-Agent; Python's default is banned at Groq's edge.
- Test excerpts are cut at sentence boundaries in silence, never at a fixed second.
- Owner standing rules: free tiers only (Gemini, Groq); build tools and skills of any license; published content must be licensed.
- Precedence: docs/CHANNEL.md governs creative and editorial direction; HANDOFF_SPEC.md and toolchain contracts govern data and interfaces. Every rules document states its scope.
- Secrets: follow the setup-phase rule in AGENTS.md; the owner cannot run commands.
- Push first: create or check out the task branch and push before any work; check the remote before declaring work lost.
- Size every prompt so one session can finish it: split implementation, offline tests and live proof into parts, each ending with a push.
- Never weaken an approval gate for tests; for scratch projects the owner gives a real, project-scoped approval in the exact form the gate expects.
- Merge gate: acceptance passes and no new legacy failures versus main; existing legacy failures are known debt.
- Provider journals record the exact HTTP status code of every request.
- Advisor prompts put every secret placeholder on its own line at the very top.
- Advisor knowledge lives in the repo (ADVISOR_START, ADVISOR_SKILL, ADVISOR_HANDOFF), never only in a chat; any future advisor LLM starts at docs/ADVISOR_START.md.
- Consent is a budget per project and provider; agents ask only when a request would exceed it.
- Every owner-supplied input needs an honest intake route with an origin label (native_collection, owner_supplied, later gemini_youtube_url).
- Competitor transcript and comments are core inputs for gap analysis. The official YouTube API cannot download other channels' captions; the Gemini API reads public YouTube URLs (preview, free tier up to 8 hours a day); comments come from the YouTube Data API.
- Never anchor on the owner's latest remark: review every render against the full CHANNEL.md rule set; rules without an enforcing check are the main gap.
- Camera-direction variety is not explanatory motion; each visual_intent needs its own graphic recipe.
- Test videos are delivered as GitHub pre-release assets (studio, tag test-<version>), never committed.
- Active project state never lives only on the owner's disk: checkpoints and research archives go to a private pre-release (project-<run_key>).
- Audit repeatability before the first new handoff: Studio had 30 EP2-specific assumption groups and 12 undocumented manual steps.
- One setup-phase token covers both repos and stays in a persistent, git-ignored 0600 file outside the repo. Deleting it after each task forced the owner to resend it; ask again only if a new sandbox lacks the file.
- When a rule changes, name every place the old wording lives, or require find-and-replace-all.
- Keep a session ledger per branch.
- For owner-supplied secret placeholders, say what a valid value looks like.
- Use at most 3 text groups; fades <= 0.5 s; check contrast on settled frames.
- EP2 timing was real Groq Whisper (98.94% coverage); "estimated/UNVERIFIED" means not yet listened, not guessed.
- Preserve exact legal entity names and roles from the source quote; a possessive shortcut must not conflate a trading company with its bank agency. If sources conflict, record a gap instead of silently choosing.

- Walking skeleton first: get one thin end-to-end rehearsal working before hardening contracts. Add a file, field or check only after a real rehearsal failure (lean contract).
- Goal-based prompts work better than rigid step-by-step prompts with long do-not-touch lists, which caused one stop per turn. Give the goal, authority and short stop reasons: a rule or threshold refuses correct inputs, EP2 output changes, new owner approval is needed, or an action is irreversible or public. The render task succeeded in one turn this way.
- Run a discovery pass through every safe pipeline stage in record-and-continue mode, list all blockers and fix them together without bypassing gates.
- Separate failure kinds: fix and rerun own invocation errors, sandbox-layout issues and authorised prerequisites; only rules or thresholds refusing correct inputs stop the task. The broad instruction "stop if any gate refuses" caused needless stops.
- "Do not touch X" protects X's thresholds and rules, not its inputs, unless the prompt explicitly also protects those inputs.
- "Copy the template and change only these values" can leave false instructions. Preserve the parsed structure and make every other line true for the current release.
- A file embedded and byte-compared in packages cannot carry changing labels or status; status lives outside versioned contract directories in `VERSIONS.md`.
- Consumers trust independent expectations: the spec asserts at the declaring commit plus the pinned baseline, never the package's own manifest.
- Consent is scope-explicit and input-bound. Restore starts a new epoch and drops consent, so the prompt must carry the owner's actual message and the step to record fresh consent.
- Agents and chats change often. Make every prompt self-contained: orientation, expected head commit and repository as source of truth.
- Use canonical paths (realpath, no symbolic links); tags and branches never share a name. Use `task/<name>` and delete the task branch after merge.
- Code built around one episode hides assumptions (Studio `REPEATABILITY_AUDIT` A01-A30). A shot plan belongs to one handoff and all readers use one resolver; add a new shot type to every visual-type switch in the same task. Inventory all readers or switches before fixing one.
- When removing release-specific values, preserve dated, labelled historical observations; confirm it is the same fact, not merely the same number.
- Never fill a missing required value with an empty or guessed one; use an already verified identity such as handoff ID plus package SHA-256.
- The advisor verifies agent claims using GitHub commits, diffs and releases before the next prompt. A kit-builder-only token could not read Studio (403).
- The owner is non-technical: one prompt per turn, short Persian explanation and an exact report list. The advisor admits its own prompt mistakes and fixes the rule, never the gate.

## 9. Historical archives (not active project state)
KB_K25_part1.zip + KB_K25_part2.zip + SHA256.txt (full old Kit Builder), KB_K23 parts, EP2_HANDOFF_K25.zip (historical sample only; not used by Studio), and the old Studio EP2_KIT_C3 (pinned Shell 152 environment, legacy goldens, probe work) plus SHELL152. The old Studio is retired; do not resume it.

Active project state never depends on these historical owner-disk archives. Use the private project pre-release assets and verify their hashes.
