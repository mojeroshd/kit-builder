# Adaptation record

- Skill: `ponytail`
- Adapted: 2026-11-22
- Upstream: Dietrich Gebert, `DietrichGebert/ponytail` (MIT) —
  https://github.com/DietrichGebert/ponytail/blob/main/skills/ponytail/SKILL.md
  (raw text as fetched at `~/workspace/studio-work/runtime/skills-build-20261122/upstream/pony-ponytail.md`)
- Selection record: report G #2 (`~/workspace/studio-work/runtime/repo-review/report-g-ponytail-mattpocock-survey.md`) — ADAPT (narrow).
- Adaptation type: **narrow**, per report G #2. This record lists kept vs excluded
  completely — the exclusions are the larger half of the decision and are stated as
  plainly as the keeps.

## Kept (the complete list — only these)

1. **(a) The `shortcut: <limit>, <upgrade trigger>` comment convention**, for kit
   code. Upstream's one-line form is kept exactly; the adapted skill adds the
   enforcement the convention needs here: the marker sits at the exact line that
   carries the deferral, it must name both its ceiling and the condition that
   forces the upgrade, and **a marker without a trigger is a defect** (reported as
   a finding under `ponytail-review`; a complete marker is a decision, not a
   finding, unless the expected load already crosses its stated limit). Rationale,
   per report G #2: our deferrals currently live in prose (DECISIONS, lessons),
   which code cannot be grepped for; the marker makes a deferral findable at its
   line, as the code-level twin of the exceptions register.
2. **(b) The reuse ladder, written as the code-level inventory rule** — upstream's
   six steps kept in order: does it need to exist? → already in this codebase? →
   stdlib/platform? → installed dependency? → one line? → minimum code. It is the
   code-level counterpart of the inventory-first rule (the same instinct, one level
   down). Two upstream guards are kept with it: between equal-size options take
   the one correct on edge cases, and the **never-cut list** (validation at trust
   boundaries, error handling that prevents data loss, security, accessibility,
   hardware calibration, anything the user asked for) — extended here by one entry:
   any gate, check, or Frozen Format requirement.
3. **The skipped+risk closer** — upstream's "end your reply with one or two lines:
   what you skipped or did not check, and any risk the user must know." Kept
   because it is already our report standard in practice; this adoption writes it
   into the skill, and notes its `Not checked:` form inside `ponytail-review`
   output.

## Excluded (the complete list)

1. **The lazy ethos itself — deliberately NOT taken.** Upstream's identity ("You
   are a lazy senior developer. The best code is the code never written"), its
   session-wide **"lazy mode"**, and its smallest-change-as-default posture are
   excluded in full. Plainly: **a persistent smallest-change mode fights the
   frozen-format regime and the owner's world-class bar; our gates are
   deliberately not minimal.** A mode that is always on, always preferring less,
   would press against exactly the machinery (fail-closed gates, cold review,
   full verification) this operation added on purpose. What survives is two
   bounded tools — a marker and a ladder — invoked on kit code, inside briefs
   whose scope is settled elsewhere.
2. **The levels machinery** — lite / full (default) / ultra, level-switching
   (`/ponytail lite|full|ultra`), the `argument-hint`, and "active for the whole
   session until the user says 'stop ponytail' / 'normal mode'" — all excluded.
   No part of this skill persists, activates, or deactivates anything.
3. **The plugin activation surface** — upstream's trigger phrases ("ponytail",
   "be lazy", "simplest solution") as mode switches, and its frontmatter
   `license`/`argument-hint` fields, are excluded; the adapted description states
   ordinary trigger conditions in house form.
4. **Upstream's general workmanship rules not named in report G #2** — the
   scope-listing preamble ("list every place your change must reach…"), the
   no-abstraction / deletion-beats-addition injunctions as free-standing rules,
   the comment-only-the-why rule, the grep-every-caller bug-fix rule, and the
   leave-a-check rule for new logic. These are excluded **as parts of this skill**,
   not rejected on merit: several already live here under stronger authorities
   (grep-every-caller and read-the-connected-code under `ponytail-review`; checks
   and gates under `tdd` and `constraint-driven-development`), and importing
   upstream's versions would create second, weaker authorities. The ladder's own
   step-1 "name what was skipped" is kept only as it feeds the closer (Kept #3).
5. **The companion-skill surface** — `ponytail-debt` (harvesting markers into a
   ledger), `ponytail-audit`, `ponytail-gain`, and `ponytail-help` are not
   installed. Per report G, `ponytail-debt` is a tool candidate (one grep over the
   markers from Kept #1, implemented as a small kit script if it is ever built),
   not a skill; the others were SKIP / DO NOT USE in the survey.

Nothing else was taken, and nothing else was changed.
