---
name: cold-review
description: Use when a rendered video sample is ready for review before delivery to the owner, when a cold first-viewer review needs to be run or triaged, or when any of the cold-review routes (Gemini web, ChatGPT web, Gemini API defect pass) is invoked, fails, or returns findings.
---

# Cold Review — the cold first-viewer review of rendered video samples

> Written for this toolchain, 2026-11-22, from the owner's settled rulings and the recorded production practice; no upstream.

## What "cold" means

A cold review is a first viewing by someone who knows nothing about how the sample
was made. The reviewer gets the sample and the cold prompt below — and nothing else.

- **No complaint list.** Never tell the reviewer what to look for, what went wrong
  last time, or what the producer is worried about. A reviewer told what to find
  will find it, and the review's value is that it is cold.
- **No production context.** No stage records, no design notes, no reasoning, no
  claim about what the sample is supposed to prove.
- Only **ARTIFACT + CONTRACT** leave the house (see The three routes). No keys,
  accounts, or internal data in any prompt.

The review happens **before** delivery to the owner. The owner must never be the
first viewer.

## The cold prompt

Use this text verbatim, with no additions, no preamble, and no complaint list
attached:

```
Watch this video sample carefully from start to finish, as a first-time viewer who knows nothing about how it was made. It is a sample from a history documentary. Tell me everything a normal viewer would notice: anything that looks wrong, confusing, cheap, hard to read, badly timed, or off in the sound — and also what works well. Give timestamps for each point. Be specific and honest; do not be polite.
```

> **Provenance of the prompt text:** this is the standing prompt as recorded in the
> coordinator's records and used verbatim for every cold review since 2026-11-21;
> a full-text search of the kit records for an independently filed copy was
> attempted during this build. Treat the text above as the fixed text until the
> owner changes it explicitly; do not paraphrase, shorten, or "improve" it per run.

## The stills cold prompt (pre-render; stage rules D14/F8)

Before the video render, the probe stills of ALL shots are assembled
into a pack (`tools/build_stills_pack.py`: contact sheets, one row
per shot with its spoken line printed under its frames, plus a
questions file) and reviewed cold. This review is a stage record:
the scene_sample / full_render entry carries a `stills_review`
record whose `pack_sha256` must equal the assembled pack's hash
(episode_state.py fails closed otherwise; adoption scope and the
full record shape are in docs/STAGE_RULES.md, rules D14/F8).

