# Adaptation record

- Skill: `writing-skills`
- Adapted: 2026-11-22
- Upstream: obra, `obra/superpowers` (MIT) —
  https://github.com/obra/superpowers/blob/main/skills/writing-skills/SKILL.md
  (raw text as fetched at `~/workspace/studio-work/runtime/skills-build-20261122/upstream/obra-writing-skills.md`)
- Selection record: report F #5 (`~/workspace/studio-work/runtime/repo-review/report-f-two-repo-skills-survey.md`) — ADAPT.
- Note: this skill is the authoring standard the other skills in the 2026-11-22 batch
  (`receiving-code-review`, `ponytail-review`, `ponytail`) were built under; the
  adapted SKILL.md says so where upstream talks about skill TDD.

## Kept from upstream (verbatim in substance)

- **Match the Form to the Failure** — the full table (prohibition vs positive recipe
  vs structural slot vs observable-predicate conditional), the evidence that
  prohibitions backfire on shaping problems, the no-nuance-clause rule, and the
  exemption-clauses-don't-scope rule
- **Description = trigger conditions only, never a workflow summary** — starting with
  "Use when…", third person, searchable terms
- **Wording micro-tests** — one fresh-context sample per call, always a no-guidance
  control, **5+ reps per variant, manually read every flagged match, variance is a
  metric**
- What a skill is / is not; when to create one and when not to (including: mechanical
  constraints get automated, not documented)
- Skill types, flat-namespace directory structure, separate-files-only-for-heavy-
  reference rule, interpreter-invocation rule for bundled scripts
- Code-example standard (one excellent example), the anti-patterns (narrative
  example, multi-language dilution, code in flowcharts, generic labels), and the
  discovery workflow
- The rationalizations table's substance (retained rows reworded only where the
  ceremony change required it — see Changed #3)

## Changed (the complete list)

1. **The full pressure-scenario RED-GREEN-REFACTOR ceremony is DROPPED as a
   per-edit requirement.** Removed entirely: upstream's **Iron Law** ("NO SKILL
   WITHOUT A FAILING TEST FIRST"), its **delete-the-skill threats** ("Write skill
   before testing? Delete it. Start over." / "Delete means delete", with the
   no-exceptions list), the requirement of 3+ combined-pressure scenarios per skill,
   the RED/GREEN/REFACTOR phase gates, and the STOP-before-next-skill deployment
   block with its mandatory per-skill checklist ceremony. Per report F #5, that
   ceremony is the most expensive possible process for a one-agent shop.
   **Replacement:** one baseline scenario for discipline skills, run without the
   skill and re-run once with it, plus the micro-tests (kept in full) — written as
   "Testing, at our weight" in the adapted SKILL.md. One baseline scenario for
   discipline skills is enough; technique/pattern/reference skills get one
   application/recognition/retrieval scenario at the same weight.
2. **"Skill TDD" reframed.** Upstream's framing ("Writing skills IS Test-Driven
   Development applied to process documentation", the TDD-mapping table, the
   REQUIRED BACKGROUND pointer to `superpowers:test-driven-development`) is replaced
   by a plain core principle and an explicit note that this adapted skill is the
   standard the 2026-11-22 batch was built under, and that "skill TDD" here means
   the micro-tests + one-baseline rule. The upstream TDD-mapping table is dropped.
3. **Rationalizations table trimmed and one row added.** Dropped rows that only
   defended the ceremony ("Testing is overkill", "Too tedious to test", "No time to
   test" as ceremony defences); added the inverse failure this adaptation creates —
   "The full ceremony is too heavy, so no testing at all" — with the floor stated.
4. **Paths and cross-references re-pointed.** Upstream's runtime paths
   (`~/.claude/skills/`, `~/.agents/skills/`, the codex/gemini tools references) are
   replaced by `~/workspace/custom-skills/`; upstream's bundled references
   (`references/discovery.md`, `references/flowcharts.md`,
   `references/bulletproofing.md`, `references/testing-skills-with-subagents.md`,
   `references/anthropic-best-practices.md`) are **not** copied — their transferable
   rules (description guidance, form-matching, bulletproofing's rationalization
   table / red flags) are carried inline in the adapted SKILL.md instead.
5. **House requirements added.** The `ADAPTATION.md` requirement (upstream named,
   Kept / Changed complete) for every adapted skill; the folder-name = frontmatter
   `name` check; the read-back / valid-YAML check as the checklist's last item; the
   "Don't create" list gains our gate route (a rule enforceable as a `[machine]`
   check in `STAGE_RULES.md` or a Frozen Format validator is automated, not skilled).
6. **Checklist rewritten** to the adapted weight: baseline (one scenario) →
   authoring → verification, replacing upstream's RED/GREEN/REFACTOR phase
   checklist and its git-commit / contribute-back deployment steps (our custom
   skills are not committed to an upstream fork).

Nothing else was changed.
