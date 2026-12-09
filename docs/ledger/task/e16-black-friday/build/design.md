# E16 — Black Friday, 1869 · Gate 4 design record (scene_sample)

Angle (شورا, 2026-12-08): **A — "The Corner and the Vault."** The
mechanism is the spine: about $15M of floating gold against the
Treasury's ~$100M vault, and the $4M order that broke the corner.
The access story (Corbin, Julia's letter, Gould's secret selling)
is the second-act turn; the fifteen-minute break (162½ → 133) is
the climax.

## Sealed inputs

- Narration master: `P1-r2.wav`, sha256
  `611496f5d75c8e5d200305a23bb6edb98b9156f1d07c693c18d89094d746978f`,
  597.48 s, take r2 (3rd whole-take attempt), sealed at Gate 3.
- Alignment sealed in the packet: 1,835 tokens / 1,517 atoms,
  `narration_sha256` `e6d9abea…`, `asr_sha256` `a4d583ae…`.
- Item-9 cross-check PASS: the working layer's `asr-words.json`
  hashes to the sealed alignment's `asr_sha256`; cues built from
  it tile 0–597.48 s exactly (98 cues, E16_001–E16_098).
- Text locked at Gate 2: 1,671 words, 98 sentences, eight
  sections. Claims C01–C34 (28 confirmed, 4 corrected, C33/C34
  bound at the Gate 2 close-out; C34 deliberately unused).
  Main story number read once in full: **$4,000,000** (C21).
  Twelve banned claims (B1–B12) absent from text and screen.

## Grammar in force (from the E15 pattern)

- Successor templates only (lib-2.22 pin). Every plotted or
  displayed figure carries its claim id; qualified values
  carry the qualifier's screen form first in the card label
  (ABOUT / NEARLY / ESTIMATED).
- NumberCards carry NO kicker (the standing position since E15).
- Kinetic statements render the narration's own words verbatim;
  screen-only figures ride cards and labels, never statement
  text. Kinetic reveals bind to the sealed word timings.
- The quotes plan's two quotations (C17, C18) take asset-less
  QuoteCards; nothing else is quoted on screen.
- KS / NumberCard2 / chart templates require a real visual
  backing — no asset-less typography shots.
- Face zooms keep the photo's natural framing; the camera
  moves toward the measured eye line. DocPage has no
  transformed layer (the landed fix); document ink is audited
  at pool build (one-sided blank > ~18% fails until recropped).

## Series catalogue maintenance (this branch)

The catalogue on this branch predated two publications. It now
records n=14 "The Panic of 1893" (`Mps-0B6Wbnc`, published and
verified 2026-12-08) and n=15 "The Bank Holiday, 1933"
(`8rJ3FRsYJVE`, scheduled 2026-12-10, verified; its own cron
appends it on episode/e15 the same day — replicated here so
this episode's EndCard gate judges the true queue). "The Bank
Holiday, 1933" is removed from the queue; `updated` =
2026-12-08. **The effective queue head is "THE PANIC OF 1837"**
— that is what this episode's EndCard names.

## The DocPage caption rule — recorded as [S51] in docs/RULES.md

A DocPage caption carries the document's own name or
identifier only (with its date where the document carries
one), never a descriptive clause. Owner ruling 2026-12-07 on
E15_26 («H.R. 1491 · THE BILL, AS READ ALOUD»). Recorded in
RULES.md only — deliberately NOT in STAGE_RULES.md, whose
tables the stage machinery mirrors exactly; adding a rule
there mid-episode would mean gate-code changes, and the
toolchain is frozen during an episode.

## Heroes, motif, documents

- Heroes (D1): S37 — the $4,000,000 card (C21), the order
  itself; S38 — the Gold Room at the peak (Frank Leslie's
  scene, full frame); S19 — the Erie system map.
- Motif: the room and the vault answer each other all episode
  — every Gold Room shot is one half of the argument, every
  vault/gold shot the other.
- Documents as evidence (D3): the Public Credit Act page
  (S15), the Tribune money page of September 8 (S29), the
  House Report No. 31 title page (S49) — each a DocPage with
  the document's own name as its caption ([S51] forms:
  "PUBLIC CREDIT ACT · MARCH 18, 1869", "NEW-YORK TRIBUNE ·
  SEPTEMBER 8, 1869", "HOUSE REPORT NO. 31 · MARCH 1, 1870").
- No DocPage highlight bands are authored (downgrade 7).

## Trigger audit — why there is NO chart template in E16

The standing rule decides template need from the spoken text.
Four candidate beats were audited against the library:

1. **A timeline of the September prints** (the climb 143 →
   162½, the fall to 133): the frozen timeline axis is
   MONTH-resolution (`chart.mjs` monthIndex takes YYYY or
   YYYY-MM) — a September-1869 day-by-day line collapses onto
   one x, the exact collision E15's amendment A30 recorded.
   The dated prints also come from different secondary
   accounts; a drawn line would present them as one measured
   series. REJECTED as a chart; the prints ride the narration
   and the room shots.
2. **A share chart of float vs vault** ($15M of ~$115M): the
   $115M whole is derived arithmetic (15 + 100), not a claim —
   a ShareDonut would bind a whole the ledger never made.
   REJECTED; the pair is carried by matched NumberCard2s
   (S6 ABOUT $15,000,000 C22 / S8 ABOUT $100,000,000 C04),
   same template, same scale of card, back to back.
3. **A waterfall of Gould's stake** (C13: $10,000,000 →
   $18,000,000, both designated forms): the template's step
   column must carry a figure, and the step ($8M) is
   arithmetic between the two designated values, not a
   designated form itself. REJECTED (downgrade 3); the climb
   rides the spoken sentence over the room.
