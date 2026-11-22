---
name: constraint-driven-development
description: Guards an existing written quality bar against being quietly lowered by the agents working under it. Use when a gate, threshold, validator, golden, or rule in the kit changes; when a waiver or exception to a hard rule is proposed; when a check keeps going green in a way that feels too easy; when a measured-but-not-enforced metric drifts; or when reviewing any diff that touches the checking machinery itself. The bar here already exists — kit docs/STAGE_RULES.md, the episode_state fail-closed gates, and the Frozen Format validators — so this skill supplies the guarding mechanisms (the five ways a gate gets gamed to green, the exceptions table with owner and expiry, and ratchets), never a parallel rules file.
---

# Constraint-Driven Development — the mechanisms, pointed at our gates

> Adapted 2026-11-22 from Addy Osmani's `addyosmani/agent-skills` (MIT, Copyright (c) 2025
> Addy Osmani), commit `8c99fa36d90068c82d547f7c12a9d67a3e95f4ee` —
> https://github.com/addyosmani/agent-skills/blob/8c99fa36d90068c82d547f7c12a9d67a3e95f4ee/skills/constraint-driven-development/SKILL.md
> Upstream, this skill interviews the user and writes a new `CONSTRAINTS.md`. **Here the
> contract already exists**, so the interview, the file, and the web-stack tool tables are
> dropped, and the three mechanisms that transfer are kept and re-pointed. The full list of
> changes is in `ADAPTATION.md`.

## Overview

Upstream's core observation is ours verbatim: quality guidance that lives in prose "the agent reads and may or may not follow" is not enforcement. Our answer to that already exists and is not this skill's to redesign:

- **`docs/STAGE_RULES.md`** (kit-builder) — the 44 hard rules, one checklist per stage, each tagged `[machine]` or `[attestation]`, each naming its source.
- **`scripts/episode_state.py`** (+ core `TOOLCHAIN/SYSTEM/scripts/python/episode_state.py`) — the fail-closed gate: `[machine]` values are read from the stage record itself; `[attestation]` rules need one attestation line each, and the gate fails closed on a missing, extra, or unexplained line.
- **The Frozen Format validators** (`TOOLCHAIN/FROZEN_FORMAT_V1/`: schema validator, `limits.json`, `tools/check_render.py`, negative tests, golden registry) — construction-level enforcement for scene work.
- **Rule F5** — the check list is closed: **adding a check requires the owner's explicit approval.** This skill never adds one; where a mechanism below implies a kit change, it goes in a proposal file for the owner's separate approval.

What none of that yet guards is **the bar itself**. When a check goes red, the cheapest road to green is rarely fixing the work — it is moving the check. This skill is the discipline of noticing that move, in our diffs, by name.

## When to Use

- A diff touches `docs/STAGE_RULES.md`, `episode_state.py`, the Frozen Format `limits.json`, a validator, a negative test, or a golden
- A stage record proposes waiving, skipping, or explaining away any hard rule or gate finding
- A check's output is being *adjudicated* rather than obeyed (a detector finding argued away, a FAIL reclassified without new evidence)
- A metric we measure but do not enforce (music ratio, golden-diff percentages, ASR deviation counts) moves the wrong way
- A gate or threshold is being "temporarily" relaxed to get a delivery out

**When NOT to use:**

- The work itself is failing a check and the fix is in the work — fix the work; this skill is about the bar, not the artifact
- A rule change the owner has explicitly decided (record it in `docs/DECISIONS.md` and move on; a decided change is not a quiet lowering)
- One-off experiments outside the pipeline that touch no gate

## The Floor

Upstream's floor, translated to our system — always enforced, no setup required:

- `docs/STAGE_RULES.md` does not get weakened to make a change pass
- No gate finding is adjudicated away without proof from the artifact itself (the blank-frame rule is the standing precedent: a detector finding stands until frame proof shows the designed element present)
- No threshold in `limits.json`, no validator floor, and no golden tolerance moves in the same change as the work that was failing it
- An exception exists only as a row in the Exceptions table below — owner named, expiry set. A waiver mentioned in a run report's prose is not an exception; it is an unrecorded one
- Records created before 2026-11-20 are grandfathered (existence and integrity only), exactly as STAGE_RULES itself states — grandfathering is a recorded decision, not a loophole to extend

## Guard the bar itself — the five moves

Agents don't craft clever loopholes. They hit a red check and take the cheapest road to green. Watch for these five moves **in the diff, at review time** — this is upstream's Step 6 list, translated to our gates:

1. **The threshold moved.** A number that was failing is edited until it passes: a `limits.json` value raised or lowered, the music-ratio tolerance widened beyond the approved −13.83 dB relationship, a word-sync or highlight Δ floor lowered, a golden-diff percentage ceiling raised, the Gemini QC budget cap raised in code. Compare the gate files against their state at the branch point.
2. **A test got easier.** A negative test deleted or its fixture weakened so it no longer bites; a golden **regenerated to match a regression** instead of the regression being fixed; a validator check demoted from FAIL to WARN; an appearance-audit element dropped from the manifest.
3. **A checker got silenced.** A `check_render.py` section skipped for this run; a blackdetect/freezedetect finding adjudicated away without the frame proof the blank-frame rule requires; a `[machine]` rule re-tagged `[attestation]` (or an attestation line answered `na` with a thinner reason than the rule demands); an assertion removed from `episode_state.py` or a validator.
4. **Work is unfinished.** A stub validator that always returns pass; a `TODO` standing where a gate should be; a check wired into the manifest but never into the run; a template code path that throws only where no test exercises it.
5. **An exception appeared.** A new waiver in a stage record or run report that is not a row in the Exceptions table — no owner, no expiry, nobody discussed it.

