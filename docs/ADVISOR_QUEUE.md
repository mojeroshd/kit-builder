# Prompts written by the advisor but not yet sent. Remove an entry when the owner sends it.

## Appendix A — to Kit Builder (unsent)
```text
Approved: the research brief and its stated limits, for this rehearsal project only. This does not replace the Text Lock, listening or publishing approvals.

One check before the script: your summary names "a Continental bank branch". Verify against the ledger sources whether the entity is the Continental Trading Company (Canadian) or a bank, and use the exact entity name and role as the primary source states it. If the sources disagree, record a gap instead of choosing.

Continue the rehearsal and keep logging in docs/FRICTION_LOG.md.
```

## Appendix B — to Studio now, later to Kit Builder (unsent)
```text
Follow AGENTS.md. Same tokens stay valid.

Task (one task only, documentation and one small check): Session ledger and a fixed report format. Branch "session-ledger"; push first, then after each step; merge into main when done (all existing checks pass, no new failures).

1. Permanent rule, add it to AGENTS.md: every task keeps docs/ledger/<branch>.md on its branch: the task goal, the planned steps, and after each completed step one line with step, result and commit hash. A new session first reads the ledger and `git log` of the task branch and never redoes a step already recorded with a pushed commit. When the task is merged, the ledger stays as history.
2. Permanent rule, add it to AGENTS.md: every final report starts with one status, DONE / DONE_WITH_CONCERNS / NEEDS_CONTEXT / BLOCKED, then the commit or merge hash, the exact summary line of each test suite and gate, and ends with one line "Not checked / risks:". Never claim a result without its command output.
3. Add a small automatic check (a test) that fails if a non-main task branch with commits has no ledger file.
4. Use this task itself as the first ledger.

Do not touch: any code, data or rule other than AGENTS.md, the new ledger folder and the new test.
Definition of done: both rules in AGENTS.md; the test passes and fails correctly on a missing ledger; merged into main.
Report: in the new format.
```

## Appendix D — to Studio after fixes 2-4 (unsent)
```text
Follow AGENTS.md. Same tokens stay valid.

Task (one task only, audit and one skill file, no rendering code changes): Channel compliance matrix and a full design-review rubric. Branch "channel-compliance"; push first, then after each step; merge into main when done.

1. docs/CHANNEL_COMPLIANCE.md: every rule in kit-builder docs/CHANNEL.md, one row each: the rule; how it is enforced today (automatic gate with its name / agent checklist / not enforced); evidence (file or test); the smallest fix if not enforced. Include at least: labels attached to the objects they name, origin and destination labels at route ends, period-accurate maps and borders, honest scales, at least three labeled parts per scene, mute-readability, one explanatory job per scene, pacing 4-6 s, settled reading time >= 2 s, continuity transitions instead of plain fades, at most two functional accents, no icons or clipart, SCHEMATIC tag, SFX rules, typography and palette.
2. A Studio skill ".agents/skills/studio-design-review/SKILL.md" (our own; adapt ideas, do not copy): a fixed order of review lenses (truth and evidence; explanation, meaning a viewer understands the mechanism muted; cartography and data honesty; composition and hierarchy; typography and color; motion timing, smoothness and speed; continuity and pacing; audio). Every finding must state what, why (citing the CHANNEL.md rule or check), a measured value where possible, and the fix. End with a Block or Approve verdict. The rubric runs on every render, on both still frames and moving frames, and its result goes into the test-release notes.
3. Apply the rubric now to TEST_60S_v9 (release test-v9). Include at least these known S03 map findings and verify each: route labels not at the arrow ends; the arc bows south instead of along the great-circle direction; modern borders in a 1930s story; no direction of flow; too wide a frame with empty ocean; low land/sea contrast; oversized end markers; a redundant label repeating the caption; whether the film-strip sprocket border is part of the video itself and whether CHANNEL.md calls for it.
4. Run all tests and both gates (no rendering changes expected); merge.

Report: merge commit hash; counts in the compliance matrix (automatic / checklist / not enforced); the v9 review verdict; findings per lens (count and the top 3); the top 10 fixes in priority order.
```
