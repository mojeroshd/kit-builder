---
name: ponytail-review
description: Use when reviewing a change for quality — kit code, a commit, a branch, a diff, or a subagent's delivered work — when the findings need to be reported, when asked "review this", "code review", "is this over-engineered", or when a subagent report's findings need a standard shape.
---

# Ponytail Review — the finding format

> Adapted 2026-11-22 from Dietrich Gebert's `DietrichGebert/ponytail` skill
> `ponytail-review` (MIT) —
> https://github.com/DietrichGebert/ponytail/blob/main/skills/ponytail-review/SKILL.md
> The six lenses, the lean taxonomy, the concrete-case rule, and the output format
> are upstream, verbatim in substance. What changed is listed in `ADAPTATION.md`:
> the format is adopted as the written standard for kit code reviews and subagent
> findings, and the skill states explicitly that it is a single-axis format that
> complements — never replaces — our two-stage review.

## What This Skill Is — and Is Not

**This skill is a single-axis (quality) format.** It answers one question: is this
change good code — correct, safe, tested, lean?

It **complements, never replaces, the two-stage review** (our standing practice for
delegated work):

1. **Stage 1 — spec compliance:** does the deliverable match exactly what the brief
   required — nothing missing, nothing extra?
2. **Stage 2 — quality:** is it well built? **This skill's format is the written
   standard for stage 2's findings** — and for kit code reviews generally.

A pass in one stage does not substitute for the other. A change can be lean,
correct, and well-tested (this skill: Ship) and still be the wrong change (stage 1:
it built something the brief did not ask for). Conversely, a spec-perfect change
with a data-loss bug fails here.

**Consequential artifacts still go through doubt / cold review.** A narration text
lock, a Frozen Format template or gate change, a full-render go-ahead, a rendered
video sample — those are governed by `doubt-driven-development` and the cold-review
routes, not by this format. Where a subagent report carries findings inside those
processes, the findings are *shaped* by this format; the *process* that decides
them is the two-stage review and the doubt cycle, and received findings are triaged
under `receiving-code-review`.

## 1. Understand First

- Review what is named: uncommitted or staged changes, a branch, a commit, files,
  or a subagent's delivered change. Nothing named: the uncommitted changes, or the
  last commit if there are none.
- **Read the connected code, not only the diff:** callers of every changed
  function, the functions it calls, the tests, the README.
- Trace the real flow: where data comes in, what is stored, what goes out.
- A change can break code it does not touch. When a signature, return value, or
  behaviour changes, grep every caller.
- Find the expected load in the repo (README, deploy config, the stage record):
  one person running a script, or many users and processes at once. Judge scale
  against that, and say which load you assumed.

## 2. Look For — the Six Lenses, in Order

Order of importance: correct, safe, holds under load, tested, fast, lean. Lean
still matters: every extra line must be read, tested, and fixed later.

1. **Bug:** wrong result, crash, missed edge case (empty, zero, last item,
   rounding, time zones), a caller broken by the change, a fix applied in one
   caller while the shared function stays broken.
2. **Risk:** security holes (injection, weak randomness, secrets, missing checks
   on input from users), data loss (errors swallowed, writes in the wrong order,
   no transaction).
3. **Scale:** fine for one user, wrong for many: check-then-write races, the same
   work done by every process, memory or lists that only grow, a query per item,
   O(n²) on big input, per-process state that must be shared.
4. **Missing test:** risky new logic (a branch, a parser, money, security, data
   writes, a bug fix) with no test that fails when it breaks. One good test, not
   coverage.
5. **Speed:** big slowdowns are problems. Small wins (work repeated in a hot loop)
   are suggestions; some software counts every millisecond.
6. **Lean:** code that should not exist or should be smaller — the lean taxonomy:
   - **delete:** dead code, unused options, speculative features
   - **reuse:** the repo already has this helper (name the path)
   - **stdlib:** the standard library or platform already does it; a new dependency
     for a few lines
   - **yagni:** abstraction with one implementation, config nobody sets
   - **merge:** near-copies that must change together
   - **split:** one function doing several unrelated jobs, so it is hard to read or
     test. Split by job, never by line count, and never into helpers that exist
     only to make a function shorter.

## 3. Check Before You Report

- **Every finding needs a concrete case:** "this input or situation leads to this
  wrong result." **No case, no finding — it is not reported.**
- Re-read the lines and confirm: the caller exists, the value can really be empty,
  the code really is unused.
- A shortcut marked with a `shortcut:` comment that names its limit and upgrade
  trigger (see the `ponytail` skill) is a decision, not a finding — unless the
  expected load already crosses the stated limit.
- Propose the smallest fix that works. Prefer fixes that delete code. Never add
  layers, frameworks, or config the problem does not need.
- No style taste, no "consider", no vague worries.

## 4. Output — the Written Standard

Very simple English: short sentences, everyday words. Explain a technical term the
first time you use it. The reader may never have seen this code.

Start with `What this change does:` in two or three sentences.

Then the findings in **three severity groups**, skipping empty groups:

- **Must fix:** bug, security, data loss, breaks at the expected load.
- **Should fix:** risky code without a test, real slowness, duplication, a function
  that mixes jobs, code that should not exist.
- **Nice to have:** small speed-ups, shorter forms.

**Number findings continuously across all groups**, so the reader can say "fix 2
and 5". Every finding has **all four parts**, each one or two short sentences:

```
2. **Orders land on the wrong day** (`billing/close_day.py:L40-52`)
   - **What this is:** At midnight this job closes the day and bills all orders of that day.
   - **Problem:** It takes "today" from the server clock, which runs in UTC. An order placed
     at 00:30 in Berlin is billed on the day before.
   - **Fix:** Compute the day once in the shop's time zone:
     `datetime.now(ZoneInfo("Europe/Berlin")).date()`. One line, nothing else changes.
   - **If we skip it:** Late orders show the wrong date, and accounting fixes them by hand.
```

End with all three closing lines that apply:

- `Verdict: Ship.` or `Verdict: fix 1 and 3 first.`
- `Lean: -<N> lines possible.` — when lean findings exist.
- `Not checked:` — one line, if something mattered and you could not check it.

Nothing found: `What this change does:`, then `Looks good. Ship.` and one line on
what you checked.

This format is also the shape for **findings inside subagent reports** on kit code:
the report's findings section uses the three groups, the continuous numbering, the
four parts, and the closing lines — so a finding can be referenced by number across
the report, the triage (`receiving-code-review`), and the fix round.

Lists findings, changes no code.

## Verification

A review followed this standard when:

- [ ] The connected code was read (callers, callees, tests), not only the diff, and the assumed load is stated
- [ ] Every reported finding names a concrete case; anything without one was dropped, not reported
- [ ] Findings sit in the three groups, numbered continuously across groups, each with all four parts (What this is / Problem / Fix / If we skip it)
- [ ] The closing lines are present: Verdict, `Lean: -N lines possible` (when lean findings exist), and `Not checked:` (when something material went unchecked)
- [ ] The review is presented as the quality axis only — spec compliance was (or will be) judged separately under the two-stage review, and any consequential artifact was routed to doubt / cold review rather than settled here
