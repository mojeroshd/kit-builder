# E14 — stills cold review: structured triage (D14/F8)

Review: Gemini web route (mandatory route), all 26 contact sheets
of the stills pack, 7 muted-probe questions answered.
Pack: runtime/e14/stills-pack/, pack_sha256
766e2f9d717fcf9af6b7a22cd24da4eb6435074a9df8981277ca337f74d560d5
(== the pack_sha256 bound in build/scenes/preflight-record.json;
the pack's own pack.json hashes to the same value).
Triaged 2026-12-04 by frame verification on the full-resolution
stills (runtime/e14/scenes/stills/, 228 files, 1920×1080), the
sealed shotlist and the design record (build/scenes/design.md,
amendments 1–18). The reviewer's timecodes were not relied on
(they overlap and drift); every class below was settled on the
frames and the records.

**Outcome: zero proven production defects. No still was changed,
no fix was applied, and the still_preflight PASS recorded in
build/scenes/preflight-record.json (every layer, item-9 ASR
binding in derivative mode) stands unaltered — no re-run was
required because nothing it measured has changed.**

## Per-class verdicts

### 1. Repeated shots — REJECTED (reviewer duplicated its own critique)

The shotlist census is mechanical: 76 shots, 74 distinct pooled
assets, zero assets used twice (recomputed from shotlist.json for
this triage; the validator asserted the same at build).

- E14_56 vs E14_64: E14_56 is a KineticStatement over
  photo-ledger-book, 435.4–440.8 s (5.4 s), line "Now the ledger:
  who paid, who profited, and who bore the cost." E14_64 is a
  KineticStatement over doc-book-088, 543.0–557.2 s (14.22 s),
  line "Who profited? The syndicate's own books record it…".
  Only E14_64 matches the reviewer's "same ledger line, 14.2 s"
  description; the identical text was pasted onto E14_56.
- E14_57 / E14_65 / E14_73: E14_57 is a DocPage over doc-repeal
  (10.74 s, the repeal act of Nov 1, 1893), E14_65 is a
  KineticStatement over photo-steamer (5.16 s, an Atlantic
  steamer photograph — no document at all), E14_73 is a DocPage
  over doc-gold-standard-act (11.64 s). Only E14_73 matches the
  reviewer's "1900 law page, 11.6 s" description; it was pasted
  onto both neighbours.
- Frame proof: the five final stills are five visibly different
  images (handwritten banker's ledger; the syndicate's account
  folio; the repeal page; the steamer; the Gold Standard Act
  page) with five distinct md5 hashes (63d75810…, b78f16fb…,
  46921439…, 1d6bf107…, dd63beac…).
- The "many near-identical bill/office shots" sub-claim fails on
  the same census: no image repeats in the episode. Distinct
  banknote faces, reverses and region crops are distinct pool
  assets by the standing E11/E12/E13 precedent, each used once.

### 2. NumberCard separators — REJECTED (sheet-resolution misread)

All six NumberCard final stills were cropped at native
resolution over the figure area and read pixel-close. Every
card renders COMMA separators — the comma glyphs carry their
descending tails, unambiguous at native resolution:

- E14_02 $62,315,400 · E14_04 $41,340,181 · E14_31 $155,931,002
- E14_33 $147,000,000 · E14_54 $41,500,000 · E14_70 $107,571,230

The reviewer's three period readings ($155.931.002,
$147.000.000, $107.571.230) are the same three cards whose
digits it read correctly; at contact-sheet scale (each still
shown ≈430 px wide, JPEG) the comma's tail vanishes and the
glyph reads as a period. No formatting defect exists.

### 3. Caption lines unreadable — REJECTED (sheet-resolution artefact)

The line under each amount was cropped at native resolution on
all six cards and is crisp and fully legible at 1920×1080; a
960×540 downscale simulation of E14_02 and E14_31 keeps the
line plainly readable, matching the preflight layout layer's
PASS at both resolutions. All six lines match the expected
readings in questions.json character for character:

