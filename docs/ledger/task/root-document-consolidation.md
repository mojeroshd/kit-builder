# Root document consolidation — part 2

## Resume here

Part 1 merged as `759380ffc0f6692693506d13163733b5819f58e9`; its final default suite passed 811/811 and its extended comparison had no new failures against baseline main, though extended is not green. On branch `task/root-document-consolidation`, consolidate the specified root documents into their single appropriate owners, move historical material to `docs/archive/` with links, preserve all bytes/evidence and packaging/append-only history, update document tests, run the relevant acceptance and frozen EP2 checks, then merge under C40. The separate S50 amendment follows only after that merge. Never touch `task/first-episode-1929-research`.

## Baseline

Tracked root before: `.gitignore`, `AGENTS.md`, `APPROVALS.md`, `CHANNEL_CONCEPT_EN.txt`, `CURRENT_STATE.md`, `DISTRIBUTION.json`, `HANDOFF_SPEC.md`, `KB_PLAYBOOK.md`, `LESSONS.md`, `PROJECT.md`, `README.md`, `START.md`, `START_HERE.md`, `START_HERE_FA.md`, `STATUS.md`. Root after is not yet changed. Part 1 gates 1–3 are mechanically enforced in synthetic tests; Studio/publication gates are outside this front route. No real provider calls were made.
