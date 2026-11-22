---
name: planning-and-task-breakdown
description: Use when you have a spec or clear requirements and need to break work into implementable tasks, when a task feels too large to start, when you need to estimate scope, when work will be delegated to subagents or split across sessions, or when parallel work is possible.
---

# Planning and Task Breakdown

> Adapted 2026-11-22 from three upstreams:
> Addy Osmani's `addyosmani/agent-skills` (MIT, Copyright (c) 2025 Addy Osmani) —
> https://github.com/addyosmani/agent-skills/blob/main/skills/planning-and-task-breakdown/SKILL.md
> (the base skill: plan mode, dependency graph, vertical slicing, the per-task block,
> sizing, checkpoints, the never-overwrite rule);
> Jesse Vincent's (obra) `obra/superpowers` writing-plans (MIT) —
> https://github.com/obra/superpowers/blob/main/skills/writing-plans/SKILL.md
> (merged in: Interfaces, Global Constraints, Review Focus — no separate writing-plans skill);
> Matt Pocock's `mattpocock/skills` to-tickets —
> https://github.com/mattpocock/skills/blob/main/skills/engineering/to-tickets/SKILL.md
> (merged in: blocking edges + frontier, expand–contract — no separate to-tickets skill).
> What was taken from each, and what changed, is listed in `ADAPTATION.md`.

## Overview

Decompose work into small, verifiable tasks with explicit acceptance criteria. Good task breakdown is the difference between an agent that completes work reliably and one that produces a tangled mess. Every task should be small enough to implement, test, and verify in a single focused session.

**This skill's per-task block is the mandatory skeleton for delegated-work briefs.** A task written in this skeleton is what `subagent-driven-development` extracts into a brief file and what `executing-plans` works from: if a delegated task lacks any field of the block, the brief is not ready to dispatch.

## When to Use

- You have a spec and need to break it into implementable units
- A task feels too large or vague to start
- Work needs to be parallelized across multiple agents or sessions
- You need to communicate scope to a human
- The implementation order isn't obvious

**When NOT to use:** Single-file changes with obvious scope, or when the spec already contains well-defined tasks in this skeleton.

## The Planning Process

### Step 1: Enter Plan Mode

Before writing any code, operate in read-only mode:

- Read the spec and relevant codebase sections
- Identify existing patterns and conventions
- Map dependencies between components
- Note risks and unknowns

**Do NOT write code during planning.** The output is a plan recorded in the task-list target (see Output Files: the kit task ledger or GitHub issues), not implementation.

### Step 2: Identify the Dependency Graph

Map what depends on what. Kit-shaped example — a Frozen Format template change:

```
Template props schema (limits.json)
    │
    ├── Validator + negative tests
    │       │
    │       └── Golden registry update
    │
    └── Scene code consuming the props
            │
            └── Episode sample render using the template
```

Episode-shaped example — an episode stage sequence:

```
Narration text lock
    │
    ├── Voice master
    │       │
    │       └── Scene design (timed to the master)
    │               │
    │               └── Samples ──► owner + cold review ──► (owner gate) full render
    │
    └── Source/claims ledger (feeds captions + description)
```

Implementation order follows the dependency graph bottom-up: build foundations first. The same edges are then written per task as **Blocked by** (Step 4) — the graph is the picture, the per-task field is the enforceable record.

### Step 3: Slice Vertically

Instead of building all the database, then all the API, then all the UI — build one complete feature path at a time:

**Bad (horizontal slicing):**

```
Task 1: Build entire database schema
Task 2: Build all API endpoints
Task 3: Build all UI components
Task 4: Connect everything
```

**Good (vertical slicing):**

```
Task 1: User can create an account (schema + API + UI for registration)
Task 2: User can log in (auth schema + API + UI for login)
Task 3: User can create a task (task schema + API + UI for creation)
Task 4: User can view task list (query + API + UI for list view)
```

Kit/episode form of the same rule: a slice is one complete, verifiable path — "the counter template counts, holds, and passes its golden" is a slice; "all templates' animation code, then all their tests, then all their goldens" is horizontal and is not.

