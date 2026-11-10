# Root document consolidation — part 2

## Resume here

Part 2 merged as `ecd939afded0304cabb9e791b16b71f737789709`. Its final HEAD `441edb97a559b9e3625fbef713225fbec9440d07` passed default acceptance 811/811 and frozen EP2; extended had the same 91 failure identities as merged Part 1 (extended itself remains failing). The separate advisor S50 amendment is complete; see `docs/ledger/task/s50-advisor-amendment.md`. Never touch `task/first-episode-1929-research`.

## Baseline

Tracked root before: `.gitignore`, `AGENTS.md`, `APPROVALS.md`, `CHANNEL_CONCEPT_EN.txt`, `CURRENT_STATE.md`, `DISTRIBUTION.json`, `HANDOFF_SPEC.md`, `KB_PLAYBOOK.md`, `LESSONS.md`, `PROJECT.md`, `README.md`, `START.md`, `START_HERE.md`, `START_HERE_FA.md`, `STATUS.md`. Root after is not yet changed. Part 1 gates 1–3 are mechanically enforced in synthetic tests; Studio/publication gates are outside this front route. No real provider calls were made.

## Relocation implementation

- `APPROVALS.md`, `CHANNEL_CONCEPT_EN.txt`, `CURRENT_STATE.md`, `KB_PLAYBOOK.md`, `START.md`, `START_HERE.md`, `START_HERE_FA.md`, and `STATUS.md` were moved byte-for-byte into `docs/archive/`. Archive manifest hashes and document tests enforce preservation; current status, setup and entry information remain with their existing single owners. The protected channel concept bytes match their previous root version.
- `LESSONS.md` moved byte-for-byte to `docs/LESSONS.md`. The append tool still proves historical commits containing the old path as well as future commits using the new path. Entry points say search the journal, never read it in full. `profiles.py` resolves only the three legacy packaged root inputs from the archive when absent at root, retaining package-member names and supporting extracted kits; its runtime pin was updated. No EP2 exporter was changed.
- Documentation tests passed 12/12 on the archive/compatibility fixture; no provider calls. Full acceptance and frozen EP2, same-main extended comparison, final pin checks and merge are pending. Root tracked after is expected to be `.gitignore`, `DISTRIBUTION.json`, `AGENTS.md`, `README.md`, `PROJECT.md`, `HANDOFF_SPEC.md`.

- Documentation suite after the final pin change: 12/12 PASS. Reusable lesson L262 was appended with the script; prior 261 entries preserved, single-commit and 69-commit history proofs PASS. Tracked root after: `.gitignore`, `AGENTS.md`, `DISTRIBUTION.json`, `HANDOFF_SPEC.md`, `PROJECT.md`, `README.md`.
- Added regression coverage for both extracted-kit root inputs and archive fallback, including refusal of a broken root symlink; the standalone concept check retains its old root fallback. Documentation 12/12 PASS. Full suites must be rerun at the final committed HEAD.
- Consolidated the seven prior status, decision, playbook and entry-pointer texts into the single historical owner `docs/archive/ROOT_HISTORY.md`, while retaining byte-identical originals as evidence. Current entry, setup and status owners link to the consolidated history.

- Final Part 2 HEAD: default `ran=811 failures=0 errors=0 skipped=0`, 34/34 suites; EP2 PASS SHA-256 `05b3d4266481a1e1ee9cdd79476f34033e067dd630caf672c441ea238d4e40a4`, 19,633,404 bytes, 34 historical entries identical and one existing gap. Extended `ran=1444 failures=2 errors=89`, same 91 suite-qualified failure identities as Part 1, none added or removed.
