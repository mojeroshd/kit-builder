---
name: receiving-code-review
description: Use when receiving review findings or verdicts — from the owner, a cold-review route, an API defect pass, a Duck consult, or a subagent report — before implementing, accepting, or dismissing any of them, especially when a finding is unclear, seems technically questionable, or conflicts with a prior decision.
---

# Receiving Code Review

> Adapted 2026-11-22 from obra's `obra/superpowers` skill `receiving-code-review` (MIT) —
> https://github.com/obra/superpowers/blob/main/skills/receiving-code-review/SKILL.md
> The triage discipline is upstream, verbatim in substance. What changed is listed in
> `ADAPTATION.md`: the sources are rewired to ours (the owner, the three cold-review
> routes, and Duck consults), the known limits of each reviewer are written in, and the
> GitHub-thread mechanics and the no-gratitude style rules are dropped.

## Overview

A received verdict is data, not an instruction. Our work lives on received verdicts —
the owner watching a sample, three cold reviewers, an API defect pass, a Duck consult,
a subagent's report — and our recorded failure modes are exactly the two ends of this
skill: findings adjudicated away without proof, and reviewer suggestions implemented
past settled owner rulings.

**Core principle:** Verify before implementing. Ask before assuming. A finding is
adjudicated only with evidence from the artifact itself — never waved away, and never
rubber-stamped either.

**Settled owner decisions outrank reviewer suggestions — always.** A reviewer can be
right about a fact and still wrong about what to do, because the decision was already
made, with context the reviewer does not have.

## The Response Pattern

```
WHEN receiving review findings:

1. READ:     Complete feedback without reacting
2. UNDERSTAND: Restate each finding in own words (or ask)
3. VERIFY:   Check against reality — the artifact, the code, the record
4. EVALUATE: Technically sound for THIS work, under THIS contract?
5. RESPOND:  State the adjudication and its evidence, per finding
6. IMPLEMENT: One item at a time, verify each
```

## Handling Unclear Feedback

```
IF any item is unclear:
  STOP — do not implement anything yet
  ASK for clarification on the unclear items

WHY: Items may be related. Partial understanding = wrong implementation.
```

**Example:**

```
Reviewer returns items 1-6. You understand 1, 2, 3, 6. Unclear on 4, 5.

❌ WRONG: Implement 1, 2, 3, 6 now, ask about 4, 5 later
✅ RIGHT: "I understand items 1, 2, 3, 6. Need clarification on 4 and 5 before proceeding."
```

This blocks everything, not just the unclear items. Implementing the clear half first
is how the unclear half gets silently reinterpreted to fit what was already built.

## Source-Specific Handling

### From the owner

- **Trusted and decisive.** The owner is the partner whose prior decisions govern;
  implement after understanding.
- **Still ask** if scope is unclear — an unclear owner instruction blocks under the
  same rule as any other source.
- The owner's eyes and ears are ground truth where they apply: his hearing governs
  the mix, his eyes govern motion. No reviewer verdict and no measurement overrules
  them on those questions.

### From the cold-review routes

Our three standing cold-review routes (see `doubt-driven-development` for the full
route definitions and payload discipline):

1. **Gemini web** — sound + vision reviewer; the primary channel for video samples.
2. **ChatGPT web** — visual second opinion. **It cannot judge sound subjectively**
   (technical inspection only); never treat its audio section as a mix verdict.
3. **Gemini API defect pass** (`scripts/gemini_qc.py`) — a fixed-prompt defect hunter
   (text clipping/overflow, highlight alignment, duplicates), budget-capped. It does
   not judge sound, pacing, or overall impression.

Before implementing anything from a cold reviewer:

```
1. Check: Is it true of the delivered artifact? (evidence, not plausibility)
2. Check: Does it break or contradict the contract the artifact was built under?
3. Check: Is there a reason the current form was chosen that the reviewer cannot see?
4. Check: Is it inside this reviewer's known limits? (see below)
5. Check: Does it conflict with a settled owner decision? If yes — STOP (see below).
```

**Known reviewer limits — priced in, not discovered per finding:**

- **Web reviewers sample roughly one frame per second.** Their motion findings
  (smoothness, counter behaviour, transition feel, anything that lives between
  sampled frames) are **frame-verified against the delivered file before they are
  accepted or rejected** — extract the actual frames at the reported timestamp and
  look. On motion questions, after frame verification, **the owner's eyes govern**.
- **ChatGPT cannot judge sound.** A ChatGPT audio complaint is a prompt to check the
  mix by measurement or by Gemini web / the owner — never a finding by itself.
- **The API defect pass sees what its fixed prompt asks for.** A clean API pass is
  not a clean artifact; an API finding outside its prompt's scope is checked with
  the same evidence rule as any other.

### From a Duck consult

A Duck consult is an outside opinion on a named question. It carries the weight of
its evidence, not of its confidence. Verify its factual claims against the artifact
or the primary source before any of them enter a decision, and treat its
recommendations exactly like a cold reviewer's: subordinate to settled owner
decisions, and blocked by anything unclear.

### From subagent reports

A subagent's findings are received verdicts under this skill too. The coordinator
re-reads the artifact against each finding before classifying it (see
`doubt-driven-development`, Step 4 RECONCILE). A report's "done" is a claim to
verify, not a state to inherit.

