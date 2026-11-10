> Historical record: consolidated former root context, not current rules or reusable consent.

# Consolidated former root context

The following original texts are preserved verbatim for context. Their original links reflect their former root location; use the [archive index](README.md) for current destinations.

---

## Original STATUS.md

# Status

Current status and decisions: [`docs/ADVISOR_HANDOFF.md`](docs/ADVISOR_HANDOFF.md). Roadmap and ordered work: [`PROJECT.md`](PROJECT.md). Active rules: [`docs/RULES.md`](docs/RULES.md).

---

## Original CURRENT_STATE.md

> Superseded by docs/ADVISOR_HANDOFF.md for current status and docs/RULES.md for active rules; the observations below are historical.

# K25 addendum — 2026-11-04

- The current toolchain comes from the GitHub clone route in README.md. For a project checkpoint use `front restore --help`; it refuses symlinked destination ancestors and requires fresh consent afterward.

- Pre-package active suite: 1,225 tests, 0 failures/errors/skips (62 new tests). Full result: K25_ACTIVE_TESTS.json. Clean-restore results are reported separately at delivery.

- New preferred Studio package: `EP2_HANDOFF_K25.zip`; SHA-256 `6d5eaecc9a5d4065d222d8ad2f6347e45f8da66e48a583b8c242620db22bf2f2`. The original handoff remains untouched.
- Additive directing-inputs@1: 81 shots, 23 topic boards (all 3-5 sentences), 163 exact labels, 22 canonical entities and 2 MISSING needs (civilian public, decision junction).
- All shots carry the existing non-none visual_intent. Every label has a validated global word-entry range; all 12 matched:false entries are excluded.
- B1_C5 uses the owner's three explicitly named labels and produces the sole directing warning. Pending catalog plates remain not owner-cleared.
- Historical K25 exports used a catalog-bound sidecar. That implementation conflicts with the later visual-intent-only rule in AGENTS.md; it is not an instruction to prepare or reuse an asset list. The contract question is recorded in docs/FRICTION_LOG.md.
- One pre-existing unverified-claim source gap remains visible in the bundle; no new factual, artwork, render or publication acceptance is asserted.
- Current task authority is recorded in tests/fixtures/ep2/K25_OWNER_REQUEST.txt; runtime consent is not transferable in a checkpoint. Historical state below is retained verbatim.

---

# Current state — 2026-11-03 UTC

- Episode 2 Phase 1 is complete: sourced ledger and research pack bound; owner-approved draft Text Locked; owner audio accepted; owner confirmed 15 listening checks; doctor READY_FOR_HANDOFF at export.
- The included v2 HANDOFF ZIP has 81 sentence-level shots and one documented source gap for an unverified claim, which remains out of narration. Handoff SHA-256: `ed7931991cc5d1f13c5e6e41bcde43946daa8f6a6b47daac8aa9f0586c9a151c`. Studio v1-only compatibility is not established.
- Alignment independently calculated 98.94% word coverage with warnings; timing is owner-reviewed, not a guarantee of exact word alignment. The locked text and narration master remain unchanged. No video render or publication is approved.
- Active front toolchain includes K-U1 gate changes, status alias, sentence spans matching shots, 30-second timed span maximum, and v2 handoff. Fresh consent is required after restore; past review evidence is historical and does not authorize new API calls.
- Install dependencies with the README.md setup and acceptance command. No credential is included; example files contain placeholders.
- Obtain the current toolchain by GitHub clone as described in README.md. Verify project checkpoint hashes; SHA-256 checks corruption, not authenticity.

## Historical K-U3 limitations (still relevant)

# Current state — 2026-11-02 UTC

