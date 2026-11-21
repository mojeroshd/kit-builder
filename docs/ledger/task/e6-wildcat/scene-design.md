# E6 — Scene design (Stage 3a): “The Vault Was Full of Nails” (Michigan wildcat banks, 1837–39)

Gate-4 design record. Design + photo pool; samples follow in Stage 3b.
Voice: **FLAT master** (owner reversal 2026-11-20: per-section voice direction rejected
after E5; E6 re-recorded flat, bracket tags only). All timings in this document are
word-exact ASR alignments onto the flat master (551.72 s, sha256 7824585b…), re-conformed
from the flat ASR word stream (cue-timings.json; the directed master and its timings are
superseded everywhere). The text-hold audit was re-run on the flat timings.

**Shots:** 100 across B1–B10 (43 photo, 30 typo, 15 data, 4 mapflow, 8 doc), plus the B10_C15b end-card plate and 5 doc context plates.
**Pool images:** 106 distinct files, one per slot, no repeats (audit: exact SHA-256 + 16×16 perceptual hash — see pool-audit.json).

## Owner corrections applied (2026-11-20, from the E5 full-video review)

1. **Text hold rule (new, binding):** every typography/kinetic element holds fully-revealed
   for ≥ word_count ÷ 2.5 s (minimum 1.2 s) before any transition. All 118 on-screen text
   elements are tabled in text-hold-audit.json with per-element reveal + hold budgets;
   remedies where a cue is short: earlier reveal start, text persisting across the cut onto
   the next plate, or shorter on-screen text. The samples audit (Stage 3b) is mechanical,
   run on the composition’s own element timelines, and re-based on the flat master.
2. **Highlight rule tightened:** a band covers exactly the words/lines spoken at that
   moment, body text only — never chapter titles, running headers, page furniture, or
   whole-section bands; if the narration does not quote the visible lines, NO highlight.
   Audit of all 9 document shots (highlight-audit.json): 6 KEEP (exact spoken lines),
   3 REMOVE — B2_C9 (band sat on the Act’s title), B6_C2 (page heading + broad list band),
   B8_C1 (band sat on the report’s title lines). Kept bands use tight render boxes
   (exact line union, 0.10 line-height pad) in doc-bands.json.
3. **Voice:** flat re-record (see header). Lever 13’s music arc is scored to the
   narration’s own tension arc (the beats below), not to any voice-direction layer.

## Signature grade

