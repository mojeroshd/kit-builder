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
| `channel-taste` | The owner's settled visual rulings as a pre-delivery checklist for visual decisions (typography, plates, credits, counters, DocPage zooms, highlights, the warm unified grade, identity audit, thumbnails). Numbers live in the Frozen Format limits.json, not here. | Written for this toolchain, 2026-11-22, from the owner's settled rulings; no upstream. Provenance note is in the folder's `SKILL.md`. |
| `codebase-design` | Shared vocabulary for designing deep modules — interface, depth, seams, adapters. | Owner-supplied install, 2026-11-21 (mattpocock skill set). No SOURCE/ADAPTATION file in the folder. |
| `cold-review` | Cold first-viewer review of the FINAL film before owner delivery (STAGE_RULES F7/F8; sample-stage web review removed 2026-12-05): the verbatim cold prompt, the reviewer routes (any independent route actually run counts), one 480p ~17 MB copy run by the agent itself, and the triage rules. | Written for this toolchain, 2026-11-22, from the recorded cold-review practice; no upstream. Provenance note is in the folder's `SKILL.md`. |
| `constraint-driven-development` | Guards the written quality bar (STAGE_RULES, gates, Frozen Format validators) against being quietly lowered: the five gate-gaming moves, the exceptions table, ratchets. | Adapted 2026-11-22 from Addy Osmani's `addyosmani/agent-skills` (MIT), commit `8c99fa36`. See the folder's `ADAPTATION.md`. |
| `diagnosing_bugs` | Diagnosis loop for hard bugs: no hypothesis and no fix before a tight, deterministic, red-capable repro of the exact symptom exists. | Owner-supplied install, 2026-11-21 (mattpocock original; an earlier local condensed draft is preserved in the folder as `SKILL-local-draft.md`, with `skill.yaml` and `scripts/hitl-loop.template.sh`). |
| `doubt-driven-development` | CLAIM → EXTRACT → DOUBT → RECONCILE → STOP: every non-trivial decision gets a fresh-context adversarial review before it stands (max 3 cycles). | Adapted 2026-11-22 from Addy Osmani's `addyosmani/agent-skills` (MIT), commit `8c99fa36`; the cross-model machinery is replaced by this project's cold-review routes. See the folder's `ADAPTATION.md`; `references/orchestration-patterns.md` is bundled unmodified from the same upstream commit. |
| `executing-plans` | Inline execution of a written plan by the coordinator for well-specified, low-risk kit work: per-task completion contract, `Ruling:` lines as the mid-run decision ledger, one fresh whole-branch review at the end. Scoped out of production stages; no owner stops (only owner act is final viewing, docs/RULES.md C16). | Adapted 2026-11-22 from obra/superpowers (Jesse Vincent, MIT). See the folder's `ADAPTATION.md`. |
| `lesson-retrieval` | The read-first procedure as an executable skill: search LESSONS / DECISIONS / STAGE_RULES / the method doc by symptom keywords before designing any method, fix or brief; cite lesson numbers in briefs; replace a recorded method only explicitly, with the reason recorded. | Written for this toolchain, 2026-11-22, from the owner's read-first standing rule; no upstream. Provenance note is in the folder's `SKILL.md`. |
| `planning-and-task-breakdown` | The mandatory per-task block for delegated-work briefs (acceptance criteria, verification commands, Interfaces, Global Constraints, Review Focus, blocking edges/frontier, sizing), the kit task ledger as the task-list target, and the never-overwrite-an-incomplete-plan rule. | Adapted 2026-11-22 from Addy Osmani's `addyosmani/agent-skills` (MIT), with blocks merged from obra/superpowers `writing-plans` and mattpocock `to-tickets` (neither installed standalone). See the folder's `ADAPTATION.md`. |
| `ponytail` | Narrow adoption: the `shortcut: <limit>, <upgrade trigger>` marker convention for kit code (rule C44) and the reuse ladder as the code-level inventory rule. The session-wide lazy mode is deliberately NOT taken. | Adapted narrow 2026-11-22 from DietrichGebert/ponytail. See the folder's `ADAPTATION.md` for kept vs excluded. |
| `ponytail-review` | The findings format for kit code reviews and subagent findings: three severity groups, continuous numbering, four-part findings (What / Problem / Fix / If we skip it), Verdict + Lean + Not checked closers. Complements, never replaces, the two-stage review. | Adapted 2026-11-22 from DietrichGebert/ponytail. See the folder's `ADAPTATION.md`. |
| `receiving-code-review` | Triage discipline for received verdicts (owner, Gemini, ChatGPT, Duck): verify with evidence before implementing, unclear items block, settled owner decisions outrank reviewer suggestions. | Adapted (light) 2026-11-22 from obra/superpowers (Jesse Vincent, MIT). See the folder's `ADAPTATION.md`. |
| `retro` | Session retrospective: mine a finished session for environment improvements (navigation, automated checks, coding standards). | Owner-supplied install, 2026-11-21 (mattpocock skill set). No SOURCE/ADAPTATION file in the folder. |
| `subagent-driven-development` | Delegation mechanics: the brief file as the single source of requirements, the report-to-file contract, BASE recorded before dispatch, two-verdict task review, fix-loop cap with parked-with-ruling exits, compaction-proof progress ledger. | Adapted 2026-11-22 from obra/superpowers (Jesse Vincent, MIT); Claude-Code machinery replaced by this runtime's delegation and the kit task ledgers. See the folder's `ADAPTATION.md`. |
| `tdd` | Test-driven development: tests at the interface/seam, mock only at system boundaries; includes `tests.md` and `mocking.md`. | Owner-supplied install, 2026-11-21 (mattpocock skill set). No SOURCE/ADAPTATION file in the folder. |
| `verification-before-completion` | Evidence before claims: no completion claim without fresh verification output. | Installed as-is 2026-11-22 from obra/superpowers (Jesse Vincent, MIT); `SKILL.md` byte-identical to upstream. See the folder's `SOURCE.md`. |
| `writing-for-agents` | How to write documents agents consume — skills, AGENTS.md, briefs — as strong context pointers; includes `SKILL-MECHANICS.md`. | Owner-supplied install, 2026-11-21 (mattpocock skill set). No SOURCE/ADAPTATION file in the folder. |
| `writing-skills` | The authoring standard for custom skills: match the form to the failure, trigger-only descriptions, wording micro-tests against a no-guidance control. The per-edit pressure-scenario ceremony is dropped. | Adapted 2026-11-22 from obra/superpowers (Jesse Vincent, MIT). See the folder's `ADAPTATION.md`. |

## What is NOT here

Product built-in skills (the skills that ship with the agent product itself, under
`/opt/muse/skills/`) are **not** copied here: they ship with the product, so any
future agent already has them. Only custom skills — the ones that exist solely
because this project installed or adapted them — belong in this archive.


`skills/SHA256SUMS` pins every tracked file under `skills/` except the manifest itself (evals media .mp4 excluded — gitignored, not in repo); CI runs `sha256sum -c` and `scripts/test_skills_archive.py`, which fails if the manifest ever covers only part of the archive again. Honest limitation: CI cannot see the live workspace, so this catches archive-side drift only; live-side edits must re-copy and re-hash in the same change.
