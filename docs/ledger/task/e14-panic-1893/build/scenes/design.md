# E14 — Gate 4 design (The Panic of 1893)

Status: design for the scene/sample stage, written 2026-12-04 from
the locked narration (digest a9e6ceae…), the sealed voice (master
645.05 s, sha 406d86b1…) and the sealed alignment. Item-9
cross-check before any cue work: sha256 of the runtime voice
stream (runtime/e14/voice/asr-words.json) =
e2d6f8db94635b13c28765fe179735cf91b87a72cc5d1fea72dce8b25e93b724
== the sealed alignment's asr_sha256 — PASS (make_cues.py asserts
it before deriving any timing; make_corrected_asr.py asserts it
again before deriving the corrected stream; the corrected
stream's derivation log names the sealed master on both sides
with item9_crosscheck PASS — the derivative shape the item-9
preflight binding consumes).

Grammar (frozen validator + lib-2.12 contracts, read before
designing): KineticStatement, NumberCard and the chart templates
REQUIRE a real visual backing — asset-less typography shots
cannot validate. Every shot below carries a distinct pool asset;
no image repeats (obverse/reverse faces and region crops are
distinct pool assets, E11/E12/E13 precedent). The single QuoteCard
is asset-less: the frozen QuoteCard plate is centred and cannot
clear a full-frame photograph's face, and E12's S42 ruling —
carried by E13's S31 — settled the bare card on the series'
banked black-gold backdrop as the designed path. The EndCard is
asset-less (E12/E13 precedent).

Library: the episode pins lib-2.12. The OLD chart names
(BarChart, LineChart, MoneyFlow, SlopeChart, ShareDonut,
UnitGrid, TimeBreakdown, TimelineChart, DualLineChart,
WaterfallChart) are BANNED from this episode — the validator's
pin table refuses them from episode 14; only the successors
(MoneyFlow2, DualLineChart2, TimelineChart2, ShareDonut2,
UnitGrid2, SlopeChart2, TimeBreakdown2, WaterfallChart2) and
AnimatedLineChart may carry chart beats.

Heroes (D1): S34 DualLineChart2 (the reserve's fall, Machine —
the episode's spine as one dated series against the custom
line); S60 TimelineChart2 (the Ledger fall — two bond sales
that bought months, not safety); S5 (the Treasury building
under "This is the story of how it emptied"). Series motif
(D2): the period map returns once (S55, the summer of 1893 —
America with no central bank). Flows (D3): no box chains; the
machine's loop is carried by the note assets themselves
(obverse out, reverse back) and the reserve series chart.

## Chart declarations (successors only)

- CHART A (S34 → cues 043–046) — DualLineChart2 over
  doc-ar1894-reserve. Series RESERVE (the dated spine, Gate 1
  verified): MAR 1893 ≈101.0 (valueText "≈$101M", spoken
  "about $101,000,000") · APR 1893 97.011330 ("$97,011,330") ·
  AUG 1893 ≈96.0 ("≈$96M") · SEP 1893 ≈93.0 ("≈$93M"). Series
  THE CUSTOM LINE: 100.0 flat at all four dates (the regarded
  $100,000,000 of cue 019 — a custom, drawn as a line so the
  crossing in April is visible). Per-point anchors bind to the
  spoken onsets in cues 044/045/046 (A12: four bound elements
  across three cues — dense). Title "THE RESERVE, AGAINST THE
  LINE IT WAS NEVER ALLOWED TO CROSS" — shortened at build if
  the 540p envelope refuses it; source "U.S. TREASURY ANNUAL
  REPORTS 1893–1894".
- CHART B (S48 → cues 067–070) — ShareDonut2 over doc-occ-1893.
  The Comptroller's own count, FY ending Oct 31 1893: total
  158 NATIONAL BANKS SUSPENDED; segments RESUMED 86 ·
  INTO RECEIVERS' HANDS 65 · IN EXAMINERS' HANDS 7. Every
  segment carries its cue + anchor + onset binding (067 total,
  068, 069, 070 — dense). The banned "500 banks failed" figure
  appears nowhere; cue 073's 503 suspensions are spoken over a
  document page, never charted as failures.
- CHART C (S60 → cues 087–092) — TimelineChart2 over
  doc-ar1895-table. Axis 1894-01 → 1895-03. Events: THE
  FEBRUARY ISSUE (1894-02), THE NOVEMBER ISSUE (1894-11), THE
  CONTRACT (1895-02). Milestones bound to their spoken
  onsets: JAN 1894 · $74,108,149 (089) · JUL 1 1894 ·
  $64,873,024.06 (090) · DEC 1894 · $31,907,221 OUT (092) ·
  JAN 1895 · $45,117,738 OUT (092) · FEB 8 1895 ·
  $41,340,181 (091). Title "TWO BOND SALES BOUGHT MONTHS —
  NOT SAFETY"; source "U.S. TREASURY ANNUAL REPORT 1895".

