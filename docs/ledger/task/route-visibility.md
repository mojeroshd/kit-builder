> Scope: task ledger. Active rules: docs/RULES.md.

# Episode route visibility

- Step: PROJECT.md Backlog, route visibility.
- Reuse: existing front doctor, RUNBOOK ordered commands, L232 parser test, silver visual backlog and the pinned EP2 rebuild.
- Owner requested a read-only route view with missing-tool and out-of-order diagnostics, without new gates or changing existing doctor exit behavior.
- Bootstrap verified `/data/cli-friction-resume/kit-sandbox/kit-builder`; branch `task/route-visibility` started and pushed at main `1bdb424d38678000335379f3a3208124a5a71820`. Initial pinned EP2 rebuild PASS: 19,633,404 bytes, 34 identical historical entries, one pre-existing gap. The first attempted rebuild used a nonexistent guessed path and failed before execution; the documented `TOOLCHAIN/SYSTEM/scripts/python/acceptance_rebuild.py` then passed. No provider calls.
- Investigation: existing doctor reports independent checks, and its CLI failure handler writes a runlog and checkpoint on blocked results. A route view must avoid this mutation without altering ordinary doctor behavior. The publication route is documented as superseded/missing; Studio state and approvals are not automatically inferable from Kit project artifacts. The available silver scratch snapshot predates lock and is not the completed private render; do not represent it as the latest live project.

## Resume here

Implement and test an opt-in read-only route view; do not change existing gates, approvals or default doctor exits. Identify steps from the current runbook, check documented command implementations and use only verifiable current project evidence. Run documentation, acceptance and the pinned EP2 rebuild, record sample output with its provenance, then merge under C40 and delete only this task branch. Never modify the episode branch.
