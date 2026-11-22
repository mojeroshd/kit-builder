---
name: executing-plans
description: Use when executing an implementation plan in the current session as the implementer yourself, when the owner chose inline execution, when no subagent tool is available, or when the work is well-specified, low-risk kit work that does not need a per-task implementer and reviewer pair.
---

# Executing Plans

> Adapted 2026-11-22 from Jesse Vincent's (obra) `obra/superpowers` (MIT) —
> https://github.com/obra/superpowers/blob/main/skills/executing-plans/SKILL.md
> The completion contract, the progress ledger, the `Ruling:` line, and the single
> final whole-branch review are upstream, verbatim in substance. What changed is
> listed in `ADAPTATION.md`: the superpowers script paths are stripped (extractions
> are done in our tooling or by hand), the plan/ledger home is the kit task ledger,
> the final review routes through our doubt/cold-review machinery, and our standing
> stops override upstream's "rulings, not stalls."

## Overview

Execute the plan yourself, task by task, in this session: no implementer subagent per task, no reviewer per task. One fresh-context review of the whole branch at the end.

**Why inline:** Subagent-driven development pays for a fresh implementer and a fresh reviewer on every task, each re-reading the codebase from zero. Inline execution pays for one context (yours) plus one reviewer at the end. What it gives up is a fresh context per task and a second pair of eyes per task. This skill keeps what those two things bought, by other means: the brief is the spec, the ledger is your memory, TDD is the per-task gate, and the final reviewer is the second pair of eyes.

**Core principle:** The plan already did the thinking. Execute it exactly, prove each step with a test you watched fail and then pass, and leave a record that survives your own forgetting.

**Scope — read this first.** This skill is for **well-specified, low-risk kit work only**: tasks in the `planning-and-task-breakdown` skeleton with real verification commands, a bounded diff, and no stage-gate, gate-machinery, or perceptual-artifact judgment in the loop. Anything larger, riskier, or less specified goes to `subagent-driven-development` (per-task implementer + two-verdict review) or back to planning. When in doubt about the scope, that doubt is the answer: do not run it inline.

**Narration:** between tool calls, narrate at most one short line — the ledger and the tool results carry the record.

**Continuous execution:** Do not pause to check in with your human partner between tasks. They chose inline execution to spend less, not to answer "should I continue?" after every task. Execute all tasks from the plan without stopping — subject to the stops below, which are not check-ins.

**Rulings, not stalls — inside already-approved work only.** Conflicts, ambiguities, plan defects — decide them. The spec is the binding authority, the plan is its argument, and your judgment settles what neither answers. Record every decision in the ledger as `Ruling: <what you decided> — <why> — <what it costs if wrong>`, and keep going. Deviating from the plan without a ledgered ruling is a decision made in secret.

