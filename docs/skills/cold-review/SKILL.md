---
name: cold-review
description: Use for every 540p draft and 1080p final render — the Neon High review step (the installed Gemini skill `youtube-documentary-qa` on Pass 1 at 540p and Pass 2 at 1080p; Tier-1 six-pillar P0/P1/P2 timestamped defects triaged [FIXABLE IN CUT] / [SYSTEMIC]; one fix commit; hard max-r2, never an automatic Render #3) plus the cold first-viewer review — when the finished film is ready for its cold first-viewer review before delivery to the owner (full_render, F7/F8 — since 2026-12-05 the Gate 4 sample stage is NOT web-reviewed; its review is the deterministic checks plus the fresh-eyes factual pass in this skill), when a cold review needs to be run or triaged, or when the cold-review route (Gemini web `Neon`, `Thinking level: High` — the single reviewer, owner ruling 2026-12-29; AI Studio fallback) is invoked, fails, or returns findings.
---

# Cold Review — the cold first-viewer review of rendered video samples

> Written for this toolchain, 2026-11-22, from the owner's settled rulings and the recorded production practice; no upstream.

> **SCOPE CHANGE (2026-12-05, programme items (e)+(m) — read first):**
> the Gate 4 SAMPLE stage no longer routes samples or the stills pack
> to external web reviewers. Across E13+E14 the sample-stage web
> reviews produced zero accepted defects; everything frame-changing
> came from the owner, the deterministic checks or the factual
> sweeps. For scene_sample entries dated on or after 2026-12-06 the
> step is REMOVED, not optional: do not run these routes on samples,
> do not record a `cold_review` / `stills_review` for a scene_sample
> entry (episode_state refuses one), and do not re-add the step. The
> sample stage's review is the deterministic pre-cut checks (the
> stills pack is still assembled and measured by the stills/preflight
> machinery), the fresh-eyes factual pass below (D16, unchanged), and
> the owner's viewing of the finished film. **This skill's routes now
> serve the FINAL FILM only:** the video cold review binds at
> full_render (F7) and the stills-pack review at full_render (F8),
> exactly as written below. docs/STAGE_RULES.md D13/D14 carry the
> removal; docs/DECISIONS.md 2026-12-05 records it.

## Neon High review step — two passes, max-r2 (owner order 2026-12-31)

Binds every current and future episode, Episode 38 included. An
episode gets at most two renders and exactly two review passes, in
this fixed order:

```
Render #1 540p draft  →  Pass 1 (youtube-documentary-qa)  →  ONE fix commit
  →  Render #2 1080p final  →  Pass 2 (youtube-documentary-qa)  →  stop (max-r2)
```

1. **ALWAYS invoke the installed Gemini skill `youtube-documentary-qa`**
   in Gemini web (`Neon`, `Thinking level: High`; AI Studio fallback
   only when Gemini web is down, same skill if available there, the
   substitution recorded) on BOTH renders: **Pass 1** on the 540p
   draft itself (`final-540p-draft.mp4`, no proxy) and **Pass 2** on
   the 1080p final (or its one 480p ~17 MB review copy, owner order
   2026-12-08). The pass is never skipped, replaced by a plain prompt
   or run on only one render; if the skill cannot be invoked the pass
   is a failed route, reported by name (Triage rules), never silently
   dropped. The audit prompt below goes to the skill as its request,
   so the defect format stays the six pillars and the P0/P1/P2
   timestamped list.
2. **Triage every defect** — after frame/audio verification on the
   file (a line the file does not confirm is struck with its reason) —
   with exactly one tag:
   - **[FIXABLE IN CUT]** — fixable inside this episode: its shotlist,
     copy, mix or assets.
   - **[SYSTEMIC]** — needs a toolchain or rule change. Log it for the
     owner (the owner defects report and the between-episodes backlog,
     with timestamp, pillar and the rule or tool it needs) and do NOT
     fix it in the episode — the toolchain stays frozen mid-episode
     (docs/RULES.md C03).
