# Adaptation record

- Skill: `executing-plans`
- Adapted: 2026-11-22
- Upstream: Jesse Vincent (obra), `obra/superpowers` (MIT) —
  https://github.com/obra/superpowers/blob/main/skills/executing-plans/SKILL.md
  (raw copy read from `~/workspace/studio-work/runtime/skills-build-20261122/upstream/obra-executing-plans.md`)
- Selection record: report F shortlist #3
  (`~/workspace/studio-work/runtime/repo-review/report-f-two-repo-skills-survey.md`).

## Kept from upstream (verbatim in substance)

- The whole premise: inline execution by the coordinator — no implementer subagent per
  task, no reviewer per task — and the Why-inline accounting of what that gives up and
  what replaces it (brief is the spec, ledger is memory, TDD is the per-task gate,
  final reviewer is the second pair of eyes)
- The core principle line; narration discipline (at most one short line between calls)
- Continuous execution; the four upstream stop conditions (kept, and overridden/
  extended — see Changed 4)
- The `Ruling:` line for every mid-run call, in upstream's format
  (`Ruling: <decision> — <why> — <cost if wrong>`; per-task form
  `Task <N>: Ruling: <finding> — <what you decided and why> — <cost if wrong>`)
- Setup: ledger-survives-compaction doctrine (completed tasks are DONE, never redone;
  trust the ledger and `git log` over recollection), the pre-flight Interfaces
  conflict scan with its `Pre-flight: no shared interfaces` line, read plan + spec,
  spec as binding authority, provisional rulings without a reachable spec
- The task loop: read the brief for every task (memory is a summary; the brief has the
  exact values), bookkeeping rides along with the commit, RED-GREEN step order,
  watch-it-fail as a step, every `Expected:` compared against real output, the three
  outcomes (matches / code wrong → debugging / plan wrong → rule and ledger),
  BASE never `HEAD~1`
- **The completion contract**, all four items, with evidence in-session
- The completion line format:
  `Task <N>: complete (commits <base7>..<head7>, tests: <command> → <result>)`;
  a failing run records nothing
- The final review: ONE fresh whole-branch review on the most capable model, Review
  Focus handed verbatim, ledger rulings pointed to, explicit model specification,
  the no-subagent-tool self-review fallback with its ledger line and its declared
  weakness, re-grading by effect (the reviewer graded the spec, not the effect),
  "Declined to judge" lines becoming rulings, Critical/Important → ONE fix pass with
  each fix RED→GREEN + green suite, Minor → ledgered deferred and never fixed in the
  pass, no re-review, no second fix pass
- Finish: every `Ruling:` line and every deferred minor collected exhaustively into
  the final message, in order, with costs if wrong
- The whole Common Rationalizations table (plus two added rows — see Changed 7)

## Changed (the complete list)

1. **Superpowers script paths stripped.** `scripts/task-start`,
   `scripts/task-done`, `../subagent-driven-development/scripts/sdd-workspace`, and
   `../subagent-driven-development/scripts/review-package` do not exist here and are
   not copied. Brief extraction, BASE recording, the completion test run, and
   review-package construction are done in our tooling or by hand
   (`git rev-parse HEAD`; `git log --oneline` / `git diff --stat` / `git diff -U10`
   redirected to one file), with the evidence rules kept exactly.
2. **Plan/ledger home = the kit task ledger.** The `<repo-root>/.superpowers/sdd/`
   workspace shared with upstream's subagent-driven-development is replaced by
   `docs/ledger/<branch>.md` (kit rule C12), shared with our adapted
   `subagent-driven-development` in the same way (a plan can change executors
   mid-flight). Upstream's "delete this plan's workspace when the final review is
   clean" is dropped — there is no workspace to delete; the ledger stays as the record.
3. **Sub-skill references re-pointed to installed skills.** `superpowers:test-driven-development`
   → our installed `tdd`; `superpowers:systematic-debugging` → our installed
   `diagnosing_bugs` (with its stricter red-repro bar noted); `superpowers:verification-before-completion`
   → our installed `verification-before-completion`; `superpowers:using-git-worktrees`
   → the kit house rule (temporary worktree from `origin/main`);
   `superpowers:finishing-a-development-branch` → dropped (finishing is owner-gated,
   Changed 4); the `superpowers:writing-plans` plan provenance and the
   `../using-superpowers/references/` platform pointers → our
   `planning-and-task-breakdown` skeleton in the kit ledger. The upstream
   code-reviewer template path (`../requesting-code-review/code-reviewer.md`) is not
   copied.
4. **Standing stops OVERRIDE "rulings, not stalls."** Upstream's four stops are kept
   as Stops 1–4 and extended: Stops 5–6 add the **samples checkpoint**, the **five
   owner gates (kit C16)**, **full-render permission**, and the **autonomy suspension**
   (in force since 2026-11-20). The override is stated three times — in the rulings
   paragraph, in §2 (a ruling whose "smallest change" crosses a stop stops the task
   instead), and in the Stops list — and the Finish section ends at the owner gate
   instead of upstream's branch-finishing handoff: this skill does not merge, publish,
   render in full, or pass the samples checkpoint on its own authority.
5. **Scope made explicit** (report F #3's condition): a Scope paragraph limits the
   skill to well-specified, low-risk kit work — skeleton-complete tasks with real
   verification commands, a bounded diff, no stage-gate/gate-machinery/perceptual
   judgment in the loop — and routes everything else to
   `subagent-driven-development` or back to planning. Upstream stated the inline
   choice as the partner's preference; here the scope is also a property of the work.
6. **Final review routed through our doubt/cold-review machinery, not a new seat.**
   Upstream dispatched `superpowers:requesting-code-review`'s reviewer; here the one
   fresh whole-branch review runs under the adapted `doubt-driven-development`
   skill's Step 3 discipline (adversarial prompt, ARTIFACT + CONTRACT only, no CLAIM,
   no session history), and for perceptual artifacts through the standing cold-review
   routes that skill names (Gemini web, ChatGPT web, Gemini API defect pass). No new
   reviewer persona, channel, or template is created.
7. **Two rationalization rows added** ("My ruling covers this gate — it's low-risk";
   "This is basically low-risk, inline is fine") for the override and the scope;
   the dot-graph process diagram is replaced by a prose list (our skills carry no
   graph blocks).
8. **Verification checklist added** (house format), covering scope, the ledger, BASE,
   the completion contract, the `Ruling:` format, the single routed final review,
   and the standing stops.
9. **Description rewritten trigger-only** (house rule: trigger conditions, never a
   workflow summary), with the scope condition named in the triggers.

Nothing else was changed.