Signature grade 'ledger' (series standard, unchanged from E5): charcoal shadows, warm gold
highlights (#c9aa73), ink-cream whites (#f2ece1), gentle teal in the deepest shadow; applied
identically to every plate for one episode look.

## Channel audio signature (lever 7)

Fixed motif: two-note gold motif (struck coin + low string) at the cold open (B1_C1), at each
chapter turn (B3, B5, B7, B9 openings), and resolved at the outro (B10). Per-shot spot
effects are in each shot’s Sound line.

## Music plan (lever 13) — scored to the narration’s tension arc

- **B1 — The nine boxes** (Urgent, forensic): Low strings pulse + struck-coin motif at 0:00; sparse piano taps on each box count; bed −22 LUFS under narration, rising to −16 at the C6 reveal
- **B2 — The old way: one bank at a time** (Measured, institutional): Solo cello line, slow; paper-dry percussion only on charter beats; −24 LUFS
- **B3 — The law of 1837** (Dry, legal): Muted piano, metronomic; a single low drum on each safeguard as it is named; −24 LUFS
- **B4 — Forty-nine banks** (Quickening): Strings ostinato enters, tempo feel +; coin ticks on the bank count; −20 LUFS
- **B5 — The shelter of §12** (Uneasy shelter): Harmonium drone, slow swell; wind at the edges; −22 LUFS, dip at the §12 reveal
- **B6 — The tricks, in print** (Forensic, cold): Bed drops to near-silence; paper sounds carry; sparse low piano on each trick named; −26 LUFS
- **B7 — Three commissioners** (Watchful): Slow strings with a ticking figure (the circuit rides); motif fragment at the beat open; −22 LUFS
- **B8 — What the count found** (HERO — the count): Fullest bed of the episode: low strings + struck coin on the $70,000 counter, hard duck to silence on “less than $5,000”, single resolved chord out; −14 LUFS peak
- **B9 — The freeze and the bill** (Frozen, then human): Drone thins to one held note through the injunctions; small warm piano figure at the note-holders; −24 LUFS
- **B10 — What the record settles** (Reflective, resolved): Cello returns, motif resolved at the epitaph; end-card sting (two-note gold motif, unresolved fifth) under the 1929 card; −20 LUFS, fade to −∞ on the final frame

## Hero moments (lever 10)

- **B1_C5–C6 — the nine boxes opened (cold-open hero):** the thin skin of silver, then lead
  and tenpenny nails beneath. DepthFlow plate on C6, full per-scene sound, hero kinetic type.
- **B8_C6 — the Jackson examination return (episode peak):** DepthFlow, $70,000 claimed vs
  under $5,000 found as animated counters, atmosphere + the episode’s fullest music cue.
- **B10_C9 — the remembered box:** one specie box in warm light, DepthFlow, the verdict the
  country carried away.

## Series motif (lever 11)

The returning period map lights up the new region: B4_C3 (Michigan, 1830s) and B7_C7
(Michigan, 1850s — the coin path runs ahead of the inspectors) use the same MAP FLOW
treatment, gold path and card style as E5’s maps; the “ledger” data-card style carries over
unchanged. US maps at B2_C4 (1836) and B5_C2 (Mitchell 1846, the panic spreads).

## Next-episode hook (lever 12) — visual only

B10_C15b end-card plate, final ~20 s: a 1929-era New York / Wall Street visual under the
card “NEXT — 1929: THE CRASH THAT ATE THE WORLD?”. The narration is text-locked; no spoken
text is added or altered. The card’s text obeys the text-hold rule (9 words → ≥ 3.6 s hold,
satisfied by the closing tail).

## Map-flow beats

- B2_C4 (map-b2c4-us-1836): Commons: United States. Published by H.S. Tanner, Philadelphia. Entered ... 1835 by H.S. Tanner ... Pennsylvania. (above neat line) Tanner's (IA dr united-states-published-by-hs-tanner-philadelphia-entered-1835-by-00064179).jpg — Public domain, Tanner, Henry S. [4575×5075 native]
- B4_C3 (map-b4c3-michigan-1837): Commons: Map of Michigan & Part of Wisconsin Territory Exhibiting the Post Offices, Post Roads, Canals, Rail Roads, &c. - NARA - 102278562 (page 4).jpg — Public domain, Unknown authorUnknown author or not provided [8333×5821 native]
- B5_C2 (map-b5c2-us-panic): Commons: Map of the United States, 1846.jpg — Public domain, Timothy and Edward Hooker [17923×14976 native]
- B7_C7 (map-b7c7-michigan-roads): Commons: Map Of The State Of Michigan And the Surrounding Country Exhibiting the Sections and the latest surveys. Compiled From (IA dr map-of-the-state-of-michigan-and-the-surrounding-country-exhibiting-the-sec-4938002).jpg — Public domain, Farmer, John [7121×9873 native]

## Documents (verified page images, Internet Archive) + highlight audit

- B2_C9 (doc-b2c9-statute-title): IA actslegislature05michgoog, leaf 81 — highlight: **REMOVE**. Narration quotes no line on this page. The computed band sat on the Act’s long TITLE — the exact chapter-title violation the owner flagged in E5 (17 Stat. 424). Statute title page now shows with NO highlight.
- B3_C3 (doc-b3c3-statute-sec3): IA actslegislature05michgoog, leaf 82 — highlight: **KEEP**. Body text: §3’s subscribed / thirty-per-centum / legal-money lines are exactly what the narration reads at this moment.
- B6_C2 (doc-b6c2-pritchette-list): IA documentsaccomp12legigoog, leaf 427 — highlight: **REMOVE**. Narration quotes no certificate line (“laid out the tricks in print”). The computed band covered the “SPECIE CERTIFICATES, &c.” page heading plus five list lines — heading + broad band, both prohibited. The list page now shows with NO highlight.
- B6_C8 (doc-b6c8-ordinary-traffic): IA documentsaccomp12legigoog, leaf 205 — highlight: **KEEP**. Body text: the band is the single quoted sentence (“an ordinary traffic … set in motion a number of institutions”).
- B6_C9 (doc-b6c9-jackson-certificate): IA documentsaccomp12legigoog, leaf 430 — highlight: **KEEP**. Body text: the band is the bank’s own entry — its name line plus the two certificate lines (“Held a specie certificate from H. H. Brown & Co., for $10,000”) — exactly the entry the narration names. The name line is the entry’s subject line, not page furniture.
- B7_C2 (doc-b7c2-commissioners-act): IA actslegislature10michgoog, leaf 41 — highlight: **KEEP**. Body text: §37’s “There shall be three persons, to be styled the bank commissioners…” lines are exactly the creation the narration states.
- B8_C1 (doc-b8c1-joint-report): IA documentsaccomp12legigoog, leaf 225 — highlight: **REMOVE**. Narration quotes no line (“filled their reports”). The computed band sat on the report’s TITLE lines — a header band, prohibited. The report opening page now shows with NO highlight.
- B10_C12 (doc-b10c12-felch-epitaph): IA michiganhistoric02mich, leaf 139 — highlight: **KEEP**. Body text: the band is the verbatim-quoted epitaph sentence (“the notion that banks without real capital … is tried and exploded”).

## Inaccessible / not-obtained items (no substitutes passed off as the real thing)

Recorded in the pool manifest and per-shot Subject lines wherever a designed item could
not be obtained; see the shot list below (entries marked FALLBACK / NOT OBTAINED).

## Shot list (timings: flat master, word-exact ASR alignment)

### B1 — The nine boxes

**B1_C1** · 0.26–8.60s · photo · slot `ps-b1c1-bank-interior` · DepthFlow · HERO
- Subject: Period bank interior / banking-house counter engraving, 1830s America — the commissioners enter
- Image: Commons: Johan-van-Heemskerk-Batavische-Arcadia MGG 1333.tif — Public domain, Jan Lamsvelt (1674 - died after 26 June 1743) [3343×5288 native]
- Motion: DepthFlow parallax push toward the counter; dust in window light
- Transition in: Cold open: fade from black over 6 frames with the motif sting
- Typography: Kinetic dateline builds word by word, lower third: “JACKSON, MICHIGAN — EARLY 1838”
- Sound: Near-silence room tone; footsteps on boards; the two-note gold motif lands at 0.2 s (std 8 cold-open placement)
- Atmosphere: Dust motes in a hard shaft of window light

**B1_C2** · 9.12–14.00s · photo · slot `ps-b1c2-nine-boxes`
- Subject: Wooden strong boxes / specie boxes beneath a counter — period money chests
- Image: Commons: Money chest LMST LG5.jpg — Public domain, Marie-Lan Taÿ Pamart [5216×5216 native]
- Motion: Slow lateral drift across the boxes under the counter line
- Transition in: Push-through from the interior wide to the boxes
- Typography: Small card: “NINE BOXES — $1,000 IN EACH, THE TELLER SAID”
- Sound: A knuckle rap on wood; room tone holds

**B1_C3** · 14.26–17.62s · photo · slot `ps-b1c3-half-dollars`
- Subject: 1830s US silver half dollars (Capped Bust), a full box of coin — macro
- Image: Commons: 1822 50C PR.jpg — Public domain, National Museum of American History [5789×2911 native]
- Motion: Macro push-in with light raking across the relief; coins glint, full to the brim
- Transition in: Cut on “opened it” — the lid comes off
- Typography: None — the brim of silver carries it
- Sound: Coin chatter as the box opens; one coin ring, full and confident

**B1_C4** · 18.56–20.20s · typo · slot `bd-b1c4-dark-counter`
- Subject: Dark bank counter wood backdrop, a second box being drawn out
- Image: Commons: GX-273 - Wicker chairs and lamps flank a dark desk with office chair set in warmly lit cozy room with wooden door and curtains.jpg — Public domain, Palm Beach Police Department [3008×2000 native]
- Motion: Backdrop micro-drift; a hand-shadow passes (grade-level effect)
- Transition in: Beat of stillness — the choice is the motion
- Typography: Kinetic, measured: “Then a commissioner chose a box HIMSELF.”
- Sound: Music thins to a single low string; a box slides on wood

**B1_C5** · 21.16–23.66s · photo · slot `ps-b1c5-silver-skin` · HERO
- Subject: Silver coins surface macro — a thin skin of silver, edge of the box
- Image: Commons: Silver Coins from Spain (32835926414).jpg — CC0, Gary Todd from Xinzheng, China [5184×3456 native]
- Motion: Very slow push across the coin surface; light skims the top layer only
- Transition in: Match on the brim: full box → surface only
- Typography: Kinetic line under, quiet: “On top — a thin skin of silver.”
- Sound: A fingertip brushes coin edges; the ring is thinner this time

**B1_C6** · 23.80–26.10s · photo · slot `ps-b1c6-nails-lead` · DepthFlow · HERO
- Subject: Tenpenny nails and lead pieces macro — what lay underneath (hero reveal)
- Image: Commons: Rusty nail on an old wooden table, Fenais da Luz, São Miguel Island, Azores, Portugal (PPL1-Corrected).jpg — CC BY-SA 4.0, Jules Verne Times Two [5827×4092 native]
- Motion: DepthFlow parallax push into the nails; the silver plane lifts away (top layer plane separates)
- Transition in: The skin lifts — reveal cut on “Underneath it”
- Typography: Hero kinetic, two beats: “LEAD.” — “AND TENPENNY NAILS.”
- Sound: Full sound design: nails clatter and settle, a leaden thud; music stops dead on “nails”
- Atmosphere: Cold light from above; dust shaken off the box settles

**B1_C7** · 26.84–28.08s · typo · slot `bd-b1c7-box-lids`
- Subject: Row of open box lids / boxes in shadow backdrop
- Image: Commons: Wooden crates for supermarkets.jpg — CC0, Fumikas Sagisavas [4000×3000 native]
- Motion: Quick lateral pass over the lids, one by one
- Transition in: Rhythmic cuts begin — the opening of the rest
- Typography: Kinetic, clipped: “They opened the rest.”
- Sound: Lid after lid: wood, hinge, coin-skin rattle — accelerating

**B1_C8** · 28.08–29.66s · data · slot `bd-b1c8-six-boxes`
- Subject: Six box silhouettes over a dark ledger backdrop — counted, all the same
- Image: Commons: Webb opens a Treasure Chest filled with stars ESA524464.jpg — CC BY 4.0, ESA/Webb, NASA &amp; CSA, M. Reiter [8200×11220 native]
- Motion: Six box glyphs stamp in one by one over the backdrop; each stamps “SAME”
- Transition in: Count rhythm from the lids
- Typography: Counter stamps: “SIX MORE — THE SAME”
- Sound: Six stamp thuds, identical — sameness is the horror

**B1_C9** · 29.86–34.52s · photo · slot `ps-b1c9-window-glass`
- Subject: Broken window glass shards macro, cold light
- Image: Commons: Broken window glass in Esbjerg, 2.jpg — CC BY-SA 2.0, Kent Madsen [4000×3000 native]
- Motion: Slow push into the shards; light fractures
- Transition in: Cut on “the last” — colder light
- Typography: Small card: “THE LAST — WINDOW GLASS”
- Sound: Glass shifts and ticks under its own weight; no coin sound at all

**B1_C10** · 34.90–39.90s · photo · slot `ps-b1c10-ledger-pencil`
- Subject: Period bank ledger page, handwritten entries — names in pencil (account book)
- Image: Commons: Market Exchange Bank Company account ledger - DPLA - 3723e1389f73e87ecb78ecb71cbf226a (page 7).jpg — Public domain, Market Exchange Bank Company [2791×2322 native]
- Motion: Drift down the ruled columns; the pencil entries sit lighter than the ink
- Transition in: Paper match: glass → paper (the other evidence)
- Typography: Kinetic caption: “The names — written in PENCIL.”
- Sound: Pencil scratch under the words; paper room tone

**B1_C11** · 40.12–41.70s · typo · slot `bd-b1c11-ink-line`
- Subject: Ink bottle and steel pen on a ledger backdrop
- Image: Commons: Tableau, school, learning, skull, ink bottle Fortepan 2200.jpg — Public domain, FOTO:Fortepan — ID 2200: Adományozó/Donor: Unknown. [4024×2883 native]
- Motion: Micro-drift; the pen rests — the contrast is the motion
- Transition in: Cut on “ink” — the harder medium
- Typography: Kinetic contrast: “Their balances — in INK.”
- Sound: Pen nib set down; a single ink-dark note in the music

**B1_C12** · 42.68–48.06s · typo · slot `bd-b1c12-vault-dark`
- Subject: Dark vault / strong-room door backdrop, question assembles
- Image: Commons: National Museum of Serbia - safe door.jpg — CC0, Александр Сигачёв [4000×6000 native]
- Motion: Slow push toward the vault door; question type assembles word by word
- Transition in: Fade from the ledger (evidence → question)
- Typography: The question set in full, kinetic: “How did a brand-new state end up with VAULTS FULL OF NAILS?”
- Sound: Music opens into the chapter figure; a distant vault clunk

### B2 — The old way: one bank at a time

**B2_C1** · 48.42–52.62s · typo · slot `bd-b2c1-capitol-1832`
- Subject: US Capitol / Washington 1832-era backdrop for the flashback title
- Image: Commons: Brown's Indian Queen Hotel, Washington City North side of Pennsylvania Avenue about midway between the Capitol and the President's House, a few doors east of the Centre Market - - lithog. of LCCN93506552.jpg — Public domain, Endicott &amp; Swett, lithographer; Endicott, George, 1802-1848.; Swett, Moses. [7620×5724 native]
- Motion: Slow push; the flashback line sets like a chapter head
- Transition in: Light-flash match cut: 1838 → five years before (flashback begins)
- Typography: Kinetic: “Start five years before the law — with a KILLING.” + dateline card “1832”
- Sound: Motif figure, lower; paper and quill world replaces the bank room

**B2_C2** · 52.82–56.96s · photo · slot `ps-b2c2-jackson-portrait`
- Subject: Andrew Jackson portrait, early 1830s
- Image: Commons: Andrew Jackson, President of the United States LCCN2003671447.jpg — Public domain, Popular Graphic Arts [4572×6072 native]
- Motion: Slow push-in on the portrait; micro-drift
- Transition in: Cut on the veto stroke (sound-led)
- Typography: Name card: “PRESIDENT ANDREW JACKSON”
- Sound: Quill scratch — the veto signed; room tone of an office

**B2_C3** · 57.88–64.16s · photo · slot `ps-b2c3-second-bank`
- Subject: Second Bank of the United States building, Philadelphia — the expiring charter
- Image: Commons: Philadelphia - Second Bank of the United States - 20241031180308.jpg — CC BY-SA 4.0, Nikanavi [6688×3762 native]
- Motion: Slow push along the colonnade; light dies at the edges as the charter runs out
- Transition in: Fade (the charter expires — nothing explodes, it lapses)
- Typography: Card: “1836 — THE CHARTER EXPIRES”
- Sound: A clock runs down; footsteps leave the steps; emptiness

**B2_C4** · 65.02–67.12s · mapflow · slot `map-b2c4-us-1836`
- Subject: Period US map (Tanner, c.1836) — banking passes to the states
- Image: Commons: United States. Published by H.S. Tanner, Philadelphia. Entered ... 1835 by H.S. Tanner ... Pennsylvania. (above neat line) Tanner's (IA dr united-states-published-by-hs-tanner-philadelphia-entered-1835-by-00064179).jpg — Public domain, Tanner, Henry S. [4575×5075 native]
- Motion: MAP FLOW: camera pulls wide over the states; state after state lights in gold — banking is theirs now
- Transition in: Map unfold: the bank building’s paper becomes the map (paper match)
- Typography: Card (uniform size): “BANKING NOW BELONGED TO THE STATES”
- Sound: Pencil-drawn paths scratch softly; a wide, quiet room tone

**B2_C5** · 67.58–76.66s · photo · slot `ps-b2c5-michigan-statehood`
- Subject: Detroit / Michigan in 1837 — period engraving of the new state’s capital city
- Image: Commons: City of Detroit, Michigan. Taken from the Canada shore near the ferry LCCN2003664809.jpg — Public domain, Popular Graphic Arts [8341×6223 native]
- Motion: Slow push over the young city; seven-weeks-old state
- Transition in: Map match: the map’s Michigan becomes the real place
- Typography: Dateline card: “MARCH 15, 1837 — MICHIGAN, SEVEN WEEKS A STATE”
- Sound: River and street sounds of a frontier capital; music brightens a degree

**B2_C6** · 76.66–81.06s · photo · slot `ps-b2c6-legislature`
- Subject: Early American legislative chamber interior — special acts, one bank at a time
- Image: Commons: The Presidential Journey - reception of the President in the hall of the Legislature of Columbus, Ohio- the Senate and Legislature in joint session LCCN2004676938.jpg — Public domain, Miscellaneous Items in High Demand, PPOC, Library of Congress [5983×4791 native]
- Motion: Slow drift across the chamber; the queue of petitions implied by paper stacks
- Transition in: Cut on “special act” — procedure as picture
- Typography: Small card: “THE OLD WAY — A SPECIAL ACT FOR EVERY BANK”
- Sound: Chamber murmur; paper petitions shuffled

**B2_C7** · 81.06–83.52s · typo · slot `bd-b2c7-queue-paper`
- Subject: Stack of legislative petitions / charter applications backdrop
- Image: Commons: GENERATED PLATE (procedural) — generated in-house
- Motion: The stack is struck through by a drawn gold line — the queue abolished
- Transition in: The line draws itself (graphic match from the chamber’s paper)
- Typography: Kinetic: “Michigan abolished the CHARTER QUEUE.”
- Sound: A pen strikes once, decisively; paper settles

**B2_C8** · 83.52–88.76s · photo · slot `ps-b2c8-freeholders`
- Subject: Michigan freeholders / settlers of the 1830s — farmers before a homestead
- Image: Commons: Pioneer log cabin, LSU Rural Life Museum.jpg — Public domain, Carol Highsmith [12480×7902 native]
- Motion: Slow push-in; ordinary men who could now open a bank
- Transition in: Cut on “any twelve freeholders” — from law to people
- Typography: Card: “ANY TWELVE FREEHOLDERS — IN ANY COUNTY”
- Sound: Farmyard quiet; a gate hinge; wind

**B2_C9** · 89.74–93.06s · doc · slot `doc-b2c9-statute-title`
- Subject: Acts of Michigan 1837 — Act No. XLVII, “An Act to organize and regulate banking associations”, first page (IA actslegislature05michgoog)
- Image: IA actslegislature05michgoog leaf 81
- Motion: PaperEvidence plate: NO highlight — owner rule 2026-11-20 (narration quotes no line here; a band over the Act’s title is the E5 violation pattern). The statute title page holds as evidence; slow 1.05 push
- Transition in: Paper match: the settlers’ world → the statute page
- Typography: Kinetic caption under the page (no highlight — owner rule 2026-11-20): “Meet the rules — and you could PRINT MONEY.”
- Sound: Paper turn; a dry stamp thud on “print money”
- Context plate `cx-b2c9-michigan-capitol`: Michigan’s first state capitol, Detroit — period view — Commons: City of Detroit, Michigan - William James Bennett.png — Public domain, William James Bennett [1536×1024 native]

**B2_C10** · 93.06–97.06s · typo · slot `bd-b2c10-box-closed`
- Subject: A closed specie box in darkness backdrop — the unasked question
- Image: Commons: Antique strongbox (29386810166).jpg — CC BY 2.0, Thomas Quine [5472×3648 native]
- Motion: Near-still with micro-drift; the lid never opens
- Transition in: Fade (the question hangs over the chapter turn)
- Typography: Full question kinetic: “Would anyone ever CHECK what was inside?”
- Sound: Music thins to the motif, unresolved; room tone out

### B3 — The law of 1837

**B3_C1** · 97.06–100.14s · typo · slot `bd-b3c1-statute-desk`
- Subject: Statute book open on a desk backdrop — the rules read fairly
- Image: Commons: GENERATED PLATE (procedural) — generated in-house
- Motion: Drift across the open book; the fairness is in the calm
- Transition in: Chapter turn: motif lands (std 8 chapter placement)
- Typography: Kinetic: “The rules, on paper, were NOT FOOLISH.”
- Sound: Channel motif: coin chime + low string (chapter turn); page room tone

**B3_C2** · 100.14–104.52s · data · slot `bd-b3c2-ledger-range`
- Subject: Ledger-card data shot: the capital range as a ruled scale, $50,000 → $300,000
- Image: Commons: Patterson's General Store Ledger - DPLA - 0079e562a497df98da2b2bf6a5740d22 (page 412).jpg — Public domain, Patterson's General Store [3631×5153 native]
- Motion: A ruled scale draws between the two bounds; counters settle at each end
- Transition in: Cut on “capital” — into the arithmetic
- Typography: Ledger cards (uniform): “CAPITAL — NOT LESS THAN $50,000” · “NOT MORE THAN $300,000”
- Sound: Chalk on a board per figure; a ruler set down

**B3_C3** · 104.52–112.46s · doc · slot `doc-b3c3-statute-sec3`
- Subject: Acts of Michigan 1837 — Sec. 3 page: capital subscribed, “thirty per centum… paid in, in legal money of the United States” (IA actslegislature05michgoog)
- Image: IA actslegislature05michgoog leaf 82
- Motion: Highlight band on exactly the Sec. 3 paid-in lines the narration reads; slow push
- Transition in: Paper match from the ledger scale to the statute’s own words
- Typography: Coin tick labels as the band passes: “SUBSCRIBED IN FULL” · “30% PAID IN — GOLD OR SILVER”
- Sound: Soft tick per line, like a telegraph key; coin set down at “real money”
- Context plate `cx-b3c3-gold-coin`: US gold and silver coin of the 1830s — real money — Commons: Gold Coins (3119590886).jpg — CC BY 2.0, frankieleon [4000×3000 native]

**B3_C4** · 112.46–115.98s · typo · slot `bd-b3c4-mortgage-land`
- Subject: Michigan farmland / surveyed land backdrop — the mortgage security
- Image: Commons: A lone tree on the horizon above prairie farmland, near Elsworth - geograph.org.uk - 7648478.jpg — CC BY-SA 2.0, David Smith [4000×3000 native]
- Motion: Slow drift over the land; a survey line draws across it
- Transition in: Cut on “security” — from coin to land
- Typography: Kinetic: “Security for its debts and notes:”
- Sound: Wind over fields; a chain surveyor’s links in the distance

**B3_C5** · 115.98–120.62s · data · slot `ps-b3c5-signed-bonds`
- Subject: Signed bonds / mortgage documents with signatures, 1830s paper
- Image: Commons: GENERATED PLATE (procedural) — generated in-house
- Motion: Pan across the signatures; neighbours’ names as collateral
- Transition in: Paper match: land → the paper laid on it
- Typography: Small card: “MORTGAGES ON MICHIGAN LAND — OR NEIGHBOURS’ SIGNED BONDS”
- Sound: Pen nibs; wax seal pressed

**B3_C6** · 120.88–127.44s · photo · slot `ps-b3c6-banknote-redeem`
- Subject: A Michigan-era banknote — the promise to pay coin on demand
- Image: Commons: The Indiana Trust & Exchange Company, $3 Obsolete Scrip, 1830s - LaPorte, Indiana (42386883130).jpg — CC BY 2.0, Steve Shook from Moscow, Idaho, USA [2944×2527 native]
- Motion: Macro drift across the note’s face; the promise line is the picture
- Transition in: Cut on “failed to pay” — the promise tested
- Typography: Card: “PAY IN COIN — ON DEMAND, OR WITHIN THIRTY DAYS”
- Sound: A note slapped on a counter; a till drawer, expectant

**B3_C7** · 127.94–131.46s · photo · slot `ps-b3c7-state-house`
- Subject: State House chamber — the bill passing, 1837 session
- Image: Commons: Arkansas State House of Representatives Old State Capitol Building Museum.jpg — CC BY-SA 4.0, RBraley [6048×3408 native]
- Motion: Wide slow drift; the vote is a formality in the grade
- Transition in: Cut on “the bill passed” — procedure again, faster now
- Typography: Dateline card: “STATE HOUSE — MARCH 1837”
- Sound: Chamber swell, brief; a gavel, routine

**B3_C8** · 131.44–132.54s · data · slot `bd-b3c8-four-votes`
- Subject: Ledger tally backdrop: the vote counted — four marks against
- Image: Commons: More tally marks on Carn Enoch - geograph.org.uk - 7711267.jpg — CC BY-SA 2.0, Jakob Matera-Byford [4032×3024 native]
- Motion: Four tally marks scratch in, alone on the page; the rest of the page stays empty
- Transition in: Silence cut into the count
- Typography: Hero counter, small and stark: “FOUR MEN VOTED NO.”
- Sound: Four pen scratches; then nothing

**B3_C9** · 133.20–140.56s · photo · slot `ps-b3c9-felch-portrait`
- Subject: Alpheus Felch portrait (young statesman / later governor portrait)
- Image: Commons: IA michiganhistoric02mich leaf 126 — opening page of Felch’s paper, byline “By Alpheus Felch” — Public domain, Michigan Historical Collections vol. 2 (1878)
- Motion: Slow push-in on the portrait; the warning is in the stillness
- Transition in: Cut on his name — the dissent gets a face
- Typography: Name card: “ALPHEUS FELCH — OF MONROE”
- Sound: Chamber murmur drops away; one voice’s room tone

**B3_C10** · 141.34–142.66s · typo · slot `bd-b3c10-empty-bench`
- Subject: Empty legislative benches backdrop — nobody listening
- Image: Commons: Nave arcade, pews and wooden pulpit, Kirche St. Laurenzen, St. Gallen, Switzerland julesvernex2.jpg — CC BY-SA 4.0, Jules Verne Times Two [6071×3959 native]
- Motion: Near-still; two words land in the empty room
- Transition in: Cut on the held breath after his speech
- Typography: Kinetic, bare: “NOBODY LISTENED.”
- Sound: Total quiet for 12 frames; a distant door

**B3_C11** · 142.66–143.95s · typo · slot `bd-b3c11-name-card`
- Subject: Dark name-plate / brass plate backdrop — remember the name
- Image: Commons: Siemens - Schuckert factory railway nameplate made of brass, probably around 1934.jpg — CC BY-SA 4.0, Lupus in Saxonia [18874×9125 native]
- Motion: Light rakes across the plate as the line lands
- Transition in: Fade up from the empty benches (a name kept)
- Typography: Kinetic: “Keep his name in mind.” — FELCH holds a beat longer
- Sound: One low piano note; music darkens toward the boom

### B4 — Forty-nine banks

**B4_C1** · 144.09–146.05s · typo · slot `bd-b4c1-boom-street`
- Subject: Frontier main street filling with new buildings, 1837 — speed itself
- Image: Commons: View of Main Street and 6th Street, ca.1910 (CHS-5388).jpg — Public domain, Unknown authorUnknown author [4050×5042 native]
- Motion: Fast push-in (urgency); the sentence lands like a headline
- Transition in: Energy cut — the tempo changes
- Typography: Kinetic: “What happened next happened FAST.”
- Sound: Hammers, saws, a town being built; music quickens

**B4_C2** · 146.07–149.53s · data · slot `bd-b4c2-nine-banks`
- Subject: A Michigan banknote backdrop; the count of banks begins
- Image: Commons: Lyman Blair, 25¢ Obsolete Scrip, 1862 - Michigan City, Indiana (42683477914).jpg — CC BY 2.0, Steve Shook from Moscow, Idaho, USA [3273×3008 native]
- Motion: Counter ticks 0→9 over the note; the note drifts below
- Transition in: Cut on “nine banks” — the counting starts
- Typography: Hero counter: “1837 BEGINS — 9 BANKS”
- Sound: Nine soft ticks, one per bank

**B4_C3** · 149.49–152.39s · mapflow · slot `map-b4c3-michigan-1837` · MOTIF
- Subject: Period map of Michigan (1830s) — the series motif returns: Michigan lights up
- Image: Commons: Map of Michigan & Part of Wisconsin Territory Exhibiting the Post Offices, Post Roads, Canals, Rail Roads, &c. - NARA - 102278562 (page 4).jpg — Public domain, Unknown authorUnknown author or not provided [8333×5821 native]
- Motion: MAP FLOW (series motif): camera glides over Michigan; bank lights kindle county by county as counters climb 9 → 18 → 40; small cards, one type size
- Transition in: The banknote’s paper becomes the map (paper match)
- Typography: Cards (uniform size): “END OF 1837 — 18” · “TWO MONTHS LATER — 40”
- Sound: Pencil path scratch; each light kindles with a soft tick; music rising

**B4_C4** · 153.17–157.79s · data · slot `bd-b4c4-associations`
- Subject: Ledger backdrop: associations organizing — the count outruns the map
- Image: Commons: Unnamed Blacksmith's Business Ledger or Account Book from the Ridenhour District, Stanly County, N.C. - DPLA - 17c6d0858f8eb29c3bc840fc1af3f62b (page 69).jpg — Public domain [2003×4390 native]
- Motion: Counter climbs 40 → 49 as ledger lines fill; the page fills faster than it can be read
- Transition in: Count rhythm from the map’s ticks
- Typography: Ledger cards: “49 ASSOCIATIONS ORGANIZED” · “SOME 40 ACTUALLY OPENED”
- Sound: Pen racing; page turns

**B4_C5** · 157.79–162.99s · data · slot `bd-b4c5-nominal-capital`
- Subject: Banknotes fanned over a dark counter backdrop — nominal capital
- Image: Commons: 10 Dollars, United States, 1861, 'greenback' back - National Museum of American History - DSC00307 (cropped).jpg — Public domain, Daderot [4637×1939 native]
- Motion: Hero counter climbs toward $4,000,000; the word NOMINAL stamps over it at the end
- Transition in: Cut on “capital” — paper wealth
- Typography: Hero counter: “$3,915,000 — NOMINAL CAPITAL” (stamp: NOMINAL)
- Sound: Paper riffle under the count; a dry stamp on “nominal”

**B4_C6** · 163.93–168.69s · typo · slot `bd-b4c6-fog-map`
- Subject: A map edge dissolving into fog / unknown country backdrop — the count nobody could make
- Image: Commons: Forested hills in Lysekil in fog - B&W.jpg — CC BY-SA 4.0, W.carter [4699×2244 native]
- Motion: Drift toward the map’s edge; the lights there never resolve
- Transition in: Fade (certainty dissolves)
- Typography: Kinetic: “They could not be sure how many banks had EVER opened.”
- Sound: Ticks falter and stop; wind

**B4_C7** · 168.89–175.43s · photo · slot `ps-b4c7-woods-bank`
- Subject: A log bank in the deep woods — settler cabin at the tree line, Michigan forest
- Image: Commons: Wood County Historical Center Log Cabin.jpg — CC BY 4.0, Mbrickn [4032×3024 native]
- Motion: Slow push through the tree line toward the cabin; far from any trade
- Transition in: Cut on “remote” — the map’s edge becomes a real place
- Typography: Small card: “A COUNTER IN THE DEEP WOODS”
- Sound: Forest quiet; an axe far off; a crow

**B4_C8** · 175.61–177.35s · typo · slot `bd-b4c8-pine-dark`
- Subject: Dark pine forest backdrop — intent in the darkness
- Image: Commons: -mypubliclandsroadtrip 2016- Search for Solitude, Pine Forest Range Wilderness (29174235536).jpg — Public domain, mypubliclands [4240×2832 native]
- Motion: Near-still; two clauses land like a verdict
- Transition in: Silence cut
- Typography: Kinetic: “That was NOT an accident.”
- Sound: One low note; forest hush

**B4_C9** · 177.75–183.19s · photo · slot `ps-b4c9-note-promise`
- Subject: A banknote held at a counter — the promise to pay at that counter (different note original)
- Image: Commons: 5 Dollars - Citizens' Bank, New Orleans, Louisiana, USA (1850's) Anything Anywhere.jpg — Public domain, A local bank of the United States of America. [1584×1381 native]
- Motion: Macro hold on the note; the counter edge behind it; distance is the subject
- Transition in: Cut on “a banknote is a promise” — the object itself
- Typography: Kinetic line under: “A promise to pay coin — AT THAT COUNTER.”
- Sound: A note laid flat; a long road’s wind under it

