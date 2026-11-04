# Kit Builder Playbook (read before every task)
## A. Start
- Read this file, LESSONS.md, APPROVALS.md, CURRENT_STATE.md. State the checkpoint and the SHA-256 of each part.
- Restore: take `RESTORE.py` out of part 1 (`unzip -p KB_K25_part1.zip RESTORE.py > RESTORE.py`), then run it with `--parts-dir` pointing at the part ZIPs and `--dest` at a location that does not exist yet. Do not unpack the parts by hand: the restorer reads the chunks out of them, verifies every file, runs setup and the active suite, then the doctor, which needs its own one-use restore-check consent.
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
- Checkpoint: parts < 95 MiB, FILES.sha256, RESTORE.py, no file in two parts, SHA-256 of each part in chat.
- If effort runs low: stop at a step edge and deliver *_IN_PROGRESS.
- Report in English, max 12 lines. Never write guides.