- K-U3 cleanup was partial; the owner accepted its backup as the base. Episode 2 was later completed as the owner-selected EDITORIAL_TEST; demand is not established and the video-title claims remain unverified.
- **Research policy requested:** ≥10,000 target views and ≥1,000 median views, plus five period queries, and YouTube API metadata only. A new native YAML template includes the target-view floor and queries. The old K-U2 scorer reads neither floor nor the new query list; the native scorer has no configured median floor. Do not claim the two floors are active. New behavior tests expose these gaps. No YouTube API calls in K-U3.
- **Cleanup is partial:** 56 legacy-only test files and `VERIFY_PACKAGE.py` were moved into uniquely named `ARCHIVE/` folders; 12 mixed active/legacy test files and one shared fixture test file remain. Render/scene/publish code stays in `TOOLCHAIN/` because the existing build and active handoff parser depend on production files and integrity manifests. It remains legacy and is not a supported render path. `VERIFY_M2_CHECKPOINT.py` remains at the root.
- **Base version:** K-U2 completed checkpoint SHA-256 `c5944e4fd71bd4820c8cb88f0fceb0ff6abb0f24871494a9ba2f15c7810219ee`. It remains the authoritative full fallback. K-U3 is a partial development checkpoint, not a certified final upgrade. Check the separately delivered ZIP hash; an archive cannot contain its own final hash.
- **Known K-U2 incident:** public extraction of a YouTube watch page returned transcript text despite the no-captions instruction. No captions API was called; see `K_U2_REPORT.md`. The new discovery policy prohibits watch pages.
- **Studio boundary:** frozen handoff v1 remains unchanged. The Kreuger project and frozen M1 handoff must remain byte-identical; quantity suggestions remain unapproved. Legacy render is not covered by active front-half certification.
- Do not use the proposed research floor as an automatic gate or claim all legacy code has moved.

---

## Original APPROVALS.md

> Historical record: these decisions are evidence, not current or reusable consent.

# Owner decisions on record

Index only, one line per decision that exists in a file. A line here is not a reusable grant: consent is per action, needs a current message, and expires (`TOOLCHAIN/RULES/current-consent.md`). "Undated in record" means the source file carries no date; none was invented.

- 2026-11-02 — Episode 2 topic is Standard Oil and IG Farben (demand MEDIUM, not established) — topic selection only, not research/API consent or factual approval — `DECISION_LOG.md`
- Undated in record — research brief approved with the "do NOT claim" list kept — `RESEARCH_BRIEF.md` only, not script, Text Lock, audio, production or publication — `git show cfe9208:EPISODE_2/research/owner/brief_approval.json`
- Undated in record — Episode 2 runs as an owner-chosen EDITORIAL_TEST — editorial-test route only, no source, transcript, quota, production or publication gate waived — `tests/fixtures/ep2/research/owner/editorial_exception.json`
- Undated in record (message: "approve") — R2a review packet approved as a whole, 7 editorial checks PASS — that packet's scope — `git show cfe9208:EPISODE_2/research/owner/OWNER_MESSAGE_EP2_R2a.txt`, `git show cfe9208:EPISODE_2/research/owner/actual-owner-answer-EP2_R2a.json`
- 2026-11-03 — owner-approved R2a draft locked (TEXT_LOCKED) — locked script and spoken text, unchanged since — `tests/fixtures/ep2/FRONT/draft-EP2_R2a/script.text-lock.json`, `CURRENT_STATE.md`
- 2026-11-03T00:36Z — full-listen attestation confirmed for the narration master — that master audio and timing JSON hashes only — `git show cfe9208:EPISODE_2/OWNER_AUDIO_81/timing_report.json`
- 2026-11-03 — 15 listening checkpoints confirmed by the owner — those checkpoints — `CURRENT_STATE.md`
- 2026-11-03 — no video render or publication approval exists — render and publication — `CURRENT_STATE.md`
- Undated in record (v22 policy) — mandatory digital signatures removed for new channel projects — new projects only, legacy records keep their original verifier — `TOOLCHAIN/RULES/current-consent.md`
- 2026-11-04 — Add directing_inputs.json without changing the v2 shot schema; generate EP2 with the specified plate/label references (B1_C5 explicitly names three labels), test, package K25 and clean-restore — this task only; no narration, audio, legacy, artwork-clearance, render or publication approval — `tests/fixtures/ep2/K25_OWNER_REQUEST.txt`

Cleanup relocation: retained evidence lives in `tests/fixtures/`; removed paths above are explicitly addressed through Git history, not new approval.

---

## Original KB_PLAYBOOK.md

# Kit Builder playbook

Active rules: [`docs/RULES.md`](docs/RULES.md). Setup and operational commands: [`README.md`](README.md). Current status: [`docs/ADVISOR_HANDOFF.md`](docs/ADVISOR_HANDOFF.md). Lessons: `TOOLCHAIN/RULES/experience-journal.jsonl`.

---

## Original START.md

See [AGENTS.md](AGENTS.md).

---

## Original START_HERE.md

See [AGENTS.md](AGENTS.md).

---

## Original START_HERE_FA.md

راهنمای شروع عامل: [AGENTS.md](AGENTS.md).