Each vertical slice delivers working, testable functionality. (Tracer-bullet wording, from to-tickets: each slice cuts a narrow but COMPLETE path through every layer; a completed slice is demoable or verifiable on its own; each slice is sized to fit in a single fresh context window; any prefactoring is done first.)

**Wide refactors are the exception** — see the expand–contract pattern under Step 5.

### Step 4: Write Tasks — the mandatory skeleton

Each task follows this structure, whether it lands in the kit task ledger or as a GitHub issue (see Output Files):

```markdown
## Task [N]: [Short descriptive title]

**Description:** One paragraph explaining what this task accomplishes.

**Acceptance criteria:**
- [ ] [Specific, testable condition]
- [ ] [Specific, testable condition]

**Verification:**
- [ ] Tests pass: [the repository's real focused-test command]
- [ ] Build/gate succeeds: [the repository's real build or gate command]
- [ ] Manual check: [description of what to verify]

**Dependencies:** [Task numbers this depends on, or "None"]

**Blocked by:** [Task numbers/titles that must complete before this task can start, or "None — can start immediately"]

**Frontier:** [Yes — every blocker is done, this task is workable now / No — waiting on: <blockers>]

**Interfaces:**
- Consumes: [what this task uses from earlier tasks — exact names, signatures, file paths, record shapes]
- Produces: [what later tasks rely on — exact function names, parameter and return types, files, records]

**Files likely touched:**
- `exact/path/to/file`
- `tests/exact/path/to/test`

**Estimated scope:** [XS / S / M / L / XL — see sizing table]

**Review Focus:** [Optional per task: the input class or failure mode this task's code will meet that its own tests do not exercise — also collected in the plan-level Review Focus block]
```

Field notes:

- **Verification steps carry real commands**, copied from the repo's own docs/gates — never placeholder text like "run the tests". If no command exists for a check, the manual check says exactly what is looked at and what pass looks like.
- **Dependencies vs Blocked by:** Dependencies names what this task needs conceptually; Blocked by is the scheduling edge — the tasks that gate its start. In most tasks they coincide; when they differ (a dependency satisfied by an artifact that already exists), Blocked by is the field executors trust.
- **Frontier** is derived, not aspirational: a task is workable when its blockers are done. Update the field as blockers complete; executors pick work from the frontier, never from behind a blocker.
- **Interfaces** (from writing-plans): a task's implementer sees only their own task; this block is how they learn the names and types neighboring tasks use. Exact signatures, not descriptions of signatures.

Worked mini-example (kit):

```markdown
## Task 3: Counter template holds its final value for 1.0s

**Description:** The Frozen Format counter template rolls to its target and then
holds the final value long enough to read, instead of cutting away on arrival.

**Acceptance criteria:**
- [ ] Final value is on screen, unchanged, for ≥1.0s before the shot ends
- [ ] Roll duration is unchanged from the current template

**Verification:**
- [ ] Tests pass: `python3 -m pytest TOOLCHAIN/FROZEN_FORMAT_V1/tests/test_counter.py -q`
- [ ] Gate succeeds: `python3 TOOLCHAIN/FROZEN_FORMAT_V1/tools/check_render.py <sample>`
- [ ] Manual check: step the rendered sample frame by frame across the hold

**Dependencies:** Task 1 (template props schema)
**Blocked by:** Task 1
**Frontier:** No — waiting on: Task 1

**Interfaces:**
- Consumes: `CounterProps { target: number, rollSeconds: number }` from Task 1
- Produces: template `Counter` with added prop `holdSeconds: number` (default 1.0)

**Files likely touched:**
- `TOOLCHAIN/FROZEN_FORMAT_V1/templates/Counter.tsx`
- `TOOLCHAIN/FROZEN_FORMAT_V1/tests/test_counter.py`

**Estimated scope:** S
```

### Step 5: Order and Checkpoint

Arrange tasks so that:

1. Dependencies are satisfied (build foundation first)
2. Each task leaves the system in a working state
3. Verification checkpoints occur after every 2–3 tasks
4. High-risk tasks are early (fail fast)