- E14_02 "IN BONDS, SOLD TO THE SYNDICATE"
- E14_04 "THE GOLD RESERVE · FEBRUARY 8, 1895"
- E14_31 "PAID IN TREASURY NOTES FOR SILVER"
- E14_33 "OF NEW PAPER IN THREE YEARS"
- E14_54 "OF CLEARING-HOUSE CERTIFICATES ISSUED"
- E14_70 "THE GOLD RESERVE · JULY 8, 1895"

### 4. E14_38 overflow — REJECTED (the shot contains no such element)

E14_38 is a KineticStatement over photo-gold-vault-crop
(266.7–272.3 s). It has no counter and no number card. All
three probe stills were viewed at full resolution: the
statement plate sits mid-frame, fully inside the frame, with
the text on the plate at start ("The machine" lit, word-by-word
build), mid and final ("The machine needed no villain. It
needed only its own / rules — and time."). The only large
numerals near the frame edges are the backing photograph's own
printed certificate-package numerals ("500", "100") — the
asset's content, not a layout element. There is no R8-F4-class
overflow in this shot; the genuine R8-F4 defect is recorded
separately (amendment 15, class 8 below).

### 5. Blank SAYS rows / MapShot "no subtitles" — REJECTED (artefact)

The pack builder (tools/build_stills_pack.py, cue_texts +
shot_sentence_ids) prints each shot's spoken line from its cue
ids. pack.json carries a full SAYS text for every DocPage
(E14_20: 161 chars; E14_29: 174; E14_57: 191; E14_73: 172) and
for the MapShot E14_55 (98 chars), and the sheets print them —
sheet-18 was viewed: the E14_55 row reads "SAYS: America had no
central bank. In the summer of 1893 it had a fund, a custom —
and an improvisation." and the E14_57 row prints its full line.
The only empty SAYS in the pack is E14_76 (EndCard): the card
carries no narration by design — it is the silent closing NEXT
card ("THE PANIC OF 1907") after the final spoken cue, which
sits on E14_75; the narration is continuous across all 118
cues on the other 75 shots (validator: 118/118 covered exactly
once). The MapShot itself carries no burned-in route or title
by design (period map, no path — E13 S17 precedent; the probe's
expected title is empty); "no subtitles" describes the absence
of a subtitle track on a still, which is not a video property.

### 6. Sheet overlays — REJECTED (contact-sheet furniture)

The row headers (shot label, template, time span), the sheet
titles and the SAYS strips are drawn onto the sheets by the
pack builder (draw_sheet); none of it exists in the video. The
small badges inside the thumbnails are the shots' own
bottom-left credits (frozen caption grammar with the vertical
gold bar), legible at production resolution in every full-res
still viewed for this triage; they are small only because a
1920×1080 still is displayed ≈430 px wide on a sheet.

### 7. Plate placement — REJECTED as a defect (design + measured record)

- E14_01: the statement plate sits at the portrait's lower
  right, over the shoulder/background; Cleveland's eyes, nose
  and mouth are fully clear in the final still (viewed).
  Reconciliation with the preflight: the face layer ran on the
  rendered stills — face_check covers 75 backed shots and 68
  protected faces with violations [] and E14_01 state PASS.
  Amendment 18 records the mechanism: S1's (and S61's) zones
  were moved right and given a recorded leftward camera drift
  (tx −10 → −8) precisely because the seed placement covered
  the portraits' eye/area budgets; the shipped placement is
  the measured fix, not the seed.
- Bill portraits: the plates the reviewer saw crossing
  "portraits" on bills cross banknote ENGRAVINGS — Stanton on
  the $1 Treasury Note of 1890 (E14_09, plate coverage 0.3275
  of the engraved face, eyes clear in the viewed still),
  Farragut on the $100 note (E14_33), Thomas on the $5 note
  (E14_72), and the BEP Carlisle engraving (E14_21). Each is a
  recorded "depiction" adjudication in
  face-adjudications.json (SHA-bound into the preflight
  record), viewed in crop by the Gate 4 agent before this
  review existed. Photographic faces carry no adjudication
  path and none was used. No plate covers a photographic face,
  and no statement plate sits on a document's evidence area
  (DocPages carry no statement plates; their evidence carries
  the highlight bands of bands-plan.md).

