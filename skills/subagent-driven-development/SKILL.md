---
name: subagent-driven-development
description: Use when executing an implementation plan with independent tasks in the current session, when a written plan or kit task ledger is ready to be worked task by task by delegated implementers, or when delegated work needs a per-task review gate before the next task starts.
---

# Subagent-Driven Development

> Adapted 2026-11-22 from Jesse Vincent's (obra) `obra/superpowers` (MIT) —
> https://github.com/obra/superpowers/blob/main/skills/subagent-driven-development/SKILL.md
> The brief/report contract, the BASE rule, the two-verdict task review, the capped
> fix loop with parked-with-ruling exits, and the compaction-proof ledger are upstream,
> verbatim in substance. What changed is listed in `ADAPTATION.md`: all Claude Code /
> superpowers machinery (the `sdd-workspace`, `task-brief` and `review-package`
> scripts, superpowers plan formats, and the bundled prompt/reference files) is
> replaced by our runtime's delegation — self-contained subagent briefs and the kit
> task ledger (`docs/ledger/<branch>.md`, kit rule C12) as the plan/ledger home.

## Overview

Execute plan by dispatching a fresh implementer subagent per task, a task review (spec compliance + code quality) after each, and a broad whole-branch review at the end.

**Why subagents:** You delegate tasks to specialized agents with isolated context. By precisely crafting their instructions and context, you ensure they stay focused and succeed at their task. They should never inherit your session's context or history — you construct exactly what they need. This also preserves your own context for coordination work.

**Core principle:** Fresh subagent per task + task review (spec + quality) + broad final review = high quality, fast iteration

**Narration:** between tool calls, narrate at most one short line — the ledger and the tool results carry the record.

**Continuous execution:** Do not pause to check in with your human partner between tasks. Execute all tasks from the plan without stopping. The only reasons to stop are the named stops below, or all tasks complete. "Should I continue?" prompts and progress summaries waste their time — they asked you to execute the plan, so execute it.

**Rulings, not stalls — inside already-approved work only.** A running plan does not wait on a human for calls that sit inside work the owner has already approved. Conflicts, ambiguities, plan defects, a cap you would have asked to exceed — decide them. The spec is the binding authority, the plan is its argument, and your judgment settles what neither answers. Record every decision in the ledger as `Ruling: <what you decided> — <why> — <what it costs if wrong>`, and keep going. A wrong ruling costs rework your human partner can see and undo; a session parked on a question costs their whole day and buys nothing.

This rule never overrides an owner gate. The stops below include merges, publishes, full renders, and the samples checkpoint: those remain owner-gated stops regardless of any ruling, and the autonomy suspension in force since 2026-11-20 stops work at the test-sample stage until the owner declares a stable method.

## When to Use

- Have an implementation plan or a kit task ledger, and its tasks are mostly independent.
- The owner has not chosen inline execution (that is `executing-plans`), and a subagent tool is available.

If there is no plan, do not start here — plan first (`planning-and-task-breakdown`). If tasks are tightly coupled, execute manually or re-plan. If the owner chose inline, or no subagent tool exists, use `executing-plans`.

**vs. Executing Plans (inline):**

- Fresh subagent per task (no context pollution) instead of one context doing every task
- Review after each task (spec compliance + code quality) instead of only at the end
- Costs a fresh context per task and per review; inline costs one context plus one final reviewer
- Both share the same plan home — the kit task ledger — and the same ledger discipline

## The Process

Per task, in order:

1. Setup (once): verify the workspace, check the ledger, read the plan, run the pre-flight scan.
2. Record BASE, write the brief file, dispatch the implementer.
3. Handle the report (statuses below).
4. Review the task — two separate verdicts, spec compliance first, then quality.
5. If the review fails: the fix loop (capped; see below). If it passes, or every open finding is parked with a ruling at the cap: complete the task in the ledger.
6. Repeat until no tasks remain, then the final whole-branch review and finish.

## Setup

