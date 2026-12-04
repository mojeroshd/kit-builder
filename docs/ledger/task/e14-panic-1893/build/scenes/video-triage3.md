# E14 — video cold review, ROUND 3 (the owner-fix-round file): structured triage (D14/F8)

File under review: `e14-samples.mp4`, sha256
`01f10f43f911de7b2ce7e44eaaa41ee459f3fc38de8f5bdc1aa8b30606eab677`,
14,325,682 bytes, 1802 frames, 60.067 s, 960x540, 30 fps — the D12
windows (beginning 0–20 / middle 315.112–335.178 / end
631.545–651.545) carrying the FULL MIX (sealed narration master +
the episode's music bed, owner fix round) and the re-aimed face
framings. Excerpt map: build/scenes/excerpt-map.md (written from
the sealed shotlist before any review of the first cut; a timed
finding naming content absent from the map is rejected outright).
Routes: Gemini web (sound+vision, standard mode) and ChatGPT web
(visual only), both on this exact file. Round-1 and round-2
triages (video-triage.md, video-triage2.md) bind the earlier cuts
(aad265de…, 7a3ae641…) and are cited, not repeated.

**Accepted Gate 4 defects on this file: NONE.** Every finding on
both routes is REJECTED or NOTED-AND-REJECTED below, each on
frames, timings, the sealed records, or measurement.

## Gemini route (sound+vision)

### G3-1. Narration cut off mid-sentence at 00:18–00:20 — "…ounces of…" — REJECTED (window edge; the take is verbatim)

Same claim as round-1 Finding A and round-2 G2-3, same verdict on
the same evidence: the beginning window ends at episode 20.000 s
by D12's construction, mid-cue-003 (cue 003 runs 16.480–23.440;
"of" ends 20.02, "gold" begins 20.02 on the sealed alignment).
The window edge is the sampler's, not an edit; the take itself is
verbatim (dual-ASR audit of the sealed master, Gate 3). The
sample's construction is recorded in the excerpt map.

### G3-2. Chronology and geography feel jumpy (1895 → "the interior" → May 1893 → "begin where the paper begins") — REJECTED (sample construction)