**Our standing stops OVERRIDE "rulings, not stalls."** No ruling — however well-reasoned, however small the apparent cost if wrong — carries work past: the **samples checkpoint** (production stops at the test-sample stage and waits for the owner's and the cold reviewers' flaws), the **five owner gates (kit C16)**, **full-render permission** (a full render runs only with the owner's explicit permission), or the **autonomy suspension** in force since 2026-11-20 (no full render, upload, or automatic continuation until the owner declares a stable method). At any of those, work stops regardless of any ruling. See Stops.

## When to Use

- You have a written plan (the kit task ledger, in the `planning-and-task-breakdown` skeleton) and the owner chose inline execution at the handoff.
- Your harness has no subagent tool. Never fabricate a dispatch; run the plan here.
- The work is well-specified, low-risk kit work within the scope above.
- Tasks are mostly independent — the same precondition as `subagent-driven-development`.

A fully specified plan makes inline execution transcription plus testing: it runs well on a mid-tier session model, and the one place the most capable model earns its cost is the final review, which this skill dispatches separately. Tell your human partner so when they choose inline.

Prefer `subagent-driven-development` when the owner wants a review gate on every task, or when the plan is long enough that its later tasks would run on a compacted context. Inline execution over a long plan still works — the ledger is what makes it recoverable — but the last tasks get the least of you.

## The Process

Per task, in order:

1. Setup (once): verify the workspace, check the ledger, read plan + spec, pre-flight scan, load TDD.
2. Take the task: extract/read its brief, record BASE.
3. Work the steps in order: TDD, run every verification, read every output, compare against each `Expected:`.
4. Commit as the plan's commit steps say.
5. Meet the completion contract, then write the completion line to the ledger and mark the todo complete.
6. Repeat until no tasks remain, then the final whole-branch review, its single fix pass, and finish.

## Setup

Ensure the work happens in an isolated workspace: use the kit house rule — main-branch work goes through a temporary worktree from `origin/main` — or verify the existing isolation. Never start implementation on a main/master branch without the owner's explicit consent.

Conversation memory does not survive compaction. An inline executor that loses its place re-implements tasks whose commits already exist — the same failure as a controller re-dispatching them, paid for in your own context. Track progress in a ledger file, not only in todos. Harness todos are a live view; the ledger is the record.

The ledger is shared with `subagent-driven-development` — same file, same format — so a plan can change executors mid-flight and the new one resumes from the same ledger.

- **The ledger home is the kit task ledger:** `docs/ledger/<branch>.md` in the repo being worked (kit rule C12). There is no separate plan workspace. Another branch's ledger is never yours to read or write.
- Check for this branch's ledger at setup. If its head names your plan/branch, tasks with a `Task <N>: complete` line are DONE — do not redo them; resume at the first task without one. Their commits exist in git even when your context no longer remembers making them: after compaction, trust the ledger and `git log` over your own recollection. A ledger that names a different branch or plan is another run's progress: leave it and start your own, fresh.
- Create the ledger with its identity as the first line: `# Ledger — branch: <branch> — plan: <plan/spec source>`.

Read the plan once, note its context and Global Constraints, and create a todo per task. If the plan names a Spec, read that too: the spec is the authority the plan argues from, and conflicts inside the plan resolve against it. A plan with no reachable spec gets a ledger note saying so — rulings made without one are provisional.

**REQUIRED SUB-SKILL:** load our installed `tdd` skill now, before Task 1. It governs every step of every task below; a plan whose steps already say "write the failing test first" does not exempt you from reading it.

Before Task 1, scan the plan for conflicts between tasks. The plan's Interfaces blocks tell you where to look: for every task that consumes what an earlier task produces, one ledger row — the two tasks, what one produces against what the other consumes, and what you found. Tasks that share nothing get no row; a plan whose tasks share nothing gets the single line `Pre-flight: no shared interfaces`. Rule on each conflict a row surfaces with the spec as the binding authority, record the ruling beside its row, and start Task 1. Each task's own text is checked when you read its brief, not here.

## The Task Loop

Everything you print, and every tool result, stays resident in your context for the rest of the session. Redirect long test output to a file in the run's working directory and read its tail; read a brief, not the whole plan.

### 1. Take the task

- Extract the task's brief by hand or with our own tooling: the task's full block from the ledger (the `planning-and-task-breakdown` skeleton — description, acceptance criteria, verification with real commands, Interfaces, Global Constraints), written or read as the single source for this task. There is no `task-start` script; the extraction is a read, not a tool dependency.
- Record BASE before starting: `git rev-parse HEAD` (or the equivalent recorded state where the work is not a git range). BASE is what the review range is cut from, never `HEAD~1`.
- Read the brief for every task, including ones you remember from setup: what you remember is a summary, the brief has the exact values, signatures, and test cases.
- Mark the task's todo in_progress.

Every tool call is a turn that re-reads your whole context. Bookkeeping rides along with work — a ledger append in the same call as the commit, never in a call of its own.

### 2. Work the steps

The plan's steps are already in RED-GREEN order; follow them in that order under the `tdd` skill, loaded at setup. A test step's code is written first and run first. Watching it fail is a step, not a formality — a test that passes before the implementation exists is a finding about the test.

Every step that runs a command has an `Expected:` line. Run the command, read its output, and compare. Three outcomes:

- **Matches.** Next step.
- **The code is wrong.** Use our installed `diagnosing_bugs` skill. Find the cause; never patch the symptom to make the step's output match. (Its bar is stricter than upstream's debugging skill: no fix before a deterministic red repro of the exact symptom.)
- **The plan is wrong** — a step contradicts the spec, an interface from an earlier task doesn't match what this task consumes, a command that cannot work. Rule on the smallest change that satisfies the spec, ledger it as `Task <N>: Ruling: <finding> — <what you decided and why> — <cost if wrong>`, and continue. The ruling is carried, not remembered: later tasks that touch the same interface read it from the ledger. A ruling never carries the work past a standing stop (see Stops): if the "smallest change" crosses one, the task stops there instead.

Commit as the plan's commit steps say. A task that spans several commits is fine; BASE is what the review range is cut from, never `HEAD~1`.