Ensure the work happens in an isolated workspace: use the kit house rule — main-branch work goes through a temporary worktree from `origin/main` — or verify the existing isolation. Never start implementation on a main/master branch without the owner's explicit consent.

Conversation memory does not survive compaction. In real sessions, controllers that lost their place have re-dispatched entire completed task sequences — the single most expensive failure observed. Track progress in a ledger file, not only in todos.

- **The ledger home is the kit task ledger:** `docs/ledger/<branch>.md` in the repo being worked (kit rule C12). That file is both the plan of record for the run and the progress ledger. There is no separate plan workspace and no per-plan scratch directory; another branch's ledger is never yours to read or write.
- Check for this branch's ledger before dispatching anything. If one exists, read it first: tasks with a `Task <N>: complete` line are **done — never re-dispatch them**. Resume at the first task without a completion line. The ledger is your recovery map: the commits it names exist in git even when your context no longer remembers creating them. After compaction, trust the ledger and `git log` over your own recollection.
- Create the ledger with its identity as the first line: `# Ledger — branch: <branch> — plan: <plan/spec source>`.
- A ledger whose first line names a different branch or plan is another run's progress: leave it and start your own.

Read the plan once, note its context and Global Constraints, and create a todo per task. If the plan names a Spec, read that too: the spec is the authority the plan argues from, and conflicts inside the plan resolve against it. A plan with no reachable spec gets a ledger note saying so — rulings made without one are provisional.

Before dispatching Task 1, run a pre-flight conflict scan: for every task that consumes what an earlier task produces, one ledger row — the two tasks, what one produces against what the other consumes, and what you found. Tasks that share nothing get no row; a plan whose tasks share nothing gets the single line `Pre-flight: no shared interfaces`. Rule on each conflict the scan surfaces with the spec as the binding authority, record the ruling beside its row, and start Task 1.

## Model Selection

Use the least powerful model that can handle each role to conserve cost and increase speed.

**Mechanical implementation tasks** (isolated functions, clear specs, 1-2 files): use a fast, cheap model. Most implementation tasks are mechanical when the plan is well-specified.

**Integration and judgment tasks** (multi-file coordination, pattern matching, debugging): use a standard model.

**Architecture and design tasks**: use the most capable available model. The final whole-branch review is one of these — dispatch it on the most capable available model, not the session default.

**Review tasks**: choose the model with the same judgment, scaled to the diff's size, complexity, and risk. A small mechanical diff does not need the most capable model; a subtle concurrency change does. Scoped re-reviews of small fix diffs take a cheap-to-mid tier.

**Fix-loop escalation (rounds 4–5)**: use a model at least one tier above the implementer that got stuck.

**Always specify the model explicitly when dispatching a subagent.** An omitted model inherits your session's model — often the most capable and most expensive — which silently defeats this section.

**Turn count beats token price.** Wall-clock and context cost scale with how many turns a subagent takes, and the cheapest models routinely take 2–3× the turns on multi-step work — costing more overall. Use a mid-tier model as the floor for reviewers and for implementers working from prose descriptions. When the task's plan text contains the complete code to write, the implementation is transcription plus testing: use the cheapest tier for that implementer. Single-file mechanical fixes also take the cheapest tier.

**Task complexity signals (implementation tasks):**

- Touches 1–2 files with a complete spec → cheap model
- Touches multiple files with integration concerns → standard model
- Requires design judgment or broad codebase understanding → most capable model

## The Task Loop

**Small same-shape work:** when the plan lists several small edits of the same kind across files, batch them into one dispatch where one brief can state the shared shape and the per-file differences, instead of one implementer per file.

Everything you paste into a dispatch prompt — and everything a subagent prints back — stays resident in your context for the rest of the session and is re-read on every later turn. Hand artifacts over as files.