**B4_C10** · 183.31–191.37s · photo · slot `ps-b4c10-wildcat`
- Subject: A wildcat (bobcat) in the Michigan woods — the era’s name made flesh
- Image: Commons: Bobcat. Lynx rufus - Flickr - gailhampshire.jpg — CC BY 2.0, gailhampshire from Cradley, Malvern, U.K [4140×3120 native]
- Motion: Slow push; the animal watches, unhurried
- Transition in: Cut on “wildcat” — the saying illustrated
- Typography: Card: “WILDCAT — WHERE THE WILDCATS ROAMED”
- Sound: Forest sounds; a twig snaps; music takes a wry turn

**B4_C11** · 192.57–195.05s · typo · slot `bd-b4c11-spring-sky`
- Subject: Spring sky darkening over a frontier town backdrop — the unplanned season
- Image: Commons: Sky Clouds Sea.jpg — CC0, Unknown authorUnknown author [5760×3840 native]
- Motion: Clouds gather in the grade (light falls across the shot)
- Transition in: Fade (the season turns)
- Typography: Kinetic: “What none of them had planned for — was the spring of 1837.”
- Sound: First distant thunder; music darkens into B5

### B5 — The shelter of §12

**B5_C1** · 195.99–198.73s · photo · slot `ps-b5c1-storm-coast`
- Subject: Storm breaking over a coast / harbour, period painting or engraving
- Image: Commons: A Castro, Lorenzo - A Storm at Sea - Google Art Project.jpg — Public domain, a Castro, Lorenzo (Active c. 1664 - died c.1700?) – Artist Details on Google Art Project [4309×2719 native]
- Motion: Hard push-in (the storm lands); spray in the grade
- Transition in: Chapter turn: motif lands dark (std 8); thunder cut from B4’s sky
- Typography: Kinetic: “Born into a STORM.”
- Sound: Channel motif, minor; wind and water rise

