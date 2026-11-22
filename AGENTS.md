Step 0: run `python3 -B scripts/bootstrap_sandbox.py` (add `--token-file PATH` if the setup token is absent).

# Agent entry point

Read these sources in order before work:

1. `docs/RULES.md`.
2. Search `TOOLCHAIN/RULES/experience-journal.jsonl` by task keywords (`docs/LESSONS.md` is its index); never read the journal in full. Search `docs/FRICTION_LOG.md` by verbatim errors with `run.py friction`.
3. `docs/ADVISOR_HANDOFF.md`.

**Step 0 pre-attempt checklist:** Before attempting main-agent, Kit Builder or Studio work, read journal entries L330–L333 in `TOOLCHAIN/RULES/experience-journal.jsonl` and friction entries 237–240 in `docs/FRICTION_LOG.md`; apply the relevant offline document, geometry, motion and independent-review remedies within `docs/RULES.md` and S50.

**Reuse ladder — before building anything new (owner decision, 2026-11-19):** 1) Does it need to exist at all? 2) Is it already in the inventory or this repository? 3) Does the standard library or a native platform feature already do it? 4) Is an installed dependency already present that does it? 5) Can it be one line? 6) Only then build the minimum that works. This generalizes the workflow-audit F1 inventory gate to code and tools; building parallel machinery beside an existing mechanism is a defect, not initiative.

**Read recorded experience before designing any method (owner standing rule, 2026-11-20):** Before designing any method or workflow for a stage, read the recorded lessons, decisions and rules for that stage first (`docs/LESSONS.md`, `docs/DECISIONS.md`, `docs/RULES.md`, the stage's toolchain rules, prior episode ledgers). Recorded experience that is never used is worthless. A new method may replace a recorded one only explicitly, with the reason recorded.

**Stage hard rules — one checklist per stage (owner decision, 2026-11-20):** `docs/STAGE_RULES.md` holds the operational hard-rules checklist for every production stage, one line per rule with its source. The episode-state gate enforces the machine-checkable rules at record and verify time and requires the attestation block for the rest; read the stage's checklist before working that stage.

**Episode state record — no side routes (owner decision, 2026-11-19):** every episode carries one hash-bound `episode-state.json` with its packet or project state (record and check it with `scripts/episode_state.py`), with one entry per stage in order — topic, comparison, text_lock, voice, scene_sample, full_render, final_package — each binding its artifact by SHA-256 with date and recorder. Work without the record is off-pipeline: a deliverable with no state record, or a stage whose artifact no longer matches its recorded hash, is invalid, and no owner approval may be presented for off-pipeline work. The hard transitions verify the previous stage before running: Text Lock requires the comparison, voice acquisition requires the Text Lock, the full render requires the scene sample, and the final package requires the full render. Gates check existence and integrity of evidence only, never quality.

## Read before each step

Before any gate, run `PYTHONUSERBASE=/data/journal-python python3 -B scripts/stage_preflight.py --gate <1|2|3|4|5> --project "$PROJECT"` using the real existing project path; omit `--project` only before project creation and rerun with it later. Before a Gate 2 owner review add `--review-ready`; for a ledger packet without a front project, pass `--packet PACKET_DIR` instead of `--project` — review-ready then also verifies the bound competitor comparison record (or a recorded owner waiver) before the narration is presented. Before a comments run add `--confirm-plan "$COMMENT_PLAN_SHA256"`; before release creation add `--release-target "$FULL_COMMIT_SHA"`. A diagnostic pass is not consent or a substitute for gate checks. Read the linked guides and search the relevant lessons before acting at each gate; newly appended lessons are routed by stage, with unknown tags shown at every gate. After an observed mistake or successful fix, record exact error, stage, root cause, applicability, evidence and next action in the friction log and, when durable and supported, use `scripts/append_lesson.py` with its required proof; do not claim untested fixes. Follow standing [DownSub.com](docs/DECISIONS.md#2026-11-15--standing-subtitle-provenance-and-1837-gate-2-preparation) and [Sweet-Spot](docs/DECISIONS.md#2026-11-14--sweet-spot--optimum-workflow-simplification) decisions. After a failed or burned run, the task ledger gets an evidence-based post-mortem before any retry of that step (Working conventions in `docs/RUNBOOK.md`).

| Step | Read |
| --- | --- |
| Gate 1 — Topic & Research | [Audience selection](TOOLCHAIN/RULES/audience-selection.md) · [Research to story](TOOLCHAIN/RULES/research-story.md) · [Project goal](docs/DECISIONS.md#project-goal-standing) · Search [LESSONS](docs/LESSONS.md) for topic-check, research, transcript (L221, L290); L307, L310, L312, L319, L320, L321, L322, L323 |
| Gate 2 — Script & Text Lock (~1,500 words) | [Story craft](TOOLCHAIN/RULES/story_craft.md) · [Channel execution](TOOLCHAIN/RULES/channel-execution.md) · [Red lines](TOOLCHAIN/RULES/reference/shared/RED_LINES_CHECKLIST.md) · [Channel](docs/CHANNEL.md) · [Pre-Text Lock availability](docs/RUNBOOK.md#pre-text-lock-asset-availability) · Search [LESSONS](docs/LESSONS.md) for writing, availability (L206, L291); L310, L312, L318, L320, L321, L324, L325, L326 |
| Gate 3 — Audio, ASR & v3.1 Handoff | [v3.1 gates](docs/RUNBOOK.md#new-project-v31-gates) · [K26](docs/RULES.md) · Search [LESSONS](docs/LESSONS.md) for audio, asr, handoff, restore, consent (L292–L294, L301–L303); L310, L312, L318, L321, L365 |
| Gate 4 — Studio Samples (3×20s) & 1080p Render | [Studio CATALOG — Visual direction](https://github.com/mojeroshd/studio/blob/main/docs/CATALOG.md#L9) · [S23, S25, S50](docs/RULES.md) · Search [LESSONS](docs/LESSONS.md) for studio, staging, document, graphics, visual-review (L295–L300); L304, L305, L306, L308, L309, L310, L311, L312, L313, L314, L315, L316, L317, L318, L321, L364, L365, L366 |
| Gate 5 — Publication Package | [Thumbnail policy](TOOLCHAIN/RULES/thumbnail-policy.md) · [K24](docs/RULES.md) · `scripts/publication_step.py` · L310, L312, L318, L321 |

For repository-specific setup and commands, use its README. Historical guidance, including protected `docs/archive/CHANNEL_CONCEPT_EN.txt`, is scoped in `docs/TOOLCHAIN_HISTORY.md` and is not active rules. Consolidated former root context: `docs/archive/ROOT_HISTORY.md`.