**Waiting on dispatched subagents:** never poll a wait interface with short timeouts, and never sit in one silent, open-ended wait either. While you have local work — ledger updates, preparing the next brief, reading reports — keep working; child results arrive on their own. When you are genuinely idle, wait in bounded stretches, and between stretches post one line of status and reconcile your live children: list them, and chase any that finished without reporting. A bounded stretch keeps nearly all of a long wait's efficiency while guaranteeing a stuck or lost child is noticed within minutes, not at the end of the session.

### 1. Dispatch the implementer

Record BASE (`git rev-parse HEAD`, or the equivalent recorded state — branch + HEAD SHA + any uncommitted-state note — where the work is not a git range) before dispatching — the review package and fix-round diffs need it.

- **Task brief — the single source of requirements.** Before dispatching an implementer, write the task's full text to a brief file, by hand or with our own tooling: extract the task block from the ledger/plan exactly, including its acceptance criteria, verification steps, Interfaces and Global Constraints (the `planning-and-task-breakdown` skeleton). The brief file lives alongside the ledger or in the run's working directory, named for the task (`task-N-brief.md`). Compose the dispatch so the brief stays the single source of requirements. Your dispatch should contain: (1) one line on where this task fits in the project; (2) the brief path, introduced as "read this first — it is your requirements, with the exact values to use verbatim"; (3) interfaces and decisions from earlier tasks that the brief cannot know; (4) your resolution of any ambiguity you noticed in the brief; (5) the report-file path and report contract. Exact values (numbers, magic strings, signatures, test cases) appear only in the brief. Never make a subagent read the whole plan file.
- **The brief is self-contained.** Our runtime's subagents start isolated, with no inherited transcript: everything the implementer needs — task, interfaces, global constraints, report contract, the no-subagents rule below — must be in the dispatch or in the brief file it points to. Nothing may rely on "as discussed earlier."
- **Report file:** name the implementer's report file after the brief (brief `…/task-N-brief.md` → report `…/task-N-report.md`) and put it in the dispatch prompt. **The implementer writes the full report there and returns only status, commits, a one-line test summary, and concerns.** The full report never comes back through the dispatch return.
- A dispatch prompt describes one task, not the session's history. Do not paste accumulated prior-task summaries ("state after Tasks 1–3") into later dispatches — a real session's dispatch hit 42k chars of which 99% was pasted history. A fresh subagent needs its task, the interfaces it touches, and the global constraints. Nothing else.
- The dispatch carries the no-subagents contract: the implementer never dispatches subagents — not helpers, and never a reviewer. Review arrives from you, after the report. In real sessions, every reviewer a worker spawned duplicated the task review the controller dispatched anyway — a full extra review seat per task.
- If an earlier task parked a finding in the area this task touches, carry a pointer to that ledger entry in the dispatch.
- Record the implementer's agent identity from the dispatch result — fix-loop rounds 1–3 resume this agent.
- Never dispatch multiple implementation subagents in parallel (conflicts).

### 2. Handle the report

Implementer subagents report one of four statuses. Handle each appropriately:

**DONE:** Build the review package by hand or with our tooling — `git log --oneline <BASE>..HEAD`, `git diff --stat <BASE>..HEAD`, and `git diff -U10 <BASE>..HEAD`, redirected to one uniquely named file — then dispatch the task reviewer with that file's path. BASE is the commit you recorded before dispatching the implementer — never `HEAD~1`, which silently drops all but the last commit of a multi-commit task.

**DONE_WITH_CONCERNS:** read the report file before reviewing. Concerns about correctness or scope must be addressed before review; observations (noted, not blocking) are ledgered and the task proceeds to review.

**NEEDS_CONTEXT:** provide the missing context named in the report and re-dispatch (resume the same agent where the runtime allows). Missing context is a brief defect — note it for the next brief.

**BLOCKED:** read the blocker. If it is context, treat as NEEDS_CONTEXT. If it is task size, split the task in the ledger and re-brief. If it is a plan defect, rule on it in the ledger or escalate. Never re-dispatch the identical brief and hope.

