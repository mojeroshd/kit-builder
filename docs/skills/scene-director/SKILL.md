---
name: scene-director
description: Scene Director — whole-film direction pass for Time And Ledger documentaries: acts/chapters, rhythm, seam beats, transitions vocabulary, hero holds. Use before shotlisting and again on the assembled film.
---

# Scene Director

Owner ruling 2026-12-14: scene design is directed as a whole film, not
per-shot template filling. A director pass runs BEFORE shotlisting
(period photos/documents sourced first) and again on the assembled
film (frames + timing), before owner viewing.

## The pass, in order
1. **Acts/chapters first.** Divide narration into chapters by argument
   turn, not by template availability. Each chapter gets: key question,
   establishing real photo/document, detail shots, one hero hold
   (number/document/comparison held long enough to read), exit beat.
2. **Narration seam = chapter break.** Two-part narration split sits
   inside a deliberate beat: chapter title or key question over a
   related real photo/document, music breath (bed dips/pauses), thought
   pause before part 2 speaks. Tone/speed change must read as a new
   chapter, never as a splice. Gate: seam shot is a chapter beat with
   >=1.2s hold before/after, no diagram mid-reveal across the seam.
3. **Rhythm variation.** Shot lengths vary with meaning: establishing
   wide -> detail -> evidence -> hero hold. No metronome cuts; no
   same-template run >3; semantic change every 2.5-4s, new composition
   every 7-11s, nothing static >12s.
4. **J/L-cut feel under continuous narration.** Picture changes land
   slightly before/after sentence ends, not always on them; next
   chapter's picture may arrive under the last words of the previous
   (L) or narration leads into a held picture (J). Judge cuts by
   playing across them.
5. **Breath beats.** Deliberate pause/hold before a reveal and after
   it lands; music dips under key lines, returns after. Silence is a
   tool, not dead air: the held frame must carry meaning.
6. **Transitions: small vocabulary.** Hard cut default; dissolve only
   for time/place change; wipe only for mechanism direction. No
   decorative transitions. Every transition answers: what does it clarify?
7. **Juxtaposition meaning.** Adjacent shots must argue: claim ->
   document, price -> payer, secrecy -> grouped table -> breakout.
   If a shot could move unchanged into another episode, cut it.
8. **Coded visuals lead, hero photos punctuate** (owner 2026-12-30,
   from Episode 38). Target about 65-70% coded visuals (charts,
   maps, counting numbers, diagrams, typeset quotes, the living
   ledger) and 30-35% hero archival photos; PhotoCard/PhotoFull at
   most 40% of non-EndCard shots (validator), each hero photo a
   continuous-tone scan (>=1200 px wide, >=540 px tall, >=32 gray
   levels, >=15% midtones; the single photo-quality rule). Documents appear as the typeset verbatim line with a
   readable highlighted excerpt (QuoteCard `props.excerpt`), never full-frame.
   A new visual event at least every 6.0 s (cut or in-shot beat), and
   the film opens on an animated outcome/tension event with the next
   event before 5.0 s. Floating icons and decorative stock banned;
   present-day imagery only for present-day lines. (Episodes 21-37:
   period photo/document base for the majority of runtime.)

## Hero object: the Living Ledger (owner 2026-12-30)
Give the episode one recurring hero object: a `HeroObject` ledger
(accounts such as PAID / PROFITED / BORE THE COST, flows between
them) with one `ledger_id`, placed at each argument turn where the
account changes (typically 3-5 appearances). It grows: each
appearance raises `stage`, carries every earlier entry
(`carried: true`) and adds the new ones on their spoken beats.
Amounts are claim-bound or `unknown`. Shape: docs/SCENE-AS-EVENT.md
(Hero Object template).

## Storytelling cards (owner 2027-01-01)
A people / cast breakdown is a `DossierCastGrid` (2-5 named people:
role, one key fact, optional status badge and archival portrait — a
monogram stands in when none is pooled; spotlight each person on the
beat the line names them). A tweet, email, headline or court /
engineering filing shown as the evidence is a `PrimaryArtifactCard`
with the artifact's exact words and the spoken phrase highlighted
(the phrase must occur in the text; crimson for the damning line).
Neither takes a shot asset or credit: the source line is
`props.source` (docs/SCENE-AS-EVENT.md "Storytelling templates").
**Second set (owner 2027-01-01):** a who-to-whom chain (money,
approvals, a load path; 3-6 named parties, one link `broken`
with its warning) is a `FlowNetworkDiagram`; a located event,
a move between places or a region-to-city zoom is a
`MapLocationZoom` (preferred over MapShot for new shotlists);
a code line, flag, record, spec clause or terminal log shown as
the evidence is a `CodeSpecTerminal` with the real, cited
excerpt and the spoken token as an exact `match`. All three
require `props.source` (RULES S06) and take no shot asset or
credit (docs/SCENE-AS-EVENT.md "Storytelling templates, second
set"). Before picking any of the five, read the recipe cards
(when to use / avoid, word and size caps, 2–3 hero diagrams per
episode, one crimson accent per frame) and time its beats to the
spoken words: docs/storytelling-recipes.md.

## Gate (deliberate violation must block)
Director checklist in production line: chapters declared, seam beat
present, hero holds listed, transition vocabulary respected,
asset-backed runtime share >=55% (Episodes 21-37 only; retired from
Episode 38 for the 40% photo cap and the 6.0 s pacing gate),
same-template run <=3. A shotlist
without a director pass does not seal scene_sample.

Prior art: documentary editing practice — split edits (J/L) hide
seams, silence/breath before-after key lines, cut for emotion/story
before geometry (Murch), assembly->rough->fine stages, chapter
hinges worked as transitions not footage faults.

## Restored skeleton (existed Nov, orphaned Dec — owner 2026-12-14)
Retention structure: open loop in first 30s, re-hook every 60-90s,
close loops explicitly, story sheet before scenes, ~8 chapters.
Directing levers (13): establishing, detail, evidence document,
hero number, comparison, map, portrait, chapter title, breath beat,
juxtaposition, callback object, present-day stake, next-episode hook.
NOT restored: per-section narration direction, cut/transition SFX, horn motif,
directing_inputs contract.

## Root-correction principle (owner 2026-12-14)
Every fix lands in the permanent production path/rules/tests;
the current episode is only the proof case. No episode-only patches.
