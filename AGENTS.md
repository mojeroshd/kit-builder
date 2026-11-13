Step 0: run `python3 -B scripts/bootstrap_sandbox.py` (add `--token-file PATH` if the setup token is absent).

# Agent entry point

Read these sources in order before work:

1. `docs/RULES.md`.
2. Search `TOOLCHAIN/RULES/experience-journal.jsonl` by task keywords (`docs/LESSONS.md` is its index); never read the journal in full. Search `docs/FRICTION_LOG.md` by verbatim errors with `run.py friction`.
3. `docs/ADVISOR_HANDOFF.md`.

## Read before each step

Read the linked guides and search the relevant lessons before acting at each gate.

| Step | Read |
| --- | --- |
| Gate 1 — Topic & Research | [Audience selection](TOOLCHAIN/RULES/audience-selection.md) · [Research to story](TOOLCHAIN/RULES/research-story.md) · [Project goal](docs/DECISIONS.md#project-goal-standing) · Search [LESSONS](docs/LESSONS.md) for topic-check, research, transcript (L221, L290) |
| Gate 2 — Script & Text Lock (~1,500 words) | [Story craft](TOOLCHAIN/RULES/story_craft.md) · [Channel execution](TOOLCHAIN/RULES/channel-execution.md) · [Red lines](TOOLCHAIN/RULES/reference/shared/RED_LINES_CHECKLIST.md) · [Channel](docs/CHANNEL.md) · [Pre-Text Lock availability](docs/RUNBOOK.md#pre-text-lock-asset-availability) · Search [LESSONS](docs/LESSONS.md) for writing, availability (L206, L291) |
| Gate 3 — Audio, ASR & v3.1 Handoff | [v3.1 gates](docs/RUNBOOK.md#new-project-v31-gates) · [K26](docs/RULES.md) · Search [LESSONS](docs/LESSONS.md) for audio, asr, handoff, restore, consent (L292–L294, L301–L303) |
| Gate 4 — Studio Samples (3×20s) & 1080p Render | [Studio CATALOG — Visual direction](https://github.com/mojeroshd/studio/blob/main/docs/CATALOG.md#L9) · [S23, S25, S50](docs/RULES.md) · Search [LESSONS](docs/LESSONS.md) for studio, staging, document, graphics, visual-review (L295–L300) |
| Gate 5 — Publication Package | [Thumbnail policy](TOOLCHAIN/RULES/thumbnail-policy.md) · [K24](docs/RULES.md) · `scripts/publication_step.py` |

For repository-specific setup and commands, use its README. Historical guidance, including protected `docs/archive/CHANNEL_CONCEPT_EN.txt`, is scoped in `docs/TOOLCHAIN_HISTORY.md` and is not active rules. Consolidated former root context: `docs/archive/ROOT_HISTORY.md`.
