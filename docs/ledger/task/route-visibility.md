> Scope: task ledger. Active rules: docs/RULES.md.

# Episode route visibility

- Step: PROJECT.md Backlog, route visibility.
- Reuse: existing front doctor, RUNBOOK ordered commands, L232 parser test, silver visual backlog and the pinned EP2 rebuild.
- Owner requested a read-only route view with missing-tool and out-of-order diagnostics, without new gates or changing existing doctor exit behavior.
- Bootstrap verified `/data/cli-friction-resume/kit-sandbox/kit-builder`; branch `task/route-visibility` started and pushed at main `1bdb424d38678000335379f3a3208124a5a71820`. Initial pinned EP2 rebuild PASS: 19,633,404 bytes, 34 identical historical entries, one pre-existing gap. The first attempted rebuild used a nonexistent guessed path and failed before execution; the documented `TOOLCHAIN/SYSTEM/scripts/python/acceptance_rebuild.py` then passed. No provider calls.
- Investigation: existing doctor reports independent checks, and its CLI failure handler writes a runlog and checkpoint on blocked results. A route view must avoid this mutation without altering ordinary doctor behavior. The publication route is documented as superseded/missing; Studio state and approvals are not automatically inferable from Kit project artifacts. The available silver scratch snapshot predates lock and is not the completed private render; do not represent it as the latest live project.

- Baseline documentation: 12/12 passed. Acceptance: 713/713, 28/28 suites passed, including pinned EP2 SHA-256 `05b3d4266481a1e1ee9cdd79476f34033e067dd630caf672c441ea238d4e40a4` and 34-entry historical comparison. These are baseline results, not tests of the requested feature.
- Research: `front_cli.main` calls `failure()` for blocked reports, which writes runlog/checkpoints; any read-only route mode must bypass that write while preserving the ordinary doctor return code and behavior. `front_safety.doctor` supplies verified front checks and `workflow_state.verify` cross-checks state evidence. Do not infer owner decisions from mere artifact existence. `SYSTEM/manager.py` dispatches `publish` to absent `AI2_Pipeline_Agent/publishing.py`; checking only that `TOOLCHAIN/run.py` exists would miss the actual missing tool. Studio commands have their own checkout and project state; Studio review/render/publication cannot be inferred from Kit project state without recorded evidence.
- Read-only direct `front_safety.doctor` on `/data/cleanup-reclassification-evidence/scratch-project` produced BLOCKED; project, claims, research and draft passed; review, Text Lock, handoff claim mapping, consent and timing missing. A full project file-content fingerprint was unchanged. This is a prior restored scratch snapshot before lock, **not** the completed silver render and not sample output from the requested feature.
- No route implementation, new regression tests, RUNBOOK instruction or merge yet. No provider, render, public action or episode-branch change.

## Resume here

First inspect the entire RUNBOOK and L232 parser test, map each ordered stage and its true command target/evidence, including manual/Studio steps and the missing publish implementation. Implement and test an opt-in read-only route view; do not change existing gates, approvals or default doctor exits. Identify steps from the current runbook, check documented command implementations and use only verifiable current project evidence. Run documentation, acceptance and the pinned EP2 rebuild, record sample output with its provenance, then merge under C40 and delete only this task branch. Never modify the episode branch.
