# ADVISOR HANDOFF v4 — read this fully before replying to the owner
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

## 3. Environment and access
- Agents run in Notion's Linux sandbox: 2 CPU, ~4 GB RAM, ~23 GB disk; internet, git, npm and GitHub all work.
- EVERY NEW CHAT STARTS ON AN EMPTY MACHINE. The project lives on GitHub; a new agent clones it. Use the canonical path /vercel/sandbox/data (/data is a symlink; using /data broke a restore once).
- Repos (private): github.com/mojeroshd/kit-builder and github.com/mojeroshd/studio. The default branch is main. A stale branch, wip-isolation, still exists in kit-builder: ignore it, and delete it when convenient.
- Tokens: the owner creates fine-grained tokens (github.com/settings/personal-access-tokens/new): 7-day expiry, only the needed repos, Contents read/write (read-only for review agents). The token goes ONLY to the agent, inside the prompt, never to you. Standard prompt line:
  "Token: PASTE_TOKEN_HERE (environment variable + credential helper only; never in a file, the remote URL or output; remove it after the push)."
  Remind the owner to revoke the token after each task. Agents correctly refuse device authorization: it grants broader access.
- Your own GitHub access (via monday.com + GitHub app): you can list files and folders, list branches and commits, and search code (snippets). You CANNOT read full files or write. For full reports, ask the owner to attach the files. For small docs, the owner creates them in the GitHub web UI (Add file > Create new file).

## 4. Phase 1: Kit Builder (repo kit-builder) — usable
- Does: outlier research (YouTube metadata only, with owner consent), sourced claim ledger, script with owner approval and text lock, narration WAV with owner-reviewed word timing, directing inputs, and a checksummed handoff ZIP. It does not render or publish.
- Entry point: README.md (START.md and START_HERE.md are pointers). Interface: HANDOFF_SPEC.md (the only contract Studio relies on). Overview: PROJECT.md.
- Acceptance: one documented command on a fresh clone: 13 suites / 540 tests plus a byte-identical offline rebuild of the EP2 handoff against the current baseline (ZIP SHA-256 9bc3c18d7aae9f77342a7f52fce4401f1e580845565ea3397a253bf3644cc9f0; history in docs/BASELINES.md).
- Baseline rule: a document-only change may alter only the edited documents, their manifest entry sizes/hashes, the bundle fingerprint and producer.source_sha256, with an empty logic diff. The verifier must never gain hard-coded hash exceptions. A pre-existing historical_readme exception is listed for review.
- Pending: 20 legacy suites coupled to the old Studio (docs/LEGACY_STUDIO_TESTS.md). Not urgent.
- GAP (blocks new episodes): the new-topic native topic/transcript gate has only EP2 examples. Fix it by running one real NEW topic end to end (needs a topic and approvals from the owner).
- Last commits on main: cfe9208 (contract clarification), 188e8d7 (PROJECT.md).

## 5. Phase 2: Studio (repo studio) — working, quality not yet enough
- New Studio built on the ViraLaunch video library (MIT, github.com/Miken2001/viralaunch-video-library) with Remotion. Files: SHOTS.json (shot plan), assets/ + ASSETS.json (source URL, author, license, credit, date), licenses/. The EP2 handoff ZIP is NOT in git: attach EP2_HANDOFF_K25.zip to every new Studio chat.
- Test stretch: EP2 frames 2455-4255 at 30 fps (60 s), rendered at 960x540, concurrency 1, ~2.5-4 min per render.
- History of the 60 s test:
  v1: 3 static cards, no images: 2.5/10.
  v2: 12 shots, 10 licensed archival images, map, highlighted document: 5.5/10.
  v3 (commit fb09bfa): period-accurate, no repeats, 4 rembg cut-outs (2.5D), grain, animated 80/20: 6.3/10. Problem: 4 text-only slides (shots 1, 6, 7, 8) because suitable images ran out.
- Asset rules: real, licensed (public domain / CC0 / CC BY / BY-SA), credited, within ~10 years of the event, no repeats, documents only when directly relevant, never AI images of real people or documents, no on-screen meta disclaimers. Unlicensed repos are not reused (swatimitra88/remotion-usage-in-claude had no license; OpenMontage's license could not be confirmed).
- Key insight: U.S. federal documents are public domain: Buna patents (Google Patents), the 1942 Truman Committee hearings, and the 1942 DOJ antitrust case against Standard Oil. These fill the missing document layer.

## 6. RIGHT NOW
The previous Studio chat hit its token limit. The owner is starting a NEW Studio chat with a prompt that: reads PROJECT.md and HANDOFF_SPEC.md, clones studio, renders one still as a setup check, then builds v4 (replace shots 1, 6, 7, 8 with those real public-domain documents shown as 2.5D documents with phrase highlights; numbers placed on documents), renders, commits, adds a README pointer to PROJECT.md, and delivers TEST_60S_v4.mp4, a contact sheet and ASSETS.json.
Your first job: review the v4 result. Ask the owner to WATCH the video (contact sheets cannot show motion) and give one sentence on the best and worst parts.

## 7. Next steps after v4
1. If ~7/10: freeze the visual rules and make "asset sourcing + shot plan" a standard Studio step (a documented command reading the handoff package). Research ready-made tools for each remaining gap (word-level captions: @remotion/captions; transitions; map styling) before writing code.
2. Phase 1: one real NEW topic end to end (fixes the transcript-gate gap). Ask the owner for the topic.
3. A full-episode render (watch RAM: 4 GB; use concurrency 1 or 2, and --disallow-parallel-encoding if needed; consider cloud rendering only if local fails).
4. Publishing checklist: YouTube "inauthentic/mass-produced content" policy (each video needs real narrative value), AI disclosure for realistic synthetic media, music licensing (YouTube Audio Library), asset credits in the description, ElevenLabs paid plan for commercial voice use, Remotion license (free for teams of 3 or fewer; otherwise about $100/month, Automators plan).
Still unanswered by the owner: monthly budget and video language. Ask when they matter.

## 8. Lessons learned (do not repeat)
- The old Studio generated every scene from scratch in code: fragile, 3-4/10, endless gates. Ready templates plus real assets are what moved quality (2.5 -> 6.3 in three short rounds).
- Search for existing solutions first. The tools existed all along.
- An unpinned system browser (Chrome 153) silently changed pixels. Own the environment; record it.
- A gate that inspects nothing must fail. Validate every gate on known-good work first.
- Zip checkpoints and 7-patch chains were fragile. Git/GitHub replaced them. Checkpoint (saved state) is not certification (gates pass).
- Separate by evidence (file-access tracing), not by guessing.
- Multi-goal prompts stall agents. Each prompt: one task, one deliverable.
- Agents stop correctly on surprises. Reply with a complete rule, not another narrow exception.
- Do not over-invest in legacy tests or polish before the main bottleneck (video quality) is solved.
- Never claim an ability you have not tested (the advisor once claimed GitHub write access it did not have).

## 9. Archives (owner's disk; keep until a full episode exists)
KB_K25_part1.zip + KB_K25_part2.zip + SHA256.txt (full old Kit Builder), KB_K23 parts, EP2_HANDOFF_K25.zip (needed for Studio tests), and the old Studio EP2_KIT_C3 (pinned Shell 152 environment, legacy goldens, probe work) plus SHELL152. The old Studio is retired; do not resume it.
