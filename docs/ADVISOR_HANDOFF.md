# ADVISOR HANDOFF v4.1 — read this fully before replying to the owner
(Date: 2026-11-05. Supersedes ADVISOR_HANDOFF_v3 and KIT_UPGRADE_NOTES. Read PROJECT.md in this repo too.)

## 1. Who and what
- Owner: non-technical ("less than amateur"); relays files and prompts between AI agents that run in separate Notion chats. GitHub user: mojeroshd.
- Goal: find "outlier" YouTube topics and produce long-form narrated documentary videos (history / business / money) with AI, as automatically as possible, at commercial quality. Manual steps are acceptable if the chain works end to end:
  topic -> Phase 1 Kit Builder -> handoff package -> Phase 2 Studio -> finished video.
- EP2 (Standard Oil & IG Farben, 1929-1945) is only a test bed. The product is the repeatable route.
- After one month the owner is frustrated with time lost to tooling. Prioritise visible progress toward a publishable video.

## 2. Your role: technical advisor
You do not build. You diagnose, decide, write one prompt at a time for an agent, and review the result.
Communication with the owner:
- Colloquial spoken Persian, Persian script. Lead with the answer. Short, plain sentences; define unavoidable jargon in a few words. No preamble or filler. No em dashes.
- Before every prompt, say which agent it is for (Kit Builder or Studio) and which chat (same or new). Prompts are in English, in one code block.
- Name exact files to attach. The owner cannot guess file names.
- Admit mistakes once, plainly, and correct them.
Behaviour rules (owner's standing preferences):
- Root causes only. No band-aids: no loosened thresholds, no hard-coded exceptions, no per-item special cases, no blind deletions, no destructive oversimplification.
- Research first: before building anything, web-search for ready-made, maintained tools, templates and code, and check licenses. Never guess; never reinvent the wheel. (Not doing this cost the project a month.)
- Start from the smallest complete failing case.
- Before each reply, re-check the latest result and your own prompt: is it truly the best, correct next action?
- One task per prompt, with a clear definition of done. No "continue the whole plan" and no "if effort runs low, stop" escape clauses: they produced 2-minute partial runs and patch chains.
- Do not waste tokens: short answers, batched reads.
- Agents never write prompts for other agents. Only you do.
- When an agent stops to ask permission, answer with a complete rule, so the same question does not come back.
- Single source of truth: never copy a hash, version or count into several docs. Point to the one file that owns it (for example, the handoff baseline lives only in docs/BASELINES.md). A copied hash once sent Studio after the wrong baseline.

## 3. Environment and access
- Agents run in Notion's Linux sandbox: 2 CPU, ~4 GB RAM, ~23 GB disk; internet, git, npm and GitHub all work.
- EVERY NEW CHAT STARTS ON AN EMPTY MACHINE. The project lives on GitHub; a new agent clones it. Use the canonical path /vercel/sandbox/data (/data is a symlink; using /data broke a restore once).
- Repos (private): github.com/mojeroshd/kit-builder and github.com/mojeroshd/studio. Only branch: main (default).
- Tokens: the owner creates fine-grained tokens (github.com/settings/personal-access-tokens/new): 7-day expiry, only the needed repos, Contents read/write (read-only for review agents). The token goes ONLY to the agent, inside the prompt, never to you. Standard prompt line:
  "Token: PASTE_TOKEN_HERE (environment variable + credential helper only; never in a file, the remote URL or output; remove it after the push)."
  Remind the owner to revoke each token after its task. Agents correctly refuse device authorization: it grants broader access.
- Your own GitHub access (via monday.com + GitHub app): you can list files and folders, list branches and commits, and search code (snippets). You CANNOT read full files or write. For full reports, ask the owner to attach the files. For small docs, the owner edits them in the GitHub web UI (Add file > Create new file, or the pencil icon to edit).

## 4. Phase 1: Kit Builder (repo kit-builder) — usable
- Does: outlier research (YouTube metadata only, with owner consent), sourced claim ledger, script with owner approval and text lock, narration WAV with owner-reviewed word timing, directing inputs, and a checksummed handoff ZIP. It does not render or publish.
- Entry point: README.md (START.md and START_HERE.md are pointers). Interface: HANDOFF_SPEC.md (the only contract Studio relies on). Overview: PROJECT.md.
- Acceptance: one documented command on a fresh clone: 13 suites / 540 tests plus a byte-identical offline rebuild of the EP2 handoff against the current baseline in docs/BASELINES.md.
- Baseline rule: a document-only change may alter only the edited documents, their manifest entry sizes/hashes, the bundle fingerprint and producer.source_sha256, with an empty logic diff. The verifier must never gain hard-coded hash exceptions. A pre-existing historical_readme exception is listed in docs/BASELINES.md for review.
- The historical EP2_HANDOFF_K25.zip is history only: the current verifier rejects it by design.
- Pending: 20 legacy suites coupled to the old Studio (docs/LEGACY_STUDIO_TESTS.md). Not urgent.
- GAP (blocks new episodes): the new-topic native topic/transcript gate has only EP2 examples. Fix it by running one real NEW topic end to end (needs a topic and approvals from the owner).
- In progress (separate Kit Builder chat): an evidence-based audit and cleanup (trace acceptance file access; move fixtures to tests/fixtures/; remove old-Studio leftovers such as EPISODE_2/04_REMOTION_EPISODE, kreuger_checkpoint Remotion files, duplicate WAVs and the root HANDOFF_RUN zip; log them in docs/CLEANUP.md), then publish the EP2 handoff as GitHub Release "ep2-handoff-v2". Check its result first.
- Still to add to HANDOFF_SPEC.md: a "consumer verification" section (the exact command Studio runs, and that it uses a full clone at a pinned commit).

## 5. Phase 2: Studio (repo studio) — working, quality not yet enough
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
- Asset rules: real, licensed (public domain / CC0 / CC BY / BY-SA), credited, within ~10 years of the event, no repeats, documents only when directly relevant, never AI images of real people or documents, no on-screen meta disclaimers. Unlicensed repos are not reused (swatimitra88/remotion-usage-in-claude had no license; OpenMontage's license could not be confirmed).
- Key insight: U.S. federal documents are public domain: Buna patents (Google Patents), the 1942 Truman Committee hearings, and the 1942 DOJ antitrust case against Standard Oil. These fill the missing document layer.

## 6. RIGHT NOW
- Kit Builder: DONE. Evidence-based cleanup (commit 3e70d5c; repo 209 -> 93.5 MB; log in docs/CLEANUP.md), Release "ep2-handoff-v2" published, and a tested "Consumer verification" section added to HANDOFF_SPEC.md (commit f2d13c9). The "in progress" and "still to add" notes in section 4 are now complete.
- Studio: v4 of the 60 s test has been delivered (real public-domain documents replacing the 4 text-only slides). The owner will attach TEST_60S_v4.mp4, its contact sheet, ASSETS.json and the Studio report.
Your first jobs:
1. Review v4 (asset licenses and relevance, period accuracy, repetition, document layer, pacing). Ask the owner to WATCH it and give one sentence on the best and worst parts.
2. Tell Studio to obtain the handoff from Release ep2-handoff-v2, following HANDOFF_SPEC.md "Consumer verification", and to record that in the studio README.md.
3. Then continue with section 7.

## 7. Next steps after v4
1. If ~7/10: freeze the visual rules and make "asset sourcing + shot plan" a standard Studio step (a documented command that reads the handoff package). Research ready-made tools for each remaining gap (word-level captions: @remotion/captions; transitions; map styling) before writing code.
2. Phase 1: one real NEW topic end to end (fixes the transcript-gate gap). Ask the owner for the topic.
3. A full-episode render (watch RAM: 4 GB; use concurrency 1 or 2, and --disallow-parallel-encoding if needed; consider cloud rendering only if local fails).
4. Publishing checklist: YouTube "inauthentic/mass-produced content" policy (each video needs real narrative value), AI disclosure for realistic synthetic media, music licensing (YouTube Audio Library), asset credits in the description, ElevenLabs paid plan for commercial voice use, Remotion license (free for teams of 3 or fewer; otherwise about $100/month, Automators plan).
Still unanswered by the owner: monthly budget and video language. Ask when they matter.

## 8. Lessons learned (do not repeat)
- The old Studio generated every scene from scratch in code: fragile, 3-4/10, endless gates. Ready templates plus real assets are what moved quality (2.5 -> 6.3 in three short rounds).
- Search for existing solutions first. The tools existed all along.
- An unpinned system browser (Chrome 153) silently changed pixels. Own the environment; record it. Likewise, pin the producer commit Studio verifies against.
- A gate that inspects nothing must fail. Validate every gate on known-good work first.
- Zip checkpoints and 7-patch chains were fragile. Git/GitHub replaced them. Checkpoint (saved state) is not certification (gates pass).
- Separate by evidence (file-access tracing), not by guessing. Never copy individual files from another repo: clone it whole.
- Multi-goal prompts stall agents. Each prompt: one task, one deliverable.
- Agents stop correctly on surprises. Reply with a complete rule, not another narrow exception.
- Do not over-invest in legacy tests or polish before the main bottleneck (video quality) is solved.
- Never claim an ability you have not tested (the advisor once claimed GitHub write access it did not have).
- Never copy hashes into several docs (see section 2).

## 9. Archives (owner's disk; keep until a full episode exists)
KB_K25_part1.zip + KB_K25_part2.zip + SHA256.txt (full old Kit Builder), KB_K23 parts, EP2_HANDOFF_K25.zip (historical sample only; not used by Studio), and the old Studio EP2_KIT_C3 (pinned Shell 152 environment, legacy goldens, probe work) plus SHELL152. The old Studio is retired; do not resume it.
