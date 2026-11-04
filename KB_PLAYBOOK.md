# Kit Builder Playbook (read before every task)
## A. Start
- Read this file, LESSONS.md, APPROVALS.md, CURRENT_STATE.md. Identify the current Git revision and project checkpoint.
- Obtain the toolchain with `git clone --branch main https://github.com/mojeroshd/kit-builder.git KB_CLEAN`; follow README.md for setup and acceptance. Resume a project only from its own verified checkpoint using `front restore --help`; a restored project requires fresh consent.
- For a separately authorized legacy Studio workflow only: verify the package, inspect `workflow start PROJECT --compact` and its execution context, and follow the relevant stage rules. For motion craft read `STYLE_BRIEF.md`; brand/theme/Inter own identity. Use `SCENE_TEMPLATES.md` and `scene compile` for new scenes; bespoke TSX is a logged exception, never a scan bypass. Local self-check, scoped opening/full candidate reviews and separately authorized publishing remain legacy; none is part of Phase 1 acceptance. Preserve existing project identity, unknown accounting and failed attempts.
## B. Goal
- A Studio-ready handoff that needs zero manual repair.
## C. Rules
1. Research: YouTube metadata only, with scoped owner consent for each run. Credentials live only in a local `.env` beside the research config, never in the kit, lessons or a checkpoint.
2. Every number a claim states has a structured quantity with the ledger fields `type, value, unit, currency, date, semantic_limitation, source_literal`. `quantities` is required on every claim; `[]` is allowed only for a non-quantitative claim. `unit`, `currency` and `date` may be null; `value` may not.
3. Locked narration is byte-bound. Never change it after lock without owner approval in APPROVALS.md and a new Text Lock.
4. Word timing: words are aligned to the locked text under tolerant-anchor@1 (coverage >= 95%, no unmatched run of 5+ words). Imported `shot_id` and `matched` are recomputed, never trusted. Words with `matched: false` stay visible in the handoff instead of being repaired. What Studio draws is a Studio decision.
5. Every shot has a visual_intent. Never "none" in a new episode.
6. Any incompatible handoff field, type or meaning change needs a new schema version and a note for Studio.
7. Never change legacy episode data.
8. Every handoff includes a validated directing_inputs.json.
## D. Checks
- `python -B TOOLCHAIN/run.py test --out /tmp/front-tests.json` passes.
- `python -B TOOLCHAIN/run.py front handoff --out OUT EPISODE_2` builds the handoff bundle and verifies it before publishing; `python -B TOOLCHAIN/run.py front doctor EPISODE_2` reports project state and blocks without current consent.
## E. Deliver
- Deliver the project checkpoint and its SHA-256 as produced by `front checkpoint`; the Git repository is the toolchain source.
- If effort runs low: stop at a step edge and deliver *_IN_PROGRESS.
- Report the checks and any remaining gaps in the format requested by the owner.