Use this text verbatim for the stills review, with the pack's
questions appended after it (question text and shot labels exactly
as the pack's questions.json prints them):

```
Look at these contact sheets as a first-time viewer who knows nothing about how they were made. Each row is one shot from a history documentary, with the line spoken over it printed under its frames. Go through every row and tell me everything a normal viewer would notice: anything that looks wrong, confusing, cheap, hard to read, or out of place — and also what works well. Refer to each point by the shot label printed on its row. Be specific and honest; do not be polite.

Then answer the numbered questions below from the pictures alone, exactly as if the sound were off: for each one, write precisely what figure, route, or result you read. If a question's picture is not clear enough to answer, say so — do not guess.
```

The questions are the muted-viewer probe: one per NumberCard (its
held final frame), MapShot (its completed route) and chart (its
completed frame). The coordinator compares each answer with the
expected reading recorded in questions.json; every mismatch is a
triage item in the stills_review record, with a note. The route is
Gemini web (mandatory, as for the video cold review); ChatGPT web
may add a visual second opinion. The stills review never replaces
the video cold review — it runs BEFORE the render so the defects
it catches cost stills, not a render.

> **Provenance of the prompt text:** fixed text from the
> early-detection layer build (owner-approved proposal,
> 2026-11-23; docs/DECISIONS.md). It is a separate artifact from
> the video cold prompt above; do not merge them, and do not
> paraphrase either per run.

## The three routes

Run the routes that apply to the sample. Each route is a different viewer with
different limits; none substitutes for another.

### 1. Gemini web — sound + vision

- Route: gemini.google.com, via the saved Secure Vault login.
- This is the only web route that judges **sound + vision** together: the mix,
  the music audibility, the pacing, and the picture.
- Sign-in goes through the Secure Vault, never chat or files. Web sessions expire
  within ~a day; an expired session is a route failure to report (see Triage
  rules), not a reason to skip silently.

### 2. ChatGPT web — visual second opinion only

- Route: chatgpt.com, via the saved Secure Vault login.
- **Visual second opinion only. It cannot judge sound subjectively** — never treat
  its audio comments as a mix verdict.
- Sign-in goes through the Secure Vault, never chat or files. Web sessions expire
  within ~a day.

### 3. Gemini API defect pass — fixed-prompt defect hunter

- Route: the kit's `scripts/gemini_qc.py`.
- A fixed-prompt defect hunter, not an impression reviewer: it hunts the defects
  its prompt names (for example text clipping/overflow and alignment defects).
- **Budget-capped per episode: 4 requests, hard cap 5, enforced by the tool.**
  The cap is not this skill's to raise; an exhausted budget is a route failure
  to report.

### What leaves the house

- Only **ARTIFACT + CONTRACT** leave the house: the sample file under review and
  the cold prompt (web routes) or the tool's fixed prompt (API route).
- **No keys, accounts, or internal data in any prompt** — no credentials, no
  session context, no stage records, no complaint list.

## The fixed obvious-things checklist

Checked **on the delivered file, every time**, by the coordinator, in addition to
whatever the routes return. A sample is not ready for the owner until every item
below has been checked on the file itself:

- [ ] **Black / empty stretches:** no black or empty stretch ≥1s without frame
      proof of a designed element in it.
- [ ] **Text timing and collisions:** no text collisions, no text cut off, no text
      appearing before or after its spoken moment.
- [ ] **Readable text:** no unreadable text — text over busy backgrounds sits on a
      backing plate.
- [ ] **Asset identity audit:** no modern or wrong-era assets, and no asset whose
      own printed text contradicts the narration line it illustrates. The audit
      covers what is printed **on** the image — issuer, subject, date — including
      page furniture / running heads, and the on-screen credit text itself (a
      credit naming an unrelated institution is a defect even when the image
      texture is fine).
- [ ] **Music audibility:** music is not inaudible in narration gaps, and not off
      the approved bed ratio.
- [ ] **No sound effects:** no sound effect is present. SFX are removed;
      narration + music only.
- [ ] **Counters:** no counter that steps instead of counting, and no counter that
      vanishes at its final value instead of holding it to be read.
- [ ] **Documents:** no document that starts unreadably small, and no document cut
      before it can be read.

## Triage rules

Reviewer and machine findings are data, not verdicts. Triage every finding before
acting on it:

- **Frame-verify before accepting.** Every machine / reviewer finding is
  frame-verified on the delivered file before it is accepted. The web reviewers
  sample ~1 frame per second and misread fast motion and crossfade instants; a
  finding that the frames do not confirm is not a defect.
- **The owner's eyes govern motion.** Where the owner and a reviewer disagree on
  motion (a counter reading as stepped, a zoom reading as a pan), the owner's
  eyes govern.
- **Settled owner decisions outrank reviewer suggestions.** A suggestion that
  contradicts a settled ruling is rejected on that basis — for example a reviewer
  asking for banned SFX, or for dropping the word-by-word reveal. Do not re-open
  settled questions because a cold reviewer raised them.
- **A failed route is reported, never silently skipped.** If a route cannot run
  (login expired, provider error, budget exhausted), the delivery report names
  the route and the reason. Skipping is acceptable; silent skipping is not.
- **Review before delivery.** All of the above happens before the sample reaches
  the owner. The owner must never be the first viewer — a defect the owner finds
  first is a failure of this process, not of the owner's eyes.

## Closing note — gate status

**Gate status (2026-11-22): this review IS a stage gate** — the owner approved
the F5 item explicitly («اجازه میدم», 2026-11-22): rules D13/F7 (`[machine]`)
in `docs/STAGE_RULES.md`, enforced by `scripts/episode_state.py` on
scene_sample and full_render records dated on or after 2026-11-22.

Before that approval this skill was a mandatory working procedure only, and
its closing note stated plainly that it did not claim gate status; that
position is superseded by the line above.