Add explicit checkpoints to the task list:

```markdown
## Checkpoint: After Tasks 1–3
- [ ] All tests pass
- [ ] Application builds without errors
- [ ] Core flow works end-to-end
- [ ] Review with human before proceeding
```

**Work the frontier** (from to-tickets): at any moment, the workable set is exactly the tasks whose blockers are all done. For a purely linear chain that means top to bottom. Never start a task behind an unfinished blocker and never treat "mostly unblocked" as unblocked.

**Expand–contract for wide refactors** (from to-tickets): a wide refactor is one mechanical change (rename a shared symbol, retype a field in `limits.json`, rename a template prop) whose blast radius fans across the whole codebase, so a single edit breaks many call sites at once and no vertical slice can land green. Don't force it into a tracer bullet; sequence it as expand → migrate → contract:

1. **Expand:** add the new form beside the old so nothing breaks. One task, blocked by nothing it migrates.
2. **Migrate:** move the call sites over in batches sized by blast radius (per package, per directory, per episode), each batch its own task blocked by the expand, keeping the gates green batch to batch because the old form still exists.
3. **Contract:** delete the old form once no caller remains, in a task blocked by every migrate batch.

When even the batches can't stay green alone, keep the sequence but let them share an integration branch that all block a final integrate-and-verify task; green is promised only there.

## Task Sizing Guidelines

| Size | Files | Scope | Example |
|------|-------|-------|---------|
| **XS** | 1 | Single function or config change | Add a validation rule |
| **S** | 1–2 | One component or endpoint | Add a new API endpoint |
| **M** | 3–5 | One feature slice | User registration flow |
| **L** | 5–8 | Multi-component feature | Search with filtering and pagination |
| **XL** | 8+ | **Too large — break it down further** | — |

Kit/episode readings of the same table: XS = one value in `limits.json` or one gate threshold; S = one template or one script fix with its test; M = one stage slice end to end (e.g. a new scene type: schema + template + test + golden); L = a multi-template or multi-stage change — split unless the split would break the slice; XL = an episode pipeline change spanning stages — always split by stage.

If a task is L or larger, it should be broken into smaller tasks. An agent performs best on S and M tasks.

**When to break a task down further (split triggers):**

