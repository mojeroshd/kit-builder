# Skills archive — the agent-independent copy

This folder is the canonical, agent-independent copy of every custom skill the
Time And Ledger toolchain uses.

The working copies live in the current agent's local workspace
(`~/workspace/custom-skills/`). That location dies with that agent's access. This
folder exists so the skills survive: if the owner ever has to hand this project to
a new agent, the new agent installs the skills from here and loses nothing.

## Sync rule

**Whenever a skill is added to the agent's custom skills or to the toolchain, it
is copied into this folder in the same change. A skill install is not complete
until this copy exists.**

The same applies in reverse for edits: when a skill in the working copy is
changed, the change is mirrored here in the same change, byte-for-byte. Skill
folders are copied whole — `SKILL.md` plus every companion file the folder
carries (`SOURCE.md`, `ADAPTATION.md`, `references/`, `scripts/`, and any other
file that is part of the skill).

One file is deliberately not archived: `diagnosing_bugs/.write-lock`, a zero-byte
transient lock file created by the local skill manager. It is not skill content.

## Inventory (as of 2026-11-22)

| Skill | Purpose | Provenance |
| --- | --- | --- |
| `codebase-design` | Shared vocabulary for designing deep modules — interface, depth, seams, adapters. | Owner-supplied install, 2026-11-21 (mattpocock skill set). No SOURCE/ADAPTATION file in the folder. |
| `constraint-driven-development` | Guards the written quality bar (STAGE_RULES, gates, Frozen Format validators) against being quietly lowered: the five gate-gaming moves, the exceptions table, ratchets. | Adapted 2026-11-22 from Addy Osmani's `addyosmani/agent-skills` (MIT), commit `8c99fa36`. See the folder's `ADAPTATION.md`. |
| `diagnosing_bugs` | Diagnosis loop for hard bugs: no hypothesis and no fix before a tight, deterministic, red-capable repro of the exact symptom exists. | Owner-supplied install, 2026-11-21 (mattpocock original; an earlier local condensed draft is preserved in the folder as `SKILL-local-draft.md`, with `skill.yaml` and `scripts/hitl-loop.template.sh`). |
| `doubt-driven-development` | CLAIM → EXTRACT → DOUBT → RECONCILE → STOP: every non-trivial decision gets a fresh-context adversarial review before it stands (max 3 cycles). | Adapted 2026-11-22 from Addy Osmani's `addyosmani/agent-skills` (MIT), commit `8c99fa36`; the cross-model machinery is replaced by this project's cold-review routes. See the folder's `ADAPTATION.md`; `references/orchestration-patterns.md` is bundled unmodified from the same upstream commit. |
| `retro` | Session retrospective: mine a finished session for environment improvements (navigation, automated checks, coding standards). | Owner-supplied install, 2026-11-21 (mattpocock skill set). No SOURCE/ADAPTATION file in the folder. |
| `tdd` | Test-driven development: tests at the interface/seam, mock only at system boundaries; includes `tests.md` and `mocking.md`. | Owner-supplied install, 2026-11-21 (mattpocock skill set). No SOURCE/ADAPTATION file in the folder. |
| `verification-before-completion` | Evidence before claims: no completion claim without fresh verification output. | Installed as-is 2026-11-22 from obra/superpowers (Jesse Vincent, MIT); `SKILL.md` byte-identical to upstream. See the folder's `SOURCE.md`. |
| `writing-for-agents` | How to write documents agents consume — skills, AGENTS.md, briefs — as strong context pointers; includes `SKILL-MECHANICS.md`. | Owner-supplied install, 2026-11-21 (mattpocock skill set). No SOURCE/ADAPTATION file in the folder. |

## What is NOT here

Product built-in skills (the skills that ship with the agent product itself, under
`/opt/muse/skills/`) are **not** copied here: they ship with the product, so any
future agent already has them. Only custom skills — the ones that exist solely
because this project installed or adapted them — belong in this archive.