## The downgrade list (no silent downgrades — every fallback
## from a triggered visual, with its written reason)

1. Cue 019 (Cleveland's quoted sentence) → the asset-less
   QuoteCard, not the printed message page. Reason: the
   quotes-plan binds exactly this sentence to the QuoteCard,
   and the standing E12 S42 / E13 S31 ruling makes the bare
   card the designed path (the centred plate cannot clear a
   photographic face and a face has no adjudication path).
   The author's printed pages DO appear as documents at S28
   (his August 1893 message) and S35 (his December 1894
   message, KS over the page).
2. Cue 003 (3,500,000 ounces of gold coin) → KineticStatement
   over the gold-coin photograph, no chart. Reason: a single
   quantity with no comparison, share or series inside its
   cue; the contract's dollar side is carded at S2 and its
   reserve outcome at S4. A chart of one number adds nothing
   beyond the spoken words (the standing chart rule).
3. Cue 038 (168,674,682.53 fine ounces) → the cue's dollar
   total is carded at S30 ($155,931,002); the ounce figure
   rides the same NumberCard shot's statement window as
   narration only. Reason: two cards inside one 16-second
   cue collide with the count-span and final-hold rules
   (E13 S36/S36b split precedent is for a 45-word cue; this
   cue is 19 words and its two figures are one breath).
4. Cue 078's second figure ($38,300,000 outstanding at the
   peak) → rides the KS tail shot S54 over the second
   certificate; the issued total ($41,500,000) is carded at
   S53. Reason: the cue's grammar is issued → peak →
   redeemed; a second card inside the cue breaks the first
   card's hold (E13 split-cue precedent: card + statement
   tail).
5. Cue 092's two monthly withdrawals → milestones inside
   CHART C (TimelineChart2), not separate cards. Reason:
   they are dated points on the fund's own timeline and are
   bound as chart elements at their spoken onsets — the
   triggered treatment for a dated series, and denser than
   two separate cards would be.

## Per-section plan (76 entries: 75 content shots + EndCard)

### Exhibit (001–005, 0.0–35.2 s)
- S1 KS 001 — photo-cleveland (the President whose Treasury
  signed; portrait).