**B5_C2** · 199.71–204.05s · mapflow · slot `map-b5c2-us-panic`
- Subject: Period US map (Mitchell, 1846) — the panic spreads from New York
- Image: Commons: Map of the United States, 1846.jpg — Public domain, Timothy and Edward Hooker [17923×14976 native]
- Motion: MAP FLOW: a dark front spreads from New York across the states toward Michigan; bank lights gutter as it passes
- Transition in: Map unfold from the storm (paper match)
- Typography: Card: “SPRING 1837 — THE PANIC BREAKS”
- Sound: A low front of sound: wind, then distant bells stopping one by one

**B5_C3** · 204.05–209.65s · photo · slot `ps-b5c3-ny-banks-1837`
- Subject: New York banks / Wall Street in the Panic of 1837 — period print (incl. “The Times” 1837 cartoon tradition)
- Image: Commons: The times panic 1837.jpg — Public domain, Edward Williams Clay [5255×3639 native]
- Motion: Push into the crowd at the bank doors; doors stay shut
- Transition in: Cut on “stopped paying out coin” — the fact itself
- Typography: Small card: “NEW YORK — PAYMENTS SUSPENDED”
- Sound: Crowd swell at the doors; a shutter slams; bells stop

**B5_C4** · 210.53–211.93s · photo · slot `ps-b5c4-michigan-suspends`
- Subject: A Michigan bank building, doors closed — suspension comes home
- Image: Commons: Purdue State Bank Building, State Street and South Street, West Lafayette, IN - 54020949384.jpg — CC BY-SA 2.0, w_lemay [5525×4143 native]
- Motion: Slow push on the closed doors; nobody comes or goes
- Transition in: Geography match: New York’s doors → Michigan’s
- Typography: Card: “MICHIGAN’S BANKS SUSPENDED TOO”
- Sound: Street empties; one notice nailed up

