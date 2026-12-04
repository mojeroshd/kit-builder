# E14 — video cold review, ROUND 2 (the D12 re-cut): structured triage (D14/F8)

Review: two routes on the RE-CUT samples file e14-samples.mp4
(sha256 7a3ae641b1806d56d86b54f316b56144728ad5c24edff125d24d0d748a49b5da,
14,102,791 bytes, 1802 frames, 960x540, 30 fps, 60.088 s) —
Gemini web (sound+vision) and ChatGPT web (visual only) —
judged ONLY against the re-cut excerpt map
(build/scenes/excerpt-map.md): file 0–20.000 s = episode
0.000–20.000 (E14_01/02, E14_03 partial); file 20.000–40.067 s
= episode 315.112–335.178 (cues/E14_59–62 whole, edges on cue
boundaries); file 40.067–60.088 s = episode 631.545–651.545
(E14_116 partial — the window opens 1.44 s into the cue, as
the map records — E14_117/118 whole, then the silent
EndCard). The joins at file 20.000 and file 40.067 are
sample-construction seams. The file is NARRATION-ONLY by
construction (the sealed master, hash-verified by
build_samples_e14.py before cutting; the music bed is scored
and mixed at Gate 5), so silence under any shot is a format
artefact, never an episode property.

Triaged 2026-12-04 by frame verification on THIS file
(frames extracted at the cited file times and viewed; the
production-resolution stills and the round-1 triages —
build/scenes/stills-triage.md, build/scenes/video-triage.md —
stand untouched and are cited where a class was already
settled there) and by audio/timing verification against the
sealed narration alignment (narration-alignment.json,
narration_sha256 a9e6ceae…, the text-lock digest) and the
clean-tree preflight record (build/scenes/preflight-record.json,
record_sha256 49135cf41721f906fc10cdf861c1d2d5c8b456f9315d9e1e4646b85b4784cba4,
every layer PASS).

**Outcome: no proven Gate 4 defect on either route. No
reviewer finding survived verification as a defect of this
file or of the episode. One genuinely new claim (G2-6, a
faint trailing sound at the middle window's end edge) was
measured on the file and is recorded below as a quantified
sample-construction artefact — ≤10 ms of the next cue's
first-word onset at attack amplitude, 33 dB below speech —
not a syllable and not an episode defect. No frame was
changed, no fix was applied, and the still_preflight PASS
(record 49135cf4…) stands unaltered.**

---

## Gemini route (sound+vision)

### G2-1. Caption bar across Cleveland's coat; word-by-word reveal "feels like social captions" (file 0–7.4 s, E14_01) — NOTED-AND-REJECTED

Frame-verified on this file (frame at file 5.0 s, viewed):
the statement plate sits at the portrait's lower right, over
the shoulder/background; Cleveland's eyes, nose and mouth
are fully clear of it. The bar crosses the coat because the
plate's measured zone is the lower-right background/shoulder
— the placement the stills triage settled (class 7;
amendment 18 moved S1's zone right and recorded a leftward
camera drift precisely to clear the portrait's eye/area
budgets), and the preflight face layer covers E14_01 PASS
(face_check: 75 backed shots, 68 protected faces,
violations []). The load-bearing harm — a covered face —
does not exist. The word-by-word reveal is the frozen
KineticStatement grammar, timed to the spoken words
(preflight word-sync layer PASS); "feels like social
captions" is a taste description of the series' settled
typography (round-1 CG-2), not a defect with evidence.

### G2-2. $62,315,400 callout over a dense page = clutter (file 7.4–16.5 s, E14_02) — NOTED-AND-REJECTED

Frame-verified on this file (frame at file 10.0 s, viewed):
the NumberCard plate sits centre over the AR 1895 page; the
page's text remains framed and legible around the plate, the
card's line ("IN BONDS, SOLD TO THE SYNDICATE") is legible,
and the credit ("U.S. Treasury Annual Report 1895") is in
frame. The plate is the shot's content — cue E14_002 states
the figure and the card is its Exhibit treatment; the Gemini
route itself recorded this same treatment as a positive in
round 1, and round-1 CG-3 settled the class on the same
beginning window (kept as-is in the re-cut). The card's
static hold is design amendment 15's recorded R8-F4
downgrade (stills triage class 8) — known/recorded, not a
new finding.

### G2-3. Narration cut off mid-sentence at 00:16–00:19 — "…ounces of…" before "gold" — REJECTED (window edge; the take is verbatim)

Settled on the sealed alignment timings for cue E14_003
(episode 16.480–23.440): "ounces" 19.46–19.80, "of"
19.80–20.02, "gold" 20.02–20.22, "coin," 20.22–20.88. The
beginning window ends at episode 20.000 — 20 ms before
"gold" begins — so the file necessarily ends the excerpt on
"…ounces of". That edge is the D12-fixed beginning window
(0–20.000) ending mid-cue-003, exactly as the excerpt map
records; it is not an edit of the narration. The take itself
is verbatim at this locus: round-1 Finding A established
the full evidence chain (locked text; sealed alignment; the
r12 full-take ASR context string "…deliver 3.5 million
ounces of gold coin, at…"; a fresh Groq master clip pass,
verbatim). No voice-stage escape exists here.

### G2-4. Hard jump at ~00:19–00:20 into "In the interior, depositors…" — feels disjointed — REJECTED (sample seam)

File 20.000 is the join between excerpt 1 (episode
0.000–20.000) and excerpt 2 (episode 315.112–335.178) —
two points 295 s apart in the episode, spliced by the
sample's construction (excerpt map). The middle window
opens exactly on cue E14_059's first frame ("In the
interior, depositors were already drawing out their money
and hoarding it.", episode 315.109–319.489; the window
starts 315.112, on the cue boundary by the re-cut's
recorded snap). In the episode there is no jump: cue 059
follows cue 058 in continuous narration. A join between
excerpts is not an episode cut.

