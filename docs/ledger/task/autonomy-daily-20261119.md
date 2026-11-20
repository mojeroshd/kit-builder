# Task ledger — Recording the full-autonomy daily-production directive (2026-11-19)

Authorization: owner directive in the main Muse on 2026-11-19 (20:38 CST) — produce and publish 1 video per day automatically, with no owner approvals except sensitive cases (deleting a video, the channel, or GitHub repos; blockers unsolvable even after searching), and move pre-publication content QC the agent cannot do itself to free Gemini API multimodal review per episode. This task is the RECORDING of that directive only: no pipeline code changed, no production work started.

## Environment

- Kit root `~/workspace/studio-work/kit-builder`; GitHub auth via `~/workspace/studio-work/gh-env.sh` + `gh auth setup-git` before git operations; `git pull` on main first (main was `b1a14a5`).
- `scripts/bootstrap_sandbox.py` FAILS in this VM (`/data` does not exist) — the known environment quirk recorded in the E4 and record-experiences ledgers; the suite criterion is branch vs main under identical conditions.
- Branch: `task/autonomy-daily-20261119` from kit main `b1a14a5`.
- The pre-existing untracked directory `TimeLedger_CHANNEL/` is not part of this task and appears in no commit.

## What was recorded

- `docs/DECISIONS.md`, new entry "2026-11-19 — Full autonomy: one video per day, produced and published without per-stage owner approvals", with the owner's exact text and translation. Scope recorded:
  1. Daily autonomous production + scheduled publication under the established model (private upload, `publishAt` next free daily slot, 16:00 America/New_York, 1 video/day); the E4 episode-scoped delegation is generalized to every episode.
  2. Per-stage owner approvals retired; the stage gates remain as internal quality checks the agent must still pass and record in the episode-state record.
  3. Owner approval remains required ONLY for: deleting a video, deleting the channel, deleting GitHub repositories, and blockers unsolvable after genuine search (L349).
  4. Pre-publication QC the agent cannot do itself (watching/listening to renders) moves to Gemini API multimodal review per episode (research, narration, audio, image/video); the owner offers free API access (a key is already on file in the protected directory).

## Follow-up (same day): Gemini QC adoption verdict recorded

The research landed while this branch was still open, so the verdict was recorded in the same DECISIONS entry (its QC bullet) rather than a later entry:

- **ADOPTED design:** Files API upload (the YouTube-URL route is public-only, unusable pre-publication); per episode 4–5 batched requests — one video pass (static 1 FPS, high media resolution for text-heavy checks), one audio pass (verbatim transcript diffed against the locked script), one batched stills/thumbnail pass, and text checks against the episode's provided sources only (free Search grounding is NOT available on the successor models — not depended on).
- **Models/quotas:** routine passes on gemini-3.5-flash-lite (reported free quota ~500 requests/day); gemini-3.8-flash reserved for a few consolidated passes (reported ~20 requests/day); requests/day, not tokens, is the binding limit. Same AI Studio API key as the Gemini TTS already in the pipeline.
- **Known limits recorded:** no published defect-detection accuracy benchmark; small/clipped text needs the high-res pass plus full-res stills; audio cannot reliably catch mispronunciations that transcribe as the correct word; silence/music-level checks stay local (ffmpeg); duplicate-image detection stays mechanical (existing no-repeat audit).
- **Validation gate:** the QC must first prove itself on Episode 3's five known owner-caught defects before it is trusted as the sole pre-publication check.
  5. Standing technical exception: the weekly OAuth consent (Testing-mode refresh token) still needs one owner consent + code per upload week — a technical necessity, not an approval gate.

## Conflicts flagged in the DECISIONS entry (not reconciled)

Per the task instruction, conflicting rule text was flagged, not rewritten:

- Kit `docs/RULES.md` **C16** — five owner gates defined as owner approvals.
- Kit `docs/RULES.md` **C06** — stop conditions tied to the C16 gates.
- Kit `docs/RULES.md` **C17** exception and **S29** — full private render only with the owner's explicit permission; full-video acceptance a separate owner decision at gate 4.
- DECISIONS "Scheduled publication replaces the draft-only model" (2026-11-19) — "the owner's acceptance still precedes every upload", superseded in effect; the scheduling model stands.
- Studio repo `lean-render/README.md` (scoped render approval; owner's acceptance of samples before any full-length render; "Do not add gates or infer approval") and Studio `AGENTS.md` ("Keep S50 and scoped approvals intact") — Studio-side wording flagged for the same reconciliation pass; not touched by this task.
- Mechanical boundary noted (limit, not a conflict): v3.1 witness receipts validate exact standalone owner tokens; the directive is free text and is not such a token, and no owner reply may be fabricated (E3/E4 precedent). Token-reserved stages remain a stop-and-record boundary until the pipeline is deliberately changed.

## Tests (branch vs main, identical conditions)

- `python3 -B TOOLCHAIN/tests/test_rules_docs.py` — branch: 12 tests, 1 failure. Main (`b1a14a5`): 12 tests, 1 failure — the identical test, `test_tracked_markdown_has_no_obsolete_labels`, caused only by unclassified `test-deps/*.dist-info` files in this VM (the known environment artifact, L347). Zero new failures.
- `python3 -B TOOLCHAIN/run.py test` (unified suite) — branch: ran 769, failures 2, errors 62, suites 38 / 28 passed, handoff comparison PASS (SHA-256 `80a6a24d…`). Main (`b1a14a5`): ran 769, failures 2, errors 62, suites 38 / 28 passed, handoff comparison PASS with the identical SHA-256. Identical results — zero new failures; the pre-existing failures/errors are environmental (missing optional packages in this VM) and unchanged by this docs-only change.
- `git diff --check` clean. Commits on this branch: `423ea95` (directive + ledger) and `b3e7f13` (Gemini QC adoption verdict).