- It would take more than one focused session (roughly 2+ hours of agent work)
- You cannot describe the acceptance criteria in 3 or fewer bullet points
- It touches two or more independent subsystems (e.g., auth and billing; in our work: voice and scene design, or kit code and episode assets)
- You find yourself writing "and" in the task title (a sign it is two tasks)
- A reviewer could meaningfully reject one half of it while approving the other half (from writing-plans' task right-sizing: fold setup, configuration, scaffolding and documentation steps into the task whose deliverable needs them; split only where that independent-rejection test passes)

## Plan-Level Blocks (from writing-plans)

Every plan written with this skill carries these two blocks above its task list, in the ledger or plan document:

### Global Constraints

The governing spec's / rules' project-wide requirements — version floors, dependency limits, naming and copy rules, platform requirements, the kit's hard rules that bind this work — one line each, **with exact values copied verbatim from the governing spec/rules**. Every task's requirements implicitly include this section. Do not paraphrase a constraint: a paraphrase is a new value nobody approved. If there is no governing spec, say so in this block; constraints invented at planning time are marked as planning decisions, not quoted as spec.

### Review Focus

The five input classes or failure modes the spec implies but no task's tests exercise that are most likely to bite a person using this software — one line each, naming the input or condition and the behavior a reasonable person would expect, most likely first. The spec is a vision document: it says what the software must do, not everything it will meet, and its silence on an input is not permission for that input to break the program. Write the list here, once, with the spec in front of you. Then, for each line, add the test that pins it to the task that owns the code, in that task's own Verification block. An empty section means you checked and found none, not that you skipped the check. Executors hand this block to the final whole-branch reviewer verbatim.

## Output Files

- **Plan document:** the reasoning that doesn't map onto individual tasks — design decisions, risks, open questions, the dependency graph, Global Constraints, Review Focus. In kit work this lives at the head of the branch's task ledger; for a standalone plan, a markdown file named for the work. Always markdown.
- **Task list:** recorded in the **task list target** (defined below). NOT `tasks/todo.md` — that upstream default does not exist in this operation.

### Task List Target

The task list target is where tasks and checkpoints are recorded. It is defined once, here; every other reference in this skill defers to it.

- **Kit work: the kit task ledger, `docs/ledger/<branch>.md`** (kit rule C12) — one task block per task, in the Step 4 skeleton, with checkpoints as ledger sections every 2–3 tasks. The ledger is also the execution progress record (`subagent-driven-development` / `executing-plans` append completion lines to it), so plan and progress never live in two files.
- **GitHub issues:** where the work is tracked as issues, create one issue per task instead of (not in addition to) ledger task blocks. Map the Step 4 structure onto the issue: acceptance criteria and verification steps in the body, Blocked by via the tracker's native blocking relationship where it has one, otherwise a "Blocked by" section naming the blocking issues, and the ledger/plan keeps an ordered index of issue IDs rather than a duplicate checklist. Publish issues in dependency order (blockers first) so each task's edges can reference real identifiers.
- Record which target is in use at the head of the plan document (e.g. "Tasks tracked in `docs/ledger/<branch>.md`" or "Tasks tracked in GitHub issues #…–#…") so downstream steps and future sessions know where to look.

### Never overwrite an incomplete plan

**Never overwrite an incomplete plan.** Before writing the plan document or the task list, check whether the target already exists and still contains unchecked tasks:

- Same work being replanned (the user asked to revise or extend this plan) → update the existing files in place.
- Different work → **stop and ask.** The unchecked tasks may be mid-build in another session. Do not delete, overwrite, or rename the existing files on your own; present the conflict and let the user decide (finish the old plan first, explicitly discard it, or tell you where the new plan should go).

The same rule applies to the ledger and to GitHub issues: never bulk-close, delete, or renumber another plan's open tasks or issues to make room for new ones. An unchecked plan may be mid-build elsewhere; overwriting it destroys work state that exists nowhere else.

## Plan Document Template

```markdown
# Implementation Plan: [Feature/Project Name]

Source spec: [path to the spec this plan was generated from; omit if no spec]
Tasks tracked in: [ledger path or issue range]

## Overview
[One paragraph summary of what we're building]

## Architecture Decisions
- [Key decision 1 and rationale]
- [Key decision 2 and rationale]

## Global Constraints
[Verbatim from the governing spec/rules, one line each — see Plan-Level Blocks]

## Review Focus
[Five uncovered input classes / failure modes — see Plan-Level Blocks]

## Task List

### Phase 1: Foundation
- [ ] Task 1: ...
- [ ] Task 2: ...

### Checkpoint: Foundation (after every 2–3 tasks)
- [ ] Tests pass, builds/gates clean

### Phase 2: Core Features
- [ ] Task 3: ...
- [ ] Task 4: ...

### Checkpoint: Core Features
- [ ] End-to-end flow works

### Phase 3: Polish
- [ ] Task 5: ...
- [ ] Task 6: ...

### Checkpoint: Complete
- [ ] All acceptance criteria met
- [ ] Ready for review

## Risks and Mitigations
| Risk | Impact | Mitigation |
|------|--------|------------|
| [Risk] | [High/Med/Low] | [Strategy] |

## Open Questions
- [Question needing human input]
```

When tasks live in GitHub issues, keep the Task List section above as an ordered index of issue IDs or links instead of a duplicate checklist. When tasks live in the kit ledger, the ledger IS this document: keep the header blocks (Overview / Global Constraints / Review Focus) at its head and the task blocks as its body.

## Parallelization Opportunities

When multiple agents or sessions are available:

- **Safe to parallelize:** Independent feature slices (frontier tasks with no shared blockers), tests for already-implemented features, documentation
- **Must be sequential:** Database migrations, shared state changes, dependency chains — anything behind a blocker
- **Needs coordination:** Features that share an API contract (define the contract first — in the Interfaces blocks — then parallelize)

## Self-Review (from writing-plans)

After writing the complete plan, look at the spec with fresh eyes and check the plan against it. This is a checklist you run yourself — not a subagent dispatch.

1. **Spec coverage:** Skim each section/requirement in the spec. Can you point to a task that implements it? List any gaps; if a requirement has no task, add the task.
2. **Step scan:** Every task must let its implementer write exactly one reasonable thing: a line that decides nothing ("handle edge cases", "add appropriate validation") is a gap; a function body the signature and tests already determine is a transcript. Fix both.
3. **Type consistency:** Do the types, method signatures, and property names in later tasks' Interfaces match what earlier tasks produce? A function called `clearLayers()` in Task 3 but `clearFullLayers()` in Task 7 is a bug.
4. **Review Focus:** For each line, is there a task whose tests exercise it, pinned in that task's Verification? If not, add the test or keep the line in the plan-level block for the final reviewer.
5. **Edges:** Every Blocked by names a real task in this plan; the frontier at plan time is exactly the tasks with "Blocked by: None"; no cycles.
6. **Proportion:** A plan several times longer than the spec it implements is a transcript of the program, not a plan. Replace bodies with signatures, test names and assertions, and check each task is still unambiguous.

If you find issues, fix them inline. No need to re-review — just fix and move on.

## Common Rationalizations

| Rationalization | Reality |
|---|---|
| "I'll figure it out as I go" | That's how you end up with a tangled mess and rework. 10 minutes of planning saves hours. |
| "The tasks are obvious" | Write them down anyway. Explicit tasks surface hidden dependencies and forgotten edge cases. |
| "Planning is overhead" | Planning is the task. Implementation without a plan is just typing. |
| "I can hold it all in my head" | Context windows are finite. Written plans survive session boundaries and compaction. |
| "The old plan is stale, I'll just replace it" | Unchecked tasks may be mid-build in another session. Overwriting them destroys work state that exists nowhere else. Stop and ask. |
| "Blocked by is just Dependencies restated — skip it" | Dependencies describe; Blocked by schedules. The frontier is computed from Blocked by, and executors start blocked work when the field is missing. |
| "I'll paraphrase the constraints so they read better" | A paraphrased constraint is a new value nobody approved. Global Constraints are copied verbatim or marked as planning decisions. |

## Red Flags

- Starting implementation without a written task list
- Overwriting a plan, ledger, or task list that still has unchecked tasks for different work, without asking
- Writing tasks to `tasks/todo.md`, or scattering tasks across both a ledger and issues as duplicate checklists
- A delegated-work brief whose task lacks any field of the Step 4 skeleton
- Tasks that say "implement the feature" without acceptance criteria
- No verification steps in the plan, or verification steps without real commands
- All tasks are XL-sized
- No checkpoints between tasks (checkpoints belong every 2–3 tasks)
- Dependency order isn't considered; Blocked by / Frontier fields missing or stale
- A wide refactor forced into a single vertical slice instead of expand–contract
- Global Constraints paraphrased instead of copied verbatim from the governing spec/rules

## Verification

Before starting implementation, confirm:

- [ ] Every task has acceptance criteria
- [ ] Every task has a verification step with real commands
- [ ] Every task has Interfaces (Consumes/Produces), Files likely touched, and an XS–XL size with no L/XL left unsplit without a recorded reason
- [ ] Task dependencies are identified and ordered correctly; every task has Blocked by, and Frontier is accurate at plan time
- [ ] A wide refactor, if any, is sequenced expand → migrate (blast-radius batches) → contract
- [ ] The plan carries Global Constraints copied verbatim and a Review Focus block with each line pinned to an owning task's test or kept for the final reviewer
- [ ] Tasks are recorded in the task list target (kit task ledger or GitHub issues) — not `tasks/todo.md`
- [ ] No pre-existing incomplete plan was overwritten without explicit user confirmation
- [ ] No task touches more than ~5 files without being split or justified
- [ ] Checkpoints exist every 2–3 tasks and between major phases
- [ ] The human has reviewed and approved the plan