3. **One fix commit after Pass 1.** Fix ALL [FIXABLE IN CUT] P0 plus
   the top 3 [FIXABLE IN CUT] P1 (ranked by viewer impact) in ONE
   single commit on the episode branch, then Render #2. A selected
   defect's class is swept across the episode inside that same commit
   (HANDOFF.md sweep-the-class). Remaining fixable P1 and all P2 are
   recorded in the triage, not fixed in a second commit.
4. **Hard max-r2 ceiling.** 540p Pass 1 → fix commit → 1080p Pass 2,
   then stop. There is never an automatic Render #3. Any
   [FIXABLE IN CUT] P0 still present after Pass 2 is escalated to the
   owner with its timestamps and proposed fix, with no re-render;
   only the owner's explicit order starts a third render. Pass 2's
   P1/P2 and every [SYSTEMIC] line go into the same owner report.

## Tier-1 broadcast audit — the defect format of both passes (owner order 2026-12-31)

Every render of an episode — the 540p draft (Render #1, Pass 1) and the
1080p final (Render #2, Pass 2) — is audited against Tier-1 broadcast
documentary standards (PBS NOVA / BBC Horizon / HBO) before the owner
sees it. The audit runs on the exact rendered file (the 540p draft
itself, no proxy; the 1080p final or its one 480p review copy) through
the `youtube-documentary-qa` skill and its output is the defect list
below. It sits beside the cold first-viewer review: the cold prompt
stays verbatim and blind; the audit is a second, separate message to
the same reviewer (Gemini web `Neon`, `Thinking level: High`, invoking
`youtube-documentary-qa`; AI Studio fallback) plus the agent's own
pass, and every defect is frame/audio-verified on the file before it
is accepted (Triage rules).

### The six pillars

1. **Narrative Pacing** — a hook with an outcome or tension inside the
   first 5 s; one explanatory job per scene; a visual event at least
   every 6.0 s; chapter turns land on the argument's turns; no held
   dead frame, no rushed payoff; the close lands on the human cost.
2. **Visual / Diagram Integrity** — every diagram is specific to the
   episode and accurate (2-3 HeroObject hero diagrams, real archival
   evidence); charts plot true quantities on zero-based scales with a
   labelled axis unit and exact values; a percentage difference reads
   as baseline vs total (100 vs 125); bar counts match the copy; one
   spatial orientation held across shots (no mirrored diagram, maps
   north-up); no generic fallback metaphor (snapping box-beam, water
   waves under land structures, unlabeled scale, empty conference
   circles, envelope for a voicemail); source credit in the fixed
   lower-left title-safe corner, clear of geometry and branding.
3. **Narration-to-Screen Factual & Polarity Sync** — every on-screen
   figure, date, name and quote equals the claim ledger and the locked
   narration; every callout is authored copy, never a mid-phrase slice
   of the narration; negations survive verbatim; negative status
   (NOT QUALIFIED, MISSING, FAILED TO CLOSE) shows the red cross,
   positive/verified the gold check; archival evidence appears on its
   exact spoken line.
4. **Voiceover Continuity** — one voice from first word to last: same
   timbre, pace, room and loudness across the part seam and every
   pickup; no prompt leak, clipped word or tail burst; slash numbers
   and technical abbreviations spoken in their normalized form.
5. **Sound Design / Mix** — narration clearly on top at the approved
   bed ratio; the bed moves through its acts (hook, analytical build,
   pre-failure tension, low or silent breath under the casualties/
   closing) with no abrupt level jumps; no cut, chapter or transition
   sound (slap, shutter, whoosh, impact, riser) and no horn; any
   effect is subtle and motivated by a visible event.
6. **Immersion Breakers** — anything that pulls a viewer out: text
   collisions or cut-off text, unreadable text, wrong-era or
   contradicting assets, stepped counters, black or empty stretches,
   crossfade flashes, watermark/credit clutter, a face cut by a plate.

### The audit prompt (sent to `youtube-documentary-qa` as its own message after the cold review)

```
Audit this documentary render against Tier-1 broadcast documentary standards (PBS NOVA, BBC Horizon, HBO). Go through it from start to finish under six pillars: 1 Narrative Pacing, 2 Visual/Diagram Integrity, 3 Narration-to-Screen Factual & Polarity Sync, 4 Voiceover Continuity, 5 Sound Design/Mix, 6 Immersion Breakers. List every defect as one line: severity (P0 = breaks trust or accuracy, must fix before release; P1 = clearly below broadcast standard; P2 = polish), timestamp (m:ss or m:ss-m:ss), pillar number, what is on screen or in the sound, and why it falls short. Sort by timestamp. Do not list strengths. If a pillar has no defect, write "pillar N: no defect".
```

### The output: a P0/P1/P2 timestamped defect list

The audit record (beside the cold-review record of the same render)
is one list, sorted by timestamp, one defect per line:

```
P0 | 3:42      | pillar 3 | [FIXABLE IN CUT] | card "FUNDS TOUCHED" drops the narration's "not" | source: narration cue E38_024
P1 | 0:51-0:58 | pillar 5 | [FIXABLE IN CUT] | bed stays at build level under the casualties; no breath
P2 | 7:10      | pillar 6 | [SYSTEMIC]       | credit corner collides with the lower-left plate in the template | logged for owner
```

The triage tag is added by the agent after verification; the
reviewer's line is kept as it came, the tag and any strike reason
beside it.

- **P0** — accuracy, polarity or trust breaks (a wrong figure, a dropped
  negation, a mirrored diagram, a voice change, a cut/transition sound):
  every [FIXABLE IN CUT] P0 from Pass 1 is in the one fix commit; one
  still present after Pass 2 is escalated to the owner (timestamps +
  proposed fix), with no re-render.
- **P1** — below broadcast standard (pacing holes, a generic metaphor,
  an unlabelled axis, a level jump): the top 3 [FIXABLE IN CUT] P1 from
  Pass 1 are in the one fix commit; the rest are recorded.
- **P2** — polish: recorded; never a reason for a further commit or
  render.

Each line is frame/audio-verified on the file before it is triaged; a
line the frames or the sound do not confirm is struck with its reason.
Pass 1 (540p) drives the one fix commit before Render #2; Pass 2
(1080p) is the last pass — its open lines go to the owner with the
private film, never to a Render #3.
The machine checks behind pillars 2, 3, 4 and 5 run pre-render
(docs/STAGE_RULES.md broadcast standard); the audit is the
eyes-and-ears check on the rendered file.

## What "cold" means

A cold review is a first viewing by someone who knows nothing about how the sample
was made. The reviewer gets the sample and the cold prompt below — and nothing else.

- **No complaint list.** Never tell the reviewer what to look for, what went wrong
  last time, or what the producer is worried about. A reviewer told what to find
  will find it, and the review's value is that it is cold.
- **No production context.** No stage records, no design notes, no reasoning, no
  claim about what the sample is supposed to prove.
- Only **ARTIFACT + CONTRACT** leave the house (see The one reviewer). No keys,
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

## The stills cold prompt (pre-render; stage rule F8)

Before the video render, the probe stills of ALL shots are assembled
into a pack (`tools/build_stills_pack.py`: contact sheets, one row
per shot with its spoken line printed under its frames, plus a
questions file) and reviewed cold. This review is a stage record:
the full_render entry carries a `stills_review` record whose
`pack_sha256` must equal the assembled pack's hash (episode_state.py
fails closed otherwise; adoption scope and the full record shape
are in docs/STAGE_RULES.md, rule F8). At the SAMPLE stage the pack
is assembled and measured by the deterministic machinery only —
its web review there (the former D14) was removed 2026-12-05; see
the scope note at the top of this skill.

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
triage item in the stills_review record, with a note. The reviewer is
Gemini web (`Neon`, `Thinking level: High`), recorded by name in
`routes` (owner ruling 2026-12-29). For the final film the agent
makes ONE low-size review copy (480p small, about 17 MB for a
ten-minute film), uploads it to the reviewer itself, and brings back the results — never handing the owner a
link or a prompt to run himself (owner order 2026-12-08). The
stills review never replaces
the video cold review — it runs BEFORE the render so the defects
it catches cost stills, not a render.

> **Provenance of the prompt text:** fixed text from the
> early-detection layer build (owner-approved proposal,
> 2026-11-23; docs/DECISIONS.md). It is a separate artifact from
> the video cold prompt above; do not merge them, and do not
> paraphrase either per run.

## The one reviewer (owner ruling 2026-12-29)

The cold review has ONE reviewer: **Gemini web, model `Neon`, with
`Thinking level: High`**, pre-render (the stills pack, F8) and
post-render (the exact delivered film, F7). The former 4-account
panel (extra Google accounts, ChatGPT web, Qwen web) is retired; do
not run or require it. Record the route by name in `routes`
(`gemini-web-neon`).

- Route: gemini.google.com, via the saved Secure Vault login; pick
  the `Neon` model and set `Thinking level: High` before sending.
- It judges **sound + vision** together: the mix, the music
  audibility, the pacing, and the picture.
- For every 540p and 1080p render the Tier-1 audit runs through the
  installed Gemini skill `youtube-documentary-qa` (Neon High review
  step above: Pass 1 and Pass 2, max-r2).
- Sign-in goes through the Secure Vault, never chat or files. Web
  sessions expire within ~a day; an expired session is a route
  failure to report (see Triage rules), not a reason to skip silently.
- **Fallback only when Gemini web is down (owner ruling,
  2026-11-25):** run the same review through **Google AI Studio**
  (aistudio.google.com, same Google account): attach the file, pick
  the strongest Gemini model that accepts video at its highest
  thinking level, and use the same cold prompt verbatim. Record the
  route as `gemini-aistudio`. AI Studio can also inspect only a time
  slice (`start_offset`/`end_offset`) — use it for focused re-reviews
  of the changed windows of a fixed film.
- **Verify every finding** on the actual file before accepting it:
  frame-check the picture at its timestamp and listen to / measure
  the audio (see Triage rules). The reviewer's word is never a
  verdict on its own.

### The one review copy (owner order 2026-12-08)

For cold review of a finished film, make **ONE low-size copy — 480p
small, about 17 MB for a ten-minute film** — and upload it to the
reviewer. The agent itself makes the copy, uploads it, and brings
back the results; never hand the owner a link or a prompt to run
himself.

### What leaves the house

- Only **ARTIFACT + CONTRACT** leave the house: the sample file under review and
  the cold prompt (web routes) or the tool's fixed prompt (API route).
- **No keys, accounts, or internal data in any prompt** — no credentials, no
  session context, no stage records, no complaint list.

## The fresh-eyes factual viewer pass (Gate 4 sub-step, required)

Born 2026-12-04, from the owner's two E14 catches. The cold review judges
how the sample *feels*; nothing in it verifies what the sample *says*. This
pass is the factual complement, and it is **not** a cold route: the
reviewer is fresh, not blind — facts can only be checked against records.

- **Who:** an agent that did **not** build the episode (a subagent, or an
  external route with vision). The builder never runs this pass on their
  own episode — fresh eyes are the mechanism, not a courtesy.
- **Inputs — only these:** the finished sample file, and the intent
  records: the locked narration text, the claim ledger, and the series
  catalogue + production queue (`docs/series-catalogue.json`). No design
  notes, no stage reasoning, no triage history, no complaint list.
- **The factual checklist (facts only):** read **every** on-screen date,
  figure, name and title in the sample, and verify each against its
  record — dates, figures and names against the claim ledger and the
  locked text; chart and card values against the ledger; spoken figures
  against the locked text where the sample carries sound; and the
  EndCard promise against the catalogue and the queue (the card must
  name the queue's head and no already-published episode).
- **Output: mismatches only.** Each mismatch is reported as: timestamp /
  shot, what the screen shows, what the record says, and which record.
  No aesthetic judgement, no suggestions, no praise — aesthetics stay
  with the cold review. "No mismatches" is a complete report.
- **Triage:** every reported mismatch is frame-verified by the
  coordinator on the delivered file before it is acted on — the factual
  pass can misread too (E14: a reviewer's "May 1803" was a storyboard
  misread; the production frame read 1893). A mismatch the frames do not
  confirm is not a defect.
- **Placement:** runs on the finished Gate 4 sample, before the owner
  sees it; the report is recorded as the scene_sample entry's
  `factual_review` record (D16) — since 2026-12-05 this pass, with
  the deterministic pre-cut checks, IS the sample stage's review.
  The machine EndCard gate
  (`endcard_check`, in still_preflight) proves the card at preflight —
  this pass is the eyes-on-the-delivered-file backstop, and the only
  check that reads figures off the rendered charts and cards against
  the ledger.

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
- [ ] **Sound effects:** no cut, chapter or transition sound (slap,
      shutter, whoosh, impact, riser) and no horn; any effect present is
      subtle and motivated by a visible on-screen event (RULES S27).
- [ ] **Counters:** no counter that steps instead of counting, and no counter that
      vanishes at its final value instead of holding it to be read.
- [ ] **Documents:** no document that starts unreadably small, and no document cut
      before it can be read.
- [ ] **Cast and artifact cards (DossierCastGrid / PrimaryArtifactCard):** the
      highlighted words on an artifact card are the spoken phrase, verbatim, on
      the artifact's own text; the spotlit person is the one the line names; a
      monogram is correct only where the shotlist names no `photoSrc` — a
      monogram where a portrait was named is a missing asset (defect).
- [ ] **Flow, map and code cards (FlowNetworkDiagram / MapLocationZoom /
      CodeSpecTerminal):** each edge lands on the words that name it and
      the broken link is the one the line says failed; the held map stop
      is the place the line names, on real geography; the marked code
      token is the spoken one on its exact line, and the excerpt's source
      line names a real file / spec (no "illustrative" or invented code —
      RULES S06). A missing or unsourced citation line is a defect.
- [ ] **Storytelling recipes (docs/storytelling-recipes.md):** each
      storytelling card keeps its recipe caps; at most one crimson accent
      and one shadowed callout per frame; no Mermaid-style boxes; each
      cued beat lands on (2 frames ahead of) the word that names it;
      any SFX is a subtle motivated S27 cue; title / thumbnail / cold
      open follow the three packaging rules.
- [ ] **Fresh-eyes factual pass:** the fresh-eyes factual viewer pass (above)
      has run on this file by an agent that did not build the episode, and
      every mismatch it reported is triaged.

## Triage rules

Reviewer and machine findings are data, not verdicts. Triage every finding before
acting on it:

- **Frame-verify before accepting.** Every machine / reviewer finding is
  frame-verified on the delivered file before it is accepted. The web reviewers
  sample ~1 frame per second and misread fast motion and crossfade instants; a
  finding that the frames do not confirm is not a defect.
- **Excerpt map first (joined samples).** Before reading any review of a
  joined samples file, build the excerpt map: file time → episode time → the
  shots actually present, from the sealed shotlist. A timed finding that names
  content absent from the map is rejected as not describing the delivered
  file, without further work. (E11, 2026-11-29: the Gemini web route invented
  a full running order for the joined samples — charts and cards at
  timestamps where the file holds other shots; the Qwen route's descriptions
  mapped onto the file excerpt by excerpt. The map is what tells the two
  apart.)
- **The owner's eyes govern motion.** Where the owner and a reviewer disagree on
  motion (a counter reading as stepped, a zoom reading as a pan), the owner's
  eyes govern.
- **Settled owner decisions outrank reviewer suggestions.** A suggestion that
  contradicts a settled ruling is rejected on that basis — for example a reviewer
  asking for cut/transition SFX, or for dropping the word-by-word reveal. Do not re-open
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
