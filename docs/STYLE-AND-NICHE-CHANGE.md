# Changing the niche or the presentation style — the playbook

Written 2026-11-27 at the owner's request, after he asked whether his
hand stays open for a big change later (a different content niche; a
wholly different presentation style, e.g. all motion graphics and
animated SVG) — and pointed out that the first agent, on day one,
promised exactly this ("build the templates once and everything goes
in the template") and that months of running around followed instead.
This file exists so the next agent does not repeat that. Read it
whole before starting any niche or style change.

## 1. What went wrong the first time (do not re-derive this)

The day-one claim was not wrong about templates. It was wrong about
what makes a template library finished. The library was built WITHOUT
machinery that verifies its own output:

- Gates trusted self-declared records instead of measuring the
  rendered artifact (pixels, decoded frames, re-derived seals).
- Defects were found by hand, per episode, and patched per episode —
  so the same defect classes kept escaping into the next episode
  (the journal's 400+ lessons are mostly this pattern repeating).
- There was no definition of "stable", so building never had a
  finish line and never stopped.

The v2.11 rebuild is the correction: prevention by design (intent-only
data, derivations whose inputs carry their failure modes, gates that
assert universal invariants on the final artifact independently of the
builder), a planted-defect fixture required before any gate's pass
counts, fixes by class not by episode, and a measurable stability
definition (§5). A style change that skips this machinery will
reproduce the months of running around, whatever the style is.

## 2. What never needs rebuilding (the skeleton)

These parts are indifferent to niche and to visual style. A change
that touches them is not a style change — stop and ask why.

- The episode-state record and seal chain (seven stages, hash-bound,
  re-derived at verify time).
- The check-runner and its status model (PASS / FAIL / INCOMPLETE /
  NOT_APPLICABLE, with N/A derived by the runner from stage data,
  never declared by a builder).
- The deliverable-spec mechanism: every numeric deliverable value
  lives in ONE spec file; the gates reference the spec, never their
  own copies (proven by the spec-mutation fixture).
- Chunked rendering, the decomposed join (per-chunk evidence,
  stream-copy concatenation, global-only post-join checks), and the
  rule that the join never re-encodes the audio master.
- The two-act upload contract: viewing upload (always private, no
  approval input) and the separate hash-bound `set-visibility` act.
- The production discipline: STAGE_RULES checklists, the task-ledger
  habit, lessons recorded in this repo as they are earned, the
  two-stage review for delegated work.

## 3. Changing the niche only (same style)

Small. The pipeline does not know what the videos are about.

1. Record the decision in DECISIONS.md (owner's call; شورا where the
   standing arrangement applies).
2. Replace the topic-research inputs and source lists; rebuild the
   topic bench so production never idles waiting for research.
3. Review STORY_FORMAT.md: the eight-section shape is a story
   decision, not a code lock — amend it by decision if the new niche
   needs a different shape, and record the amendment the same way.
4. Extend the pronunciation dictionary and the channel-taste
   checklist where the new niche's names and visuals require it.
5. Run one lab episode end to end before the first real episode in
   the new niche. The stability counter (§5) does not reset for a
   niche change; a lab failure is a finding, not a reset.

## 4. Changing the presentation style (the real work)

Be honest with the owner about the shape of this job, in the words
used on 2026-11-27: the road is open, it is not short. The skeleton
(§2) carries over; the templates ARE the bulk of the system, so a
wholesale style replacement is a build project of the same order as
the original template build — done this time with the verification
machinery already in place. Never promise "build it once and it's
done"; promise the counter in §5 and let it judge.

Procedure, in order:

1. **Decide and record.** Owner decision in DECISIONS.md: the new
   style, what it replaces, what it deliberately keeps. شورا
   consultation before the design settles (standing arrangement),
   and prior-art research FIRST — how established producers build
   this style, published standards, post-mortems — before designing
   anything (owner rule, 2026-11-26).
2. **Work on a new version line.** A task branch off the frozen
   library, exactly like the v2.11 build. NEVER change the library
   in the middle of an episode; a style lands as a merged version
   before any episode depends on it.
3. **Build each new template family the v2.11 way:**
   - shot data carries editorial intent only — never derivable
     geometry or timing;
   - every derivable value is derived by one named derivation, and
     the derivation's inputs are treated as the risk surface;
   - every rendered element registers itself, and an independent
     check measures the OUTPUT (the pixel-oracle pattern: rendered
     pixels, not the builder's own numbers);
   - each family ships planted-defect fixtures it must catch before
     its first green counts, and a recorded red run is unconditional;
   - the family's values that belong in the deliverable spec are
     added to the one spec file, not embedded in gate code.
4. **Disposition the format-bound checks and values** — one line
   each, recorded in the version's build brief before building:
   - Format-neutral, keep as-is: loudness and true-peak, codec /
     bitrate floor, caption timing (both layers), flash safety,
     duration / frame-count, A/V parity.
   - Applies to any style that renders text: the minimum cap-height
     floor (24 px at 1080p, owner's eye decision 2026-11-27) binds
     the new style's text classes too; measure the new classes and
     record them like the old ones.
   - Applies while photographic faces appear: the face-coverage
     gate (OQ-12 values). A style without photographic faces makes
     it NOT_APPLICABLE — derived by the runner from stage data,
     never switched off by hand.
   - Style-specific, replace as a pair: the document highlight-band
     derivation and its check exist because the old style points at
     printed documents. The new style's equivalent attention device
     gets its own derivation + independent check, built to the same
     standard; the old pair is retired in the same version, not left
     running against content it no longer describes.
   - The chart sweep and chart templates: keep, extend, or retire
     by the same one-line disposition.
5. **Cold-review the new style** on rendered samples (channel-taste
   checklist, updated for the new style's rulings) before any full
   render.
6. **Lab episode first.** One fully synthetic episode runs the new
   style end to end — all gates, sample render, join, viewing
   upload — so first-exercise defects surface in the lab, not in
   production. Only then a real episode.
7. **Freeze the new line** under the standing freeze rule: after it
   lands, hardening is only for viewer-visible defects that escaped
   into a shipped episode, and the fix removes a freedom rather than
   adding a rule. Exceptions go in the exceptions register.

## 5. The stability counter (the only judge)

STABLE means, measurably: 3 consecutive episodes with zero template
escapes, zero mid-episode library changes, ≥98% first-pass chunks,
and no unresolved FAIL or BLOCKED. The counter started at Episode 10
under v2.10. A style change resets the counter to zero; a niche
change does not. Do not tell the owner the system is stable before
the counter says so — and if it resets, say that plainly, with the
escape that reset it.

## 6. The short list (tape this to the wall)

- Prior art first; design second; build third.
- Intent-only data; derive the rest; check the output, not the claim.
- Every gate ships a planted defect it must catch.
- Fix by class, never per episode.
- No library change mid-episode, ever.
- A change lands as a version, is lab-proven, then freezes.
- The counter decides "stable" — not the agent, not the calendar.
