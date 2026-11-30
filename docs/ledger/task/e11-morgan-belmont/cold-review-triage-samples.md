# Samples video cold review — triage (coordinator, frame-verified)

File: e11-samples.mp4 (sha256 b3a9931b5d584d04642aeb5308ab28b91184a177f45a3a919c6a7dabe1aec22f).
Excerpt map (verified against the sealed shotlist):
- file 00:00-00:20 = episode 0-20: E11_01 DocPage (syndicate book),
  E11_02 QuoteCard ("Closed"), E11_03 KineticStatement.
- file 00:20-00:40 = episode 289.4-309.4: E11_39 PhotoCard (Morgan),
  E11_40 PhotoCard (Belmont), E11_41 NumberCard (3.5 M OZ),
  E11_42 DocPage (contract).
- file 00:40-01:00 = episode 578.9-598.9: E11_74 + E11_75
  KineticStatements (settlement letter), E11_76 EndCard.

Routes: Gemini web (gemini-video.md) and Qwen web
(qwen-video.md). The Qwen route was added because the Gemini
reply's timestamped descriptions largely do not match the
delivered file; Qwen's map onto the file excerpt by excerpt.

## Headline disposition: ZERO accepted defects.

## Findings that do not describe the delivered file (rejected)

The reviewer's timestamped middle descriptions name shots that are
not in the file at those times — or at all: the two charts
("THE RESERVE FALLS", "TWO BOND SALES — 1894", file 00:20-00:29),
the "$31,900,000" card (file 00:39-00:42), the "endless chain"
three-shot sequence (file 00:29-00:39) and the music swell timed to
it, the "$100,000,000" card at file 00:13 and the Cleveland portrait
at file 00:17-00:20 (file 00:12-00:20 is E11_03, a statement over
the Tribune page). Those shots exist elsewhere in the episode and
were reviewed in the stills rounds; the reviewer blended them into
a plausible but invented running order. Verified by the excerpt map
above and by the coordinator's own frame extracts from the file
(t = 1, 6, 12, 19, 25, 32, 39, 45, 52, 58 s).

## Findings that describe the file — dispositions

- Opening density / no title or date anchor (00:00-00:08): the
  Exhibit cold open on the syndicate's own book is the locked
  series format; the narration's first line is the hook. Design,
  not a defect.
- "Closed" floats without context (00:06-00:08): the episode's
  single verbatim quotation; it lands exactly with its narration
  and the explanation follows in the same breath. Design.
- Morgan portrait "no name plate in the first frame" (real content,
  wrong timestamp): the name card fades in over the shot's opening
  frames — the coordinator's extract at file t=25 shows
  "J. P. MORGAN & CO. / FOR J. S. MORGAN & CO. · LONDON" fully
  present. Fade-in design.
- "3.5 M OZ" card clean and readable; its label "STANDARD GOLD
  COIN" is legible already in the 540p extract (file t=32) and the
  card's final value and label were verified at 1080p in the stills
  rounds. The recurring "number-card labels unreadable" complaint
  is a 540p + platform-compression artifact; labels measure above
  the 24 px cap-height floor at 1080p (stills verification).
- Sound: narration praised as clear and well-paced; no clipping,
  noise or sync issue reported. The mastered mix measures inside
  every settled tolerance (REL -13.52 dB vs approved -13.83 ±0.5;
  -14.92 LUFS; TP -1.79). The one timed music complaint is attached
  to a sequence that is not in the file at that time (above).
- EndCard (00:54-00:59): praised as clean and curiosity-building.
  Matches the file.

## Qwen route — dispositions (all rejected with evidence)

Qwen genuinely processed the file; its points are design-level:

- "Closed" reveal lags the spoken word (00:10): the reveal is
  anchored to the word's measured onset in the corrected ASR and
  the assembly is machine-verified (still_preflight PASS); the
  perceived lag is the reveal's own animation ramp, the same for
  every revealed word in the series.
- Portrait captions "small, fade quickly" (00:20-00:28): the name
  cards persist through their shots (5.5 s and 4.3 s — verified in
  the coordinator's extract at file t=25, mid-shot) and exceed the
  reading-time floor for two short lines.
- "3.5 M OZ" abbreviation ambiguous: the narration speaks the full
  unit ("three and a half million ounces") at the same instant,
  the label reads STANDARD GOLD COIN, and the muted probe read
  the card correctly in the stills rounds. The 12-character value
  limit is frozen.
- Card covers the prospectus terms: the contract page gets its
  own subject treatment in the very next shot (E11_42 DocPage).
- E11_42 fine print / no highlight on the spoken clause: the
  recorded Class I decision — no derived bands on these scans;
  spoken passages are carried as framed page regions. The shot
  was reviewed in the stills rounds with no accepted defect.
- Settlement-letter overlays "cognitive overload", faint purple
  typing: the letter's authentic carbon-copy appearance; the
  statement plates are the settled design (frame-verified clean
  at file t=45).
- "Sudden orchestral hit" at 00:50-00:54: the bed is one real
  track at constant gain with a gentle ±4 dB self-leveler; no
  such event exists in the measured mix (REL and loudness inside
  tolerance; no level discontinuity at that window). Qwen's sound
  complaints have mismatched measured mixes before (E9).
- EndCard tagline "vague": the next-episode plant is the settled
  D9 hook design; the man is the episode's own protagonist.
- General "static / slideshow" impression: the settled motion
  language of the format; both routes also praise the archival
  imagery, the key beats and the narration.

## Samples verdict

Zero accepted defects across both routes. The samples file is the
exact file recorded for the scene_sample stage.

## Verdict lines (structured triage)

ACCEPTED: none — zero accepted defects across both routes.
REJECTED: the Gemini route's chart, $31,900,000-card, $100,000,000-card,
Cleveland and endless-chain findings (content not present at the cited
timestamps in the delivered file — verified against the excerpt map and
frame extracts); the Gemini opening-density, "Closed"-context and
label-size points (settled cold-open and QuoteCard design; labels
verified legible at 1080p); the Qwen route's reveal-lag, caption-time,
abbreviation, card-over-document, fine-print, overlay-load, music-swell,
tagline and static-impression points (each answered with frame, timing
or measurement evidence in the dispositions above).