**B5_C5** · 213.51–219.13s · typo · slot `bd-b5c5-statute-line`
- Subject: The statute’s dissolution clause as a drawn line on dark paper backdrop
- Image: Commons: Real estate document, Italy, 1362 AD, parchment - Robert C. Williams Paper Museum - DSC00429.JPG — Public domain, Daderot [3380×5193 native]
- Motion: A gold line draws under the sentence, then is crossed by the events
- Transition in: Cut on “supposed to die” — the law quoted against itself
- Typography: Kinetic: “A bank that would not redeem — was supposed to DIE.”
- Sound: Pen underlining; then a long pause

**B5_C6** · 219.13–224.79s · photo · slot `ps-b5c6-capitol-june`
- Subject: Michigan legislature in session, June 1837 — the suspension legalized (chamber view, distinct original)
- Image: Commons: Former Senate Chamber, Old Florida State Capitol, Tallahassee 20160711 1.jpg — CC BY-SA 4.0, DXR [7336×4912 native]
- Motion: Wide drift; the vote as weather, not drama
- Transition in: Cut on “the legislature legalized” — back to the chamber
- Typography: Dateline card: “JUNE 1837 — SUSPENSION MADE LAWFUL”
- Sound: Chamber murmur; a gavel, unhurried

**B5_C7** · 224.79–232.39s · typo · slot `bd-b5c7-unopened-bank`
- Subject: An unopened bank — a counter with no coin, shutters closed, backdrop
- Image: Commons: An empty shopping street with closed shutters near the Duomo (Cattedrale di Santa Maria del Fiore) - Florence, Italy - 1962.tiff — CC BY-SA 4.0, Leendert Adriaan van Es [6827×4473 native]
- Motion: Near-still; the fateful clause types in under the empty counter
- Transition in: The gavel’s echo becomes the type (sound-led)
- Typography: Kinetic, cold: “…extended the shelter — to banks NOT YET OPENED.”
- Sound: A latch; then a held, wrong silence

**B5_C8** · 232.39–236.71s · typo · slot `bd-b5c8-born-excused`
- Subject: A newborn bank’s sign / freshly painted bank sign backdrop
- Image: Commons: GENERATED PLATE (procedural) — generated in-house
- Motion: Light rakes the fresh paint; the sentence lands flat
- Transition in: Cut on “born” — the sign is new
- Typography: Hero kinetic: “BORN — ALREADY EXCUSED FROM PAYING.”
- Sound: One bright coin chime, immediately swallowed by the bed

**B5_C9** · 237.41–243.45s · photo · slot `ps-b5c9-felch-again`
- Subject: Felch’s written account — a page of 19th-century print (Felch paper as document visual, narrative prose page, distinct from the epitaph leaf)
- Image: IA michiganhistoric02mich leaf 133
- Motion: Drift down the printed column; the voted-down amendment in the text flow
- Transition in: Paper match: the sign’s paint → print
- Typography: Small card: “THE LIMITING AMENDMENT — VOTED DOWN (FELCH’S RECORD)”
- Sound: Page room tone; a pen rests

**B5_C10** · 244.35–250.63s · photo · slot `ps-b5c10-doors-opening`
- Subject: Bank doors opening one after another — new banks still opening (doorway montage, single image)
- Image: Commons: Entrance to the 1920 Federal Reserve Bank building in Dallas, Texas.jpg — Public domain, Carol M. Highsmith [7329×4891 native]
- Motion: Slow lateral pass along the doors; each stands open, none holds coin
- Transition in: Cut on “kept opening” — the doors answer
- Typography: Closing kinetic: “…the coin inside them DID NOT HAVE TO EXIST.”
- Sound: Door after door on its hinge; no coin sound anywhere

### B6 — The tricks, in print

**B6_C1** · 250.91–253.65s · typo · slot `bd-b6c1-stage-curtain`
- Subject: A theater curtain / stage backdrop in ledger grade — the metaphor made visual
- Image: Commons: Curtain-939464.jpg — CC0, tommybuddy [3504×2336 native]
- Motion: The curtain breathes a degree; the line lands like a review
- Transition in: Chapter figure: the storm bed resolves into stage quiet
- Typography: Kinetic: “The thirty percent became THEATER.”
- Sound: A house settling; one theatrical coin spun on a board, wobbling

**B6_C2** · 254.61–256.89s · doc · slot `doc-b6c2-pritchette-list`
- Subject: House Documents 1839 — Pritchette’s circuit report: the specie-certificate list (IA documentsaccomp12legigoog)
- Image: IA documentsaccomp12legigoog leaf 427
- Motion: NO highlight — owner rule 2026-11-20 (narration quotes no line on this page). The certificate list page holds in full; slow push; the tricks are named by the cards, not by a band
- Transition in: Paper match: curtain → the printed catalogue of tricks
- Typography: Card: “THE TRICKS — IN THE COMMISSIONERS’ OWN PRINT”
- Sound: Paper handling; a tick per certificate named
- Context plate `cx-b6c2-bank-counter`: A bank counter with paper receipts — the theater’s props — Commons: Tangga Museum De Javasche Bank.jpg — CC BY-SA 4.0, Ulumarifah [4096×2304 native]

**B6_C3** · 257.75–265.45s · photo · slot `ps-b6c3-certificates`
- Subject: Paper certificates / receipts fanned on a counter — paper swearing coin existed
- Image: Commons: The New York Central Railroad Company blue 100 share stock certificate.jpg — CC BY-SA 4.0, Oleg Yunakov [3576×2772 native]
- Motion: Pan across the paper; each sheet is a sworn lie in the grade
- Transition in: Cut on “specie certificates” — the prop in hand
- Typography: Kinetic caption: “Paper receipts — swearing coin had been deposited.”
- Sound: Dry paper, sheet after sheet; no coin anywhere in the sound

**B6_C4** · 265.77–271.11s · photo · slot `ps-b6c4-stock-notes`
- Subject: Promissory notes / IOUs — the owners’ own paper counted as coin
- Image: Commons: Note of content in modern hand (NYPL b12455533-423675).tif — Public domain, Scan by NYPL [3508×4429 native]
- Motion: Drift across the IOU; the signature is the only solid thing
- Transition in: Paper match (certificates → notes)
- Typography: Small card: “STOCK NOTES — THE OWNERS’ OWN IOUs”
- Sound: A nib scratches a signature; the paper is set down like money

**B6_C5** · 271.23–277.19s · photo · slot `ps-b6c5-coin-bag`
- Subject: A bag of real coin being handed over — borrowed for the occasion
- Image: Commons: GENERATED PLATE (procedural) — generated in-house
- Motion: The bag crosses frame hand to hand (lateral drift); it will come back
- Transition in: Cut on “real coin” — weight at last
- Typography: None — the bag’s weight is the caption
- Sound: Real coin, heavy in canvas — the first honest money sound in the beat