### G2-5. Four-line text block held ~11 s over the bank interior (file 24–35 s = episode 319.1–330.2, E14_44) — REJECTED on the frames (three lines; the hold is the narration's own span)

Frame-verified on this file (frames at file 30.0 s and
33.5 s, viewed): mid-shot the completed first statement is
a TWO-line block ("Until that winter, the shrinking reserve
had been Washington's problem — / a number in a Treasury
statement."); at the shot's end the stepped plate carries
the completed block at THREE lines, hugging the text on
the measured lower zone over the bank-counter interior
(credit "At the Bank Counter · c.1893" in frame), the
photograph's faces and detail clear above the plate. No
four-line state exists at either probed time. The ~11 s
is the shot's own span (episode 319.489–330.849 = 11.36 s,
cues E14_060 + E14_061): the block lives exactly as long
as the words it carries — the hold is the narration's
duration, not a stall. This is the frozen KineticStatement
grammar adjudicated in the stills triage (class 9:
E14_37/39 three-line blocks, plate hugging the text on the
measured zone; layout and word-sync layers PASS).

### G2-6. Faint trailing syllable after "the stock market broke," (file ~39–40 s) — NOTED (measured sample-edge artefact; not a syllable, not an episode defect)

The one genuinely new claim of this round; measured, not
assumed. Sealed alignment: cue E14_062's last word "broke"
runs episode 334.249–335.149; the next word — cue
E14_063's "On" — onsets at episode 335.169, after a 20 ms
silence gap. The middle window ends at episode 335.178
because the re-cut snapped its edges to the cue boundary
on the 602-frame grid (excerpt map), so the file carries
at most the first ~10 ms of "On" past the cue end.
Measured on this file's audio (astats, mono): the "broke"
slice (file 39.10–40.037) RMS −26.9 dB, peak −6.0 dB; the
20 ms gap (file 40.037–40.057) RMS −65.7 dB; the final
10 ms (file 40.057–40.067) RMS −59.4 dB, peak −48.9 dB —
~33 dB below the speech level and ~6 dB above the silence
floor's RMS: the sub-phonemic attack of the next word,
which cannot carry a syllable. In the episode the
narration is continuous at this locus ("…the stock market
broke. On May 5, the National Cordage Company…", cues
062–063 of the sealed take). Disposition: a property of
the sample's frame-grid edge, quantified here; the window
construction is the D12/cue-snap construction itself, so
no re-cut is warranted and none is made.

### G2-7. "The paper" undefined at 00:40–00:43 — REJECTED on the timings (the words are not in this file)

