# Adaptation record

- Skill: `ponytail-review`
- Adapted: 2026-11-22
- Upstream: Dietrich Gebert, `DietrichGebert/ponytail` (MIT) —
  https://github.com/DietrichGebert/ponytail/blob/main/skills/ponytail-review/SKILL.md
  (raw text as fetched at `~/workspace/studio-work/runtime/skills-build-20261122/upstream/pony-ponytail-review.md`)
- Selection record: report G #1 (`~/workspace/studio-work/runtime/repo-review/report-g-ponytail-mattpocock-survey.md`) — ADAPT (the format).

## Kept from upstream (verbatim in substance)

- **The output format, adopted whole as the written standard:**
  - `What this change does:` opener (two or three sentences)
  - Findings in **three severity groups** — Must fix / Should fix / Nice to have —
    empty groups skipped
  - Findings **numbered continuously across all groups**, so the reader can say
    "fix 2 and 5"
  - Every finding in **four parts** — What this is / Problem / Fix / If we skip it —
    each one or two short sentences, with upstream's worked example kept
  - The closing lines: a **Verdict** line (`Verdict: Ship.` / `Verdict: fix 1 and 3
    first.`), a **`Lean: -N lines possible`** line when lean findings exist, and a
    **`Not checked:`** line when something material went unchecked
  - The nothing-found form (`Looks good. Ship.` + one line on what was checked)
- **The six lenses in fixed order** — bug, risk, scale, missing test, speed, lean —
  with their upstream contents
- **The lean taxonomy** — delete / reuse / stdlib / yagni / merge / split, including
  "split by job, never by line count"
- **The concrete-case rule:** every finding needs a concrete case ("this input or
  situation leads to this wrong result") or it is not reported; re-read and confirm
  before reporting; no style taste, no "consider", no vague worries
- **Read the connected code, not only the diff** — callers, callees, tests, README;
  trace the real flow; grep every caller when a signature or behaviour changes;
  judge scale against the expected load found in the repo and state the assumed load
- The smallest-fix preference (prefer fixes that delete code) and "lists findings,
  changes no code"
- The `shortcut:` carve-out: a marked shortcut naming its limit is a decision, not
  a finding, unless the expected load already crosses it (re-pointed at the adapted
  `ponytail` skill, which carries the convention here)
- The plain-English rule: very simple English, short sentences, technical terms
  explained on first use

## Changed (the complete list)

1. **Scope stated explicitly: single-axis (quality) format.** A new opening section
   states what upstream leaves implicit: this skill answers only "is this change
   good code". It **complements, never replaces, the two-stage review** (spec
   compliance first, quality second — this format is stage 2's written standard,
   and a pass in one stage does not substitute for the other), and **consequential
   artifacts still go through doubt/cold-review** (`doubt-driven-development` and
   the cold-review routes), not this format.
2. **Adopted as the standard for subagent findings too**, per report G #1: the
   format is named as the shape for findings inside subagent reports on kit code,
   not only for standalone code reviews, so findings can be referenced by number
   across the report, the triage, and the fix round.
3. **Description rewritten to trigger conditions only** (house rule, per the
   `writing-skills` standard): upstream's description summarized the review's
   contents and carried trigger phrases for the foreign plugin ("/ponytail-review"
   slash-command form dropped).
4. **Review target list widened** in §1: a subagent's delivered work is named as a
   reviewable target alongside diffs, branches, commits, and files; "the stage
   record" is added as a place the expected load can be found.
5. **Cross-references added** to the skills this one travels inside:
   `receiving-code-review` (triage of the findings this format produces),
   `doubt-driven-development` (consequential artifacts), and the `ponytail` skill
   (the `shortcut:` convention the carve-out points at). Upstream's older
   `ponytail:` legacy marker is not carried — the convention starts here, so there
   is no legacy form to honour.
6. **Verification checklist added** in house format, including the single-axis /
   two-stage boundary as a checkable item.

Nothing else was changed.