4. **A bar/line of the decision's figures** ($3M urged, $5M
   suggested, $4M agreed): three numbers in one spoken
   sentence; the agreed figure is the story. The sentence
   carries 3 and 5; the $4,000,000 stands alone as the hero
   card S37 (C21). No chart.

Comparisons the text does make are carried by the matched
card pair (S6/S8), the clearing card (S35, C19), the profit
card (S48, C30) and the mint-price card (S53, C02).

## Downgrade list (simple shots, each with its reason)

1. Cue 069's negotiation (3M / 5M / 4M) → one card on the
   agreed figure only; the urged and suggested figures stay
   in the spoken sentence, which states them in order.
2. Cue 085's wheat fall ($1.40 → $0.77, C33) → statement
   text, not a slope: two honest values do not make a line
   (the standing two-point ban).
3. C13's stake climb ($10M → $18M) → statement text (trigger
   audit 3: the waterfall's step cannot bind).
4. Cue 077's held-gold range ($50–60M) and calls (>$100M) →
   statement text: a range's midpoint is not a ledger
   number, and no card may print it.
5. C07 (Grant's "fictitiousness" answer) → a kinetic
   statement attributed in the narration, NOT a QuoteCard:
   it is not in the quotes plan, and the plan's two
   quotations are the episode's only verbatim cards.
6. The peak (cue 070) and the close (cue 098) → PhotoFull
   beats (amendment A10): their sentences run to the very
   edge of their spans, so no completed statement can rest
   the required beat before the cut; the frames carry those
   two moments without text.
7. No DocPage passage bands: no spoken passage is located
   line-by-line on the three DocPages' pages, so all three
   ship with the standard band_none declaration (the E15
   S26/S68/S82 pattern).
8. The telegram beat (cues 072–073) → one PhotoFull
   (amendment A10): the two cues are one breath — the wire
   goes out, the price is back at 133 — and the pool holds
   no second room image for the fall that is not already
   carrying another beat.

## Per-section shot plan (final, as built — 64 shots)

Exhibit (the room at its height): S1a the shouted bid over
the bulletin-board photograph (cue 001, first part) · S1b the
fountain moment over Harper's Gold Room engraving (001,
rest) · S2 the dial (002–003, the indicator plate) · S3 the
room itself (004–005, the Long Room) · S4 Washington (006–
008) · S5 the vault's house (009–010, the Treasury vault
photograph).
Question (the puzzle): S6 ABOUT $15,000,000 card over gold
bars (011–013, C22) · S7 Gould (014) · S8 ABOUT $100,000,000
card over the vault interior (015–017, C04) · S9 the street
between them (018–020) · S10 Grant (021–022).
Rules (two moneys): S11 the greenback (023–024) · S12a gold
itself (025, the 1869 eagle's reverse) · S12b the Gold Room
market (026) · S13a the paper price (027, the $50 note) ·
S13b the mint price (028–029, the 1869 eagle's obverse) ·
S14 Boutwell (030–031) · S15 the Public Credit Act (032,
DocPage).
Machine (the corner's two parts): S16 the machine stated
(033–034, grouped statement over the Gold Room plate) · S17
the spring rehearsal (035, Fowler's Gold Room) · S18 the
held gold (036–038) · S19 the Erie map (039, MapShot) · S20
the road's money moving (040, the Fall River steamer) ·
S21 Grant courted (041–042) · S22 Gould buying (043–044).
Warning (the household bought): S23 Grant full-length
(045–046) · S24 $1,500,000 card in Corbin's name (047, C09)
· S25a Butterfield placed (048) · S25b the check (049, a
filled 1869 check) · S26a Porter's account (050, first
part) · S26b the offer to Julia (050, rest, over her
portrait) · S27a Grant's letter (051, the Treasury) · S27b
the ring reads it as a promise (052–053, brokers reading a
posted bulletin) · S28 the Erie certificate (054) · S29
the Tribune money page (055, DocPage) · S30 Washington,
Pennsylvania (056–057).
Break: S31 the letter reaches Grant (058–059) · S32
QuoteCard — Julia's letter (060–061, C17) · S33 Gould reads
it (062) · S34 QuoteCard — "I am undone" (063–064, C18) ·
S35 NEARLY $239,000,000 clearing card (065, C19, over the
Tribune's September 25 front page) · S36 Fisk (066–068) ·
S37 the $4,000,000 hero card (069, C21) · S38 the peak,
full frame (070, PhotoFull) · S39 James Brown's offers
(071, the Brown family painting, cropped to his figure) ·
S40 the telegram and the fall (072–073, PhotoFull over the
telegraph corps) · S41 the vault door (074–075).
Ledger (the bill): S42a "Now count the bill" (076, the Nast
cartoon) · S42b the held gold (077, the Sub-Treasury count)
· S43 −20% stocks card (078–079, C27, over the Stock
Exchange board in session, September 25) · S44 the failed
houses (080–081, the Herald's September 25 news page) ·
S45 the courthouse injunctions (082) · S46 Tammany (083–
084) · S47 the wheat fall in words (085) · S48 ESTIMATED
$11–12M profit card (086–088, C30, over the Herald's
September 25 front page).
Echo: S49 the committee's report (089, DocPage) · S50
Garfield (090–091) · S51 Henry Adams (092) · S52 Fisk
afterwards (093) · S53 $20.67 mint-price card (094, C02) ·
S54a what moved was the paper price (095–096, the 1933
double eagle's obverse) · S54b the question outlives (097,
the Treasury street view) · S54c 1933, full frame (098,
PhotoFull over the 1933 eagle's reverse) · S55 EndCard:
NEXT / THE PANIC OF 1837 / "The first great panic of the
republic."

## Sourcing amendments (A1–A9, from the pool build)

- **A1 — Corbin: no openly licensed portrait exists.** LOC
  Pictures (0 hits), Commons, Arkivism and the web carry no
  licensable portrait of Abel Rathbone Corbin; genealogy-page
  photographs carry no licence. No substitute person was
  used: S23 rides Grant's 1869 full-length portrait and S33
  rides photo-gould-c as designed. The missing portrait is
  reported to the owner as the one photo to fetch.
- **A2 — James Brown** has no solo licensable portrait; S39
  rides Eastman Johnson's *The Brown Family* (1869, National
  Gallery of Art, CC0), cropped to Brown's figure — his
  identity from the NGA's own object notes.
- **A3 — The famous Gold Room scene is Frank Leslie's**
  (Illustrated Newspaper, Oct 9, 1869; LOC LCCN 2004667828),
  not Harper's Weekly as first assumed.
- **A4 — Rejected at viewing, never substituted:** an 1873
  panic crowd (wrong panic); a 1796 Federal Hall view (wrong
  period); a 445×300 dirt-caked buried-hoard photograph
  (quality and subject).
- **A5 — Not found openly licensed:** a period failed
  broker's office; a period Treasury gold photograph. S44
  rides the Herald's September 25 news page; the gold of
  the vault is carried by the Cash Room photographs.
- **A6 — The Tribune's September 25 money page is blocked**
  (the LOC resource route answers Cloudflare challenges;
  a reconstructed IIIF URL 404s). S35 rides the Tribune's
  September 25 front page, already held. The Herald's
  September 25 front and news pages WERE obtained through
  the IIIF service.
- **A7 — Small-source caveats** (minor beats only):
  photo-vault-door 864×978; photo-courthouse (single stereo
  view) 834×892; photo-gould-c 1227×1536; photo-fisk-b
  991×1353.
- **A8 — Dated-image caveats**, each credited as dated in
  its pool identity: the steamer is the Fall River *Bristol*
  in drydock (no under-way view openly licensed); Washington
  PA is Fowler's 1897 bird's-eye (the earliest openly
  licensed); the two Treasury vault photographs are the Cash
  Room itself photographed in 1914 (LOC LCCN 2016852700 /
  2016852684).
- **A9 — The Medbery plates scan sideways:** THE LONG ROOM
  stands after a CCW turn; THE GOLD ROOM and THE GOLD
  INDICATOR after a CW turn. Caught by viewing the processed
  sheet, not by any gate.

## Amendment A10 — the validator round (content fixes only)

The first built shotlist drew 29 validator findings. Every
fix is episode content; no gate code changed (frozen
toolchain). The classes:

1. **Designations bridge.** The Gate 2 sidecar wrote
   expanded digit forms (450,000,000) that the sealed
   ledger's own rows never state — the ledger writes $450M,
   $1.5M, $239M. The sidecar was re-authored in the ledger's
   own verbatim forms ($450M, $1.5M, $239M, "$12 million"…),
   designating exactly the same values for every figure the
   episode displays. The ledger itself is untouched. Forms
   with no verbatim parseable equivalent in their row
   (144½, 162½, the $50M range end, $25,000 in C09, Brown's
   162 in C26) designate nothing; no displayed element binds
   them.
2. **Statement caps (220 chars / 40 words).** Eight
   statements split: cue 001 at its sentence boundary
   (S1a/S1b), cue 050 at its clause boundary (S26a/S26b —
   the split is also the story's: Porter's account, then
   Julia's offer, each over its own portrait), and at cue
   boundaries for 025/026, 027/028–029, 048/049, 051/052–053,
   076/077, 095–096/097/098. Nine further period images were
   sourced for the new backings (round 4, below); two coin
   photographs each yield both faces as separate assets.
3. **PhotoFull beats.** Cues 070, 072–073 and 098 take
   PhotoFull (downgrades 6 and 8): their last words land at
   their spans' edges, so a word-by-word statement cannot
   complete and rest before the cut.
4. **Unanchored cards.** S6, S24, S43's spoken figures are
   delivered faster than the counter-flicker minimum
   (0.70s / 0.88s / 0.74s against the 1.2s floor), and S43's
   3.2s shot cannot hold a counted value for the required
   2.0s; all three — with S35, S37 and the range card S48 —
   bind by claim id and designated value without count
   anchors (the E15 S29 pattern). S43's window takes cue
   078 as its setup sentence. S48's value text is "$11–12M"
   (the 12-character value cap; the ledger's own form).
5. **The Erie map** measures aspect 3.19 against the
   MapShot envelope's 3.0 cap. It is cropped at the
   far-western margin only (aspect 2.98): the Erie main
   line, the title block and the New York inset survive
   whole.
6. **Face records.** YuNet overshoots the frame edge on two
   tight crops (stock-exchange x1 1.0001; the Adams carte
   y1 1.0619): recorded boxes are the measured faces
   intersected with the frame. On the Adams carte the
   largest-area detections are low-score (≤0.54) false
   positives on the oval mount; the pool records the
   sitter's actual face (the 0.93-score detection, verified
   by viewing) as the principal — a documented override in
   the pool authoring. The wall-street crowd's audited face
   sits at the frame's right edge; S9's camera is authored
   near-still so it stays in frame.
7. **Retirements.** photo-gold-room-a (the 1892 re-engraving
   of the Harper's panic scene — the original of that scene
   is now held at full size, and the scene may not appear
   twice) and photo-stock-exchange (the 1882 print — replaced
   by Harper's own engraving of the board in session on
   September 25, 1869) leave the pool.
8. **Round-4 sourcing** (licences read on the original
   pages): Fowler's "View of the Gold Room" (1870, Internet
   Archive); Harper's Weekly, October 16, 1869, p. 660 —
   two engravings from the one page (the Gold Room panic;
   the Stock Exchange board in session); Leslie's
   Sub-Treasury counting scene (July 31, 1869); Julia
   Grant's Brady-Handy portrait (LOC, no known
   restrictions); a filled Macon, Georgia check of June 14,
   1869 (Smithsonian National Postal Museum, public
   domain); an 1869-S Liberty Head double eagle (Commons,
   U.S. government work); the Treasury Building street view
   (Getty, CC0); "Reading the war news in Broadway" (1861,
   LOC, no known restrictions). A period photograph of a
   heap of gold coins does NOT exist under a clearly free
   licence in the sources searched (recorded failure);
   cue 025 rides the 1869 eagle's reverse instead.
9. **The 1933 gold-surrender photograph could not be
   obtained** under a quotable free licence from this
   environment (NARA's catalog serves no readable record;
   the famous March 10, 1933 Federal Reserve Bank of New
   York gold-return photograph is NYPL-credited with no
   public-domain-cleared original page obtainable). It is
   reported to the owner as a fetch item. The closing beat
   (cue 098) rides the reverse of the pooled 1933 double
   eagle — the coin of the surrender itself — so the stage
   is complete without it.

10. **QuoteCard attribution fit.** S34's quote is short, so
   its plate is narrow: the full attribution "JAY GOULD ·
   TO ABEL CORBIN, SEPTEMBER 1869" does not fit the plate
   at the minimum type size (a render-time LimitError on
   the first stills pass). The attribution reads "JAY
   GOULD · TO ABEL CORBIN, 1869"; the month is carried by
   the narration around the card. S32's longer quote takes
   a wider plate and keeps its full attribution.

Final state: **64 shots, 61 pool assets, every asset used
exactly once, validator PASS** (98 cues covered exactly
once; 46 statements and 2 quotes checked against the locked
narration, 0 adjudicated differences). Ink audit: every
document/map asset's worst one-sided blank margin ≤ 0.053.
