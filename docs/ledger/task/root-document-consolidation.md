# Root document consolidation — part 2

## Resume here

Part 1 merged as `759380ffc0f6692693506d13163733b5819f58e9`. Root files have been relocated on this branch, originals preserved byte-for-byte in `docs/archive/`, generated lesson index moved to `docs/LESSONS.md`, and active entry/status/setup owners link to the archive. Package source aliases preserve legacy output names and lesson-append verification supports both historical and relocated index paths. Documentation tests passed 12/12; run them again after the final pin change, run default acceptance and frozen EP2, and compare extended failures with the Part 1 baseline before merge. L262 has been appended and history proof passed. Then merge under C40 and do the separate S50 amendment. Never touch `task/first-episode-1929-research`.

## Baseline

Tracked root before: `.gitignore`, `AGENTS.md`, `APPROVALS.md`, `CHANNEL_CONCEPT_EN.txt`, `CURRENT_STATE.md`, `DISTRIBUTION.json`, `HANDOFF_SPEC.md`, `KB_PLAYBOOK.md`, `LESSONS.md`, `PROJECT.md`, `README.md`, `START.md`, `START_HERE.md`, `START_HERE_FA.md`, `STATUS.md`. Root after is not yet changed. Part 1 gates 1–3 are mechanically enforced in synthetic tests; Studio/publication gates are outside this front route. No real provider calls were made.

## Relocation implementation

- `APPROVALS.md`, `CHANNEL_CONCEPT_EN.txt`, `CURRENT_STATE.md`, `KB_PLAYBOOK.md`, `START.md`, `START_HERE.md`, `START_HERE_FA.md`, and `STATUS.md` were moved byte-for-byte into `docs/archive/`. Archive manifest hashes and document tests enforce preservation; current status, setup and entry information remain with their existing single owners. The protected channel concept bytes match their previous root version.
- `LESSONS.md` moved byte-for-byte to `docs/LESSONS.md`. The append tool still proves historical commits containing the old path as well as future commits using the new path. Entry points say search the journal, never read it in full. `profiles.py` resolves only the three legacy packaged root inputs from the archive when absent at root, retaining package-member names and supporting extracted kits; its runtime pin was updated. No EP2 exporter was changed.
- Documentation tests passed 12/12 on the archive/compatibility fixture; no provider calls. Full acceptance and frozen EP2, same-main extended comparison, final pin checks and merge are pending. Root tracked after is expected to be `.gitignore`, `DISTRIBUTION.json`, `AGENTS.md`, `README.md`, `PROJECT.md`, `HANDOFF_SPEC.md`.

- Documentation suite after the final pin change: 12/12 PASS. Reusable lesson L262 was appended with the script; prior 261 entries preserved, single-commit and 69-commit history proofs PASS. Tracked root after: `.gitignore`, `AGENTS.md`, `DISTRIBUTION.json`, `HANDOFF_SPEC.md`, `PROJECT.md`, `README.md`.
- Added regression coverage for both extracted-kit root inputs and archive fallback, including refusal of a broken root symlink; the standalone concept check retains its old root fallback. Documentation 12/12 PASS. Full suites must be rerun at the final committed HEAD.
- Consolidated the seven prior status, decision, playbook and entry-pointer texts into the single historical owner `docs/archive/ROOT_HISTORY.md`, while retaining byte-identical originals as evidence. Current entry, setup and status owners link to the consolidated history.
