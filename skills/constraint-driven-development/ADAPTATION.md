# Adaptation record

- Skill: `constraint-driven-development`
- Adapted: 2026-11-22
- Upstream: Addy Osmani, `addyosmani/agent-skills` (MIT, Copyright (c) 2025 Addy Osmani),
  commit `8c99fa36d90068c82d547f7c12a9d67a3e95f4ee` —
  https://github.com/addyosmani/agent-skills/blob/8c99fa36d90068c82d547f7c12a9d67a3e95f4ee/skills/constraint-driven-development/SKILL.md
- Selection record: report D #3 (`~/workspace/studio-work/runtime/repo-review/report-d-awesome-skills-survey.md`),
  report E Need 3 (`report-e-external-skill-search.md`).

## Kept from upstream (the mechanisms)

1. **"Guard the bar itself" (upstream Step 6)** — the five ways an agent games a gate to
   green (threshold moved / test made easier / checker silenced / work unfinished /
   exception appeared), checked in `git diff` at review time; tightening silent, loosening
   loud. Translated move-by-move to our gates (limits.json values, golden regeneration,
   negative-test fixtures, `[machine]`→`[attestation]` re-tags, check demotions to WARN,
   detector findings adjudicated away without artifact proof).
2. **The Exceptions table** — ID / Rule / Path / Reason / Owner / Expires, with the 90-day
   default lifetime and the rule that a waiver without owner or expiry does not exist.
3. **Ratchets (upstream Step 7)** — record today's number, refuse to get worse, compare
   against the recorded value; the 0.5% default tolerance. Re-pointed at our
   measured-not-enforced metrics (music REL ratio, golden-diff percentages, ASR deviation
   counts, Gemini QC budget).
4. **The circularity ranking** (External / Project / Suite) and the requirement that at
   least one external constraint be present — re-pointed at our external checks (owner's
   ear/eyes, cold-review channels, YouTube read-back).
5. **The floor concept** and the closing line of upstream's rationalizations: "An exception
   with an owner and a date unblocks you. Deleting the constraint unblocks everyone
   forever."

## Dropped / replaced (the complete list)

1. **No `CONSTRAINTS.md` is created.** Upstream Steps 1–3 (detect the stack, the
   four-question interview, writing CONSTRAINTS.md, the AGENTS.md/CLAUDE.md pointer line)
   are dropped: our contract already exists as `docs/STAGE_RULES.md` +
   `scripts/episode_state.py` fail-closed gates + the Frozen Format validators, and a
   parallel file would be a second source of truth. The skill names that system instead.
2. **Upstream Step 4's web-stack tool table** (tsc, Biome, Vitest/Jest, Semgrep, gitleaks,
   osv-scanner, Lighthouse, axe, dependency-cruiser, Stryker) and its `check:*` script
   block are dropped — none of those tools exist in this pipeline. Consequently the bundled
   `scripts/quality-gate.mjs` (a Semgrep/axe report enforcer) is **not** copied; it enforces
   tools we do not run.
3. **Upstream Step 5's lifecycle table** (`/build`, `/test`, `/review`, `/ship` phases) is
   dropped — our lifecycle is the episode stage order in `episode_state.py`.
4. **Sane Defaults table** dropped except the two numbers that transfer (exception
   lifetime 90 days; ratchet tolerance 0.5%), which are kept inline where they apply.
5. **Bundled file kept:** `references/floor-guard.md` is copied **unmodified** from upstream
   (the reference implementation of the five checks). Its patterns are web-ecosystem
   examples; the adapted SKILL.md states that its contract is what transfers.
6. Rationalizations and Red Flags rewritten around our gate files and precedents
   (blank-frame rule, F5 closed check list, grandfathering clause).

## Implied kit changes

Anything this skill implies for `STAGE_RULES.md` / `episode_state.py` is **not** applied —
rule F5 reserves check-list changes to the owner's explicit approval. The line-level
proposals are in
`~/workspace/studio-work/runtime/repo-review/constraint-driven-kit-proposal.md`.
