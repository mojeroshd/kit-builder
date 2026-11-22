# Adaptation record

- Skill: `planning-and-task-breakdown`
- Adapted: 2026-11-22
- Upstreams (three — this skill is a merge, and no `writing-plans` or `to-tickets`
  folder is created):
  1. **Base:** Addy Osmani, `addyosmani/agent-skills` (MIT, Copyright (c) 2025 Addy Osmani) —
     https://github.com/addyosmani/agent-skills/blob/main/skills/planning-and-task-breakdown/SKILL.md
  2. **Merged:** Jesse Vincent (obra), `obra/superpowers` writing-plans (MIT) —
     https://github.com/obra/superpowers/blob/main/skills/writing-plans/SKILL.md
  3. **Merged:** Matt Pocock, `mattpocock/skills` to-tickets —
     https://github.com/mattpocock/skills/blob/main/skills/engineering/to-tickets/SKILL.md
  (raw copies read from `~/workspace/studio-work/runtime/skills-build-20261122/upstream/`)
- Selection record: report F shortlist #2 (base + writing-plans merge)
  (`~/workspace/studio-work/runtime/repo-review/report-f-two-repo-skills-survey.md`),
  strengthened by report G shortlist #3 (to-tickets merge)
  (`~/workspace/studio-work/runtime/repo-review/report-g-ponytail-mattpocock-survey.md`).

## Kept from the base (addy planning-and-task-breakdown, verbatim in substance)

- Overview and When to Use / When NOT to use
- Step 1 plan mode (read-only; no code during planning)
- Step 2 dependency graph (with new kit/episode examples — see Changed 4)
- Step 3 vertical slicing, including the bad/good horizontal-vs-vertical example pair
- Step 4 per-task block: Description, Acceptance criteria, Verification (with real
  commands), Dependencies, Files likely touched, Estimated scope
- Step 5 ordering rules and the checkpoint block; **checkpoints every 2–3 tasks**,
  stated in the template as well as the checklist
- Task Sizing Guidelines: the XS–XL table (XS 1 file … XL 8+ = too large) and the four
  split triggers (more than one focused session / ~2+ hours; acceptance criteria not
  describable in ≤3 bullets; two or more independent subsystems; "and" in the title)
- The **never-overwrite-an-incomplete-plan rule**, kept prominently as its own headed
  section: check for unchecked tasks first; same work → update in place; different
  work → stop and ask; the rule extends to the external target (never bulk-close or
  delete another plan's open tracker items)
- Plan Document Template (Overview / Architecture Decisions / phases + checkpoints /
  Risks / Open Questions), with the two merged blocks inserted (see below)
- Parallelization Opportunities, Common Rationalizations, Red Flags, Verification —
  including the upstream rationalization and red-flag rows about overwriting
  `tasks/plan.md` / `tasks/todo.md`, re-pointed at the ledger/plan target (Changed 1)

## Taken from obra writing-plans (merge-only; exactly these)

1. **Interfaces block** — per-task `Consumes:` / `Produces:` with exact signatures,
   added to the Step 4 skeleton, with upstream's rationale (an implementer sees only
   their own task; this block is how they learn neighboring names and types).
2. **Global Constraints** — a plan-level block: the spec's project-wide requirements,
   one line each, **exact values copied verbatim from the governing spec/rules**;
   every task implicitly includes it. Added to the skeleton's context, the Plan-Level
   Blocks section, and the Plan Document Template.
3. **Review Focus block** — plan-level: the five input classes / failure modes the spec
   implies but no task's tests exercise, most likely first, each pinned to a test in
   the owning task; handed verbatim to the final whole-branch reviewer by the
   execution skills. Added per-task as an optional field and plan-level as a block.
4. **Task right-sizing test** — split only where a reviewer could meaningfully reject
   one task while approving its neighbor; fold setup/scaffolding/docs into the task
   whose deliverable needs them — added as a fifth split trigger.