### 3. The completion contract

Before a task's ledger line, all of the following are true, with evidence in this session — not inferred from the diff looking right:

- Every test the brief names exists and ran in this task, and you read the output.
- The final test run for the task passed — the completion step (§4) is that run, and it writes the command and result into the ledger line.
- Every `Expected:` line in the brief was compared against real output.
- Every deviation from the brief has a `Ruling:` line in the ledger.

**REQUIRED SUB-SKILL:** our installed `verification-before-completion` skill governs the claim. If any item is missing, the task is not complete: finish it.

### 4. Complete the task

Run the test command the brief names for the whole task, yourself, and read the output. (Upstream ran this through a `task-done` script; here the run is done in our tooling or by hand — what matters is the evidence rule, not the wrapper.) Only if the tests pass, append the completion line to the ledger, in the same message as the commit bookkeeping:

`Task <N>: complete (commits <base7>..<head7>, tests: <command> → <result>)`

A failing run records nothing; the task is not complete. When it records, mark the todo complete and take the next task.

## Final Review

Build the review package by hand or with our own tooling — `git log --oneline <MERGE_BASE>..HEAD`, `git diff --stat`, and `git diff -U10` for the range (MERGE_BASE = the commit the branch started from, e.g. `git merge-base main HEAD`), redirected to one uniquely named file — and review from that file. There is no `review-package` script.

