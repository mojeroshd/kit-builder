# Adaptation record

- Skill: `subagent-driven-development`
- Adapted: 2026-11-22
- Upstream: Jesse Vincent (obra), `obra/superpowers` (MIT) —
  https://github.com/obra/superpowers/blob/main/skills/subagent-driven-development/SKILL.md
  (raw copy read from `~/workspace/studio-work/runtime/skills-build-20261122/upstream/obra-subagent-driven-development.md`)
- Selection record: report F shortlist #1
  (`~/workspace/studio-work/runtime/repo-review/report-f-two-repo-skills-survey.md`).

## Kept from upstream (verbatim in substance)

- Fresh implementer per task + task review + broad final review; the core principle line
- Narration discipline (at most one short line between tool calls)
- Continuous execution; the `Ruling: <what you decided> — <why> — <what it costs if wrong>` format
- The four upstream stop conditions (kept, and extended — see Changed 6)
- Model Selection in full: least-powerful-model rule, explicit model on every dispatch,
  turn-count-beats-token-price, task-complexity signals, fix-loop escalation at rounds 4–5
- The waiting discipline (no short-timeout polling, no silent open-ended wait, bounded stretches)
- Dispatch §1: brief as the single source of requirements; the five dispatch contents;
  exact values only in the brief; never make a subagent read the whole plan; the 42k-char
  pasted-history warning; the no-subagents contract for implementers; parked-finding pointers;
  record the implementer's identity; never dispatch implementers in parallel
- The report-to-file contract: the implementer writes the full report to a file named after
  the brief and returns only status, commits, a one-line test summary, and concerns
- BASE recorded before dispatch (`git rev-parse HEAD`); never `HEAD~1`
- Review §3: both verdicts required (spec compliance AND task quality); reviewer inputs =
  brief file + report file + review-package file + verbatim global constraints; no re-running
  the implementer's tests; no pre-judging ("do not flag" = stop)
- The fix loop: trigger conditions, scoped re-reviews, per-round ledger lines, the hard cap
  (stated as 5 rounds — upstream's rounds 1–3 resume / rounds 4–5 escalation structure),
  parked-with-ruling exits, no silent discards, adjudication only at the cap
- Completion lines: `Task <N>: complete (commits <base7>..<head7>, review clean)` /
  `… <K> parked)`
- The ledger-survives-compaction doctrine: completed tasks are never re-dispatched;
  after compaction, trust the ledger and `git log` over recollection
- The whole Common Rationalizations table (plus one added row — see Changed 7)

## Changed (the complete list)

1. **All superpowers/Claude Code machinery replaced.** The `scripts/sdd-workspace`,
   `scripts/task-brief` and `scripts/review-package` invocations, the
   `<repo-root>/.superpowers/sdd/` per-plan workspace, and the bundled files
   (`implementer-prompt.md`, `task-reviewer-prompt.md`, `references/fix-loop.md`,
   `references/final-review.md`, `references/resuming.md`, `references/preflight.md`,
   `references/batching.md`, `references/handling-reports.md`,
   `references/cannot-verify.md`) do not exist here and are not copied. Their substance
   is inlined into this SKILL.md where it survives: brief extraction and review-package
   construction are done by hand or with our own tooling (`git log` / `git diff --stat` /
   `git diff -U10` redirected to one file); the report-status handling (DONE /
   DONE_WITH_CONCERNS / NEEDS_CONTEXT / BLOCKED), the cannot-verify handling, the
   pre-flight conflict scan, and the same-shape batching rule are stated inline as
   short procedures instead of reference-file reads.
2. **Plan/ledger home = the kit task ledger.** Superpowers plan files and the SDD
   workspace are replaced by `docs/ledger/<branch>.md` (kit rule C12), which is both
   the plan of record and the progress ledger. The upstream ledger identity line is
   re-pointed from plan-file path to branch + plan/spec source.
3. **Delegation = our runtime's self-contained subagent briefs.** A new paragraph states
   what our isolated subagents require: the dispatch or its brief file must carry
   everything (task, interfaces, global constraints, report contract, no-subagents rule);
   nothing may rely on inherited session history.
4. **Two-verdict review named as our AGENTS.md two-stage review.** Upstream's "spec
   compliance + code quality" is kept and explicitly bound to the house rule adopted
   2026-11-19: spec compliance first, quality as a separate pass; a pass in one stage
   does not substitute for the other.
5. **Worktree setup re-pointed.** `superpowers:using-git-worktrees` is replaced by the
   kit house rule (temporary worktree from `origin/main` for main-branch work).
6. **"Rulings, not stalls" scoped, and the stops list extended.** Upstream applies the
   rule generally; here it applies **only inside already-approved work**. A fifth stop
   is added: our standing stops — the samples checkpoint, the owner gates, full-render
   permission, and the autonomy suspension (in force since 2026-11-20) — override any
   ruling. The Final Review section likewise ends at the owner gate instead of upstream's
   `superpowers:finishing-a-development-branch`: this skill does not merge, publish, push
   to a shared branch, render in full, or pass the samples checkpoint on its own authority,
   and the upstream "delete this plan's workspace when the final review is clean" step is
   dropped (there is no per-plan workspace to delete; the ledger stays as the record).
7. **One rationalization row added** ("This gate is just a formality, my ruling covers
   it") for the scoped-rulings rule; the dot-graph process/when-to-use diagrams are
   replaced by prose lists (our skills carry no graph blocks).
8. **Final review kept but stated in our terms:** one fresh whole-branch review on the
   most capable model, one fix wave, minors ledgered as deferred, rulings collected into
   the final report — the upstream final-review reference file's procedure, inlined.
9. **Verification checklist added** (house format), covering the brief contract, BASE,
   both verdicts, the cap, the ledger, and the owner-gate rule.
10. **Description rewritten trigger-only** (house rule: trigger conditions, never a
    workflow summary).

Nothing else was changed.