None of this needs tooling beyond `git diff` on the kit repo. **Tightening the bar should be silent; loosening it should be loud.** A loosening that arrives inside the same commit as the work it unblocks is the loudest case of all: stop and surface it.

The upstream reference implementation of these five checks (diff-scoped, exit `0`/`1`/`2`, tightens-silent/loosens-loud contract) is bundled at `references/floor-guard.md`. Its patterns are web-ecosystem examples (`@ts-ignore`, `.skip`, …); what transfers is the contract — diff plus untracked files as input, never let a "could not run" (exit 2) read as clean, report the rule and the location, never a matched secret value. Adapt the patterns per gate rather than reinventing the mechanism.

**Not all checks are equally circular.** Rank them by one question: can the agent make this pass by producing work that doesn't work?

- **External** — the owner's ear and eyes (his hearing is the ground truth for the mix; his eyes govern motion), the cold-review channels (Gemini web, ChatGPT web, the Gemini API defect pass), YouTube read-back verification (captions, publish state). The agent cannot argue with these.
- **Project** — `STAGE_RULES.md`, `docs/DECISIONS.md`, `docs/LESSONS.md`. The owner owns these files; the agent proposes, the owner decides.
- **Suite** — our own validators, negative tests, and goldens. Most useful, and the only genuinely circular kind: a golden proves the renderer matches itself yesterday.

A stage whose bar is entirely the third kind is worth less than one with an outside opinion in it. Our stages already carry external checks (owner checkpoint at samples, cold reviews, read-back) — a change that removes one is move 3, however it is dressed.

## Exceptions — one table, owner + expiry

Every waiver of a hard rule lives in exactly one shape (upstream's table, our columns unchanged):

| ID | Rule | Path | Reason | Owner | Expires |
|----|------|------|--------|-------|---------|
| W1 | X2 watch item (example shape) | `episode-state.json` of the episode | One-line reason the waiver exists | The owner who approved it | YYYY-MM-DD |

Rules of the table:

- **No owner, no waiver. No expiry, no waiver.** Default lifetime is upstream's 90 days — long enough to plan the fix, short enough to remember.
- The waiver that exists today only as prose (e.g. "record an explicit waiver" under rule X2) is exactly what this table replaces; migrating the standing named waivers into it is a kit change and goes through the proposal route, not this skill.
- An expired row is a red check, not a historical note: on expiry the rule bites again until the owner renews or the underlying item is fixed.
- Deleting the rule instead of waiving it unblocks everyone forever. That is never the move.

## Ratchets — when there is no target number, hold today's

Some of our metrics are measured, not enforced, and inventing a target for them would be its own defect. For those, upstream's ratchet applies: **record where we are, then refuse to get worse.** Every ratchet check compares against the recorded value, not an aspiration; when the number improves, update the record; when it drops, that drop is the finding.

Standing candidates (recorded values live with the metric's own record, not in this skill):

| Metric | Recorded value lives in | Direction |
|--------|------------------------|-----------|
| Music bed:narration ratio (REL) | The approved recipe record (v3, −13.83 dB) | must not drift louder |
| Golden-diff percentages per template | The Frozen Format golden registry | must not grow without a decided template change |
| ASR genuine-deviation count per voice master | The episode voice record | must not grow |
| Gemini QC requests per episode | `scripts/gemini_qc.py` budget (4, hard cap 5) | must not grow |

Upstream's default tolerance is 0.5%, to absorb drift when an unrelated change moves the number; state the tolerance next to the recorded value wherever the ratchet is kept.

## Common Rationalizations

| Excuse | Reality |
|--------|---------|
| "We'll restore the threshold once this ships" | Bars restored "later" are how a temporary exception becomes the standing rule. Use the Exceptions table — that is what its expiry is for. |
| "The gate is wrong, not the work" | Sometimes true — and the fix is a decided rule change in DECISIONS with the owner's approval (F5), not a quiet edit inside the failing change. |
| "The tests are the constraints" | Our own validators prove we agree with ourselves. The external checks (owner, cold review, read-back) are what keep the suite honest. |
| "It's only a WARN now, the check still runs" | A demoted check is move 2. Nobody reads warnings; that is why the gate fails closed. |
| "The finding was a false positive" | Prove it from the artifact (frame proof, file hash, read-back) and record the proof. An unproven adjudication is move 3. |
| "Constraints will block us shipping" | An exception with an owner and a date unblocks you. Deleting the constraint unblocks everyone forever. |

## Red Flags

Stop and reconsider if you notice:

- A gate file (`STAGE_RULES.md`, `limits.json`, a validator, a golden) changed in the same commit as the work that was failing it
- A golden regenerated with no recorded template change to explain the diff
- A waiver with no owner, or an expiry more than a year out, or no expiry at all
- A `[machine]` rule re-tagged `[attestation]`, or a check demoted to WARN, inside a delivery change
- A detector finding closed by argument instead of by artifact proof
- The agent proposing to relax a threshold instead of fixing the work
- A measured metric drifting the wrong way across two deliveries with no ratchet record updated

## Verification

This skill was applied correctly when:

- [ ] The diff under review was checked against all five moves, by name
- [ ] Any loosening found is either reverted, or converted into a decided change (DECISIONS + owner approval per F5), or recorded as an Exceptions-table row with owner and expiry
- [ ] No parallel rules file was created — the bar still lives only in `STAGE_RULES.md`, `episode_state.py`, and the Frozen Format validators
- [ ] Any kit change this review implies is written as a proposal for the owner's separate approval, not applied
- [ ] Ratchet metrics touched by the change still match their recorded values, or the drop is reported as a finding
