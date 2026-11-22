# Adaptation record

- Skill: `doubt-driven-development`
- Adapted: 2026-11-22
- Upstream: Addy Osmani, `addyosmani/agent-skills` (MIT, Copyright (c) 2025 Addy Osmani),
  commit `8c99fa36d90068c82d547f7c12a9d67a3e95f4ee` —
  https://github.com/addyosmani/agent-skills/blob/8c99fa36d90068c82d547f7c12a9d67a3e95f4ee/skills/doubt-driven-development/SKILL.md
- Bundled with this copy: `references/orchestration-patterns.md`, fetched from the upstream
  repo root (`references/orchestration-patterns.md` at the same commit) because the catalog
  copy of the skill does not bundle it. Unmodified.
- Selection record: report D #2 (`~/workspace/studio-work/runtime/repo-review/report-d-awesome-skills-survey.md`),
  report E Need 2 (`report-e-external-skill-search.md`).

## Kept from upstream (verbatim in substance)

- The CLAIM → EXTRACT → DOUBT → RECONCILE → STOP cycle and its checklist
- The adversarial reviewer prompt, and the rule that the CLAIM is never passed to the reviewer
- The RECONCILE classification precedence: contract misread / valid + actionable /
  valid trade-off / noise
- The STOP conditions, including the hard bound of **3 cycles**
- The doubt-theater detector (in Red Flags)
- The rationalizations and red flags not listed under "Changed" below

## Changed (the complete list)

1. **Cross-model escalation replaced.** Upstream's interactive CLI machinery (ask the user
   every cycle; `which gemini` / `which codex`; stdin-piped CLI invocations; per-run
   authorization) is replaced by our standing cold-review routes, named as the reviewer
   channels: (1) Gemini web via the saved vault login (sound + vision), (2) ChatGPT web via
   the saved vault login (visual second opinion; no subjective sound judgment), (3) the
   Gemini API defect pass (`scripts/gemini_qc.py`, budget-capped). The owner's standing
   pre-authorization of these routes (2026-11-21/22) replaces the per-cycle question; the
   upstream safety properties are kept in route form: ARTIFACT + CONTRACT only, nothing else
   leaves, a failed channel is announced rather than silently skipped, and the web
   reviewers' ~1 fps sampling limit is priced in (motion findings frame-verified; the
   owner's eyes govern motion).
2. **Step 3 reviewer wiring.** Upstream's Claude Code `agents/` persona roster does not
   exist here; the fresh-context reviewer is a coordinator-spawned subagent with the
   adversarial prompt pasted verbatim, or a cold-review route for perceptual artifacts.
3. **Loading Constraints re-pointed.** "Main-session orchestrator" now names our main
   agent / coordinator; the reference path is fixed to the bundled
   `references/orchestration-patterns.md`; the nested-subagent fallback wording names the
   coordinator instead of the user.
4. **"Non-trivial" scoped to our stage artifacts** (per report D): text lock, Frozen Format
   template/gate/threshold change, full-render go-ahead, a stage method design — added as a
   short list in "When to Use". Upstream's code-shaped definition is kept above it.
5. **Two rationalization rows rewritten** for the route world ("Cross-model is always
   better", "The routes are set up, so I can send anything out" replacing the CLI
   authorization row).
6. **Red Flags:** the three CLI-specific flags (hardcoded CLI invocation, silent cross-model
   skip in an interactive cycle, silent CLI fallback) rewritten as route equivalents.
7. **Interaction with Other Skills** re-pointed to skills that exist here (`tdd`,
   `diagnosing_bugs`, our two-stage delegated-work review, narration source vetting);
   upstream's `code-review-and-quality`, `source-driven-development` and
   `debugging-and-error-recovery` references removed.
8. **Verification checklist:** the three cross-model/CLI items replaced by route items
   (channels named, skips announced, payload discipline, motion frame-verification).

Nothing else was changed.