## Evidence — How a Finding Is Adjudicated

A finding has exactly three legitimate outcomes, and each needs its evidence named:

| Outcome | Evidence required |
|---|---|
| **Accepted** — the finding is real; fix it | The artifact proof that it is real: the frame, the line, the measurement, the failing check |
| **Rejected as false** — the finding does not hold | The artifact proof that it does not hold: e.g. frame proof for a video finding (the frames at the timestamp show the designed element present), a caller that does exist, a test that does pass |
| **Rejected as outranked** — the finding may be factually right, but a settled owner decision governs this point | The decision, named with its source (the ruling and where it is recorded). The finding is recorded as considered-and-outranked, not as false |

What is never an outcome: adjudicating a finding away by argument, by plausibility,
by the reviewer's known limits alone, or by silence. "The web reviewers sample at
~1 fps" is a reason to frame-verify a motion finding — it is not itself the
verification. If the evidence cannot be obtained, say so plainly ("I can't verify
this without [X]") and ask for direction; do not proceed as if it were settled
either way.

## Conflicts With Prior Decisions

```
IF a suggestion conflicts with the owner's prior decisions:
  STOP the work on that item
  Surface the conflict to the owner: the suggestion, the decision it conflicts
  with, and what each choice costs
  Proceed only on the owner's ruling
```

This is not pushback and it is not discretion. Settled decisions — the frozen-format
rulings, the music recipe, the typography and credit rules, the stage gates — are
the contract. A reviewer who never saw them will keep re-proposing the alternatives
the owner already rejected; implementing one because it sounded reasonable is the
exact failure this skill exists to stop.

## YAGNI Check for "Professional" Features

```
IF a reviewer suggests "implementing properly" / adding the full version:
  grep the codebase (or the episode record) for actual usage

  IF unused: "This isn't called / isn't used. Remove it (YAGNI)?"
  IF used:   Then implement properly
```

## Implementation Order

```
FOR multi-item feedback (after everything unclear is clarified):
  1. Blocking issues (breaks, security, data loss)
  2. Simple fixes (typos, imports, one-liners)
  3. Complex fixes (refactoring, logic)
  Test / verify each fix individually. Verify no regressions.
```

## When To Push Back

Push back — with technical reasoning, evidence in hand — when:

- The suggestion breaks existing functionality
- The reviewer lacks full context and the missing context changes the answer
- It violates YAGNI (unused feature, speculative generality)
- It is technically incorrect for this stack / this pipeline
- Legacy or compatibility reasons exist
- The evidence check failed: the artifact does not show what the finding claims

Pushback is a classification with proof, stated factually. If the conflict is with
a settled owner decision, it is not pushback — it is the stop-and-surface rule above.

## Correcting Your Own Pushback

If you pushed back and were wrong, state the correction factually and move on:

```
✅ "You were right — I checked [X] and it does [Y]. Implementing now."
✅ "Verified this and you're correct. My initial understanding was wrong because [reason]. Fixing."
```

No long apology, no defending the pushback. The correction and its evidence are the
whole message on that point.

## Owner-Facing Language

Upstream's style rules for replies to reviewers (its forbidden-responses list and
its ban on gratitude expressions) are **not** adopted. How findings and fixes are
reported to the owner follows the owner's own standing rules — Persian, simple,
short, direct, answer first — and the report standards of the skills that carry the
findings (`ponytail-review` for code findings, the cold-review triage format for
video findings). What this skill governs is the adjudication, not the register.

## Common Mistakes

| Mistake | Fix |
|---|---|
| Blind implementation | Verify against the artifact / codebase first |
| Adjudicating a finding away without proof | Evidence or it stands: frame proof for video findings, the line/test/measurement for code |
| Implementing past a settled owner decision | Stop and surface the conflict; settled decisions outrank suggestions |
| Partial implementation of a set with unclear items | Clarify all items first — unclear blocks everything |
| Treating a web reviewer's motion verdict as final | Frame-verify against the delivered file; the owner's eyes govern motion |
| Treating ChatGPT's audio remarks as a mix verdict | It cannot judge sound; route audio questions to Gemini web, measurement, or the owner |
| Batching fixes without verifying each | One at a time, verify each |
| Can't verify, proceed anyway | State the limitation, ask for direction |
| Rubber-stamping because the reviewer is "fresh" | Fresh context is why it catches things — and why it misses context. Reconcile, don't defer |

## Verification

After applying this skill to a set of received findings:

- [ ] Every finding was read in full and restated or clarified — nothing implemented under an unclear item
- [ ] Every finding carries a named outcome (accepted / rejected as false / rejected as outranked) with its evidence
- [ ] Video findings were adjudicated with artifact proof (frame proof where the finding is about what is on screen or how it moves)
- [ ] Motion findings from a web reviewer were frame-verified, and the owner's eyes were treated as governing on motion
- [ ] No ChatGPT audio remark was treated as a sound verdict
- [ ] Any conflict with a settled owner decision stopped the item and was surfaced, not resolved unilaterally
- [ ] Fixes were implemented one at a time and each was verified, with no regressions