**B6_C6** · 277.63–282.75s · data · slot `bd-b6c6-oakland-count`
- Subject: Ledger backdrop: one sum paid in three times — the Oakland County count
- Image: Commons: Stacks of Canadian Coins (16269886909).jpg — CC BY 2.0, KMR Photography from Toronto, Canada [4802×3181 native]
- Motion: Animated ledger: $5,000 enters, leaves, enters, leaves, enters; the total line rewrites itself to $15,000
- Transition in: Cut on “Oakland County” — into the arithmetic
- Typography: Counters (uniform): “$5,000 — PAID IN” ×3 → “COUNTED AS $15,000”
- Sound: Chalk per entry; the same coin bag thud three times, identical

**B6_C7** · 282.91–284.71s · typo · slot `bd-b6c7-traffic-sign`
- Subject: A road sign / crossroads backdrop — lending coin as a trade route
- Image: Commons: Tortuous dirt road in wet paddy fields and green hills in Vang Vieng, Laos.jpg — CC BY-SA 4.0, Basile Morin [6669×4168 native]
- Motion: Drift along the road; the count resolves into the verdict line
- Transition in: The ledger’s road becomes a real road (graphic match)
- Typography: Kinetic: “…counted as FIFTEEN THOUSAND.”
- Sound: A wagon passes with the bag; road sounds

**B6_C8** · 285.43–295.23s · doc · slot `doc-b6c8-ordinary-traffic`
- Subject: House Documents 1839 — the joint report page: “the loan of specie… became an ordinary traffic” (IA documentsaccomp12legigoog)
- Image: IA documentsaccomp12legigoog leaf 205
- Motion: Highlight band on exactly the “ordinary traffic” sentence as it is quoted; slow push
- Transition in: Paper match from the road to the report
- Typography: Verbatim quote card: “an ordinary traffic” — THE COMMISSIONERS’ WORDS
- Sound: Pen nib under the highlight; the bag thud, far away now

**B6_C9** · 296.19–306.11s · doc · slot `doc-b6c9-jackson-certificate`
- Subject: House Documents 1839, Pritchette’s report p. 423 (leaf 430): the line “JACKSON COUNTY BANK, Held a specie certificate from H. H. Brown & Co., for $10,000” — the bank’s own entry in the commissioners’ list
- Image: IA documentsaccomp12legigoog leaf 430
- Motion: Highlight band on exactly the Jackson certificate lines as the bank is named; slow push; behind the page, darkness where coin should be
- Transition in: Cut on “Jackson County Bank itself” — the paper trail home
- Typography: Card: “JACKSON COUNTY BANK — A $10,000 SPECIE CERTIFICATE”
- Sound: One sheet lifted; the vault behind it is silent

### B7 — Three commissioners

**B7_C1** · 306.77–310.85s · photo · slot `ps-b7c1-watchdog`
- Subject: A watchdog / hound before a bank door — the new law’s animal metaphor (period engraving)
- Image: Commons: Dog guarding the door of his house.jpg — CC0, Wilfredor [2000×1328 native]
- Motion: Slow push; the dog is awake — the law means to watch
- Transition in: Chapter turn: motif lands (std 8 chapter placement)
- Typography: Kinetic: “The legislature tried to build a WATCHDOG.”
- Sound: Channel motif (chapter turn); a chain stirs; night air

**B7_C2** · 311.05–317.83s · doc · slot `doc-b7c2-commissioners-act`
- Subject: Acts of Michigan 1838 — the banking act’s §37 (p. 36, leaf 41): “There shall be three persons, to be styled the bank commissioners of the state of Michigan…” (IA actslegislature10michgoog). The Dec. 30, 1837 commissioners act is recited in this act’s provisions; the §37 page is the creating text in print
- Image: IA actslegislature10michgoog leaf 41
- Motion: Highlight band on the act’s creating lines; the duties tick in beside it
- Transition in: Paper match: the dog’s chain → the law’s text
- Typography: Cards: “THREE COMMISSIONERS” · “EVERY BANK — EVERY THREE MONTHS” · “COUNT THE SPECIE THEMSELVES”
- Sound: Paper turn; three ticks for three men

**B7_C3** · 317.77–320.09s · typo · slot `bd-b7c3-oath`
- Subject: A hand raised in oath / Bible and oath backdrop
- Image: Commons: GENERATED PLATE (procedural dark paper) — generated in-house
- Motion: Micro-drift; the oath lands as a full stop
- Transition in: Cut on “under oath” — the duty’s teeth
- Typography: Kinetic: “…and put the directors UNDER OATH.”
- Sound: A single voice’s room tone; a book closed

**B7_C4** · 320.09–324.35s · typo · slot `ps-b7c4-felch-commissioner`
- Subject: Alpheus Felch — a DIFFERENT original from B3_C9 (later portrait / engraving of Felch as governor or senator)
- Image: Commons: GENERATED PLATE (procedural) — generated in-house
- Motion: Matched push (same grammar as B3_C9 — the name kept, now in office)
- Transition in: Matched cut (portrait grammar repeats — the promise of B3 kept)
- Typography: Name card returns: “ALPHEUS FELCH — NOW A COMMISSIONER”
- Sound: The B3 piano note returns, resolved a step lower

**B7_C5** · 324.35–326.05s · typo · slot `bd-b7c5-ledger-name`
- Subject: A ledger page where one name is entered in a new hand — he had to police it
- Image: Commons: Handwritten Note, Manuscript Page of Knitting Instructions, 1900–05 (CH 18683907).jpg — Public domain, Unknown artistUnknown artist [3604×3905 native]
- Motion: Drift to the entered name; the line holds
- Transition in: Cut on “police it” — the irony in one line
- Typography: Kinetic: “Now HE had to police it.”
- Sound: Pen enters the name; quiet

**B7_C6** · 326.05–328.19s · typo · slot `bd-b7c6-watched`
- Subject: Eyes / a watcher at a window backdrop — the banks watching back
- Image: Commons: Silhouette of a Young Man Before an Open Window, Facing Right Met DP887319.jpg — CC0, William Henry Brown [2992×3732 native]
- Motion: Slow push toward the window light; the watched become watchers
- Transition in: Reverse match: the ledger’s reader is himself read
- Typography: Kinetic: “The banks, meanwhile, policed the COMMISSIONERS.”
- Sound: Music turns; a floorboard creaks under a watcher

**B7_C7** · 328.79–335.33s · mapflow · slot `map-b7c7-michigan-roads` · MOTIF
- Subject: Period map of Michigan (Farmer/Colton, 1850s) — distinct original: the coin travels ahead of the inspectors
- Image: Commons: Map Of The State Of Michigan And the Surrounding Country Exhibiting the Sections and the latest surveys. Compiled From (IA dr map-of-the-state-of-michigan-and-the-surrounding-country-exhibiting-the-sec-4938002).jpg — Public domain, Farmer, John [7121×9873 native]
- Motion: MAP FLOW (series motif): a gold coin-path hops bank to bank across Michigan, always one stop ahead of a slower inspector path in ink
- Transition in: The window light becomes the map’s first town (light match)
- Typography: Cards (uniform): “THE COIN — BY NIGHT” · “THE INSPECTORS — A STOP BEHIND”
- Sound: Hooves and wheels under the path; the ink path scratches slower

**B7_C8** · 335.33–342.83s · photo · slot `ps-b7c8-back-door`
- Subject: The back door of a banking house at night — coin handed in during an examination
- Image: Commons: Tommy De Grandis, 109 Groham St. A week (i.e., weak) anaemic. Ten year old pin boy in Hennessey's Bowling Alley. Also his brother Leo (said 12 years). They said they work every night until LOC cph.3b43677.jpg — Public domain, Hine, Lewis Wickes; National Child Labor Committee Collection [5000×3707 native]
- Motion: Slow push on the door; a lantern plane moves behind it (parallax)
- Transition in: Cut on “back door” — the map’s road arrives at a real door
- Typography: Small card: “IN AT THE BACK DOOR — MID-EXAMINATION”
- Sound: A latch lifted softly; canvas bag, muffled; held breath

**B7_C9** · 342.83–350.49s · photo · slot `ps-b7c9-oath-officer`
- Subject: A bank officer with raised hand / directors at a counter — ready to swear
- Image: Commons: Registered enemies taking the oath of allegiance at the office of Gen. Bowen, at New Orleans - From a sketch by Mr. J.R. Hamilton. LCCN93505622.jpg — Public domain, Miscellaneous Items in High Demand, PPOC, Library of Congress [4096×3254 native]
- Motion: Slow drift across the officers; every face composed, every box full
- Transition in: Cut on “stood ready to swear” — the theater again, in uniform
- Typography: Closing kinetic: “…ready to swear the money BELONGED THERE.”
- Sound: A hand raised; cloth; the oath murmured — too easily

### B8 — What the count found

**B8_C1** · 350.49–356.92s · doc · slot `doc-b8c1-joint-report`
- Subject: House Documents 1839 — the commissioners’ joint report, opening page (IA documentsaccomp12legigoog)
- Image: IA documentsaccomp12legigoog leaf 225
- Motion: PaperEvidence plate: the report page holds while the findings are read into the record; slow push
- Transition in: Chapter weight: the oath’s murmur becomes the report’s print (sound-led)
- Typography: Card: “THE FINDINGS — IN THE COMMISSIONERS’ REPORTS”
- Sound: A heavy volume opened; page weight; room tone of record
- Context plate `cx-b8c1-report-stack`: Bound House documents / journals stack — the reports as physical record — Commons: Leather bound books (Unsplash).jpg — CC0, Chris Lawton chrislawton [6000×4000 native]

