# E14 — stills cold review, ROUND 2 (the post-fix pack): structured triage (D14/F8)

Pack under review: the packet stills pack at
`docs/ledger/task/e14-panic-1893/stills-pack.json`, pack_sha256
`c331759e5e1c2b71e6760859959f4490acedb57987c25e5a691c752bc087a15f`
(26 contact sheets, 76 shots), bound in the clean-tree preflight
record `ac595b961b1d3123ad2bc289341d3aaea09d971b4d518bcf7daaf12b0392cd8c`.
Route: Gemini web (standard mode), on this exact pack.

What changed since the round-1 review (pack 766e2f9d…, triage
build/scenes/stills-triage.md): the owner fix round re-rendered
seven shots' stills after re-aiming their focals to the eye band
(E14_01, E14_12, E14_18, E14_21, E14_27, E14_68, E14_71 —
build/scenes/owner-fix-round.md), and the E14_61 pool-layer cure
re-rendered E14_61 only. No other still changed; the preflight
was re-issued on the clean tree and PASSes every layer, the face
layer included (75 backed shots, 68 protected faces).

**Accepted Gate 4 defects on this pack: NONE.** Every finding is
REJECTED below, on the frames, the sealed shotlist/pool records,
or measurement.

## Per-class verdicts

### 1. Plates over documents and banknotes — REJECTED as a defect (design + measured record)

Same class as round-1 class 7. Plates sit on each backing's
measured emptiest zone, hug their text in space and time, and
never cover a protected face — the bound preflight's face layer
PASSes all 75 backed shots with the corrected focals, E14_61
included (max coverage 0.0593 against the 0.15 limit). A plate
over a document's blank margin or a banknote's field is the
series' evidence grammar, verified per shot by the geometry and
face layers, not an eyeball judgement.

### 2. DocPage readability — REJECTED (evidence-page design + sheet resolution)

Same class as round-1 classes 2/3. The four DocPage shots show
the evidence pages at plate scale; the spoken lines ride the
plates, which are crisp at production 1080p (round-1 method:
native-resolution crops and a 960x540 downscale simulation, both
legible). Illegibility reported from contact sheets is the sheet
artefact already adjudicated — a sheet frame is a fraction of
the production frame.

### 3. First-frame one-word stubs — REJECTED (sheet presentation artefact)

The sheets show each shot's probe frames, including the first
frame, where a word-by-word statement build has spoken one word.
The completed build is what the episode shows: pack.json carries
the full SAYS text for every shot, and the final stills carry
the completed statements (verified on final stills throughout
the triages — this round, E14_45 and E14_62 were re-read at
production resolution for video-triage3 CG3-1 and class 6 below,
and read complete). A mid-build first frame is not a frame the
viewer ever holds on.

### 4. Chart scale and legibility — REJECTED (verified at production resolution)

The three successor charts (E14_35 DualLineChart2, the ShareDonut2
and TimelineChart2 shots) were verified at production 1080p by
round-1's legibility method (video-triage item B; stills-triage
classes 2/3): titles, callouts and axis labels legible, finals
held. The one known exception stands as recorded: CHART A's
frontFrac-1 last-point callouts never paint (item G,
ACCEPTED-AND-LOGGED as a library defect for the programme; the
SEP values are carried by the narration at their bound onsets).
Nothing in this review adds to item G.

### 5. Alleged exact image repeats — REJECTED on the asset records (with the same-source relationships recorded in full)

The reviewer alleged exact repeats: E14_07 vs E14_67 (street),
E14_23 vs E14_37 (sacks), E14_62 vs E14_69 (contract page), and a
banknote "repeating" across E14_09/14/24/28/33/59/72/74. The
shotlist census binds the answer: **76 shots, 74 backed shots,
74 DISTINCT asset_ids, zero repeated asset_ids** — no asset, and
therefore no image file, is used twice (the frozen validator's
no-repeat rule PASSes in the bound preflight). Pair by pair:

- **E14_07 → photo-main-street** (file sha 61f84f12…, 2560x3046)
  vs **E14_67 → photo-main-street-bank** (sha 3948db4f…,
  1707x1896). Different asset ids, different files, different
  framings: the full Richmond Main Street vista (episode 38.4 s,
  "The United States of 1893 was rich and at peace") vs the
  bank-frontage region of the street (episode 567.6 s).
  DISCLOSED, because the pool record itself states it:
  photo-main-street-bank is a region crop of the same LOC
  photograph (Detroit Publishing 018402, LOC 2016804708) as
  photo-main-street. A wide shot and, 529 s later under
  different narration, a detail crop of its bank building are
  two framings, not a repeated image — the same pattern this
  pool uses for photo-mint / photo-mint-press (two crops of one
  stereocard, different shots).
- **E14_23 → photo-silver-vault** (LOC 2016852687, "gold &
  silver vault #2", bags floor-to-ceiling behind a lattice
  grille) vs **E14_37 → photo-gold-vault-bags** (LOC 2016852671,
  the reserve-vault arrangement, bags at right with the 50/100
  denomination boxes on the shelf). Different photographs of
  different vaults; file shas 6d5cda9b… vs ca1d2289…, dimensions
  2560x1975 vs 2560x3185. Similar subject, different images.
- **E14_62 → doc-ar1895-syndicate** (sha 54d8b1dc…, 1659x2683)
  vs **E14_69 → doc-ar1895-text3** (sha 32d1bb57…, 1609x2536).
  Different asset ids and files. DISCLOSED: both are crops of
  the same printed page (AR 1895, p. LXX, same FRASER scan —
  text3's pool record says so), framed on different passages:
  E14_62 (16.4 s) reads the syndicate's delivery over the
  contract-performance passage; E14_69 (1.7 s, "The deliveries
  were completed.") sits 56 s later over a higher passage of
  the page. The rendered frames differ in framing, plate text
  and duration; no frame repeats.
- **Banknotes** — eight shots, eight different notes/sides, by
  design (the series shows the instrument each figure names):
  E14_09 photo-note-1890-1 ($1 obverse), E14_14 photo-greenback
  ($10 US Note 1880 obverse), E14_24 photo-note-1890-20 ($20
  obverse), E14_28 photo-note-1890-20-rev ($20 REVERSE — the
  ornate green back), E14_33 photo-note-1890-100 ($100
  obverse), E14_59 photo-note-1890-1000-rev ($1,000 reverse,
  the "Grand Watermelon"), E14_72 photo-note-1890-5 ($5
  obverse), E14_74 photo-greenback-2 ($20 US Note 1880
  obverse — a different denomination and design from
  photo-greenback, per its pool record). No note image repeats.

The claim as stated — the same image shown twice — is false on
the frames and on the records. REJECTED, with the two
same-source crop relationships recorded above so the verdict is
auditable.

### 6. E14_62: "$65,116,244.62 missing from the caption" — REJECTED on the production frame

E14_62's full statement text (shotlist props, cue E14_096):
"The syndicate — Morgan's house in New York, Belmont, and their
European partners — delivered gold coin and bullion to the
value of $65,116,244.62; the last deposit landed on June 24,
1895." The production final still (E14_62__final.png,
1920x1080) shows the completed plate with the amount as its
third line, verbatim: "value of $65,116,244.62; the last deposit
landed on June 24, 1895." The same frame's backing page prints
the figure in its own text ("the amount of gold received was
$65,116,244.62"). The amount is present twice in the frame the
viewer sees; the reviewer read a mid-build sheet frame (class 3)
at sheet resolution (class 2). REJECTED.

### 7. Muted probe — carried readings, honestly recorded

The pack carries the same 7 key-frame questions (Q-E14_02,
Q-E14_04, Q-E14_31, Q-E14_33, Q-E14_54, Q-E14_55, Q-E14_70).
None of the seven probed shots was re-rendered in either fix
round (changed shots: E14_01, 12, 18, 21, 27, 68, 71 and E14_61
only), so the frames the round-1 Gemini-web probe read are the
frames this pack carries, and the round-1 readings stand as
this pack's probe record: 7 results, all `mismatch` with triage
notes — amounts 6/6 digit-correct, the mismatches being the
sheet-resolution separator/caption readings and the map
question's design absence, each dispositioned in round-1
stills-triage classes 2/3/5 and re-verified at production
resolution there. The seal input records them verbatim with
this carry-over basis stated in the notes' reference to this
section.

## Fixes applied

None. No finding on this route survived verification as a
Gate 4 defect on this pack, so no still changes; the bound
preflight PASS (record ac595b961b…) stands unaltered.
