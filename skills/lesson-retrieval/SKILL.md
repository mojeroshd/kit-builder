---
name: lesson-retrieval
description: Use when designing any method, fix, or subagent brief for a production stage, before the design work starts; when a brief for delegated work is being written; or when a recorded method is about to be replaced or deviated from.
---

# Lesson Retrieval — read the recorded experience first

> Written for this toolchain, 2026-11-22, from the owner's settled rulings and the recorded production practice; no upstream.

## The rule

Before designing **any** method, fix, or subagent brief for a stage, **first**
search the recorded experience. Designing from scratch while a recorded method
exists is the standing failure this skill prevents: the experience was paid for
once, in production, and it lives in the kit records — not in any agent's memory.

Search first. Design second. If the search changes nothing, it still costs minutes;
rediscovering a settled lesson costs a production round.

## Where to search

Search all of these, in the kit repo, before designing:

- **`docs/LESSONS.md`** — the journal of recorded experience. **Search by keyword;
  never read it in full** (kit rule C26). It is a journal to query, not a document
  to load.
- **`docs/DECISIONS.md`** — the decided changes: what was settled, when, and why.
- **`docs/STAGE_RULES.md`** — the 44 hard rules, one checklist per stage.
- **`docs/RULES.md`** — the kit's standing rules (the C-rules cited below live
  here).
- **The relevant method doc** for the stage — for example
  `docs/FROZEN_FORMAT_V1.md` for scene / format work. Name the method doc you
  searched in the brief.

## How to search — by symptom, not by solution

Search by keywords from the **symptom** or the **stage**, not from the planned
solution.

- Symptom keywords: what is wrong, what the viewer / listener / gate reported, the
  stage name, the artifact type (counter, DocPage, credit, bed, highlight…).
- **Searching by the solution only finds confirmation.** If you search for the fix
  you already intend, the journal will politely agree with you and hide the lesson
  that rules it out. Search the problem; let the record propose the solution.
- Run several phrasings. A lesson is filed under the words of the day it was
  learned, not under yours.

## What the brief must carry

Every brief for delegated work must carry the recorded experience it relies on:

- **Cite the lesson numbers** it relies on: L-numbers from `docs/LESSONS.md`, and
  the dates of the relevant entries in `docs/DECISIONS.md`.
- A brief with no citations has not done this search — send it back, do not run it.
- **If the search finds nothing, say so in the brief**, in this shape:

  ```
  no recorded experience found; searched: <queries>
  ```

  List the actual queries run. This is the same Reuse-line discipline as kit rule
  C41: the absence of a find is itself a reported result, never a silent gap.

## Replacing a recorded method

A recorded method may be replaced **only explicitly**:

- The replacement and its reason are recorded in `docs/DECISIONS.md`.
- **Silent deviation is a defect** — doing something other than the recorded
  method without a DECISIONS entry is a failure even if the new way works, because
  the next agent will read the record, follow it, and diverge from what actually
  shipped.
- Until the DECISIONS entry exists, the recorded method governs.

## Recording new experience

New experience is recorded **the same day** it is learned:

- Via **`scripts/append_lesson.py`**, into the same journal (`docs/LESSONS.md`) —
  **never scattered new files**. A lesson in a new file is a lesson nobody finds.
- **IDs are assigned at merge time**, per kit rules C34–C37. Do not pre-assign or
  guess an L-number in a draft, a brief, or a report; the journal assigns it when
  the lesson lands.

## Verification

This skill was applied correctly when:

- [ ] The search ran before any design work, across LESSONS (by keyword, not read
      in full), DECISIONS, STAGE_RULES, RULES, and the stage's method doc
- [ ] The search keywords came from the symptom or the stage, not from the planned
      solution
- [ ] The brief cites the L-numbers and DECISIONS dates it relies on — or carries
      the `no recorded experience found; searched: <queries>` line with the real
      queries
- [ ] Any replacement of a recorded method has an explicit DECISIONS entry naming
      the replacement and its reason; no silent deviation
- [ ] Any new experience from the work was appended the same day via
      `scripts/append_lesson.py`, with its ID left to merge time (C34–C37)