Sealed alignment for cue E14_116 ("But begin where the
paper begins."): "the" 630.781–630.921, "paper"
630.921–631.201, "begins" 631.201–632.421. The end window
opens at episode 631.545 — 0.34 s AFTER "paper" ends,
mid-word inside "begins" — exactly the mid-cue open the
excerpt map records honestly (no cue boundary falls in the
start range D12 leaves). The spoken words "the paper"
therefore never occur in this file's audio; what plays
from file 40.067 is the tail of "begins", then cue
E14_117 whole ("A reserve is a promise with a number on
it."). The full sentence IS present on screen: the shot's
statement plate shows it complete (frame at file 41.5 s,
viewed: "But begin where the paper begins. A reserve is a
promise with a number on it." over the $20 note, "Twenty
Dollars" legible, Hamilton portrait clear). In the
episode, cue 116 is whole and its "paper" is the Echo
section's subject — the statute page of E14_73 and cue
115's "set a gold reserve in statute" immediately before
it. A definition cannot be missing for words the file
does not contain.

### G2-8. Cash Room calm/static against panic narration (file 43–53 s = E14_75) — NOTED-AND-REJECTED (not static; no panic narration plays under this shot)

Frame-verified on this file (frames at file 46.0 s and
52.0 s, viewed): the framing at 52.0 is visibly pushed in
and shifted against 46.0 — the recorded camera move
across the shot's focal (0.62, 0.47) (round-1 Finding F).
The narration over the shot is cue E14_118, the episode's
reflective closing line ("In 1893, America watched the
number fall — in public, month by month — and learned
what a promise is worth on the day everyone asks for it
at once."): there is no panic narration under this shot
to mismatch. A single photograph held under the closing
line, with its closing title card, is the designed Echo
treatment (round-1 F / CG-8).

### G2-9. EndCard silent ~7 s, "no music swell", feels untrimmed (file 53.6–60.1 s = E14_76) — NOTED-AND-REJECTED (format artefact; the card is silent by design)

The samples file is narration-only by construction: its
audio is the sealed narration master and nothing else
(the build verifies the master's hash before cutting), so
there is no music anywhere in the file to swell — the bed
is scored and mixed at the full-render stage, and music
audibility is not judged on this file (the scene record's
attestation_notes.audio; D10 is attested on the design's
written per-section plan). The EndCard itself (episode
645.050–651.550, 6.5 s) is the episode's own final shot —
the silent NEXT card ("THE PANIC OF 1907") that follows
the last spoken cue by design (stills triage class 5) —
and the re-cut's end window ends at the episode end
because D12 requires it; its length in the file is the
episode's, not sample padding.

### Positives — recorded, no action

Narration delivery/pacing; the archival aesthetic and
credits; the thematic lines; the teaser hook. Reviewer-
confirmed strengths of the sealed design; nothing to
triage.

---

## ChatGPT route (visual only)

### CG2-1. Opening ~1 s black — REJECTED on the detector

blackdetect over THIS file: at the most sensitive setting
(d=0.1, pix_th=0.10) exactly one black stretch exists —
0.021–0.121 s (0.1 s, the fade head); at d=0.5 there is
none. There is no ~1 s black opening (round-1 CG-1,
identical on the same beginning window).

### CG2-2. Tight portrait crop; face partially cut off — REJECTED on the frame and the face records

Frame-verified on this file (frame at file 5.0 s,
viewed): Cleveland's full face is in frame — both eyes,
nose, mouth and chin all inside the picture; nothing of
the face is cut off. The framing is a close
head-and-shoulders crop of the Library of Congress
portrait (the pool asset's recorded framing). The
preflight face stage records 1 face on
photo-cleveland.jpg and face_check covers E14_01 PASS
with the face protected (stills triage class 7). "Tight"
is a taste description of the recorded framing; the
load-bearing claim — a partially cut-off face — is
disproven by the frame.

### CG2-3. $62.3M plate obscures the document; static hold — NOTED-AND-REJECTED

The same class as G2-2 / round-1 CG-3, frame-verified
there on this file: the page stays framed and legible
around the plate, and the ~9 s hold is cue E14_002's own
span (episode 7.420–16.480 = 9.06 s). The static card is
amendment 15's recorded downgrade (stills class 8).

### CG2-4. Coin crop extreme — REJECTED on the frame

Frame-verified on this file (frame at file 18.5 s,
viewed): the COMPLETE double-eagle obverse fills the
frame — rim and beading visible on all sides, the Liberty
head whole, the credit ("A Twenty-Dollar Gold Piece ·
National Numismatic Collection") in frame. It is a
full-coin framing of photo-double-eagle, not an extreme
detail crop. The statement band crossing mid-frame is
E14_03's designed statement treatment.

### CG2-5. Bank interiors static; caption bands covering detail — NOTED-AND-REJECTED

The middle window's interiors (E14_43/44/45) carry
statement plates on measured zones: frame at file 33.5 s
shows E14_44's plate on the lower zone with the room,
desks and faces above it clear, and the preflight face
layer PASSes every backed shot with violations [] — no
plate sits on a photographic face or on a document's
evidence area (stills triage classes 7/9). A statement
shot's hold is its cues' duration (G2-5).

### CG2-6. Long multi-line captions demanding — NOTED-AND-REJECTED

The same class as G2-5: the completed block is three
lines (two at the mid-shot probe), is the shot's spoken
statement revealed word-by-word with the narration, and
the preflight word-sync layer PASSes on every statement
shot. "Demanding" is a taste description of the settled
typography.

### CG2-7. Stock-exchange caption generic — NOTED-AND-REJECTED

Frame-verified on this file (frame at file 39.5 s,
viewed): the on-screen text is the locked narration
sentence itself — "In the first days of May 1893, the
stock market broke." — over the New York Stock Exchange
building photograph, credited "New York Stock Exchange ·
c.1893". There is no separate caption, generic or
otherwise; the statement is the shot's content (E14_45).

### CG2-8. Banknote shot brief; caption covers the engraving — NOTED-AND-REJECTED

"Brief" is the window's construction: the end window
opens at episode 631.545, 1.44 s into E14_74 (episode
630.101–634.721), so ~3.2 s of the shot appears in this
file — recorded in the excerpt map. The engraving claim
is round-1 Finding E, re-verified on this file (frame at
file 41.5 s, viewed): the plate crosses the note's
central medallion — the designed statement treatment —
while "Twenty Dollars" reads in full, "LEGAL TENDER FOR
TWENTY DOLLARS" runs along the top, "SERIES OF 1880" sits
at top left and the Hamilton portrait is clear. The
denomination is not obscured.

### CG2-9. Cash Room title static ~9 s — NOTED-AND-REJECTED

Round-1 F / CG-8, re-verified on this file: the framing
moves (file 46.0 vs 52.0 frames, G2-8), and the card
("A PROMISE WITH A NUMBER ON IT / THE PANIC OF 1893") is
the Echo closing title card with its recorded
shot-relative reveal [0.35, 1.05] — the episode's own end
card arriving with the final cue, not a static title
plate.

### CG2-10. EndCard text small — NOTED-AND-REJECTED

Judged on the 960x540 sample encode; readability is
judged on the 1920x1080 production stills (D14), where
E14_76's card stands in the reviewed stills pack (stills
triage class 5). Even at 540p the card reads plainly
(frame at file 57.0 s, viewed: "NEXT / THE PANIC OF 1907
/ No central bank. One man.").

### CG2-11. Progressive reveal mechanical — NOTED-AND-REJECTED

Round-1 CG-2: the word-by-word reveal is the frozen
KineticStatement grammar, timed to the spoken words
(word-sync PASS). A taste description, not a defect.

### CG2-12. Source credits tiny — NOTED-AND-REJECTED

The credits are the frozen bottom-left caption grammar
with the vertical gold bar, legible at production
resolution in every full-resolution still viewed across
both triage rounds (stills triage class 6); they are
small only at the sample's 540p scale, and readability is
judged at production resolution (D12/D14).

### CG2-13. Summary verdict — "needs another polish pass" (static images / same caption treatment / covering source imagery) — NOTED

The verdict aggregates CG2-1…CG2-12; no item survives
verification on this file, so there is nothing to polish
at Gate 4. The two genuine library defects this episode
surfaced (R8-F4 static cards; the DualLineChart2
frontFrac-1 callouts, item G) were already dispositioned
in round 1 as programme work for a future library version
through lab screening — not mid-episode edits — and
neither is in this file's windows except the amendment-15
cards, which stand as recorded.

## Fixes applied

None. No finding on either route survived verification
as a Gate 4 defect, so no frame was re-rendered, no still
was changed, and still_preflight was not re-run; its
clean-tree PASS (build/scenes/preflight-record.json,
record_sha256 49135cf4…, pack_sha256 766e2f9d…) remains
the standing verdict, and the stills review stands from
round 1 (build/scenes/stills-triage.md). This file is the
cold_review evidence for the scene_sample record of the
re-cut samples file (sha256 7a3ae641…); the round-1
triages (build/scenes/video-triage.md, stills-triage.md)
are untouched and remain the record for the first cut and
the stills pack respectively.