If the implementer asks questions — before starting or mid-task — answer clearly and completely, provide additional context if needed, and don't rush it into implementation.

### 3. Review the task — two verdicts, two separate passes

Per-task reviews are task-scoped gates. The broad review happens once, at the final whole-branch review. Never skip the task review, and never accept a report missing either verdict — **spec compliance AND task quality are both required, as separate passes** (our AGENTS.md two-stage review: review subagent output first for spec compliance — exactly what the brief required, nothing missing, nothing extra — then, as a separate pass, for quality; a pass in one stage does not substitute for the other). Implementer self-review never replaces the task review; both are needed.

- Hand the reviewer its diff as a file: the review package built above (or, for non-git work, the changed files plus the recorded BASE state). The output never enters your own context, and the reviewer sees the commit list, stat summary, and full diff with context in one read. Never dispatch a task reviewer without a diff file.
- **Reviewer inputs:** the task reviewer gets three paths — the same brief file, the report file, and the review package — plus the global constraints that bind the task.
- The global-constraints block you hand the reviewer is its attention lens. Copy the binding requirements verbatim from the plan's Global Constraints section or the spec: exact values, exact formats, and the stated relationships between components ("same layout as X", "matches Y"). The constraints block is for what THIS project's spec demands; the review method itself (spec first, quality second) is this skill's, not the brief's, to state.
- Do not add open-ended directives like "check all uses" or "run race tests if useful" without a concrete, task-specific reason.
- Do not ask a reviewer to re-run tests the implementer already ran on the same code — the implementer's report carries the test evidence.
- Do not pre-judge findings for the reviewer — never instruct a reviewer to ignore or not flag a specific issue. If you believe a finding would be a false positive, let the reviewer raise it and adjudicate it in the review loop. If the prompt you are writing contains "do not flag," "don't treat X as a defect," "at most Minor," or "the plan chose" — stop: you are pre-judging, usually to spare yourself a review loop.
- If the reviewer reports "⚠️ Cannot verify from diff" items, you verify them yourself against the artifact before you mark the task complete: check the claim in the code or output, ledger what you found, and treat a confirmed gap as a review failure that enters the fix loop.

### 4. The fix loop — capped, with parked-with-ruling exits

The loop triggers when the review reports spec ❌, any Critical or Important finding, or a ⚠️ item you confirmed as a real gap.

- **Hard cap: 5 rounds.** Rounds 1–3 resume the original implementer. Rounds 4–5 escalate: a model at least one tier above the implementer that got stuck. Past the cap, rounds don't converge — the failure is structural. Adjudicate and route; do not run a sixth round.
- Each round: send the implementer the specific findings (not the whole review conversation), the fix is implemented and tested, and the round ends with a **scoped re-review** of the fix diff only — scoped re-reviews verify fixes; they cannot wander. New findings on untouched code go to the ledger, not the loop.
- Every round writes a ledger line: `Task <N>: fix round <R> — <findings addressed> — <re-review verdict>`.
- **Parked-with-ruling exit:** when the cap trips, every still-open finding is either fixed or **parked**: ledgered as `Task <N>: parked — <finding> — Ruling: <decision> — <why> — <cost if wrong>`, and the task completes as parked (see §5). A task that cannot pass is parked with a recorded ruling — **never silently dropped, and never infinitely retried**. Silent discards are forbidden: you adjudicate only at the cap, and every ruling is a ledger entry.
- A finding you believe is wrong is not dropped either: it is adjudicated at the cap with its ruling, exactly like a finding you accept but defer.

### 5. Complete the task

When the review comes back clean — or every open finding is parked with a ruling at the cap — append the completion line to the ledger in the same message as your other bookkeeping:

- `Task <N>: complete (commits <base7>..<head7>, review clean)`
- `Task <N>: complete (commits <base7>..<head7>, <K> parked)` after a tripped breaker

Then mark the todo complete and move on. Never move to the next task while the review has open Critical/Important issues that are neither fixed nor parked-with-ruling at the cap.