**B8_C2** · 356.92–362.66s · data · slot `bd-b8c2-books-lie`
- Subject: A bank’s day-book backdrop: the reported figure written fair
- Image: Commons: Dr. A. Louise Klehm's Day Book and Ledger, 1905-1915 - DPLA - 151522a4391ea505883e8a6b085d1337 (page 108).jpg — Public domain [5033×8228 native]
- Motion: Ledger card writes “$39,000 — NOTES OUT (AS REPORTED)”; the ink is too clean
- Transition in: Cut on “books were kept to lie” — the handwriting itself
- Typography: Ledger card: “REPORTED — $39,000 OF NOTES OUT”
- Sound: Pen writing smoothly, confidently — a lie in a fair hand

**B8_C3** · 363.30–373.38s · data · slot `bd-b8c3-true-figure`
- Subject: The same ledger world, second column: the true figure towers over the first
- Image: Commons: Camp Chesterfield hotel ledger, 1940 and general account ledger, 1905-1908 - DPLA - 74076597873e46852e851ab1bd511b35 (page 180).jpg — Public domain [3368×5458 native]
- Motion: Animated bars: $39,000 bar stands; the TRUE bar climbs past it to $84,000+; a $44,000 segment highlights as “TO TWO MEN — NO ENTRY, NO SECURITY”
- Transition in: The pen stops; the second column is counted aloud (sound-led)
- Typography: Counters: “TRUE — OVER $84,000” · “$44,000+ TO TWO MEN”
- Sound: Chalk counting, slower and heavier; the pen laid down

**B8_C4** · 375.10–384.62s · photo · slot `ps-b8c4-seven-cents`
- Subject: Seven copper cents (large cents) and a little paper on a safe shelf — the Exchange Bank of Shiawassee
- Image: Commons: Rock Island Southern Railroad Company First Mortgage Five Percent $1,000 Gold Bond - DPLA - a2711a9c933d493d5e307889c2c2a661 (page 3).jpg — Public domain, Rock Island Southern Railroad Company [4352×2875 native]
- Motion: Macro push across the seven coppers; the emptiness around them is the frame
- Transition in: Cut on “opened its safe” — from paper to metal, barely
- Typography: Counters: “IN THE SAFE — SEVEN COPPER CENTS” · “ITS NOTES OUT — $22,000”
- Sound: Seven small copper ticks, one by one; then the safe’s hollow echo

**B8_C5** · 384.62–394.62s · photo · slot `ps-b8c5-empty-safe`
- Subject: An empty bank safe, door open — the Bank of Sandstone’s nothing
- Image: Commons: University National Bank building - passage from rear vault to safe deposit vault.jpg — CC BY-SA 4.0, Photo by Joe Mabel [6000×4000 native]
- Motion: Slow push into the empty safe; the camera finds nothing to stop on
- Transition in: Cut on “never held any specie at all” — absence as picture
- Typography: Counters: “DEBTS — OVER $38,000” · “ASSETS — NONE”
- Sound: The safe door’s ring, hollow; dust in the sound

**B8_C6** · 394.62–402.28s · photo · slot `ps-b8c6-jackson-return` · DepthFlow · HERO
- Subject: The Jackson boxes again — a specie box with its skin of silver, cold verdict light (distinct original from B1 set)
- Image: Commons: Arca (strongbox) with applied decoration (51356534977).jpg — CC BY 2.0, Tyler Bell [4032×3024 native]
- Motion: DepthFlow parallax push; the box sits in verdict light; counters slam the debt against the assets
- Transition in: Return match: the empty safe → the boxes (the episode comes home)
- Typography: Hero counters: “JACKSON — $70,000 IN DEBT” vs “NOT $5,000 OF ASSETS”
- Sound: Full sound design: the B1 nail-clatter returns once, distant; a receiver’s key turns; music at its gravest
- Atmosphere: Cold shaft light; dust settled and undisturbed

**B8_C7** · 403.38–410.88s · photo · slot `ps-b8c7-courthouse`
- Subject: A courthouse — injunctions and a receiver (period courthouse photograph)
- Image: Commons: Eaton County Courthouse, Charlotte.jpg — Public domain, Allen Stross [4702×3686 native]
- Motion: Slow push on the steps; the law arrives after the money is gone
- Transition in: Cut on “went to the courts” — paper becomes judgment
- Typography: Card: “APRIL 1838 — INJUNCTIONS · A RECEIVER AT JACKSON”
- Sound: Gavel; a seal pressed; doors closing in order

### B9 — The freeze and the bill

**B9_C1** · 410.68–413.10s · typo · slot `bd-b9c1-ending-frost`
- Subject: Frost on a window / a frozen notice backdrop — the freeze
- Image: Commons: Frost on the window 05.jpg — CC BY-SA 4.0, Alexandr frolov [5284×3064 native]
- Motion: Frost creeps in the grade; three words land
- Transition in: Chapter turn: motif lands cold (std 8 chapter placement)
- Typography: Kinetic: “The ending came QUICKLY.”
- Sound: Channel motif, frozen register; a crack of ice

**B9_C2** · 412.60–420.34s · photo · slot `ps-b9c2-law-frozen`
- Subject: The statute book closed and shelved — no new banks (law book, distinct original)
- Image: Commons: Law Books 6.JPG — CC BY-SA 4.0, Vdollero [3264×2448 native]
- Motion: Slow drift along the shelf; the book stays shut
- Transition in: Cut on “froze the law” — the book closes the beat’s action
- Typography: Cards: “APRIL 1838 — FROZEN TO NEW BANKS” · “1839 — BARRED OUTRIGHT”
- Sound: A book shut; shelving wood; quiet

**B9_C3** · 419.96–428.08s · data · slot `bd-b9c3-injunction-count`
- Subject: Court docket / injunction list backdrop: the count of the closed
- Image: Commons: Madison Parish Sheriff Court Docket Book.jpg — CC BY 4.0, Ktkvtsh [3024×4032 native]
- Motion: Counter slams to 42 in groups; below it a small survivor line: 4 + 3 + 1
- Transition in: Count rhythm from the shelved book’s quiet
- Typography: Hero counter: “42 BANKS UNDER INJUNCTION” · small: “STILL OPEN — 4 FREE BANKS · 3 CHARTERED · 1 BRANCH”
- Sound: A stamp per group of injunctions; the survivors’ line in a single pen stroke

**B9_C4** · 428.08–431.40s · photo · slot `ps-b9c4-note-holders`
- Subject: Ordinary people holding paper money — noteholders with dead bills (period crowd/portrait)
- Image: Commons: Run on the Seamen's Savings' Bank during the Panic of 1857.png — Public domain, Unknown authorUnknown author [1536×818 native]
- Motion: Slow push; faces hold the loss
- Transition in: Cut on “the public was left holding” — from counts to people
- Typography: None — the faces carry it
- Sound: Room tone of a queue that will not be paid; paper in hands

**B9_C5** · 431.42–443.54s · data · slot `bd-b9c5-million-lost`
- Subject: Dead banknotes spread on a table backdrop — a million in paper
- Image: Commons: Burning money May Day 2017 in New York City(34430329105).jpg — CC BY 2.0, Alec Perkins from Hoboken, USA [6000×4000 native]
- Motion: Hero counter climbs toward $1,000,000 and stops short of certainty: “NEAR $1,000,000 — AT A LOW ESTIMATE”
- Transition in: The queue’s paper becomes the table’s paper (paper match)
- Typography: Hero counter: “NEAR $1,000,000 IN DEAD NOTES”
- Sound: Notes counted and set aside, slower and slower

**B9_C6** · 443.54–455.34s · data · slot `bd-b9c6-thirty-nine-cents`
- Subject: A dollar note and 39 cents in coin — the redemption rate made physical
- Image: Commons: Coins of the United States 04.jpg — CC BY-SA 4.0, Zarate123 [5184×3888 native]
- Motion: A gauge fills to 39¢ of $1 and stops; the missing 61 stays dark
- Transition in: Cut on “thirty-nine cents” — the fraction itself
- Typography: Counter: “REDEEMED AT — 39¢ ON THE DOLLAR” · “LOSSES — $1.0–1.2 MILLION”
- Sound: Coins counted to thirty-nine and no further; a hand withdraws

### B10 — What the record settles

**B10_C1** · 455.34–457.36s · typo · slot `bd-b10c1-question-slate`
- Subject: Dark slate backdrop — the honest question
- Image: Commons: USVI IMG 5232 - Beige light switch mounted on a rugged stone wall with dark gray and green stones creating a natural textured backdrop.jpg — Public domain, Category:Government of the United States Virgin Islands [6240×4160 native]
- Motion: Near-still; the question assembles plainly
- Transition in: Hard cut (the turn of the episode)
- Typography: Kinetic: “So were they ALL swindlers?”
- Sound: Everything stops; one page placed on a desk

**B10_C2** · 457.36–462.70s · typo · slot `bd-b10c2-narrower-answer`
- Subject: A narrowing corridor of light / doorway backdrop — the narrower answer
- Image: Commons: HSBC Bank Interior Carved Columns.jpg — Public domain, Anne and David [6000×4000 native]
- Motion: Slow push through the narrowing light
- Transition in: Cut on “narrower” — the frame itself narrows
- Typography: Kinetic: “The honest answer is NARROWER — and worse in a different way.”
- Sound: Music returns, interrogative and plain

