# S50 advisor amendment

## Resume here

Part 2 merged as `ecd939afded0304cabb9e791b16b71f737789709`. This separate task applies the two advisor-supplied S50 replacements verbatim, with all other S50 bytes unchanged. Verify the exact transformation against the Part 2 parent and run documentation and default acceptance checks, including frozen EP2; then merge under C40. Do not alter the protected episode branch. The older A15 wording still says template parameters only; this task changes only the expressly supplied S50 text, not other advisor-authored rules.

## Baseline

Root before and after: `.gitignore`, `AGENTS.md`, `DISTRIBUTION.json`, `HANDOFF_SPEC.md`, `PROJECT.md`, `README.md`. Gates 1–3 remained mechanically enforced in synthetic acceptance tests; Studio and publication own gates 4–5. No live provider call or new owner consent was made.