The three windows are D12 excerpts drawn from three different
positions of one locked narration (Exhibit cold open, Warning,
Echo). The joins between windows are the sampler's joins; the
episode's own order is the locked text's design — the film opens
on the 1895 contract as a cold open and the narration itself
signposts the rewind ("But begin where the paper begins" is the
Echo section's first line, spoken over cue E14_116–117 at the
episode's end, which is where the end window sits). Judged
against the excerpt map, no episode content is out of order.

### G3-3. Stranded syllable at 00:39–00:40, after "the stock market broke," — NOTED (re-measured on this file's stem; sample-edge artefact)

The one genuinely new claim of round 2 (G2-6), repeated here and
re-measured cheaply on THIS file's narration stem
(mix-narr-full.wav, the sealed master as mixed): cue E14_062
ends at episode 335.149; the middle window ends at 335.178, one
frame past it. The first 10 ms past the cue end measures RMS
−58.8 dB (peak −49.2 dB) against speech at RMS −24.9 dB in the
same stem — ~34 dB below speech, a sub-phonemic fragment of cue
063's "On" onset at the window's edge, and under the delivered
mix's music bed it cannot present as a syllable. Round 2 measured
the same geometry on the narration-only cut (−59.4 dB vs −26.9
dB); the narration component of this file is byte-identical, so
the disposition carries: sample-edge artefact, not a syllable,
not an episode defect, no re-cut.

### G3-4. Title card over the Cash Room photo for ~10 s (00:43–00:53) — NOTED-AND-REJECTED

E14_75 (PhotoCard, episode 634.72–645.05), adjudicated twice
(G2-8, CG2-9): the framing moves across the shot, the title is
the section card by design, and the narration under it is the
reflective closing cue 118 — not panic text. The hold is the
cue's own span.

### G3-5. EndCard "dead air" and the NEXT/1907 card (00:53–01:00) — NOTED-AND-REJECTED

E14_76 (EndCard, episode 645.05–651.55) is silent by design and
D12 requires the end window to run to the episode end. On this
file the music bed IS present under the card — the reviewer
itself describes the low music swelling through 00:53–00:59,
which independently verifies the owner-fix-round cure (the first
sealed cut carried narration only and the owner could not hear
the music). In the episode the card follows the full film over
the same bed. No defect.

### G3-6. NEW CLAIM: a stray voice at 00:59–01:00 says "And the most famous and largest is the redwoods." — REJECTED BY MEASUREMENT (reviewer confabulation over the music bed)

Measured four ways on the delivered file and the mastered mix:

1. **Construction.** The mix's only voice source is the narration
   stem (mix-narr-full.wav), which is 645.05 s long — it ends
   where the last cue ends (E14_118, 645.045). The EndCard span
   (episode 645.05–651.55) contains, by construction, only the
   music bed stem (mix-bed-full.wav, full episode length). No
   voice can exist in the mix after 645.05 s.
2. **ASR on the exact claimed span.** Groq whisper-large-v3 on
   the delivered file at 58.5–60.07 s (episode 650.0–651.5, the
   claimed position): no words returned (a punctuation artefact
   only), segment no_speech_prob 0.82. On the wider tail
   (55–60.07 s): no words, no_speech_prob 0.77.
3. **Level profile.** The delivered file's EndCard span
   (53.5–60.07 s) is a smooth music contour — RMS between −16.5
   and −26 dBFS per 0.25 s, slowly varying, peaks −5.3…−15.9
   dBFS — with no syllabic burst/pause structure anywhere in it.
4. **Hallucination control.** Two independent ASR passes over
   the mastered mix's bed-only tail returned two DIFFERENT
   fluent sentences ("I'm going to go to the moon." over
   645.0–651.55; "I'm sorry." over 649–651.55), with impossible
   word durations — the signature of ASR confabulating speech
   over non-speech. Neither matches the claimed sentence, and
   neither sits at the claimed position.

Verdict: no stray voice exists in the file; the claimed sentence
is a reviewer confabulation over the music bed, of the same class
the control passes demonstrate. REJECTED.

### G3-7. "Ken Burns" slideshow look, text-animation quirks, $62,315,400 callout over a dense page (00:00–00:42) — NOTED-AND-REJECTED

The series' settled form, adjudicated at G2-1/G2-2, CG2-3 and
stills-triage classes 7/9: word-by-word plates hug their text and
sit on the measured emptiest zone; the $62.3M plate is the shot's
evidence figure over the report page that prints it. No new
element is named.

### Positives — recorded, no action

Strong hook and clear stakes; the human-stakes line at 00:29–
00:35; the core-idea line at 00:41–00:43; source captions and
consistent tone; the low, serious music and calm narration
fitting the topic (see G3-5: this also verifies the full-mix
cure).

## ChatGPT route (visual only)

### CG3-1. "CRITICAL": the caption at 00:36–00:40 reads "May 1803" instead of 1893 — REJECTED BY MEASUREMENT (reviewer misread)

Verified three ways:

1. **Layout manifest** (build/scenes/manifest.json,
   /shots/44/elements/3/text): "In the first days of May 1893,
   the stock market broke." — the text the renderer painted.
2. **Shotlist** (E14_45, episode 330.849–335.169): the statement
   text is identical, "May 1893" — and it is the locked
   narration's cue E14_062 verbatim.
3. **Frames.** The production still (E14_45__final.png,
   1920x1080) reads "In the first days of May **1893**, the
   stock market broke." unambiguously; the delivered samples
   frame at file 39.9 s reads "1893" as well, and the same
   frame's credit line reads "New York Stock Exchange · c.1893".
   The glyph is a 9; at the reviewer's storyboard resolution its
   closed loop reads as 0 — the same resolution class as the
   round-1 comma/period misreads (stills-triage class 2).

No date error exists in the file. REJECTED.

### CG3-2. Remaining points — NOTED-AND-REJECTED (adjudicated classes, cited)

Opening black/hesitant start (CG2-1: blackdetect — the only
black is the 0.021–0.121 s fade head); caption weight over the
portrait (CG2-2: full face in frame per the face records; plate
on the measured zone); $62,315,400 hold and document layers
(CG2-3, G2-2); abrupt coin transition (a hard cut at a shot
boundary, the settled cut grammar); bank interiors held/static
(CG2-5); the long accumulating caption at 00:27–00:35 (CG2-6,
G2-5: E14_44's own cue span, three lines on the frames, plate
hugging the measured zone — the suggested split is a design
change to a locked, word-synced statement build, not a defect);
stock-exchange shot brief (E14_45 is 4.32 s — the locked cue's
own length, shown whole in the window); repetitive caption
treatment (CG2-11: the series' one statement grammar); banknote
caption dominance (CG2-8); Cash Room hold (CG2-9, G3-4); EndCard
hold and small text (CG2-10, G3-5); credits small (CG2-12:
legible at production resolution, stills-triage classes 3/6);
palette monotony (the series grade, by design). Summary verdict
7/10 with "keep the visual identity, fix the execution" —
NOTED; its three recommended fixes resolve to CG3-1 (refuted by
measurement) and the two design classes above.

## Fixes applied

None. No finding on either route survived verification as a
Gate 4 defect on this file, so no frame, plate or sample byte
changes. The two claims that required measurement (CG3-1,
G3-6) are recorded above with their numbers.
