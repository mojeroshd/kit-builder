---
name: ponytail
description: Use when writing or changing kit code and a deliberate deferral or shortcut is being taken, when choosing whether to write new code or reuse what exists, when a report or reply is being closed out, or when a shortcut marker in kit code is found without an upgrade trigger.
---

# Ponytail (narrow) — the shortcut marker and the reuse ladder

> Adapted 2026-11-22, **narrowly**, from Dietrich Gebert's `DietrichGebert/ponytail`
> skill `ponytail` (MIT) —
> https://github.com/DietrichGebert/ponytail/blob/main/skills/ponytail/SKILL.md
> Only two things are taken, plus a closer we already use: (a) the `shortcut:`
> comment convention, (b) the reuse ladder as the code-level inventory rule, and
> (c) the skipped+risk closer. **The session-wide "lazy mode", its levels, and its
> plugin activation machinery are deliberately NOT taken** — see `ADAPTATION.md`
> for the complete kept-vs-excluded list and the reason.

## (a) The `shortcut:` Marker — a Deferral Lives at Its Line

A deliberate deferral — a simplification taken knowingly, with a known limit — is
marked **at the exact line that carries it**, in this form:

```
shortcut: <the limit>, <when to upgrade>
```

```python
# shortcut: loads the whole registry into memory, upgrade when a golden set passes ~500 entries
```

Rules:

- **The marker names two things: its ceiling and its upgrade trigger.** The limit
  says where the shortcut stops being true ("whole file in memory", "single
  process only", "first match wins"); the trigger says the observable condition
  that forces the upgrade ("when X exceeds N", "when a second caller needs Y").
- **A marker without a trigger is a defect.** `shortcut: good enough for now` is
  not a decision, it is rot with a label. In review (`ponytail-review`), a
  trigger-less marker is reported as a finding; a marker whose stated limit the
  expected load already crosses is also a finding. A complete marker is a
  decision, not a finding.
- **Why at the line:** our deferrals otherwise live in prose (DECISIONS, lessons),
  which code cannot be grepped for. The marker makes a deferral findable at the
  exact line that carries it, with its ceiling and trigger attached — the
  code-level twin of the exceptions register (waivers live in the register with
  owner and expiry; deferrals live at the line with limit and trigger).
- The marker does not license the shortcut. A deferral that touches a gate, a
  threshold, or a Frozen Format rule goes through the normal route
  (`constraint-driven-development`, owner-approved exceptions) — never through a
  comment.

## (b) The Reuse Ladder — the Code-Level Inventory Rule

Before writing kit code, take the first option that fully works. This is the
inventory-first rule (survey what already exists before building) at code level:

1. **Does it need to exist?** Skip features, options, and flexibility nobody asked
   for, and name what was skipped (in the closer, below). A vague request gets
   the smallest version that does the core job — within the brief; scope itself is
   settled by the brief and the two-stage review, not by this ladder.
2. **Already in this codebase?** A helper, component, service, or pattern that
   exists — use it the way the surrounding code does.
3. **Standard library or a platform feature?** Use it, unless the project has its
   own. A house component beats a native widget.
4. **An installed dependency?** Use it. Never add a dependency for a few lines.
5. **Can it be one line** a reader gets at a glance? One line.
6. **Otherwise: the minimum code that works.**

Notes that bound the ladder here:

- The ladder chooses *where code comes from*, never *whether the work is done*.
  Every part the task needs is finished — including the callers, tests, and
  fixtures a change breaks. "Minimum code" is the minimum that fully solves the
  task, read against the brief, not against effort.
- Between options of equal size, take the one that is correct on edge cases.
- **Never cut:** validation at trust boundaries, error handling that prevents data
  loss, security, accessibility, the calibration real hardware needs, anything the
  owner asked for — and, here, **any gate, check, or Frozen Format requirement**.
  Our gates are deliberately not minimal; the ladder does not reach them.

## The Closer — Skipped + Risk

End every report with what this operation already treats as its report standard,
written down here: **name what was skipped or not checked, and any risk the reader
must know.** One or two lines, plainly:

```
Skipped: <what was not done / not checked>. Risk: <what could be wrong because of it, or "none known">.
```

A report with nothing skipped says so. The closer is not optional polish — it is
how the next agent (and the owner) knows what the report does *not* cover. In
`ponytail-review` output this closer takes that format's `Not checked:` form; the
obligation is the same.

## Verification

- [ ] Every deliberate deferral in the change carries a `shortcut:` marker at its line, naming both its limit and its upgrade trigger
- [ ] No trigger-less `shortcut:` marker was left in the code (a defect, not a decision)
- [ ] New code was sourced by the ladder: existence questioned, codebase searched, stdlib/platform and installed dependencies considered before new code was written
- [ ] Nothing on the never-cut list was traded away for brevity — least of all a gate or a Frozen Format requirement
- [ ] The report closes with the skipped+risk lines, naming anything unchecked