**This is ONE fresh whole-branch review, routed through our existing doubt/cold-review machinery — not a new review seat.** Concretely: dispatch a fresh-context reviewer subagent under the `doubt-driven-development` skill's Step 3 discipline (adversarial prompt, ARTIFACT + CONTRACT only, no CLAIM, no session history), on the most capable available model — the whole-branch review is a judgment task. Give it: the package path, the plan and spec paths, the plan's Review Focus section verbatim if it has one (the input classes and failure modes the plan's tests do not exercise — the reviewer checks each deliberately), and a pointer to the ledger's `Ruling:` lines so it can weigh the calls you made. Specify the model explicitly; an omitted model inherits the session's, which may not be the most capable. This is the one fresh context the whole run buys. Do not skip it, and do not replace it with your own read of the diff. For a perceptual artifact (a rendered sample, a mix, a thumbnail), the reviewer is instead one of the standing cold-review routes named in `doubt-driven-development` — same rule: no new seat, no new channel.

**Without a subagent tool:** perform that review yourself against the package, as a separate pass after the last task's ledger line, following the same adversarial prompt. Write `Final review: self-review (no subagent tool)` to the ledger, and say so in your final message: a self-review by the author is weaker than a fresh reviewer, and the owner decides whether that is enough before merge.

Sort the findings before you act on any of them. The reviewer's severity labels are advice; the gate is yours. Its "Declined to judge" list is yours too: every line there is a ruling you make and ledger, exactly like a plan conflict — `Final: Ruling: <behavior the reviewer set aside> — <what a reasonable person using this software gets, and why that stands or why it is now a finding> — <cost if wrong>`. Re-grade first, by effect: the spec is a vision document, and a finding's grade is what a reasonable person using this software gets if it ships, not whether the spec names the input that triggers it — a reviewer who set a finding at Minor because the spec was silent has graded the spec, not the effect. Then:

- **Critical and Important** enter the fix pass.
- **Minor** goes to the ledger as `Final: minor (deferred): <one-liner>` and to your final message under "Deferred minors". Minors never enter the fix pass, and never become rulings — a ruling is a decision about a conflict, not a note that you declined a polish suggestion.

Fix the Critical and Important findings yourself — you are the implementer here — in ONE pass. Each fix is verified by TDD, not by a second reviewer: write the test that reproduces the finding, watch it fail, make it pass, then run the whole suite. Record each in the ledger as `Final: fixed <finding> — <test name> RED→GREEN, suite <N>/<N>`. A fix without a test that failed first is not verified; a suite that is not green after the pass means the pass is not over. Do not dispatch a re-review: it would re-read a diff whose covering tests already answer "addressed" and whose suite run already answers "broke nothing".

A finding you decide not to fix is a ruling — `Final: Ruling: <finding> — <why the code stands> — <cost if wrong>` — and reaches the owner in the rulings list. There is no second fix pass.

## Finish

Before you delete anything, collect every ledger line containing `Ruling:` into your final message under "Rulings I made", in the order you made them, each with what it costs if wrong, and every `minor (deferred)` line under "Deferred minors". Both lists are exhaustive. Your final message is the only place the decisions you took on the owner's behalf — and the findings you chose not to act on — reach them.

**Finishing is owner-gated where our standing stops say so.** Upstream deleted the plan workspace when the final review was clean and handed off to a branch-finishing skill; here there is no per-plan workspace to delete (the ledger stays as the record), and no merge, publish, full render, or passage of the samples checkpoint happens on this skill's authority. When the final review is clean and its fixes are committed, report — rulings and deferred minors included — and stop at the gate that applies. The kit house route (task branch → temporary worktree from `origin/main` → merge-and-delete) runs only when the owner-gated step is cleared.

## Stops

These stop you — and, for items 5–6, **no ruling overrides them**:

1. An irreversible or destructive operation.
2. A security-sensitive action.
3. A side effect outside this worktree that norms say you ask about first (a merge, a push to a shared branch, a publish).
4. A plan so broken that every path forward is a guess.
5. **The samples checkpoint** — production stops at the test-sample stage and waits for the owner's and the cold reviewers' flaws.
6. **The five owner gates (kit C16), full-render permission, and the autonomy suspension** — a full render, an upload, or any automatic continuation past a gated stage runs only on the owner's explicit word, regardless of any ruling recorded in the ledger.

For those, stop and ask.

## Common Rationalizations

| Excuse | Reality |
|--------|---------|
| "I remember what Task N says" | You remember a summary. The brief has the exact values. Read it. |
| "The plan's code is right, skip watching the test fail" | A test you never saw fail proves nothing. It is one step. Run it. |
| "I'll run the full suite at the end instead of per step" | Per-step runs are how you learn which step broke it. The end-of-task run is the contract, not a substitute. |
| "The plan is wrong here, I'll just do the right thing" | Do the right thing and ledger the ruling. Unledgered deviation is a decision made in secret. |
| "I'll write the ledger lines after a few tasks" | Compaction does not wait for a convenient moment. One line per task, in the same message as the commit. |
| "Let me check in before the next task" | They chose inline to spend less. Progress prompts spend their time instead. Only the stops stop you. |
| "I read my own diff carefully; the final reviewer is redundant" | Same author, same blind spots. The reviewer is the only fresh context this run buys. |
| "Tests should pass, the change was trivial" | "Should" is not evidence. The contract requires the command and its output. |
| "Subagents are slow and expensive, I'll skip the final review too" | Inline already removed the per-task reviewers. One review of the whole branch is the floor, not the ceiling. |
| "The reviewer said Minor, so it's Minor" | The label graded the spec's silence. Grade what the person gets. Re-grade, then gate. |
| "The fix is obvious, no need for a failing test first" | The failing test is the only proof the finding was real and is now gone. Without it you have a diff and a hope. |
| "I'll fix the minors too while I'm in there" | Every minor you fix is a test, a fix, and a suite run your partner did not ask for. Ledger them; your partner decides. |
| "My ruling covers this gate — it's low-risk" | Standing stops are not ruling material. The samples checkpoint, the five owner gates (C16), full-render permission and the autonomy suspension stop work regardless of any ruling. |
| "This is basically low-risk, inline is fine" | The scope is well-specified, low-risk kit work. If you have to argue the work into the scope, it belongs in `subagent-driven-development`. |

## Verification

Before claiming a run complete:

- [ ] The work was in scope: well-specified, low-risk kit work, executed inline by the coordinator with no per-task implementer/reviewer pair
- [ ] The ledger (`docs/ledger/<branch>.md`) was checked at setup; no completed task was redone
- [ ] Every task's brief was read, BASE was recorded before it, and every `Expected:` line was compared against real output
- [ ] Every task met the completion contract (named tests ran and were read, final run passed, deviations ledgered) before its completion line was written
- [ ] Every mid-run call is a ledgered `Ruling: <decision> — <why> — <cost if wrong>` line
- [ ] Exactly one fresh whole-branch review ran, routed through `doubt-driven-development` / the cold-review routes — not a new review seat, and not the author's own read (or, without a subagent tool, a ledgered self-review declared as such)
- [ ] Critical/Important findings got one TDD-verified fix pass with a green suite; minors are ledgered as deferred, not fixed
- [ ] The final message lists every ruling and every deferred minor, exhaustively
- [ ] No standing stop was crossed on a ruling: samples checkpoint, five owner gates (C16), full-render permission, autonomy suspension