## Final Review

When every task is complete, dispatch ONE fresh whole-branch review: the most capable available model, the full branch range (merge-base to HEAD) as a review-package file built the same way as the per-task packages, the plan and spec paths, the plan's Review Focus section verbatim if it has one, and a pointer to the ledger's `Ruling:` lines so the reviewer can weigh the calls you made.

Then: Critical/Important findings get ONE fix wave — each fix verified, the suite green after it — with fixes ledgered. Minor findings go to the ledger as deferred, not into the fix wave. A finding you decide not to fix is a ruling, ledgered in the same `Ruling:` format, and reaches the owner in the final report.

Before finishing, collect every ledger line containing `Ruling:` and every parked/deferred line into the final report, in the order they were made. The final report is the only place decisions taken on the owner's behalf reliably reach them.

**Finishing is owner-gated.** This skill does not merge, publish, push to a shared branch, render in full, or pass the samples checkpoint on its own authority: those are the standing stops. When the final review is clean, report and stop at the gate that applies; the kit house route (task branch → temporary worktree from `origin/main` → merge-and-delete) runs only when the owner-gated step is cleared.

## Stops

Only these stop a run:

1. An irreversible or destructive operation.
2. A security-sensitive action.
3. A side effect outside this worktree that norms say you ask about first (a merge, a push to a shared branch, a publish).
4. A plan so broken that every path forward is a guess.
5. **Our standing stops, which override "rulings, not stalls":** the samples checkpoint, the owner gates, full-render permission, and the autonomy suspension — work stops there regardless of any ruling.

For those, stop and ask.

## Common Rationalizations

| Excuse | Reality |
|--------|---------|
| "Close enough on spec compliance" | Reviewer found spec gaps = not done. Fix or hit the cap and adjudicate — those are the only exits. |
| "I'll fix it myself, dispatching is overhead" | Controller fixes pollute your context and skip review. Resume the implementer. |
| "One more round will converge" | Past the cap, rounds don't converge — the failure is structural. Adjudicate and route. |
| "The reviewer will just find something new anyway" | Scoped re-reviews verify fixes; they cannot wander. New findings on untouched code go to the ledger, not the loop. |
| "This finding is obviously wrong, I'll drop it" | You adjudicate only at the cap, and every ruling is a ledger entry. Silent discards are forbidden. |
| "The fix was small, skip the re-review" | Unreviewed fixes are how regressions land. Every round ends with a scoped re-review. |
| "Reviews slow the loop down" | The loop without reviews is just unverified churn. Reviews are the loop's brakes and steering. |
| "Ledger bookkeeping is overhead" | The ledger is what survives compaction. Controllers without one have re-dispatched entire completed task sequences. |
| "The implementer spawned its own reviewer — free extra assurance" | It's a duplicate seat reviewing the same diff; the task review is the gate. A worker-spawned reviewer is a defect to flag, not rigor. |
| "This gate is just a formality, my ruling covers it" | Rulings apply inside already-approved work only. Merges, publishes, full renders and the samples checkpoint are owner-gated stops, not ruling material. |

## Verification

Before claiming a run complete:

- [ ] Every task was dispatched from a brief file that was its single source of requirements
- [ ] BASE was recorded before every dispatch
- [ ] Every implementer report is in its report file; dispatch returns carried only status, commits, one-line test summary, concerns
- [ ] Every task has both verdicts — spec compliance and quality — from separate passes
- [ ] No fix loop exceeded 5 rounds; every task that hit the cap has parked-with-ruling ledger lines for its open findings
- [ ] The ledger (`docs/ledger/<branch>.md`) names every completed task; no completed task was re-dispatched
- [ ] One whole-branch final review ran; its Critical/Important findings got one verified fix wave, its minors are ledgered as deferred
- [ ] Every `Ruling:` and parked/deferred line is collected into the final report
- [ ] No owner-gated step (merge, publish, full render, samples checkpoint) was taken on a ruling alone
