# E10 — video cold review triage (coordinator)

- Route: gemini-web (Gemini web, kokojamboooai@gmail.com, new chat,
  2026-11-25 23:20–23:26 EST)
- Conversation: https://gemini.google.com/app/73898765eca8425a
- Verbatim reply: runtime/e10/scenes/cold-review-video-gemini-web.md
- Artifact: the shipped fix-round-1 sample (sha256 bf9dea3c…, 562.433 s),
  reviewed via a 720p encode (54,577,139 bytes)
- Prompt: verbatim cold video prompt from the cold-review skill.

## Accepted — one item, fix round 2

- **E10_31 gavel (05:10–05:15).** The line is a broker's margin call
  ("On March 10, Merrill Lynch called their Bermuda company for
  forty-four point six million dollars"); the backing is a judge's gavel,
  whose visual meaning is a court ruling — the wrong institution, flagged
  independently by both cold passes (stills re-review and this video
  review). Frame-verified by the coordinator on the shipped file
  (t = 312 s). Same aptness class as the E10_33 Beaufort fix in round 1.
  Fix: replace photo-gavel with an apt licensed image (broker / trading
  floor / telephone era image), coordinator identity-checks the raw file
  before the swap, chunk re-render + splice + focused re-review of the
  changed window.

## Refuted by frame / file evidence

- **"519 OZ" glitch (01:28).** E10_10 is a NumberCard with count:true —
  shotlist anchors run 0 → 5,000 over 2.16 s and the value then holds to
  the shot end (5.87 s). The reviewer's 519 is a mid-count sample of the
  counter doing exactly what the format requires.
- **Historical chart axis "only goes down to 19" (06:36–06:46).**
  Frame-verified at t = 400 s on the shipped file: E10_42 plays over the
  SEC report's own settlement chart (public domain, credited on screen);
  the frame is a mid-move crop whose axis reads 20–35 while both lines
  plunge below the visible area. The chart is not capped at 19 and does
  not contradict the spoken $10.80 close; the reviewer read a crop as the
  chart's full range.
- **End card "about two seconds" (09:18).** E10_61 runs 5.0 s by the
  shotlist (557.4–562.4 s). Reviewer imprecision.
- **Music dip at the climb (02:44–02:47).** Measured on the shipped file:
  bed-to-narration REL −13.61 dB against the approved −13.83 ± 1.0 dB,
  constant-gain bed. No dip exists in the file.
- **"Garbled" narration at 07:29.** The final-master dual-ASR audit found
  zero genuine deviations; the garble is in the reviewer's own transcript
  (same noise class as the QC addendum triage).

## Rejected — settled format or narration-carried design

- Word-by-word statement bars called "template preset / pasted on"
  (00:24, 01:20, 01:34, 04:24): the settled KineticStatement design.
- Long document holds (01:00–01:18, 01:40–01:49, 02:02–02:16,
  03:32–03:54, 04:32–05:01, 08:10–08:25): DocPage shots whose highlights
  draw on the spoken passages (verified in the stills review); durations
  follow the narration. Pacing taste, format settled.
- Opening document wall / report cover at the end: the locked Exhibit
  opening and the deliberate bookend (narration names the report as the
  sentence the story opened with).
- Map route "wobble" (00:52): the template's route draw; the reviewer
  samples ~1 fps from a CRF-28 review encode. Motion verdicts rest on the
  master and the owner's eyes.
- Quote card 14 s hold (04:08–04:22): QuoteCards hold for the spoken
  quote's duration by design.
- Number-stepping cards (02:48, 03:00, 05:42, 07:02, 07:18): each value
  lands on its own spoken beat; every figure digit-verified against the
  locked narration in the final-master QC addendum. "$1,100M" vs spoken
  "one point one billion" is the settled card format.
- AreaCompare squares (02:34): areas are value-true (195 vs 144.6 →
  side ratio √1.349 ≈ 1.16); the labels are the claim ledger's own terms
  (Hunt position vs all other reported U.S. stocks; 195 + 144.6 = 339.6 ≈
  the narrated "about 340 million ounces"). Comprehension note only.
- Times Square street shot (03:22): era/thematic motif, already triaged
  in the stills review.
- "Two lines cannot be filled in" with no ledger visual (08:00): the
  line says the figures are unknown; the three-column Ledger card stands
  in the Ledger section. Showing filled lines would contradict the text.
- Flat opening energy / exposition pacing: the settled one-flat-voice
  delivery; the same review praises the writing and the explanations.

## Positives recorded

Premise and structure praised; margin/settlement explanation "genuinely
clear"; the $9→$35 climb and paper-vs-cash turn; the $96.8M sensitivity
beat; the day-by-day late-March sequence "builds genuine momentum"; the
wipeout contrast; the ending "nuanced, unvarnished".

---

## Addendum — focused video re-review after fix round 2

Route: Gemini web, 2026-11-26 03:41–03:46 EST. Input: a
100-second window (268–368 s) of the FINAL fix-2 sample
(sha256 4bfcd065…), 720p review encode, verbatim cold prompt.
The window covers both fix-round-2 changes in motion (E10_31's
new backing; the E10_29 and E10_37 bands) and their neighbours.
Verbatim reply: `runtime/e10/scenes/cold-review-video-fix2-gemini-web.md`.
Clip timestamps +268 s = film timestamps.

CONFIRMED IN MOTION:
- E10_37: the reviewer quotes the highlighted passage correctly
  ("…told Bache Group… unencumbered… three million…") — the
  relocated band sits on the spoken quote and draws readably.
- E10_31: no complaint about the trading-floor backing itself;
  the photo is treated as evidence, not filler (its "karaoke
  bars" point is the settled statement format, rejected below).

DISPOSITIONS:
- "Narrator changes to a completely different person" at clip
  01:02 (film ~330 s) — REFUTED by the sealed voice record: one
  flat voice, one master (557.44 s, sha b9b341de…), joins
  measured clean (pauses 0.26–0.75 s, level steps ≤ +1.65 dB),
  full-master dual-ASR audit with zero genuine deviations. The
  reviewer's whole audio pass models "two voices" that do not
  exist; its phonetic claims fall with it.
- "Bache pronounced Baytch instead of Baysh" — REFUTED, and
  inverted: "Baitch" (rhyming with aitch) is the documented
  correct pronunciation (Jules Bache himself, The Literary
  Digest; lesson L428). The reviewer's preferred reading is
  the wrong one.
- "bullion as bull-YEN" (clip 01:30) — REFUTED by the same
  sealed audit + word-sync PASS; reviewer phonetics are the
  known false-positive class.
- Abrupt cuts at clip 00:00 / 01:39 — the review window's own
  extraction boundaries (268 s / 368 s), by construction; not
  a property of the film.
- E10_29 "unreadable page / nothing moves" (clip 00:04–00:33)
  — settled DocPage design; the shot carries a camera move the
  reviewer's sampling cannot judge; the banded passage is
  legible at delivery resolution (coordinator frame, t=301 s).
- "Text collision" of E10_29's title plate with the credit
  (clip 00:31–00:33) — REFUTED on the coordinator's frame at
  t=301 s: the title plate sits above the credit with a clear
  gap; both fully readable. A transition-instant sampling.
- E10_37 "highlight cut off at the left edge" (clip
  01:32–01:37) — the crop is the camera's frame edge during
  its move, not the band; containment verified arithmetically
  and visually on the shipped file (see the stills triage,
  pass 3). Same disposition as the stills pass.
- E10_33 NYSE facade as "unrelated filler" (clip 00:55–01:01)
  — adjudicated twice already (stills passes 2 and 3):
  identity-consistent, no contradiction. Rejected.
- "Wrong document page/section" (E10_34, E10_35/36, E10_38) —
  statement backings are the story's own report pages; no
  printed text on them contradicts the spoken line (the
  identity audit's test). Settled design; these shots were
  not changed in round 2.
- Spelled-out numbers; statement bars over photos/documents;
  $44M counter over a document page — settled format classes,
  rejected as in every prior triage.
- Positives recorded: writing and pacing, palette, source
  attributions, QuoteCard design, counter concept.

Outcome: no accepted finding. The video cold review now covers
the final delivered file: the full-film pass on the round-1
file (audio bit-identical in the final file — stream MD5
916456f6… in both) plus this focused pass over every window
changed since.

## Fix round 3 addendum (2026-11-26)

Round 3 changed only E10_37's camera move (pan-h → pan-zoom). Focused
video re-review: 28 s clip (film 352–380 s) cut from the fix-3 sample
(sha256 196be1e0…), Gemini web, verbatim cold prompt, standard Auto mode
(the picker was found on Neon and switched off per the owner's
2026-11-26 Neon token rule). Verbatim reply at
runtime/e10/scenes/cold-review-video-fix3-gemini-web.md.

- The fix is confirmed in motion: the reviewer places the highlight
  over the spoken quote at the right window (clip 0:08–0:13 =
  E10_37) and confirms the spoken line is the page's text.
- "Highlight crooked / pops on all at once" — REFUTED by frame
  evidence: the coordinator's frame at t=362 s on the shipped file
  shows the band mid draw-on, progressing across the quote's lines;
  containment was verified arithmetically and visually in rounds 2–3.
  The reviewer samples ~1 fps from a CRF-28 encode.
- "bullion mispronounced" — REFUTED: same claim as the fix-2 pass;
  the sealed dual-ASR audit found zero genuine deviations and
  word-sync passes. Reviewer transcript-noise class.
- Cut-off audio at clip 0:00 and the mid-word cut at 0:27 — the
  review window's own extraction boundaries (352 s / 380 s), by
  construction.
- QuoteCard-then-page "redundancy", E10_38 Tiffany backing,
  statement bars, E10_39 backing/mood, "static camera" — REJECTED:
  settled format classes, adjudicated in the round-1 and fix-2
  passes of this triage; motion verdicts rest on the master and the
  owner's eyes, not on a 1 fps sample of a re-encode.
- Positives recorded: QuoteCard aesthetic ("genuinely polished and
  theatrical"), the mix, the citation tag.

Outcome: no accepted finding. The video cold review covers the final
delivered file: the full-film pass on the round-1 file (audio
bit-identical in the final file, stream MD5 916456f6… in all rounds),
the fix-2 focused pass, and this fix-3 focused pass over the only
window changed since.