- S2 NC 002 — $62,315,400 over doc-ar1895-contract (the
  contract as printed for the Treasury's own report).
- S3 KS 003 — photo-gold-coins (3,500,000 ounces, as coin).
- S4 NC 004 — $41,340,181 over doc-ar1895-reserve (the
  reserve statement page — the fund at the signing).
- S5 KSG 005 — photo-treasury-bldg. HERO.

### Question (006–014, 35.2–70.5 s)
- S6 KS 006+007 — photo-capitol (no war, no enemy — the
  Capitol at peace).
- S7 KS 008 — photo-main-street (rich and at peace: an
  American main street, c.1893).
- S8 KSG 009+010 — photo-gold-vault (nobody stole it — the
  gold, in place).
- S9 KS 011 — photo-note-1890-1 ($1 Treasury note of 1890 —
  it left a note at a time).
- S10 KS 012 — photo-gold-bars (the public assurance: the
  gold is there).
- S11 KS 013 — photo-congress (the House in session — how
  does a government run out of gold under its own laws).
- S12 KS 014 — photo-sherman (Congress built it — the
  senator who built the machine's law).

### Rules (015–025, 70.5–127.2 s)
- S13 KS 015 — photo-treasury-bldg-2 (the rules are the
  story; the Treasury, second view).
- S14 KS 016+017 — photo-greenback (a United States note —
  the paper the fund stood behind).
- S15 KS 018 — doc-ar1893-reserve-table (no statute fixed
  its size — the fund's own table, custom-sized).
- S16 QuoteCard 019 — THE QuoteCard (quotes-plan C13):
  "$100,000,000 has been regarded as an adequate amount to
  accomplish its object." Asset-less (downgrade list #1).
- S17 KSG 020+021 — photo-cleveland-2 (regarded — the
  custom's author, second portrait).
- S18 KS 022 — photo-senate (Congress added a second rule).
- S19 DocPage 023 — doc-sherman-act (26 Stat. 289: buy
  4,500,000 ounces a month; band attempted, measurer rules).
- S20 KS 024+025 — photo-carlisle (the Secretary who chose
  — and paid gold).

### Machine (026–051, 127.2–272.3 s)
- S21 KSG 026 — photo-silver-dollar (now watch the machine
  run — a Morgan dollar).
- S22 KS 027 — photo-mint (the Treasury buys the silver —
  the Mint).
- S23 KS 028 — photo-note-1890-20 ($20 Treasury note of
  1890 — the notes go out).
- S24 KS 029 — photo-subtreasury (present it at the
  Treasury and demand coin — the New York Subtreasury).
- S25 KS 030 — photo-gold-silver-coins (gold or silver —
  the choice of metal, both metals in frame).
- S26 KSG 031+032 — photo-gold-eagle (the Treasury paid
  gold; the note did not die — a $10 eagle).
- S27 KS 033 — photo-note-1890-20-rev (put out again — the
  same note's other face).
- S28 DocPage 034 — doc-cleveland-message-1893 (the
  endless chain in the President's own message, Aug 1893;
  framed page, caption).
- S29 KS 035+036 — photo-mint-press (month after month —
  the coin press).
- S30 NC 038 — $155,931,002 over doc-ar1894-silver (the
  purchase table; cue 037 rides the card's lead-in window
  as the shot's first segment — see build note).
- S31 KS 039 — doc-ar1893-notes (the notes out and back:
  $54M out, $49M in gold — the Treasury's own statement).
- S32 NC 040 — $147,000,000 over photo-note-1890-100 (the
  notes in total — the $100 note).
- S33 KSG 041+042 — photo-silver-vault (the silver stayed;
  the gold walked out).
- S34 DualLineChart2 043+044+045+046 — CHART A. HERO.
- S35 KS 047 — doc-cleveland-message-1894 (the decline
  itself was the danger — the December 1894 message page).
- S36 KS 048+049 — photo-newspaper (every newspaper reader
  could watch it shrink).
- S37 KSG 050+051 — photo-vault-interior (no villain — its
  own rules, and time: the emptying vault).

### Warning (052–061, 272.3–330.8 s)
- S38 KSG 052+053+054 — photo-london (go back to 1890 —
  London).
- S39 KS 055 — photo-bank-of-england (Baring Brothers and
  the guarantee fund — the Bank that held it up).
- S40 KS 056 — photo-reading-rr (the Reading Railroad —
  $125,000,000 of debt).
- S41 KS 057+058 — doc-reading-news (the failure in the
  next morning's paper, Feb 1893).
- S42 KS 059 — photo-country-bank (depositors in the
  interior, drawing out and hoarding).
- S43 KS 060+061 — photo-teller (a question at every bank
  counter: is my money still there?).

### Break (062–080, 330.8–435.4 s)
- S44 KS 062 — photo-nyse (the stock market broke — the
  Exchange).
- S45 KS 063 — doc-newspaper-crash (National Cordage, in
  the paper of May 6, 1893).
- S46 KSG 064+065 — photo-wall-street (credit vanished;
  the doors began to close — Wall Street).
- S47 KS 066 — photo-bank-run-1893 (depositors queued —
  a run of 1893 itself).
- S48 ShareDonut2 067+068+069+070 — CHART B over
  doc-occ-1893.
- S49 KS 071+072 — doc-newspaper-banks (most tellings say
  500 failed — the papers of that summer).
- S50 KS 073 — doc-occ-1893-p2 (the record's own count:
  503 suspensions of every kind, May–August 1893).
- S51 KSG 074+075 — photo-frozen (it did not collapse. It
  froze. — a frozen harbour, winter 1893–94).
- S52 KS 076+077 — photo-clearinghouse (the banks
  improvised — the New York Clearing House).
- S53 NC 078a — $41,500,000 over doc-clearing-cert (the
  certificates themselves).
- S54 KS 078b — doc-clearing-cert-2 (the peak, and every
  dollar redeemed by November 1 — the second certificate;
  downgrade list #4).
- S55 MapShot 079+080 — map-us-1893 (no central bank: a
  fund, a custom — and an improvisation; the period map,
  no path, E13 S17 precedent). MOTIF.

### Ledger (081–108, 435.4–593.7 s)
- S56 KS 081 — photo-ledger-book (now the ledger).
- S57 DocPage 082+083 — doc-repeal (the repeal, Nov 1
  1893 — the statute page that struck the clause).
- S58 KSG 084+085 — photo-depression (the depression did
  not stop — toward 1897).
- S59 KS 086 — photo-note-1890-1000-rev (the notes stayed
  redeemable — the great $1,000 note's reverse).
- S60 TimelineChart2 087+088+089+090+091+092 — CHART C.
  HERO. (Cue 088 "Watch the fund anyway" rides the chart's
  opening window.)
- S61 KSG 093+094+095 — photo-morgan (so the Treasury
  signed the contract — Morgan).

  NATURAL-FRAMING ROUND (2026-12-04, owner correction; full
  record: build/scenes/natural-framing-round.md): the eight
  dominant-face shots (S1 Cleveland, S12 Sherman, S17/S18
  Cleveland-2, S21 Carlisle, S27 gold eagle, S61 Morgan, S68
  Morgan-2, S71 Bryan) were reframed from the fix round's
  face-centred cures to each photo's natural composition —
  widest start, camera travelling toward the eyes, end
  head-and-shoulders. S61 keeps its cure crop and proven pair:
  both wider pools (the uncropped LOC portrait; a full-height
  crop) were proven impossible under the frozen face gate
  (plate-wall pincer; cravat-pattern phantom sub-faces), so
  its zoom-gate residuals (end fill 1.154, asset share 0.808)
  stand recorded in the round record. S1's residual is its
  end fill 1.052 (asset limit: the head alone is 0.92 of the
  frame at minimum cover); S12/S17/S68/S71 carry the
  floor-bound eye-target residuals the zoom gate's DECISIONS
  entry records for this episode.
- S62 KS 096 — doc-ar1895-syndicate (the syndicate's
  deliveries, in the Treasury's report).
- S63 KS 097 — photo-bond-1895 (paid with $62,315,400 of
  4 percent bonds — a bond of the issue).
- S64 KS 098+099 — doc-syndicate-account (who profited —
  the syndicate's own books: $1,534,516.72).
- S65 KSG 100+101 — photo-steamer (the European account:
  unknown — the Atlantic between the two books).
- S66 KSG 102+103+104 — photo-queue-1893 (who bore the
  cost — the depositors who queued; the borrowers who
  were called).
- S67 KS 105 — photo-unemployed (the workers of a
  four-year depression; the Lebergott figure is spoken
  as an estimate, labelled in the narration itself).
- S68 KSG 106+107+108 — photo-morgan-2 (who walked away
  clean — the syndicate; Morgan, second portrait).

### Echo (109–118, 593.7–645.05 s)
- S69 KS 109 — photo-gold-delivery (the deliveries were
  completed — gold coming in).
- S70 NC 110 — $107,571,230 over doc-ar1895-final (the
  reserve, July 8 1895 — above the line again).
- S71 KSG 111+112 — photo-bryan (the argument had not
  recovered — Bryan and the silver question).
- S72 KS 113 — photo-note-1890-5 (the notes stayed in
  circulation — the $5 note).
- S73 DocPage 114+115 — doc-gold-standard-act (31 Stat.
  45: in 1900 the law set the reserve in statute —
  $150,000,000; band attempted on §2, measurer rules).
- S74 KS 116+117 — photo-greenback-2 (begin where the
  paper begins — a promise with a number on it; a second
  note face).
- S75 PhotoCard 118 — photo-cash-room (the Treasury Cash Room vault — see sourcing-F.json; the GAP exterior was replaced by this verified interior). Title "A
  PROMISE WITH A NUMBER ON IT", subline "THE PANIC OF
  1893" (E13 S55 closing-card precedent).
- S76 EndCard — asset-less. D9 plant: NEXT — "THE BANK
  HOLIDAY" / "The week America closed every bank."
  CORRECTION 2026-12-04 (post-seal, owner-caught): the card
  first shipped as NEXT — "THE PANIC OF 1907" / "No central
  bank. One man." — wrong twice: the Panic of 1907 is
  already published as E3, and the next production in the
  recorded backlog (runtime/growth/topic-backlog.md, item
  #3) is The Bank Holiday, 1933. E11's EndCard made the
  same 1907 error and E12's topic-prep flagged it in
  writing with a standing instruction not to repeat it;
  this design repeated it anyway. The corrected card
  carries the backlog's own hook for item #3.

Cue coverage: 118/118, each cue exactly once (shot segments
may split a cue only at the recorded split points: 078 at
"in all;" — S53/S54; all other shots take whole cues).
Asset census: 74 pooled assets, each used exactly once —
the builder asserts it.

## D-rules compliance (design intent; the preflight measures)

- D4 rights: public domain / CC0 / CC BY only (US Government
  works, LOC, NARA, FRASER, govinfo, Smithsonian NNC,
  Wikimedia Commons currency scans); period 1883–1903 for
  story beats (±10 y of 1893); coin/note studio scans are
  modern photographs of period objects, identified as such
  in their credits (E13 precedent). Newspapers pre-1923 are
  public domain; any page whose rights cannot be documented
  carries the E13 S05 evidence-only note (inside the video,
  never thumbnail/promotion).
- D5: archival evidence credited on its own shot from the
  pool record; no AI images of real people, places or
  documents anywhere.
- D6 holds: computed by the builder from the sealed
  alignment atoms (words ÷ 2.5, floor 1.2 s).
- D15: document-subject DocPages are S19/S28/S57/S73;
  document-backed statements are counted by the preflight's
  asset_mix — if the flat-backing share measures over the
  40% cap the design converts document backings to
  photographs before any waiver is contemplated (no waiver
  is requested by this design).
- Camera moves: DocPage moves assigned per page geometry at
  build (banded pages push-in or pan-zoom only; no adjacent
  DocPage shares a move type).
- Credits bottom-left with the vertical gold bar (frozen
  caption grammar). No text-only matte shots. No repeated
  image.

## Sourcing amendments (Gate 4, after the five sourcing passes + coordinator fills)

Sourcing outcome: A 10 OK / 1 GAP, B 10 OK / 1 GAP, C 8 OK / 1 GAP,
D 19 OK / 1 GAP, E 19 OK / 4 GAP (two of E's reported OKs — photo-newspaper,
photo-country-bank — are GAPs in its own JSON record; the JSON governs).
Every GAP was closed by redesign or by a coordinator-sourced, coordinator-
viewed replacement; nothing was silently substituted. Where this section
conflicts with the shot list above, THIS section governs.

1. S3 — photo-double-eagle (NEW, sourcing-G): the NNC 1877 Liberty Head
   $20, an example of the type current in 1893 (the narration names no
   coin date). photo-gold-coins moves to S25.
2. S14 SPLITS (statement cap: cues 016+017 = 46 words / 251 chars over the
   40-word / 220-char cap): S14 KS 016 — photo-greenback; S14b KS 017 —
   photo-double-eagle-rev (NEW, the same coin's reverse).
3. S21 — photo-mint (the Mint, the machine's house); S22 —
   photo-silver-vault (the purchased silver, in the vault);
   S25 — photo-gold-coins (paid out in coin, gold or silver);
   S33 — photo-silver-dollar (the coined silver stayed).
   (photo-gold-silver-coins does not exist: no honest two-metal
   photograph was found on the clean routes.)
4. S36+S37 MERGE — S37 KSG 048+049+050+051 over photo-gold-vault-crop
   (NEW pool asset: the lower-shelf region crop of photo-gold-vault —
   the '500' and '100' gold-certificate packages; E11 crop precedent).
   The newspaper-reader lines and the no-villain lines both play over
   the fund itself; photo-newspaper and photo-vault-interior do not
   exist on the clean routes.
5. S42 — photo-country-bank := the Dime Savings Bank interior, Detroit
   Publishing, 1900 (sourcing-G; caption strip and damaged top cropped).
6. S47 — photo-bank-run := the c.1890 'RUN ON A BANK' line engraving
   (sourcing-G; the bank is unidentified and is not claimed to be 1893's).
7. S48 CHART B backdrop — doc-newspaper-banks (the summer's suspension
   lists in print). S49 — doc-occ-1893 (the record itself, for 'the
   record does not say that'). S36's newspaper slot is gone (amendment 4).
8. S51 — photo-frozen RESTORED as designed: cue 075's own words are
   'It froze.' — the ice photograph is bound to the narration's metaphor.
9. S60 CHART C backdrop — doc-ar1895-table (as §3 originally wrote);
   S63 — doc-book-f21 (folio 21: the pasted 'United States 4% Bonds of
   1925' notice and the account); S64 — doc-book-088 (folio 24: profit
   $1,534,516.72, 'Closed.'); S69 — doc-ar1895-text3 (p. LXX: 'the
   delivery had been completed under the contract'); S70 NC 110 —
   $107,571,230 over photo-gold-delivery (the recovered reserve shown
   as the gold itself; doc-ar1895-final does not exist — the figure's
   only printed home is Cleveland's December 1895 message, whose page
   no clean route could render).
10. S66 — photo-unemployed (the Coxey line, 1894); S67 — photo-main-street-
    bank (NEW pool asset: the region crop of photo-main-street at the
    NATIONAL BANK frontage — the workers' and borrowers' town; E11 crop
    precedent); S68 — photo-morgan-2 (as designed).
11. S75 — photo-cash-room (sourcing-F; the c.1909 Cash Room vault).

Final census after amendments: 74 content shots + EndCard (S14b added;
S25 and S36 merged away). Pooled assets: 73, each used exactly once
(the builder asserts it). Downgrade list unchanged (5 entries).

12. (Supersedes amendment 7's CHART B line and the S53/S54 lines above.)
    doc-clearing-cert and doc-clearing-cert-2 are GAPs in child B's own
    JSON record — its spoken report said OK, the JSON governs: no scan
    of an 1893 clearing-house loan certificate exists on the clean
    routes. S52 — photo-clearinghouse (as designed). S53 — NC 078, the
    WHOLE cue in one shot (split inside the shot), over
    doc-newspaper-banks (New-York Daily Tribune, Aug 5, 1893 — the page
    prints $41,490,000 of Clearing House loan certificates
    outstanding; the card counts the issued total $41,500,000 and the
    $38,300,000 peak rides as narration in the same shot). S54 is
    MERGED into S53; downgrade-list entry #4 is WITHDRAWN (its reason
    was the missing second certificate page; the merge keeps both
    figures honest on one verified page). CHART B backdrop —
    doc-occ-1893-p3 (NEW, sourcing-G: OCC 1893 printed p. 11, the
    65/86/7 division in the Comptroller's prose). S49 — doc-occ-1893
    (the synopsis: 158 suspended). S50 — doc-occ-1893-p2 (as designed).
    Census corrected: 74 content shots + EndCard (S14b added; S36 and
    S54 merged away); 73 pooled assets, each used exactly once.

## Amendment 13 — validator round 1 fixes (2026-12-04)

The first frozen-validator run on the built shotlist returned 70
findings in eight classes; each class is fixed at its mechanism:

- S36 UN-MERGED: the merged S37 statement (cues 048–051) breaks the
  40-word/220-char statement cap in every mode. S36 is restored as
  its own shot (cues 048+049) over photo-gold-vault-bags — LOC item
  2016852671, the reserve vault stacked with coin bags under the
  50/100 denomination boxes (child E's original photo-gold-vault
  sourcing; its file had been overwritten by the coordinator's
  same-name download of item 2016852684, so the coordinator
  re-downloaded the 2671 master from cdn.loc.gov and re-viewed it:
  bags, boxes and shelf match E's identity text exactly). S37 keeps
  cues 050+051 over photo-gold-vault-crop. Census: 75 content shots
  + EndCard; 74 pooled assets, each used exactly once.
- CHART C (S60) ships UNBOUND (the LAB_04 pattern): its spoken
  beats sit 3.6–8.1 s apart, so the sparse milestone binding trips
  A12's freeze-gap rule on six intervals plus a tail freeze, and
  the A1 label-correspondence rule besides. A12's own doctrine —
  bind densely or not at all — governs; §4's binding promise is
  superseded. CHART B stays bound (its beats are dense; no A12
  finding). CHART A's last points gain their valueText callouts
  ($93.0M / $100M — the first/peak/last rule).
- Pool binding grammar: every pool narration_line now carries its
  cue-id head ("E14_048–049 — <line>"). The audit splits an
  unheaded line at its first em-dash and compares only the tail;
  two E14 lines whose em-dash sits near the end ("rules — and
  time", "custom — and an improvisation") failed on a single
  shared word despite identical text.
- Face records: six assets carry only speck detections (≤2.5% of
  frame — a street speck, a print artefact, distant crowd heads)
  on material whose viewed identity holds no face subject
  (photo-main-street, photo-mint, photo-bank-of-england,
  photo-country-bank, photo-clearinghouse, photo-main-street-bank):
  the record is omitted rather than anchored to a speck. Declared
  face_none strings are removed everywhere — a declaration is not
  a record; faceless assets carry neither key (the E13 pool
  shape). Real recorded faces gain focals on their boxes
  (note-1890-1, greenback, note-1890-20, note-1890-100, teller,
  bank-run, unemployed, greenback-2, cash-room).
- NumberCard anchors re-timed from the corrected ASR: S4, S30,
  S32, S70 complete their counts at the figure's onset from an
  earlier spoken word (final_onset pattern — the holds were
  0.00–2.20 s against the 2.40 s floor); S53's figure token is a
  zero-width interpolation, so its count runs from the figure's
  onset to the end of "all;" (span 2.09 s).
- Eight tight-tail statements move to groups mode, one group per
  cue (S9, S10, S12, S20, S22, S63, S67, S74): their last word
  lands <0.55 s before the window end, where words mode cannot
  satisfy the tail rule; the group onset carries the completion
  (E13's S9/S14 pattern).
- S16's QuoteCard attribution shortened to "PRESIDENT CLEVELAND ·
  DECEMBER 1894" (the 48-char cap; the annual-message fact stays
  in the design and the quote's own record).
- CHART B's total anchor corrected to the locked cue's verbatim
  span: "158 national banks suspended" (the design's paraphrase
  added "payments", which the cue does not say there).

## Amendment 14 — validator rounds 2–3 (2026-12-04)

- CHART B's TOTAL ships unbound (its three segments stay bound):
  the total's anchor sits at 6.55 s and the first segment's at
  14.97 s — binding the total leaves a 7.07 s A12 freeze-gap
  across cue 067's liabilities clause, to which no donut element
  corresponds. (In round 1 the total's A1 paraphrase failure had
  masked this by excluding it from the bound set.) Same A12
  doctrine as amendment 13, applied element-wise.
- Face_none records take the verified dict form (checked_by /
  checked_on / identity_audit_ref, bound to the standing identity
  audit — the E13 pool form). A bare string is refused as "not a
  record"; omission fails the mandate on portrait-read assets
  (photo-subtreasury, photo-nyse, photo-note-1890-1000-rev).
  Document-class assets carry neither key.
- Two more speck adjudications join amendment 13's list:
  photo-gold-vault-bags (a "face" at the frame's top-left corner
  is box print on the denomination cartons) and
  photo-gold-delivery (seven distant figures, the largest 1.7% of
  frame width; the subjects are the wagon, horses and strongbox —
  the same adjudication E13 recorded for its own delivery
  photographs).
- photo-bank-run's focal moves onto its recorded face centre
  (0.49, 0.67): the round-1 leaves-frame fix (0.49, 0.55) fell
  outside the box the focal-face audit expands; the centre
  satisfies both audits.

Validator verdict after rounds 1–3: PASS — 76 shots, 118 cues
covered exactly once, 74 unique assets, all text within limits,
all holds satisfy D6, text fidelity 59 statements + 1 quote
checked against the locked narration, 0 adjudicated differences.

## Amendment 15 — four NumberCards ship static (2026-12-04)

The stills sweep died at S2 on the frozen layout's worst-case fit
gate (R8-F4): a NumberCard's plate is sized from the FINAL value
string, but the count sweeps every intermediate value, and for
digit-mixed figures the widest intermediate is wider than the
final string. Measured on the actual renders (Playfair 900 at
150 px, plate = final box + 48 px padding):

- S2 $62,315,400: widest intermediate "$40,065,068" 944.69 px vs
  plate 930.16 px
- S4 $41,340,181: "$32,420,400" 930.35 px vs plate 869.36 px
- S30 $155,931,002: "$108,668,909" 1012.41 px vs plate 980.87 px
- S70 $107,571,230: "$104,040,709" 1012.10 px vs plate 965.91 px

S32 ($147,000,000) and S53 ($41,500,000) pass — their final
strings are zero-heavy and already the widest in their range,
which is why the earlier episodes' counts never tripped the
gate: their figures happened to be zero-heavy too. No anchor
path from 0 avoids the wide mixes (any full sweep contains
them), and shortening the count to dodge the frame enumeration
would be gaming the gate that exists to protect the plate.

Ruling: the four cards ship as STATIC NumberCards (the value
reveals whole, timed to the narration; label and kicker
unchanged). This is a recorded downgrade under the
no-silent-downgrade rule — the trigger (a spoken figure) still
gets its NumberCard; only the count animation is lost, for a
mechanical reason measured above. The library defect itself —
plate sized to the final string while the count sweeps wider
strings — is logged in the friction log for the programme: the
root fix (size the plate to the count's widest string) belongs
to a future library version through lab screening, not to a
mid-episode edit of the pinned library.

## Amendment 16 — chart label and milestone caps (2026-12-04)

The stills sweep's second death was a layout cap the validator
does not mirror: ShareDonut labels cap at 16 chars, so CHART B's
total label "NATIONAL BANKS SUSPENDED" (24) is unrepresentable;
it ships as "BANKS SUSPENDED" (the narration and the chart's
source line carry "national"). The same audit of the layout's
TimelineChart section (the successor inherits the base limits)
found CHART C's eight milestones over the max_milestones cap of
4 and several labels over the 24-char milestone cap. CHART C now
carries four milestones — the three dated reserve levels in the
LAB_04 specimen's own $M label form ($74.1M · JAN 1894, $64.9M ·
JUL 1894, $41.3M · FEB 1895; exact figures are spoken and stand
on S4's card and the AR pages) plus SECOND ISSUE · NOV 1894 —
spaced so no two labels can touch. The CONTRACT event bar widens
to Jan–Mar 1895 (the negotiation-to-signing span) so its label
fits inside its bar at the axis's right edge. Validator PASS is
unchanged (it never checked these caps); the layout is the
render truth and both charts now satisfy it.

## Amendment 17 — S57's DocPage move (2026-12-04)

The stills sweep's third death: S57's pan-zoom is unrepresentable
on an unbanded page — the layout derives a pan-zoom's travel from
the spoken region's two halves, and with no band the two framings
land 0.17 apart against the 0.25 minimum. The layout's own
alternative is taken: S57 ships pan-v (S28's proven unbanded
configuration). The four DocPage moves are now push-in, pan-v,
pan-v, push-in — the design's no-adjacent-repeat rule still
holds; the four-distinct-moves preference yields to the
measurement, recorded here.

## Amendment 18 — preflight rounds: credits, zones, cameras, face adjudications (2026-12-04)

The still preflight (item-9 ASR binding PASS in derivative mode)
failed three times before passing every layer:

- Window-gates (D6 covers credits): five short shots could not
  hold their verbose credits for the reading time. The credits
  are trimmed to the holder attribution in the pool generator
  (photo-note-1890-1/-20 → "National Numismatic Collection";
  doc-ar1893-reserve-table → "Treasury Annual Report · 1893";
  photo-mint → "U.S. Mint · Library of Congress";
  doc-ar1895-text3 → "Treasury Report · 1895"; photo-cash-room →
  "U.S. Treasury Cash Room" — the last also for the face layer:
  its long plate's tail clipped a detector false positive on the
  coin-bag folds). Descriptive forms stay in identity_as_read.
- Face-overlap, design fixes: statement zones moved off measured
  faces (S43 teller → lower; S66 unemployed → lower; S21 mint →
  right; S1 Cleveland and S61 Morgan → right plus a recorded
  leftward camera drift, tx −10 → −8 over the standard push —
  the seed path's plates covered both portraits' eye/area
  budgets; Morgan's portrait-format backing makes focal-x inert
  in cover-fit, so the camera carries the move). S75's PhotoCard
  anchors its card to the top.
- Face adjudications (packet face-adjudications.json, 13 rows,
  bound into the preflight record by SHA): twelve depiction rows
  — the banknote engravings (Stanton, Marshall-era guilloche,
  Farragut ×2 detections, Thomas, the $20 note's Liberty and its
  guilloche), the Carlisle BEP engraving, and the bank-run
  engraving's crowd figures — each viewed in crop by the
  coordinator; photographic faces have no adjudication path and
  none was used. One false_face row (E14_08): a corroborated
  still event on a certificate package's label edge, no face in
  the viewed still crop; the gate's own re-detection over the
  preimage found none and the row stood.
- The QuoteCard's library backdrop files (quote-bg-04/05/06) are
  carried in the scenes assets dir, as in E13 — without them the
  face layer cannot certify the asset-less card (no_raw_backing).

Final preflight verdict: PASS on every layer — asr-binding,
validator, layout (1080p and 960×540), geometry, word-sync
(929 words), assembly (59 statements), window-gates (all five),
asset-mix (flat backing 36.0% ≤ the D15 cap; subject 6.7%),
stills pack, face-overlap (75 backed shots, 68 protected faces,
20 adjudicated, 444 review records, 17 glance records).

## Amendment 17 — pre-Gate-5 fix round (2026-12-04)

Driven by the five external factual sweeps and the owner's
viewing of the round-4 samples; full record in
fix-round-record.md. Five shots changed (E14_32, E14_33,
E14_35, E14_51, E14_60); no other shot's spec moved.

- S32 (E14_33) label: "OF NEW PAPER IN THREE YEARS" ->
  "OR MORE BY JULY 15, 1893". C18's figure is MORE THAN
  $147,000,000 issued by July 15, 1893; the old label dropped
  the qualifier and read as the full-period total (C17's
  $155,931,002 stands on S30). The qualifier rides the label,
  not the kicker (the layout emits no kicker element for
  NumberCards), and the label is five words because the
  final-value-hold gate prices the label's word count into
  the hold: the eight-word form failed the hold at 3.6 s
  required vs 2.75 s available.
- S34 (E14_35) chart: MAR/SEP point labels "$101.0M"/"$93.0M"
  -> "~$101M"/"~$93M" (the sources give approximations; the
  ".0" asserted a precision they do not carry; "~" is measured
  in garamond700, "≈" is not). APR "$97.0M" stands (exact
  $97,011,330). Source line -> "FORD · CLEVELAND'S MESSAGE ·
  CARLISLE'S LETTER" (C16: the AR table was never extracted;
  the old line credited it).
- S60 (E14_60) timeline: THE CONTRACT bar no longer starts
  1895-01. Amendment 16 widened the bar to Jan–Mar 1895 for
  label fit; on screen that asserted a January contract,
  against C11 (signed February 8, 1895). A Feb–Mar bar's
  label fits neither inside nor beside it (the FEB 1895
  milestone label holds the beside space), so the bar now
  runs 1895-02 -> 1895-06 — signing to the last deposit
  (June 24, 1895, C29) — and the axis extends to 1895-07 to
  hold it. Source line -> "CARLISLE'S LETTER · TREASURY
  ANNUAL REPORT 1895".
- Pool credits (the credit names the source of the shot's
  statement; identity_as_read keeps the backing page's true
  provenance): doc-occ-1893-p2 (E14_51) -> "Wicker · EH.net
  Encyclopedia" (the 503 count is Wicker's compilation, C19;
  the OCC counted 158 national banks); doc-ar1893-notes
  (E14_32) -> "President Cleveland · Message of August 8,
  1893" (the statement's $54M/$49M figures are the message's
  own, near-verbatim; the backing page is the AR 1893
  Treasurer's table, as its identity records).
- Claim ledger: rows C28–C38 added for the Gate-1-verified
  facts the sweeps found unrowed (Europe clause, June 24
  1895, the 4% rate, July 8 1895, the two withdrawals,
  "maintained since 1879", the 7 examiners, "at the market
  price", the EndCard line, the Sherman and Bryan credit
  identities).
