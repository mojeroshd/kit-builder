# E1 full render — cold-review triage (coordinator)

Review route: Gemini web (gemini.google.com, account the agent Google account),
chat https://gemini.google.com/app/cce34baa041b3607 — the verbatim cold prompt
from the cold-review skill, on review-540p.mp4 (960x540 encode of the
B7_C6-fixed file, SHA 0ebfd35b…). Review completed 2026-11-22 ~20:15 CST.
Coordinator verified every checkable claim against shotlist.json,
manifest.json, pool.json, captions.srt and extracted frames
(continuation/triage-frames/) before ruling.

## ACCEPTED — genuine defects (fix before delivery)

1. **B1_C7 empty statement plate (Gemini 00:38–00:46).** Frame t0040.png
   (00:40): the statement plate sits EMPTY across the vault photo; the
   first group ("THE PRICES") lands at 4.42 s. Same defect class as
   B7_C6 (already fixed): groups-mode reveal window [0.05, 0.9] puts the
   plate on screen from frame 0. FIX: statement.reveal → [4.42, 5.27]
   (first group's onset), episode data only.
2. **B5_C2 — Franklin D. Roosevelt under "MONDAY, OCTOBER 28" (Gemini
   03:44–03:46).** Frame t0346.png confirms: asset `fdr` is FDR's first
   fireside-chat portrait (March 12, 1933, per its own pool identity
   record), placed under the Black Monday day card while the narration
   says "On Monday, October 28, investors across the country could not
   put up the cash." The pool audited this asset for line B10_S10
   (March 1933 reopening — its correct home); the shotlist assignment
   diverged. FIX: replace with a newly sourced, identity-audited period
   crash photo.
3. **B7_C3 — FDR reading, titled "GALBRAITH WENT THROUGH THE DEATH
   RECORDS" (Gemini 05:42–05:50).** Frame t0546.png confirms: asset
   `fdr-reading` is FDR at his desk reading a large book; the card names
   Galbraith, so a viewer reads Roosevelt as Galbraith. The pool audit
   recorded the true identity yet passed it for the Galbraith line — an
   audit judgment miss. FIX: replace with a newly sourced,
   identity-audited period records/newspaper image (or, if none fits,
   convert the shot to a text-only QuoteCard with the same wording).
4. **B1_C8 — `fdr-signing` in the cold open (Gemini 00:48–00:52).** The
   pool audited this asset (FDR signing, March 1933) for line B10_S9
   ("the new president acted in March 1933"); the shotlist places it at
   48–54 s under "Follow each pile separately… It becomes a ledger."
   Milder than 2–3 (no date card, no other man's name) but the same
   misplacement. FIX: replace with a newly sourced period
   ledger/bank-building photo.

## REJECTED — disproven by the record (evidence cited)

- **Phantom audio line** ("We are trying to see if there is a pattern to
  these accidents.", ~05:00): absent from captions.srt and from all
  voice records (grep, zero hits); the delivered audio stream is
  byte-identical to the ASR-verified master (100% coverage, zero genuine
  deviations). Invented by the reviewer.
- **Grammar slip** ("what almost nobody at noticed the time", 01:48):
  the locked sentence is "Here is what almost nobody noticed at the
  time" (captions.srt). A mid-reveal sample of word-by-word typography.
- **"$124 BILLION" vs narration "$126 billion"** (01:24): the card's
  text IS "$126 BILLION" (B2_C8, shotlist). "124" is a mid-count frame
  (anchors 0 → 126).
- **Intermediate number "flashes"** ($12B before $22B; $161 before $205;
  −26% before −30%; 4,983 before 9,000; $0 BILLION at count start):
  NumberCards count continuously through their anchors by the owner's
  standing rule (numbers must truly count and land on the spoken word);
  a ~1 fps sampler catches passing values. Working as designed.
- **"Same Hoover face reused"** (05:10): two distinct assets —
  `hoover-portrait` (B2_C1) and `hoover-formal` (B6_C6). No image
  repeats in the episode (validator-checked).
- **Discount-rate "empty dark box"** (02:04–02:10): B3_C4's label "THE
  DISCOUNT RATE" is present from 0.3 s (frame t0207.png); the value
  counts 0 → 6 across anchors 4.906–6.226 s, landing exactly on the
  spoken "six percent" at the sentence's end. Designed behaviour, not
  an empty plate. (Perception note kept below.)

## NOTED — perception / taste items, no fix in this pass (owner's eyes govern)

- Number-format friction: cards render "$2,400 MILLION" / "$1,300
  MILLION" where the narration says "$2.4 billion" / "$1.3 billion" —
  factually equal, but the viewer must convert. Future-episode style
  note: prefer the narration's unit on the card.
- B3_C4's large plate reads mostly empty while it waits for its count
  (see above); B7_C4's two-bar suicide chart reads bare; B7_C6's
  statement-over-newspaper reads busy and holds ~24 s (the
  empty-plate defect there is already fixed; Gemini reviewed the fixed
  file and describes the plate WITH its text).
- Dow charts: the middle (Oct 28) point carries no value label (axis
  dates are printed). Fisher portrait framing, the CAUTION street
  sign, cheering men under "IT WORKED", the period Puck cartoon, the
  March 1933 Morning Call page appearing during the 1930–33 arc, and
  the general "still photos with zooms" format judgment — all recorded
  for the owner's own viewing verdict; none is a factual or
  construction defect under the standing rules.

## Disposition

Fixes 1–4 are applied at the episode-data level; affected chunks
re-render; final_gates + check_render re-run on the new bytes; a SECOND
Gemini web cold review runs on the new file (the gate binds the review
to the delivered SHA — a re-render invalidates round 1 for sealing),
and this triage is extended with round 2 before the records seal.

## Round-2 fix record (2026-11-22, coordinator-verified)

New delivered candidate: `audio-full/e1-full-fixed2.mp4`,
SHA-256 `aa45f5f2d61175b6db0f4a6ea9b205c0af37a151e6c4ddb2fa52c12dc1614951`,
17,466 frames decode-verified, segment totals unchanged, audio stream
byte-identical to the round-1 file (AAC hash `6529157d…` both).
Full record: continuation/FIX-ROUND2-REPORT.md.

- Fix 1 (B1_C7): statement.reveal → [4.42, 5.27]. Frame proof
  b1c7-noplate-f1201.png (+1.6 s: vault photo clean, no plate) and
  b1c7-plate-f1321.png (+5.6 s: plate with "THE PRICES") — both viewed
  by the coordinator. check_render SegA: B1_C7 probe healthy, no
  empty-plate finding.
- Fix 2 (B5_C2): asset `fdr` → `crash-steps` (crowd on the Sub-Treasury
  steps opposite the NYSE, Black Thursday week, Oct 1929, Associated
  Press, public domain via Wikimedia Commons; identity read from the
  image + catalogue record; no legible text, no recognisable person;
  verified distinct from the episode's five other crowd photos).
  Frame proof b5c2-mid-f1789.png viewed by the coordinator: period
  crowd + "MONDAY, OCTOBER 28" card + "Wikimedia Commons" credit.
- Fix 3 (B1_C8): asset `fdr-signing` → `bank-bookkeepers` (behind the
  teller's window, Oxford National Bank, Oct 1916, Miami University
  Libraries, public domain; clerks at adding machines, ledger on the
  counter; no recognisable person). Disclosed deviation: the photo is
  1916, outside the ~10-year evidence window — accepted by the
  coordinator because the shot is an abstract metaphor backdrop
  ("Follow each pile separately… It becomes a ledger."), not a dated
  exhibit, and nothing in the image contradicts the line; the only
  alternative found was older (1908) and unfetchable. Frame proof
  b1c8-mid-f1535.png viewed by the coordinator.
- Fix 4 (B7_C3): PhotoCard/`fdr-reading` → QuoteCard with the same
  wording ("GALBRAITH WENT THROUGH THE DEATH RECORDS" / "OCT–NOV 1929:
  AMONG THE YEAR'S LOWEST"). The brief's sanctioned fallback: a genuine
  Commons + LoC search found no fitting period image at usable
  resolution (coroner's-office photo = 1024 px portrait of a named
  official; Variety front page = 639 px; death certificates found are
  foreign parish records; morgue image is an 1868 engraving).
- Gates on fixed2: final_gates PASS (17,466/17,466, silence 0,
  black 0, −14.64 LUFS, TP −1.02). check_render partitioned: SegA and
  SegC reproduce exactly the adjudicated baseline findings at identical
  values; SegD reproduces its 3 baseline findings plus ONE new one —
  the black-screen probe on B7_C3 (mean 22.0, std 13.7).
  **Coordinator adjudication of the new B7_C3 finding: REJECTED as a
  defect, same ruling as B1_C6 and B5_C1** — frame b7c3-mid-f2230.png
  (viewed by the coordinator) shows the quote and attribution fully
  present and legible on the designed matte; the probe threshold was
  calibrated on photo-backed shots and a bare QuoteCard is a designed
  text-only shot. (Gate recalibration remains a separate item requiring
  the owner's explicit approval under STAGE_RULES F5; not applied.)
- Also verified: the reviewer's "one-second shack cut" is B8_C5
  (KineticStatement over `shacktown`), duration 2.2 s, cue B8_S4 —
  not a defect.
- Validator after fixes: PASS — 76 shots, 102 cues covered exactly
  once, 72 unique assets, no image repeats, all D6 holds satisfied.

## Cold review round 2 (on fixed2, SHA aa45f5f2…) — coordinator triage

Route: Gemini web, chat https://gemini.google.com/app/79122f7dc5d34947,
on review-540p.mp4 regenerated from fixed2 (encode SHA 25e1e0f9…).
All four round-1 defects are GONE from this review: no FDR under the
Monday card, no FDR under the Galbraith card (the QuoteCard renders;
only a contrast note on its sub-line), no FDR signing in the cold open,
no empty plate at B1_C7 (the three-piles stack is described, as
designed). The reviewer again praised the hook, the three-piles
framing, the margin explanation, the myth debunk and the ending hook.

### ACCEPTED — genuine (fix round 3)

1. **B2_C5 chart source line leaks internal text (Gemini 01:10–01:15).**
   Frame triage2-frames/margin-0112.png confirms the rendered source
   line reads "Margin purchase at the typical 10% margin · locked
   text" — the words "locked text" are in props.source and print on
   screen. A full-string audit of every rendered text field found this
   is the ONLY such leak. FIX: source → "Margin purchase at the
   typical 10% margin".
2. **Five more empty-plate shots of the B7_C6/B1_C7 class.** Gemini
   caught two on frames (B4_C9 "blank for the first three seconds";
   B8_C14 "blank dark bar for the first six seconds" — both confirmed
   on coordinator frames triage2-frames/banner-0330.png and
   children-0738.png: empty plates over the operators photo and across
   the children's faces). The coordinator then audited EVERY
   groups-mode statement in the data (first-group onset vs reveal
   start): the full defect list is B1_C5 (5.773 s), B3_C2 (2.019 s),
   B4_C5 (1.424 s), B4_C9 (3.951 s), B6_C6 (4.195 s), B7_C1 (2.369 s),
   B8_C14 (6.096 s). FIX: reveal → [first onset, onset + 0.85] for
   each, the established remedy. (B8_C6 0.586 s and B9_C7 0.624 s are
   sub-second overlaps inside the plate's own fade-in — not visible
   empty stretches; left as designed.) Why check_render missed them:
   its plate probe samples mid-element, so an empty window shorter
   than half the plate's span escapes — recorded for the lesson file;
   the gate change itself needs the owner's F5 approval.
3. **B3_C7 Fisher framing (flagged in BOTH rounds).** Coordinator
   frames at +3.2 s and at the shot's end (triage2-frames/
   fisher-0226.png, fisher-0234-end.png): the QuoteCard's backdrop
   framing never brings Fisher's eyes/head into frame — mouth, chin
   and torso only, for the whole 12.9 s shot, under his own name and
   quote. Genuine framing defect. FIX at data level if the template's
   framing controls allow (focal/zoom), else replace the backing
   photo with a wider-composition Fisher photograph (full identity
   audit), else report back.

### REJECTED — disproven by the record

- **Audio "stumbles" (03:04 "their kind of done"; 03:29 "missing
  pool")**: the locked captions read "did what their kind had done in
  1907" and "But the pool had spent cash to protect a price tag." The
  delivered audio is byte-identical to the ASR-verified master (100%
  coverage, zero genuine deviations). Mishearings.
- **"at noticed" grammar (01:48, repeated from round 1)**: same
  ruling as round 1 — locked text and ASR record contradict it; a
  mid-reveal reading of the word-by-word animation.
- **Dow chart "conflict" (03:55)**: the second chart plots Oct 25
  (301.22) → Oct 29 (230.07) — the locked claims' own figures,
  historically correct closes; the narration's percentages describe
  Oct 28 and Oct 29 individually. No data error.
- **Switchboard photo "repeated" (02:35 vs 03:30)**: two different
  assets (telephones-2; operators); the validator's duplicate check
  is clean (72 unique assets, DUP ASSETS: []).
- **B2_C8 "empty box" (01:23–01:31)**: frame triage2-frames/
  card-0126.png shows the label "ESTIMATED WHOLE MARKET" present from
  0.3 s; the value counts on its spoken anchors (5.55–7.35 s) — the
  same designed pattern as B3_C4 in round 1. Perception note kept
  (the plate is large while it waits).
- **Number-format class** (16.4M vs "over 16 million"; $2,400 MILLION;
  $1,300 MILLION; 249 per 1,000; counts starting at $0): factually
  consistent with the locked claims; style notes, as round 1.

### NOTED — perception/taste (owner's eyes govern)

Run-on statement banners (the statements reproduce the locked
sentences' fragments without punctuation); pacing holds (coin ~15 s,
paper floor ~16 s, Morning Call ~24 s, bank building ~12 s); the
B2_C1 extreme Hoover close-up (eyes visible, face complete, 1.5 s —
reads as a deliberate sting); asset-fit grumbles (messenger boys,
bread photo under the short-seller lines, map legibility, chart
plainness, Galbraith sub-line contrast). None is a factual or
construction defect under the standing rules.

### Disposition

Fix round 3 (data only) → re-render affected chunks → final_gates +
partitioned check_render on the new bytes → cold review round 3 on
the new SHA → this triage extended again → then sealing and delivery.

---

## Fix round 3 — record (2026-11-22/23, report FIX-ROUND3-REPORT.md)

Data only; no template or gate code. B2_C5 source line corrected
("Margin purchase at the typical 10% margin" — frame proof
gate-frames/r3-b2c5-source-f575.png). Seven statement reveal windows
moved to their first-group onsets (B1_C5, B3_C2, B4_C5, B4_C9, B6_C6,
B7_C1, B8_C14; frame proofs r3-*-noplate-*.png — plates absent before
the words, present with them). One gate-forced deviation: B1_C5's
plate leads its first word by ~0.87 s (the D6 hold gate caps the
window; the exact-onset window fails the validator — the groups-mode
hold inconsistency is L382 material and an F5-list item; the other six
plates start exactly on their onsets). B3_C7 backdrop replaced: the
library has NO data-level framing control (centre-locked cover crop),
and every period Bain portrait puts Fisher's eyes outside the visible
band at every zoom; the selected photograph is Fisher in 1944 with
his own folding-globe map models (pool id fisher-globe, credit
"Bibliothèque et Archives nationales du Québec"; frame proofs
r3-b3c7-f2753.png, r3-b3c7-end-f3033.png — face and eyes in frame at
both). New file: audio-full/e1-full-fixed3.mp4, SHA-256
a3095c45cfddba82ad804e9b453087f3870d0d3979916ef1fd64057f38f93037;
17,466 frames decode-verified; audio byte-identical (AAC 6529157d…).
final_gates PASS. Partitioned check_render: NO new findings vs the
adjudicated baseline (check-render-adjudication.md + the B7_C3
adjudication above); all baseline findings reproduce at identical
values; the seven fixed statement shots probe healthy.

## Cold review round 3 (2026-11-23) — Gemini web, fixed3

Route: Gemini web (the agent Google account), chat
https://gemini.google.com/app/32fc766c5ca4d3ac, on review-540p.mp4
regenerated from fixed3 (SHA bfdd0202…). Verbatim cold prompt.
Praise, consistent with rounds 1–2: the three-piles framework, the
myth-busting points, the 10% margin visual, the voice, the credits,
the closing hook. NONE of the round-1/2 genuine defect classes
reappear: no empty plates, no on-screen internal text, no FDR.

### REJECTED — with evidence

- **"Wrong person: Buckminster Fuller, not Fisher" (02:22–02:34)**:
  the reviewer's one new factual claim, and it is wrong. The
  photograph IS Irving Fisher: Wikipedia's Irving Fisher article
  captions this very image "Irving Fisher and his map that can be
  folded into a globe, 1944"; the map is Fisher's own work — his
  paper "A World Map on a Regular Icosahedron by Gnomonic
  Projection" (Geographical Review 33, 1943, p. 605) and Fisher &
  Miller's "World Maps and Globes" (1944), the book visible on the
  table in the frame; Fisher also held the folding-map patent
  (US 2,436,860, 1948). Fuller (born 1895) was 48 and dark-haired in
  1944; the man in the frame is white-haired with Fisher's goatee at
  77. The reviewer pattern-matched the icosahedral map to the more
  famous Dymaxion and invented the identification. The pool identity
  audit's catalogue read stands.
- **"$124 BILLION vs $126 billion" (01:24–01:31)**: mid-count sample,
  as in rounds 1–2. Coordinator frame grabs from fixed3: 91.0 s shows
  $125 BILLION (mid-roll), 92.5 s shows the landed "$126 BILLION —
  ESTIMATED WHOLE MARKET" (gate-frames/r3-verify-126b-landed2.png).
- **Counting/format class** (0 PERCENT start on the discount rate;
  ticking counters at 07:08–07:24 and 09:01–09:08; 16.4M vs "over 16
  million"; $2,400 MILLION): counts run through their spoken anchors
  by the owner's rule; formats are factually consistent with the
  locked claims. Same adjudication as rounds 1–2.
- **"WESELL cramped" (03:38–03:42)**: a mid-reveal sample of the
  word-by-word build; word_sync PASS on the delivered bytes.

### NOTED — perception/taste (owner's eyes govern)

B1_C5's plate reads oversized with empty room below the early lines
(the plate is sized for the full stacked statement); Dow chart label
size on phones; the stacked three-piles line without punctuation;
Hoover unidentified at 00:54 (as round 2); the CAUTION sign (as
round 1); the U.S. Steel per-share wording; the feedback-loop text
wall (as rounds 1–2); FRB page eye strain and highlight colour at
540p; the "That sentence matters" pacing; the Galbraith QuoteCard
reading as filler (the adjudicated fallback; the owner was told);
the suicide charts' minimal axes; the Nashville map route's
legibility; "the column" not visually set up before the Ledger
statement; the repetitive stills rhythm and the closing teaser pace
(format judgments — the owner's eyes govern).

### Final disposition

Round 3 surfaces NO new genuine defect. The full_render cold-review
requirement is satisfied for fixed3 (SHA a3095c45…) by rounds 1–3
together: round 1 (fixed, SHA 0ebfd35b…) found B1_C7 + the FDR class;
round 2 (fixed2, SHA aa45f5f2…) found the B2_C5 leak, the seven
remaining empty plates and the Fisher framing; round 3 (fixed3)
confirms all of them gone and adds none. Two residuals are disclosed
to the owner with the viewing copy: B1_C5's ~0.87 s plate lead
(gate-forced; root fix in the library build) and the Fisher
photograph's 1944 date (the only public-domain Fisher photo whose
face survives the template's centre crop). Proceed to sealing,
prerelease and the private viewing upload.