5. **The step standard and Self-Review** — "done when the implementer can write exactly
   one reasonable thing"; the self-review checklist (spec coverage, step scan, type
   consistency, Review Focus, proportion), plus two checks added for the merged fields
   (Edges, and Review Focus pinning stated for our executors).

   Not taken from writing-plans: its plan-file location
   (`docs/superpowers/plans/…`), its checkbox step format with full code blocks per
   step, its execution-handoff script/dialogue, and the `superpowers:` sub-skill
   chain — the execution skills here are our adapted `subagent-driven-development`
   and `executing-plans`, and the task home is the kit ledger (Changed 1).

## Taken from mattpocock to-tickets (merge-only; exactly these)

1. **Blocking edges as a first-class field** — per-task **Blocked by:** in the Step 4
   skeleton (alongside, not replacing, the base skill's Dependencies), published as
   native blocking links on a real tracker or as a "Blocked by" section in the item body.
2. **Frontier** — per-task Frontier field and the work-the-frontier rule: a task is
   workable when its blockers are done; executors pick from the frontier; a linear
   chain is worked top to bottom.
3. **Expand–contract for wide refactors** — upstream's wide-refactor exception in
   full: expand (new form beside old) → migrate call sites in batches sized by blast
   radius (per package / per directory), each batch its own task blocked by the
   expand, gates green batch to batch → contract (delete the old form, blocked by
   every migrate batch); the shared-integration-branch fallback when batches cannot
   stay green alone, with green promised only at the final integrate-and-verify task.
4. **Tracer-bullet wording** for vertical slices (narrow but complete path, demoable
   on its own, sized to one fresh context window, prefactoring first) — folded into
   Step 3 as a parenthetical restatement of the base skill's slicing rule.
5. **Publish in dependency order** (blockers first) so edges can reference real
   identifiers — in the GitHub-issues branch of the Task List Target.

   Not taken from to-tickets: the `/setup-matt-pocock-skills` configuration dependency,
   the `.scratch/<feature>/issues/` local-file tracker shape, the quiz-the-user step
   as a mandatory gate, the `ready-for-agent` triage label, the no-file-paths rule for
   tickets (our skeleton deliberately keeps Files likely touched — briefs here are
   execution documents, not public tracker posts), and `disable-model-invocation`.

## Changed from the base (the complete list)

1. **Task-list target replaced.** Upstream's default `tasks/todo.md` (and its
   `tasks/plan.md` plan document) is dropped. The target is: kit work → the kit task
   ledger `docs/ledger/<branch>.md` (kit rule C12), which doubles as the execution
   progress record; or GitHub issues, one per task, with the Step 4 structure mapped
   onto the issue body and Blocked by as native edges or a body section. The plan
   document's reasoning lives at the head of the ledger for kit work. Red Flags,
   Rationalizations and Verification are re-pointed accordingly (no `tasks/todo.md`).
2. **The per-task block is the mandatory skeleton for delegated-work briefs** (report F
   strengthening): a delegated task missing any field is not ready to dispatch; the
   execution skills consume exactly this skeleton.
3. **Verification strengthened in wording:** steps must carry the repository's real
   commands (copied from its docs/gates); a check with no command states what is
   looked at and what pass looks like.
4. **Examples replaced.** Upstream's web-feature examples are dropped; the dependency
   graph and sizing table carry kit/episode readings (Frozen Format template props →
   validator → goldens → sample render; narration text lock → voice master → scene
   design → samples → owner gate; XS = one `limits.json` value, M = one stage slice),
   and a worked kit mini-example in the full skeleton is added (counter-template hold).
   The generic vertical-slicing account example pair is kept from upstream as the
   clearest statement of the rule.
5. **Sizing kept, scope labels aligned:** the table keeps upstream's XS–XL file counts;
   Step 4's Estimated scope field now names the XS–XL labels directly (upstream's
   template said Small/Medium/Large in prose while its table used XS–XL).
6. **Description rewritten trigger-only** (house rule), extended with the delegation
   trigger ("work will be delegated to subagents or split across sessions").
7. **Dropped:** upstream's "See Also" pointer to a `definition-of-done.md` reference
   that is not bundled here (per-task acceptance criteria stand on their own in this
   skill), and the `/build`-command references tied to the dropped `tasks/` default.

Nothing else was changed.