### 8. Static cards — CONFIRMED as known/recorded (not a defect)

The four cards the reviewer found barely counting are exactly
the four static NumberCards of design amendment 15:
E14_02 ($62,315,400), E14_04 ($41,340,181), E14_31
($155,931,002) and E14_70 ($107,571,230) — design S2/S4/S30/S70.
Shotlist proof: those four value props carry a timed reveal
and no count; the other two cards (E14_33, E14_54) carry
count:true and count visibly. Amendment 15 records the cause
with measurements: the frozen layout's R8-F4 worst-case fit
gate — the plate is sized to the final string while the count
sweeps wider intermediate strings (e.g. S2's "$40,065,068" at
944.69 px vs a 930.16 px plate) — and the ruling that the four
ship static as a recorded downgrade, the library root fix
(plate sized to the count's widest string) belonging to a
future library version through lab screening, not a
mid-episode edit. The class is closed as known/recorded; the
library defect stays on the programme's list via the friction
log entry of 2026-12-04.

### 9. E14_37/39 statement block — DESIGN, not a defect

E14_37 (253.6–266.7 s, 13.12 s) is the 13.1 s shot the reviewer
meant. Its start still shows the word-by-word build under way
("Every newspaper" lit on a first-line plate) and its final
still shows the completed block — three lines, not four —
with the stepped plate hugging the text on the measured zone
over photo-gold-vault-bags. E14_39 (272.3–282.0 s,
photo-london) shows the same designed behaviour in its final
still: a three-line block, plate hugging the text, fully
in-frame. This is the frozen KineticStatement grammar working
as designed (word-by-word reveal; plate follows the text in
space and time), and both shots passed the layout and
word-sync layers of the preflight.

## Muted-probe scorecard (7 questions)

Expected readings from the pack's questions.json; reviewer
readings as returned by the Gemini web route.

| Q | Shot | Amount read | Line / other read | Disposition |
|---|------|-------------|-------------------|-------------|
| Q-E14_02 | E14_02 NumberCard | $62,315,400 — CORRECT | Line not read | Line legible at 1080p and 540p (class 3): sheet artefact |
| Q-E14_04 | E14_04 NumberCard | $41,340,181 — CORRECT | Line not read | Same as above |
| Q-E14_31 | E14_31 NumberCard | $155.931.002 — digits CORRECT, separators WRONG (periods for commas) | Line not read | Card renders commas (class 2); line legible (class 3): sheet artefact |
| Q-E14_33 | E14_33 NumberCard | $147.000.000 — digits CORRECT, separators WRONG | Line not read | Same as above |
| Q-E14_54 | E14_54 NumberCard | $41,500,000 — CORRECT | Line not read | Line legible (class 3): sheet artefact |
| Q-E14_55 | E14_55 MapShot | — | Answered "no subtitles"; no route or title reported | Expected reading: no route drawn, no added title (bare period map by design). The absence the probe encodes is the design (class 5); nothing in the picture was misread because there is nothing drawn to read |
| Q-E14_70 | E14_70 NumberCard | $107.571.230 — digits CORRECT, separators WRONG | Line not read | Card renders commas (class 2); line legible (class 3): sheet artefact |

Summary: amounts 6/6 digit-correct, 3/6 separator-correct;
caption lines 0/6 read at sheet resolution, 6/6 legible at
production resolution; the map question was not answered as
posed. Every mismatch traces to contact-sheet resolution or
to the reviewer answering a different question — none traces
to a production defect.

## Fixes applied

None. No class survived frame verification, so no still was
deleted or re-rendered and still_preflight was not re-run; its
recorded PASS (build/scenes/preflight-record.json, all layers,
pack_sha256 766e2f9d…) remains the standing verdict for this
pack. The one genuine library defect in scope of the review —
R8-F4 — was already known, measured and treated at the episode
level by amendment 15 before the review ran, and its root fix
remains programme work for a future library version.
