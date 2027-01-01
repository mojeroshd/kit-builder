# HANDOFF.md — Cold-Start Guide for Any New Agent

Read this file first if you are starting fresh on **Time And Ledger** (`mojeroshd/kit-builder`) with zero prior history. Everything needed to continue production safely lives in this repository (except private logins/keys, which the owner keeps off-repo).

## 1. First 60 Seconds (Find Where We Left Off)
1. Check `docs/series-catalogue.json`, `docs/ledger/closed/`, and active remote branches (`git branch -r`) to identify the last closed episode, any in-progress episode branch, and the next queued episode.
2. Read `AGENTS.md` for repo-specific commands and rules, and load the 5 production skills in `docs/skills/` as needed:
   - `docs/skills/scene-director/SKILL.md` — Whole-film direction pass
   - `docs/skills/channel-taste/SKILL.md` — Owner's settled visual checklist
   - `docs/skills/cold-review/SKILL.md` — Final-film cold review protocol
   - `docs/skills/verification-before-completion/SKILL.md` — Evidence-before-claims iron law
   - `docs/skills/external_agent_prompts/SKILL.md` — Read-only boundaries when prompting external AIs
3. If you need YouTube Studio, Google Flow, or external AI accounts, ask the owner privately. **Never commit credentials, API keys, OAuth tokens, account emails, or personal names to this repository.**

## 2. Owner Communication & Shortcuts
- **Language & tone:** Plain, short, direct colloquial Persian. Avoid technical jargon, file paths, or code terms unless asked. No flattery, no process narration — report results or real blockers only.
- **Shortcuts:**
  - `!` — Explain simply in colloquial Persian with 1 example from the current topic (no daily-life analogies).
  - `؟` — Reply in 3 short lines only: (1) Goal, (2) Real work actively running right now (never invent activity), (3) Next step.
- **Zero fabrication:** Never claim a task is running, sent, fixed, or passing without fresh verification evidence.

## 3. Hard Operational Guardrails
- **One episode at a time:** Work strictly linearly on ONE active episode until approved, scheduled, and closed. Do not juggle multiple episodes in parallel inside one agent.
- **Tool freeze & no bureaucracy:** Do not modify `TOOLCHAIN/` code, invent governance/meta-rules, create new skills, or run red-team/audit loops during episode production. Only fix recurring (3+) root causes in explicitly owner-approved windows between episodes.
- **Render cap (`max-r2`) & full review before asking:** Maximum 2 renders per episode: 540p Pass 1 → one fix commit → 1080p Pass 2, each pass invoking the Gemini skill `youtube-documentary-qa` (`docs/skills/cold-review/SKILL.md`). There is never an automatic Render #3: any fixable P0 still present after Pass 2 is escalated to the owner with its exact timestamps (verified on the actual final video file) and proposed fix, with no re-render; a 3rd render starts only on the owner's explicit order. Always run the full independent review (§4, stated once there) before escalating.
- **Sweep-the-Class rule (no band-aid fixes):** Whenever review catches 2+ instances of the same defect class (e.g., unchecked images, meaningless filler shots, missing units, wrong zooms, narration seams), do NOT patch only the flagged timestamps — audit and fix **every item of that same class across the entire current episode** before re-rendering — inside the one post-Pass-1 fix commit, for the defects that commit takes on. (Applies strictly to current episode content/assets, never as an excuse to rewrite toolchain code or reopen closed episodes.)
- **Push after every stage (Anti-loss rule):** Commit and push episode work to its episode branch on GitHub after every major milestone (text lock, image pool, shotlist/scene, render) so no progress is lost if an agent session or account stops unexpectedly.
- **Topic Proof Card only when the queue is empty:** a queued topic in `docs/series-catalogue.json` proceeds without it. Only when the queue is empty, before starting research/scripting on a new episode, send the owner a 10-line Topic Proof Card (3 real competitor videos with views/subs/links from the repo's outlier tools, real viewer comments showing the gap, proposed story-first title + thumbnail text, 10-second hook, and honest risk/alternative) and wait for the owner's quick go/no-go.
- **Public repo policy:** This repository is intentionally public (owner-accepted). Never privatize it or report public episode artifacts as a defect. Secrets, credentials, and personal emails remain strictly forbidden.

## 4. Settled Production & Quality Standards
- **Visual meaning & variety (no filler, no blind scraping):** Use real period photos and primary documents (licences bound to original source pages; Arkivism is discovery only). **Visually inspect every selected image before shotlisting** — never pick images blindly by filename/keyword. **No meaningless decorative wallpaper** (e.g., blank ceilings, empty walls, generic architecture): every shot must directly illustrate the exact concept the narrator is speaking about (when no literal photo fits an abstract point, use a clean comparison/diagram/document instead). Do not repeat images across a video.
- **Framing, numbers & motion:** Zoom documents onto the readable key passage (never signatures or empty margins). Vary camera moves (zoom-in, zoom-out, pans) so the film is not monotonous. Every on-screen number card and table must show explicit units (`$`, `oz`, `%`, etc.) and column headers.
- **Packaging (Story-first titles & thumbnails):** Avoid dry textbook titles ("Explained", "What Was..."). Lead with recognizable names, human stakes, conflict, or a sharp curiosity gap before first publication: a recognizable anchor/name in the first ~40 characters plus a twist, at most 55 characters (60 before Episode 38) with a specific number or contrast; thumbnail text at most 3 words, focal subject at least 40% of the frame that add to the title (operational checklist: `docs/STAGE_RULES.md` P4).
- **Narration & sound:** `gemini-3.8-flash-tts`, voice `Charon`, style `"Investigative, conversational"`, two-part split masked with a short (~2.5 s) music bridge over the chapter card plus loudness/EQ matching. Continuous rotation music at `REL -13.83 dB ±1.0`, master `-14.5 LUFS`. One locked voice session and one VO chain; bed in 3-4 acts; only subtle motivated UI/scene SFX — no cut/transition sounds, horn banned forever (RULES S27).
- **Independent review (Maker != Judge) — the one statement of the review rule:** Run the single-reviewer cold review with Gemini web (`Neon`, `Thinking level: High`) — the only reviewer (owner ruling 2026-12-29; the 4-account panel is retired) — pre-render on the stills pack and post-render on the final rendered film (route in `docs/skills/cold-review/SKILL.md`), and verify every finding at its timestamp on the actual file (frame-check the picture, listen to/measure the audio) before fixing or reporting.
- **Release gates:** Only the 6 core release gates block release (claim/source correctness, image licence, framing/readability, word-sync, film integrity, owner viewing). Everything else is advisory.

## 5. Delivery & Episode Closure
1. Upload the finished film as **YouTube Private** first, on the **Time And Ledger** brand channel, and send the private link to the owner inside a code block (never deliver full films via GitHub; never publish or schedule directly to Public).
2. Wait for the owner's explicit approval of that exact film; nothing goes public or is scheduled without it. Once approved: schedule at `16:00 America/New_York`, attach verified captions, chapters, tags, and 1 thumbnail (built in Google Flow `Nano Banana 2.1`, 16:9, x4, crisp 1280x720 text), verify all metadata by read-back.
3. Close the episode: record compact hash summary in `docs/ledger/closed/`, tag archive, prune heavy episode packets from branch tips, tidy branches, and move to the next episode in `docs/series-catalogue.json` (or pause if the owner has paused the queue).