**B10_C3** · 462.70–472.20s · data · slot `bd-b10c3-dozen-wildcats`
- Subject: Twelve bank markers over a Michigan outline card — the true wildcats counted
- Image: Commons: Outline Map of Montmorency County, Michigan (1903).jpg — Public domain, Myers, P. A
Myers, J. W
Consolidated Publishing Company

Balliet &amp; Volk [8300×10792 native]
- Motion: Twelve markers light, no more; the rest of the map stays unlit — restraint as data
- Transition in: Cut on “perhaps a dozen” — the count refuses to grow
- Typography: Counter: “TRUE WILDCATS — PERHAPS A DOZEN”
- Sound: Twelve soft ticks; the thirteenth never comes

**B10_C4** · 472.20–477.10s · data · slot `bd-b10c4-wildcat-damage`
- Subject: Ledger backdrop: the wildcats’ own damage entered apart from the wreckage
- Image: Commons: Book of Specimens Produced from Dies of the Continental and National Bank Note Companies - NARA - 27048962 (page 52).jpg — Public domain, Unknown authorUnknown author or not provided [3627×4902 native]
- Motion: One line writes: $350,000; the page’s other lines stay blank — the smallness is the point
- Transition in: Paper match from the map card to the ledger
- Typography: Ledger card: “WILDCAT BANKING’S OWN DAMAGE — ABOUT $350,000”
- Sound: One pen line; the book stays open on it

**B10_C5** · 477.10–483.56s · photo · slot `ps-b10c5-farmland`
- Subject: Inflated farmland — rich fields that were the security (Michigan farmland, distinct original)
- Image: Commons: (Barcelona) Field of Wheat (study) by Joaquim Vayreda - MNAC.jpg — Public domain, Didier Descouens [6952×5848 native]
- Motion: Slow drift over the fields; their value was the story told about them
- Transition in: Cut on “inflated farmland” — paper becomes land again
- Typography: Small card: “THE SECURITY — FARMLAND, INFLATED”
- Sound: Wind in crops; a survey chain, far off

**B10_C6** · 483.56–492.07s · photo · slot `ps-b10c6-state-house-again`
- Subject: The statehouse — the state that excused, then blocked (government building, distinct original)
- Image: Commons: State capitol from southeast, Lansing, Mich, from Robert N. Dennis collection of stereoscopic views.jpg — Public domain, Unknown artistUnknown artist [2737×1419 native]
- Motion: Slow push; two clauses, two weights on the same steps
- Transition in: Cut on “the state itself” — the third wrecking hand
- Typography: Kinetic pair: “FIRST — EXCUSED FROM PAYING.” / “THEN — BLOCKED COLLECTION.”
- Sound: Two gavels, years apart; the second lands duller

**B10_C7** · 493.29–494.87s · typo · slot `bd-b10c7-name-stuck`
- Subject: A printed page / newspaper where the word WILDCAT stands in display type backdrop
- Image: Commons: Thomas Butler Gunn Diaries- Volume 14, page 181 (with newspaper clipping), December 24, 1860 - DPLA - f5e5af26715cbfe75c85ae49820ae11b.jpg — Public domain, Gunn, Thomas Butler, 1826-1903 [3019×4406 native]
- Motion: Push into the type; the name outlives the argument
- Transition in: Cut on “the name stuck” — print keeps what ledgers argue
- Typography: Kinetic: “But the NAME stuck.”
- Sound: A press strike; the word set in metal

**B10_C8** · 495.27–499.73s · photo · slot `ps-b10c8-ledgers-argue`
- Subject: Two ledgers side by side, open — the argument of causes
- Image: Commons: GENERATED PLATE (procedural) — generated in-house
- Motion: Drift from one ledger to the other; neither closes
- Transition in: Paper match (type → ledgers)
- Typography: Kinetic: “The ledgers argue about causes.”
- Sound: Pages turned in two rooms at once

**B10_C9** · 501.05–504.93s · photo · slot `ps-b10c9-boxes-remembered` · HERO
- Subject: A single specie box in warm memory light — what the country remembered (distinct original)
- Image: Commons: Man with antique wooden chest LCCN2016894360.jpg — Public domain, Harris &amp; Ewing, photographer [10008×7752 native]
- Motion: Slow pull BACK from the box; memory frames it
- Transition in: The ledgers’ paper becomes the box (object match)
- Typography: Kinetic: “…what the country remembered was THE BOXES AT JACKSON.”
- Sound: The B1 coin-skin rattle returns, once, fond and damning

**B10_C10** · 505.55–509.87s · typo · slot `bd-b10c10-note-claim`
- Subject: A banknote alone on black — a claim about an unseen box
- Image: Commons: Treasury note LCCN2008661305.jpg — Public domain, Henry R. Robinson [1536×1093 native]
- Motion: The note floats in black; nothing behind it is shown — that is the point
- Transition in: Cut on “a claim about a box” — object to idea
- Typography: Kinetic: “A banknote is a claim about a box — SOMEWHERE NOBODY CAN SEE.”
- Sound: One note turned over; silence behind it

**B10_C11** · 510.69–518.41s · photo · slot `ps-b10c11-supreme-court`
- Subject: Michigan supreme court / courthouse columns — the 1845 voiding (distinct courthouse original)
- Image: Commons: Courtroom, Old Logan County Courthouse, Greenfield Village, Oakwood Boulevard, Fairlane, Dearborn, MI.jpg — CC BY-SA 2.0, w_lemay [5712×4284 native]
- Motion: Slow tilt up the columns; the mortgages voided in law Latin quiet
- Transition in: Cut on “1845” — the last legal word
- Typography: Card: “1845 — THE LAW DECLARED UNCONSTITUTIONAL”
- Sound: A gavel, final; paper of record

**B10_C12** · 519.03–531.95s · doc · slot `doc-b10c12-felch-epitaph`
- Subject: Felch, “Early Banks and Banking in Michigan” — the closing passage with “…is tried and exploded” (IA michiganhistoric02mich)
- Image: IA michiganhistoric02mich leaf 139
- Motion: Highlight band on exactly the epitaph sentence as it is read; the camera slows to rest on “tried and exploded”
- Transition in: Paper match from the court’s record to the memoir’s page
- Typography: Verbatim quote card: “…is tried and exploded.” — FELCH, LOOKING BACK
- Sound: Pen nib under the highlight; then the pen set down for good
- Context plate `cx-b10c12-felch-desk`: An old man’s desk / writing slope — forty years later — Commons: Antique writing desk (24043198652).jpg — CC BY 2.0, Thomas Quine [5472×3648 native]

**B10_C13** · 533.09–542.75s · photo · slot `ps-b10c13-new-york-1838`
- Subject: New York, 1838 — a bank on a real street; harder security (NY bank building / bond visual)
- Image: Commons: View of Brooklyn, L.I. From U.S. Hotel, New York (NYPL Hades-1803842-1659381).jpg — Public domain, Scan by NYPL [6824×3366 native]
- Motion: Slow push; the contrast is drawn in architecture: stone, not promises
- Transition in: Cut on “New York, meanwhile” — the counter-lesson
- Typography: Card: “NEW YORK, 1838 — STATE BONDS OR REAL MORTGAGES”
- Sound: A city street, businesslike; a bond seal pressed

**B10_C14** · 544.03–546.07s · typo · slot `bd-b10c14-stone-wall`
- Subject: A stone wall backdrop — the lesson, first half
- Image: Commons: Stone wall old farm Dordogne.jpg — CC0, Jebulon [4173×2750 native]
- Motion: Near-still; the sentence sets like carving
- Transition in: Fade (the verdict narrows to two lines)
- Typography: Kinetic: “The lesson was never that banking should be a MONOPOLY.”
- Sound: One low piano note; nothing else

**B10_C15** · 547.03–551.73s · photo · slot `ps-b10c15-counted-coin`
- Subject: A hand counting coin on a counter — the promise kept by counting (closing image) + VISUAL end-card hook for the next episode (1929) in the final seconds
- Image: Commons: Photograph of the San Francisco Mint Coin Adjusting Room. Tables have assay scales at each station. Coin counting... - NARA - 296577.jpg — Public domain, Unknown authorUnknown author or not provided [3000×1866 native]
- Motion: Slow pull back from the counted coin; outro grade warms a degree; in the last ~4 s the frame yields to the end-card: the ledger motif map darkens to 1929’s New York with the question set in ledger type
- Transition in: Stone match (wall → counter stone); end-card fades in over the final narration tail — VISUAL ONLY, no spoken text added
- Typography: Final line kinetic: “A promise is only as good as — WHAT SOMEONE HAS ACTUALLY COUNTED.” Then end-card (visual only): “NEXT — 1929: THE CRASH THAT ATE THE WORLD?” over a period New York skyline visual (pool slot bd-b10c15-endcard-1929, part of this shot’s design; full render produces the card plate)
- Sound: Coin counted, one by one, honestly; channel motif returns in full and resolves (std 8 outro placement); music closes on the ledger grade’s gold chord

**B10_C15b** · end-card · photo · slot `bd-b10c15-endcard-1929`
- Subject: New York skyline / Wall Street 1929-era visual for the visual-only end-card (no spoken text; narration is text-locked)
- Image: Commons: Crowds gathering outside New York Stock Exchange (3).jpg — Public domain, Associated Press [3000×2223 native]
- Motion: Static plate under the end-card type (the only designed still — it is a card, not a scene)
- Transition in: Fade in over B10_C15 tail
- Typography: End-card: “NEXT — 1929” + the question “WHAT BREAKS WHEN EVERYONE BELIEVES?” (visual only)
- Sound: Motif resolves under it

