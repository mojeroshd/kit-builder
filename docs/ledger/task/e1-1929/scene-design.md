# E1 — Scene design (Stage 3a): “Where Did the Money Go? The Crash of 1929”

Gate-4 design record. Design + photo pool; samples in Stage 3b (scene-sample-record.json).
Voice: **FLAT master** (owner rule: one flat consistent delivery per episode; bracket tags only).
All timings are word-exact ASR alignments onto the flat master (581.97 s, sha256 0f4f87a6…).
Cue timings: cue-timings.json (102 locked sentences, contiguous spans 0.00–581.42 + 0.55 s tail).

**Shots:** 94 across B1–B10 (22 photo, 30 typo, 25 data, 3 mapflow, 5 doc, 9 mech).
**Pool images:** 36 selected assets, one per slot, no repeats (audit: exact SHA-256 + 16×16 perceptual hash, 0 duplicates — pool-audit.json).

## Owner corrections applied

From the E5 full-video review (2026-11-20), carried over from E6:

1. **Text hold:** every typography element holds fully-revealed ≥ word_count ÷ 2.5 s (floor 1.2 s), mechanically audited at design level (design-resolved.json: 0 fails across 140 elements). Remedies used where a cue is short: earlier reveal at the phrase start, shorter on-screen text, stacked zones, and elements persisting across the cut onto the next shot (flagged persist=True in the data).
2. **Highlights:** a band covers exactly the spoken body-text lines — never titles, headers, page furniture or whole sections; if the narration does not quote the visible lines, NO band. All four FRB bands passed the OCR acceptance battery (unique infix match, line-height ±35% vs the page median, re-read verification on the crop) — ocr-verify.json. The Evening Star and New York Times pages carry NO band (their headlines are not quoted lines).
3. **Plates keyed to the element window:** every text over a photo/document sits on a backing plate that fades in and out WITH its element (the E6 full-render defect — plates visible from t=0 — is designed out: plates render inside the element window only).

From the E6 full-video review (2026-11-21) — the five new binding checks, applied to this design:

1. **COLLISION-FREEDOM** — design: every element carries a declared zone; stacked elements in one shot occupy distinct zones, and zone-persistent stacks (ledger lines, chart labels, bank labels) never share a zone. Samples: elements render inside explicit bounding boxes (data.ts) and a mechanical audit checks pairwise box overlap over time (sample-audit.json).
2. **SFX DISCIPLINE** — ≥3 variants per recurring sound (ticker, tick, clink, paper, stamp families are built as v1/v2/v3 in the sample prep), never the same take twice in a row; every sync effect is tied to a named visible action in the shot’s Sound line; levels are MEASURED against the narration in the sample audit (beds ≈24 dB under speech; effects ≥4 dB under the narration RMS at their placed volume).
3. **READABILITY** — plates/scrims by construction (see correction 3 above), verified on rendered frames at every sampled element’s peak (frame review in the sample record).
4. **TIMING** — every element’s reveal is anchored to the ASR start of its spoken word on the master (design-resolved.json carries the anchor per element); the sample audit re-derives the anchor times from the ASR stream and diffs them. Document bands sweep line-by-line WITH the spoken passage, not at the number.
5. **PHOTO ERA/SUBJECT FIT** — every selected photo carries a dated era/subject verdict in the pool table below (source + date + verdict). Modern images the fetch rounds surfaced (2013/2015 Federal Reserve building photos, modern crowd/street photos, a modern “then-and-now” gimmick photo) were rejected on sight. Three items could not be obtained in public-domain sources and are recorded by name under “Not obtained” with their designed fallbacks — nothing was silently substituted.

## Signature grade

Signature grade “ledger” (series standard, unchanged from E5/E6): charcoal shadows, warm gold highlights (#c9aa73), ink-cream whites (#f2ece1), teal = money in, muted red = loss/risk; applied identically to every plate for one episode look.

## Channel audio signature (lever 7)

Two-note gold motif (struck coin + low string, the E5 asset-bank motif.wav) at the cold open, at chapter turns (B3, B5, B7, B9 openings), resolved at the outro; under the final hook card it re-opens on an unresolved fifth. Per-shot spot effects are in each shot’s Sound line.

## Music plan (lever 13) — scored to the narration’s tension arc

- **B1** — Cold open — urgent, forensic: low strings pulse + ticker rhythm under; motif at 0:00; bed ≈ −24 dB under speech, rising only in the S5 question gap.
- **B2** — The build — measured, greedy: slow cello + coin ticks on the pyramid build; swell at the ≈$126B reveal; −24 dB.
- **B3** — The turn — dry, ironic: muted piano, metronomic; a hollow tick for Babson, a warm (false) major swell for Fisher, cut dead at “Babson was right.”
- **B4** — Black Thursday — panic contained: strings ostinato + dense ticker; hard duck under Whitney’s bid; false calm (major) over the weekend line, then a low call-tone.
- **B5** — The spiral — mechanical dread: pulse tightens each loop; day-cards on drum-less stamps; bed thins to a single held note by pile one’s collapse.
- **B6** — The ledger — forensic, cold, then warm: near-silence + paper for the page turns; struck coin on each ledger line; first warm chord at “the banking system had not.” Fullest forensic cue of the episode.
- **B7** — The legend — wry, dry: solo piano, sparse; the two counts on wood ticks; bed darkens as the rate line climbs.
- **B8** — Pile three — human, heaviest: low strings return, slow; crowd room tones; the counter scene near-silent except coins; long somber resolve at the verdict.
- **B9** — Who profited — empty room: bed drops out under the empty column; a sub-bass sink under “underwater”; sparse piano over the long fall to 1932; silence at “never made whole.”
- **B10** — The answer — resolved, then open: cello returns; the three stamps dry; motif resolves at “repriced”, then re-opens (unresolved fifth) under the 1933 hook card.

## Hero moments (lever 10)

- **B1_C1–C2 — Black Tuesday (cold-open hero):** the 1934 NYSE floor photograph under a slow push; the 16.4-million-share counter rolls with the spoken number. (A DepthFlow plate was rendered for this photo and REJECTED on frame review — the depth model warps this long interior; the camera-move treatment replaces it. Recorded here per the image-defect rule.)
- **B6_C1–C6 — the October ledger (episode peak):** the Federal Reserve Bulletin’s own page 703, four OCR-verified bands, the ledger lines writing themselves (out −$2.0 B in red, in +$1.0 B in teal, the −$2.4 B month ruled in gold), ending in the three-piles payoff card.
- **B9_C2–C3 — the pool underwater:** the bankers’ $205 purchase line drawn at the documented bid; the market line falls through it within two days (down nearly a quarter) and the frame’s lower half takes the water tint below the crossing.

## Series motif (lever 11)

The returning period map lights up the new region: B2_C1 — a 1926 US highway-system map, the camera travels to New York, the money center lights gold; B8_C2–C3 — a second, distinct period map (c.1926 Rand McNally aviation map) for the Caldwell cascade: solid documented pulses only along the documented affiliate links (Nashville–Knoxville, Nashville–Louisville, C17), the wider spread as a soft regional wash (schematic). The ledger data-card style and grade carry over from E5/E6 unchanged.

## Next-episode hook (lever 12)

B10_C9 end card, final ~20 s (reveals at B10_S10, ≈569 s, holds to the end): “NEXT — MARCH 1933: WHICH BANKS REOPEN?” over the dark plate, the motif re-opened on an unresolved fifth. The narration itself plants the question; the card is its visual form.

## Mechanism scenes — the data contract

Props are design-owned (design-resolved.json `mechanisms`); certainty drives style: documented = solid/exact figures, estimated = “≈” + soft styling, illustrative = hatched fills + ILLUSTRATIVE stamp. Causation pulses only on documented links. Numbers at source precision; no invented intermediate values (chart lines join documented anchors only).

### three-piles-intro — claim stack (shared object library)

- THE PRICES — certainty: documented — source: narration structure; quantities arrive at B2_C8/B6/B8
- THE LOANS — certainty: documented — source: narration structure
- THE DEPOSITS — certainty: documented — source: narration structure
- Rhythm: labels attach to their piles in spoken order; no quantities shown before their sourced reveals

### margin-build — Pattern 6 (The Pyramid) — build step

- $100 OF STOCK — certainty: documented — source: C03 typical case
- $10 YOUR OWN — certainty: documented — source: C03 (typically 10 percent)
- $90 BORROWED — certainty: documented — source: C03
- Rhythm: cue (price named) → transmission (coin + slip move in) → consequence (stack stands, collateral tag ties)

### pyramid-full — Pattern 6 (The Pyramid)

- ≈ $22 BILLION — certainty: estimated — source: C04/S2
- ≈ $126 BILLION — certainty: estimated — source: C04/S2
- Rhythm: tower stands on the base; the CALL tag is the cue for B5’s spiral; numbers at source precision, ≈ styling for estimates

### spiral-loop — Pattern 3 (The Circulation) as a closed loop / cause chain

- A SALE LOWERS PRICES — certainty: documented — source: C03 mechanic
- LOWER PRICES TRIGGER NEW CALLS — certainty: documented — source: C03 mechanic
- NEW CALLS FORCE NEW SALES — certainty: documented — source: C03 mechanic
- Rhythm: each station lights only as its clause is spoken; the return pulse closes the loop; no quantities (mechanism only) — SCHEMATIC

### the-counter — Pattern 1 (The Counter)

- DEPOSIT SLIPS (CLAIMS) — certainty: illustrative — source: mechanism per narration B8_S7; no bank-specific ratio sourced
- CASH IN THE VAULT — certainty: illustrative — source: same
- Rhythm: queue arrives (cue) → coins cross the counter (transmission) → coins end while slips remain (consequence); hatched fills + ILLUSTRATIVE stamp

### price-tag — amount reveal / object reprise

- ≈ $126 BILLION — A PRICE — certainty: estimated — source: C04/S2
- Rhythm: the tag is the last trade made visible; the REPRICED stamp is the consequence

## Documents + highlight audit

- **FRB Bulletin, November 1929, printed p. 703** (FRASER scan) — four bands, all KEEP, all OCR-verified (unique match; body line heights; re-read 11/11, 14/14, 9/9, 31/32 tokens):
  - Band A-nonbank (B6_C2): 3 lines, status pass, re-read 11/11.
  - Band B-nyc (B6_C3): 2 lines, status pass, re-read 14/14.
  - Band C-total (proof composition (the episode carries the −$2.4 B as its ledger total; the band is frame-proven in the sample ProofDoc)): 2 lines, status pass, re-read 9/9.
  - Band D-fedny (B6_C5): 6 lines, status pass, re-read 31/32.
- **FRB Bulletin opening page** (B6_C1): context page, NO band (no line is quoted from it).
- **The Evening Star, Oct 30 1929** (B1_C5): NO band — the narration quotes no line; the paper’s own headline (WALL STREET PANIC AT END) is the visual.
- **The New York Times, Oct 30 1929** (B7_C6): NO band — headlines page shown as the legend’s press artifact; nothing on it is quoted.

## Pool — selected assets with era/subject verdicts

| Asset | File | Source | Date | Verdict |
|---|---|---|---|---|
| floor-crowd | cand/floor-crowd-L1.jpg | Library of Congress, Prints & Photographs (ds.06722) | 1934-11-17 | PASS — the NYSE floor at Post 30 in 1934 (+5y); posts, telephone clerks and dress of the crash era; floor layout unchanged since 1929 |
| ticker-machine | cand/ticker-machine-3.jpg | Wikimedia Commons | period object (museum photograph) | PASS (object) — the glass-dome stock ticker of the pattern in use in 1929; museum object photo, series grade applied |
| newspaper-star | src/star-19291030-p1.jpg | Library of Congress, Chronicling America (sn83045462) | 1929-10-30 | PASS — the day after Black Tuesday; headline WALL STREET PANIC AT END printed on the page |
| babson | cand/babson-1.jpg | Library of Congress (Harris & Ewing) | c.1913-1925 | PASS — the man himself, period portrait |
| fisher | cand/fisher-3.jpg | Library of Congress via Wikimedia Commons | c.1910-1925 | PASS — the man himself, period portrait |
| whitney | cand/whitney-1.jpg | Library of Congress (Harris & Ewing) | 1930s | PASS — Whitney himself; a portrait plate, not presented as a 1929 scene (hearing-era photograph) |
| crowd-outside | cand/crowd-outside-2.jpg | National Archives via Wikimedia Commons | 1929-10 | PASS — the crash crowd itself, October 1929 |
| floor-crowd-2 | cand/crowd-outside-3.jpg | National Archives via Wikimedia Commons | 1929-10 | PASS — second, distinct crash-crowd photograph; the shot is the crowd outside the Exchange on Black Tuesday (design note amended from floor interior) |
| morgan-bank | cand/morgan-bank-1.jpg | Wikimedia Commons | 1914 | PASS WITH NOTE — the very corner the bankers met at; a 1914 photograph of an unchanged facade (architecture is era-stable; flagged honestly, outside the ±10y band for a building portrait) |
| operators | cand/operators-1.jpg | Library of Congress via Wikimedia Commons | c.1920s | PASS — period switchboard room |
| telephones | cand/telephones-L1.jpg | Library of Congress | c.1930 | PASS — the Exchange’s own telephone clerks’ room, c.1930 |
| board-room | cand/tape-pile-L1.jpg | Library of Congress | c.1922-12-05 | PASS — a brokerage room with ticker machines under glass domes along the desk |
| tape-pile | cand/tape-pile-L2.jpg | Library of Congress | 1939-02-23 | PASS — paper-strewn brokerage office at the era’s edge (+10y boundary) |
| telegram | cand/telegraph-office-2.jpg | Library of Congress (HABS) | historic office (documentation photo) | PASS — a period telegraph-office interior; the telegram card is code-drawn over it |
| skyline | cand/skyline-2.jpg | Wikimedia Commons | 1929 | PASS — lower Manhattan aerial published 1929 |
| certificate | cand/certificate-1.jpg | Wikimedia Commons | 1923 | PASS — a real period US stock certificate, used as a generic certificate object only (never presented as a 1929 NYSE document); museum placard strip cropped |
| coins | cand/coins-1.jpg | Wikimedia Commons | period money (objects) | PASS (objects) — period US silver dollar and certificate, macro |
| coins-2 | cand/coins-2.jpg | Wikimedia Commons | period money (object) | PASS (object) — FALLBACK for the passbook shot (B8_C1): a saver’s coin macro opens the deposits pile; a US passbook photograph was not obtained (see not-obtained list) |
| crowd-calm | cand/telephones-L3.jpg | Library of Congress (Bain News Service) | c.1928 | PASS — FALLBACK for B6_C9: a calm c.1928 office at ordinary work carries the “recovery appeared imminent” beat; a calm 1930 street crowd was not obtained |
| building-windows | cand/building-windows-L1.jpg | Library of Congress | c.1929 | PASS — a period bank facade with its windows, c.1929; the camera tilts up the face |
| headlines | cand/headlines-nyt.jpg | Wikimedia Commons presentation graphic, page cropped out and de-framed | 1929-10-30 | PASS — the day’s own front page: STOCKS COLLAPSE IN 16,410,030-SHARE DAY; modern presentation frame and captions cropped away |
| us-map-a | cand/us-map-a-L1.jpg | Wikimedia Commons, Public domain | 1926 | PASS — a real 1926 US map; New York lights as the money center (series motif) |
| us-map-b | cand/us-map-b-L1.jpg | Wikimedia Commons (Digital Commonwealth), Public domain | c.1926 | PASS — a second, distinct period US map edition for the Caldwell cascade |
| queue-line | cand/breadline-L1.jpg | Library of Congress | c.1930-1934 | PASS WITH NOTE — a period queue of waiting men; the design does not identify it as a bank queue: it carries the depositors’ question at B8_C7, credited as a Depression-era queue |
| bank-closed | cand/smalltown-bank-L2.jpg | Library of Congress (FSA) | 1936-05 | PASS — an empty small-town bank of the Depression years; the ≈9,000 suspensions were 1930-33, the landscape is the same |
| bank-closed-2 | cand/smalltown-bank-L3.jpg | Library of Congress (FSA) | 1937-08 | PASS — a second, distinct empty bank building |
| smalltown-bank | cand/smalltown-bank-L1.jpg | Library of Congress (FSA) | 1935-10 | PASS — a small-town bank of the era on its dirt main street |
| vault | cand/vault-1.jpg | Library of Congress (Harris & Ewing) | c.1910-1930 | PASS — a period bank vault interior |
| soup-kitchen | cand/soup-kitchen-2.jpg | National Archives via Wikimedia Commons | 1931-02 | PASS — the iconic February 1931 queue; the rate card it carries is the 1933 average (C21), the photo is not claimed to be 1933 |
| unemployed | cand/unemployed-L1.jpg | Library of Congress (FSA) | 1938 | PASS WITH NOTE — FSA, 1938: the Depression jobless landscape five years on; used for the cost verdict, not dated on screen |
| bank-holiday | cand/fdr-3.jpg | National Archives via Wikimedia Commons | 1933-03-04 | PASS — the bank-holiday week’s own photograph: the transition of March 4, 1933, two days before the proclamation |
| fdr | cand/fdr-1.jpg | National Archives via Wikimedia Commons | 1933-03-12 | PASS — Roosevelt at the microphone, March 12, 1933 |
| frb-cover | src/frb-cover-01.png | FRASER, Federal Reserve Archival System (fraser.stlouisfed.org) | 1929-11 | PASS — the issue itself |
| frb-p703-full | src/frb-p703-05.png | FRASER | 1929-11 | PASS — the ledger page itself; bands OCR-verified (ocr-verify.json) |
| frb-p703-left | cand/frb-p703-left.jpg | FRASER (crop of the verified page) | 1929-11 | PASS — distinct crop file of the same page; band B rebased to the crop and OCR-verified |
| frb-p703-right | cand/frb-p703-right.jpg | FRASER (crop of the verified page) | 1929-11 | PASS — distinct crop file; band D rebased and OCR-verified |

Pool audit: 36 assets, duplicate failures: 0 (SHA-256 exact + 16×16 perceptual hash, near-dup threshold ≤12/256 bits; the closest related pair — the FRB page vs its own column crops — sits at distance 38+).

## Not obtained (named, with fallbacks — no silent substitutes)

- **Bank of United States run photograph (B8_C4)** — the December 1930 run images are press photographs (Bettmann/Getty, NY Daily News archive), not in LOC or Commons public-domain collections; the 1914 Schwenk Bank queue at LOC was era-rejected (1914, −15y). FALLBACK: B8_C4 goes typography-led (dateline + card over the dark plate, crowd room-tone under). ESCALATION for the owner: a crowd/run photograph outside the Bank of United States, Bronx, December 11, 1930, from a press archive would restore the designed photo shot.
- **Period photograph of the Federal Reserve Bank of New York (B3_C4)** — Commons returns only modern (2013/2015) building photographs; LOC has no period view passing rights/date filters. FALLBACK: the 6% rate is carried as a ledger data card over the ledger plate.
- **US savings-bank passbook photograph (B8_C1)** — only Russian savings books and modern items surfaced in Commons/LOC. FALLBACK: the deposits pile opens on a saver’s coin macro (1884 Morgan dollar, a distinct file). ESCALATION: a 1920s American savings-bank passbook (deposit book) photograph would restore the designed shot.
- **A calm 1930 street crowd (B6_C9)** — not obtained; FALLBACK: NYSE clerks at ordinary work, c.1928 (LOC, Bain) carries the “recovery appeared imminent” beat.
- **A second trading-floor interior (B5_C5)** — the designed second floor photograph was not obtained; the shot uses the second, distinct October-1929 crowd photograph (Subtreasury steps) and its note is amended accordingly.

## Shot list (timings: flat master, word-exact ASR alignment)

### B1 — Cold open

**B1_C1** · 0.00–8.50s · photo · amount reveal · asset `floor-crowd`
- Typography: “TUESDAY, OCTOBER 29, 1929” (anchor Tuesday,, hold 8.08s ≥ 1.6s)
- Sound: ticker-v1 (tape stream starts, visible: ticker machine in frame next shot; clatter tied to the tape)
- Notes: HERO 1a. DepthFlow plate on the floor photograph; slow push.

**B1_C2** · 8.50–9.78s · data · amount reveal · asset `None`
- Typography: “16.4 MILLION SHARES” (anchor 16, hold 1.94s ≥ 1.2s); “A ONE-DAY RECORD” (anchor million., hold 1.34s ≥ 1.2s)
- Sound: ticker-v2 (clatter swells under the counter)
- Notes: HERO 1b. Counter rolls with the spoken number over the dark plate; shares figure is C10 (16.4M, displayed at source precision).

**B1_C3** · 10.62–17.32s · photo · document quote · asset `ticker-machine`
- Typography: “THE TICKER RAN HOURS BEHIND” (anchor behind, hold 5.18s ≥ 2.0s); “STILL PRINTING AT 7:45 PM” (anchor eight, hold 2.06s ≥ 2.0s)
- Sound: ticker-v3 (clatter, slowing, sparse)
- Notes: Ticker machine photo, macro push; paper tape leads the eye.

**B1_C4** · 18.40–24.92s · data · ledger compare · asset `None`
- Typography: “MONDAY — DOWN NEARLY 13%” (anchor 13, hold 4.8s ≥ 1.6s); “TUESDAY — NEARLY 12% MORE” (anchor 12, hold 2.04s ≥ 1.6s)
- Sound: stamp-v1 (first card); stamp-v2 (second card)
- Notes: Two ledger day-cards slam in sequence, muted red. Anchors C10.

**B1_C5** · 25.78–33.06s · doc · document quote · asset `newspaper-star`
- Typography: “WHERE DID ALL THE MONEY GO?” (anchor Where, hold 11.1s ≥ 2.4s, persist)
- Sound: paper-v1 (page settle)
- Notes: Evening Star front page, Oct 30 1929 (LOC). Headline WALL STREET PANIC AT END is the paper’s own; no band (headline is not body text; narration quotes no line).

**B1_C6** · 33.44–42.64s · typo · claim stack · asset `plate-dark`
- Typography: “THREE QUESTIONS WEARING ONE COAT” (anchor three, hold 6.66s ≥ 2.0s)
- Sound: bed shift: motif fragment
- Notes: Kinetic line over the dark counter plate.

**B1_C7** · 42.64–47.42s · mech · claim stack · asset `None`
- Typography: “THE PRICES” (anchor prices, hold 5.5s ≥ 1.2s); “THE LOANS” (anchor loans, hold 4.1s ≥ 1.2s); “THE DEPOSITS” (anchor deposits, hold 2.42s ≥ 1.2s)
- Sound: clink-v1 (pile 1); clink-v2 (pile 2); paper-v2 (pile 3)
- Notes: Three labeled piles build on the ledger table in spoken order. Schematic objects; no quantities yet (values arrive in B2/B6/B8).

**B1_C8** · 48.36–53.56s · typo · claim stack · asset `plate-ledger`
- Typography: “FOLLOW EACH PILE SEPARATELY” (anchor Follow, hold 5.66s ≥ 1.6s); “IT BECOMES A LEDGER.” (anchor becomes, hold 3.42s ≥ 1.6s, persist)
- Sound: motif (two-note gold, channel signature)
- Notes: Blank ledger plate (atmosphere, text-free art); the words land on the page.

### B2 — Prices and the pyramid

**B2_C1** · 54.02–54.92s · mapflow · map route · asset `us-map-a`
- Typography: “PILE ONE — THE PRICES” (anchor prices., hold 4.9s ≥ 1.6s, persist)
- Sound: whoosh-v1 (camera travel into the map)
- Notes: SERIES MOTIF: the returning period US map; camera travels to New York, the money center lights gold.

**B2_C2** · 55.58–59.36s · data · amount reveal · asset `None`
- Typography: “63 — AUGUST 1921” (anchor 63, hold 7.46s ≥ 1.2s, persist)
- Sound: tick-v1 (line drawing)
- Notes: Dow line begins at the documented 63 anchor (C02). Line between anchors is drawn plain; anchors are the data.

**B2_C3** · 59.36–66.26s · data · amount reveal · asset `None`
- Typography: “381 — SEPTEMBER 3, 1929” (anchor 381, hold 4.92s ≥ 1.6s); “SIXFOLD IN EIGHT YEARS” (anchor 381, hold 4.92s ≥ 1.6s)
- Sound: tick-v2; riser-v1 (peak)
- Notes: Line reaches the documented 381.17 peak anchor; display rounds to 381 as the source chart does (C02).

**B2_C4** · 66.26–69.62s · typo · claim stack · asset `plate-dark`
- Typography: “YOU DID NOT NEED THE MONEY.” (anchor You, hold 8.6s ≥ 2.4s, persist)
- Sound: bed: low pulse enters
- Notes: Kinetic slam over the dark plate.

**B2_C5** · 69.74–76.62s · mech · money flow · asset `None`
- Typography: “$100 OF STOCK” (anchor price, hold 4.88s ≥ 1.2s); “$10 YOUR OWN” (anchor 10, hold 5.68s ≥ 1.2s); “$90 BORROWED” (anchor borrowed, hold 4.16s ≥ 1.2s)
- Sound: clink-v3 (own coin); paper-v3 (loan slip)
- Notes: MECHANISM (Pattern 6 build): one purchase assembled — gold $10 base, ivory $90 loan slip, $100 stock certificate object on top. Typical 10% per C03 (displayed as the typical case).

**B2_C6** · 76.62–80.24s · typo · claim stack · asset `plate-dark`
- Typography: “THE STOCK ITSELF WAS THE COLLATERAL” (anchor collateral., hold 4.88s ≥ 2.4s)
- Sound: tick-v3 (tag tie-on)
- Notes: Collateral tag ties to the stock object (object continuity from B2_C5).

**B2_C7** · 80.24–83.78s · photo · amount reveal · asset `certificate`
- Typography: “AS LONG AS PRICES ROSE, THE LOAN FELT FREE” (anchor rose,, hold 11.56s ≥ 3.6s, persist)
- Sound: paper-v1
- Notes: Period stock certificate photograph, slow push.

**B2_C8** · 83.78–90.48s · data · amount reveal · asset `skyline`
- Typography: “THE WHOLE MARKET — RESEARCHERS’ ESTIMATE” (anchor estimate,, hold 5.92s ≥ 2.0s); “≈ $126 BILLION” (anchor 126, hold 2.69s ≥ 1.2s)
- Sound: riser-v2 (mountain)
- Notes: Amount reveal over the 1929 skyline. Estimated certainty (C04): ≈ + soft band styling per the data contract.

**B2_C9** · 92.62–101.12s · data · amount reveal · asset `None`
- Typography: “MARGIN LOANS — REAL BORROWED CASH” (anchor margin, hold 5.2s ≥ 2.0s); “≈ $22 BILLION” (anchor 22, hold 3.87s ≥ 1.2s)
- Sound: clink-v2 (gold base pour)
- Notes: The gold base bar forms under the price mountain silhouette. Estimated certainty (C04).

**B2_C10** · 101.12–108.36s · mech · cause chain · asset `None`
- Typography: “EVERY LOAN COULD BE CALLED” (anchor called, hold 3.1s ≥ 2.0s)
- Sound: tick-v1 (call lever tag); bed: tension holds
- Notes: MECHANISM: the full pyramid — ≈$126B ivory price tower on the ≈$22B gold loan base; a CALL tag hangs from the base. Schematic; quantities at source precision (C04).

### B3 — The turn

**B3_C1** · 108.84–113.56s · typo · claim stack · asset `plate-dark`
- Typography: “THE ECONOMY HAD ALREADY TURNED.” (anchor economy, hold 2.12s ≥ 2.0s)
- Sound: bed: motif fragment, low
- Notes: Kinetic over dark plate.

**B3_C2** · 113.56–119.42s · data · timeline · asset `None`
- Typography: “NBER BUSINESS-CYCLE DATING” (anchor Research, hold 4.52s ≥ 1.2s); “AUGUST 1929 — THE PEAK” (anchor August, hold 7.12s ≥ 1.6s, persist)
- Sound: stamp-v3 (peak marker)
- Notes: Timeline strip: the peak marker lands at August 1929 (C01).

**B3_C3** · 119.42–124.58s · data · timeline · asset `None`
- Typography: “THE RECESSION BEGAN BEFORE THE CRASH” (anchor recession, hold 5.02s ≥ 2.4s)
- Sound: tick-v2
- Notes: Timeline extends one month; the crash marker sits AFTER the peak marker — order is the argument (C01).

**B3_C4** · 124.58–132.52s · data · amount reveal · asset `plate-ledger`
- Typography: “DISCOUNT RATE — 6%” (anchor 6, hold 1.86s ≥ 1.2s)
- Sound: paper-v2
- Notes: FALLBACK (recorded): no period photograph of the Federal Reserve Bank of New York was obtained in PD sources (Commons returns only modern building photos) — the rate is carried as a ledger data card over the ledger plate. Rate per C05.

**B3_C5** · 132.52–136.70s · photo · document quote · asset `babson`
- Typography: “SEPTEMBER 5, 1929” (anchor September, hold 4.1s ≥ 1.2s)
- Sound: paper-v3
- Notes: Babson portrait plate (Bain News Service, LOC via Commons), gentle drift envelope (portrait, L355).

**B3_C6** · 136.70–143.14s · typo · document quote · asset `plate-parchment`
- Typography: ““A CRASH IS COMING, AND IT MAY BE TERRIFIC.”” (anchor crash, hold 5.92s ≥ 3.6s); “ROGER BABSON, SEPTEMBER 5, 1929” (anchor terrific., hold 4.26s ≥ 2.0s); “IT DIPPED, RECOVERED — AND MOCKED HIM.” (anchor The, hold 3.18s ≥ 2.4s)
- Sound: tick-v3
- Notes: Verbatim quote (C06, substring-verified at Text Lock) set as a document quote on the parchment plate.

**B3_C7** · 143.14–148.96s · photo · document quote · asset `fisher`
- Typography: “MID-OCTOBER 1929” (anchor mid-October,, hold 4.74s ≥ 1.2s)
- Sound: paper-v1
- Notes: Fisher portrait plate (Bain News Service), gentle drift.

**B3_C8** · 148.96–155.58s · typo · document quote · asset `plate-parchment`
- Typography: ““WHAT LOOKS LIKE A PERMANENTLY HIGH PLATEAU.”” (anchor permanently, hold 5.44s ≥ 2.8s); “IRVING FISHER, MID-OCTOBER 1929” (anchor quoted, hold 1.88s ≥ 1.6s)
- Sound: tick-v2
- Notes: Verbatim quote (C07, substring-verified).

**B3_C9** · 155.58–157.66s · typo · claim stack · asset `plate-dark`
- Typography: “BABSON WAS RIGHT.” (anchor right., hold 1.54s ≥ 1.2s)
- Sound: stamp-v1 (verdict)
- Notes: Two-second cue; the slam lands on the word.

**B3_C10** · 157.66–165.82s · mech · cause chain · asset `None`
- Typography: “LOANS CALLABLE AT ANY HOUR” (anchor loans, hold 2.7s ≥ 2.0s)
- Sound: bed: tension, low
- Notes: The pyramid object returns, darker (object continuity; code-drawn, not a repeated image).

### B4 — Black Thursday and the pool

**B4_C1** · 166.26–171.26s · photo · amount reveal · asset `crowd-outside`
- Typography: “THURSDAY, OCTOBER 24” (anchor Thursday,, hold 5.78s ≥ 1.2s); “DOWN 11% AT THE OPEN” (anchor dropped, hold 5.16s ≥ 2.0s, persist)
- Sound: ticker-v1 (clatter returns); crowd-bed (room tone, low)
- Notes: Crowd outside the Exchange, Oct 1929 (NARA via Commons). Fall at the open per C08.

**B4_C2** · 172.84–176.06s · photo · amount reveal · asset `tape-pile`
- Typography: “12.9 MILLION SHARES” (anchor 12.9, hold 2.8s ≥ 1.2s)
- Sound: ticker-v2 (dense clatter)
- Notes: Tape and paper: the record day (C08).

**B4_C3** · 176.06–180.08s · typo · claim stack · asset `plate-dark`
- Typography: “BROKERS QUOTED PRICES THAT NO LONGER EXISTED” (anchor brokers, hold 9.04s ≥ 2.8s, persist)
- Sound: ticker-v3 (clatter thins)
- Notes: Kinetic over dark plate; the ticker is hours behind (C08).

**B4_C4** · 180.64–186.74s · photo · split compare · asset `morgan-bank`
- Typography: “MORGAN” (anchor Morgan,, hold 4.3s ≥ 1.2s); “CHASE” (anchor Chase, hold 3.64s ≥ 1.2s); “NATIONAL CITY” (anchor National, hold 3.24s ≥ 1.2s)
- Sound: door-v1 (meeting door); paper-v2
- Notes: 23 Wall Street (1914 photograph). The three bank labels attach in spoken order (C09).

**B4_C5** · 186.74–189.90s · typo · cause chain · asset `plate-dark`
- Typography: “THEY SPENT REAL MONEY TO DEFEND A PRICE” (anchor money, hold 13.7s ≥ 3.2s, persist)
- Sound: clink-v1 (real money)
- Notes: The 1907 rhyme stated in words.

**B4_C6** · 190.30–201.86s · photo · amount reveal · asset `whitney`
- Typography: “$205 A SHARE” (anchor 205, hold 6.66s ≥ 1.2s); “25,000 SHARES OF U.S. STEEL” (anchor 25,000, hold 5.3s ≥ 2.0s)
- Sound: crowd-bed (floor hush); stamp-v2 (the bid)
- Notes: Whitney portrait plate (Senate-committee photograph, LOC via Commons). Bid per C09 — exact documented figures.

**B4_C7** · 201.86–203.12s · typo · claim stack · asset `plate-dark`
- Typography: “IT WORKED.” (anchor worked., hold 7.3s ≥ 1.2s, persist)
- Sound: riser-v1 (brief lift)
- Notes: Same bid at the other posts, then the two-word verdict.

**B4_C8** · 203.12–209.34s · data · ledger compare · asset `None`
- Typography: “THURSDAY’S CLOSE — DOWN BARELY 2%” (anchor 2, hold 5.04s ≥ 2.0s)
- Sound: tick-v3
- Notes: Day line: open −11% vs close −2% — two documented anchors (C08/C09), nothing between.

**B4_C9** · 209.34–218.22s · photo · cause chain · asset `operators`
- Typography: “THE LOANS WERE STILL THERE.” (anchor cash, hold 7.74s ≥ 2.0s); “OVER THE WEEKEND, THE MARGIN CALLS WENT OUT” (anchor margin, hold 7.16s ≥ 3.2s, persist)
- Sound: tick-v1 (switchboard plugs, tied to the visible switchboard)
- Notes: Telephone switchboard, 1920s: the calls going out (waiver-recorded timing at Text Lock).

### B5 — The spiral

**B5_C1** · 218.22–223.06s · typo · document quote · asset `telegram`
- Typography: “PUT UP MORE CASH — OR WE SELL YOUR STOCK TODAY.” (anchor Put, hold 8.0s ≥ 4.0s, persist)
- Sound: tick-v2 (telegraph key, tied to the telegram office photo)
- Notes: The margin call as a telegram card over the telegraph-office photograph. The words are the narration’s own definition (C03 mechanic).

**B5_C2** · 223.60–228.34s · photo · cause chain · asset `telephones`
- Typography: “MONDAY, OCTOBER 28” (anchor Monday,, hold 4.64s ≥ 1.2s)
- Sound: ticker-v1; telephones-bed (office tone)
- Notes: Brokers at telephones: investors could not put up the cash.

**B5_C3** · 228.34–233.28s · photo · cause chain · asset `board-room`
- Typography: “THE BROKERS SOLD FOR THEM” (anchor sold, hold 4.5s ≥ 2.0s)
- Sound: ticker-v2 (selling wave)
- Notes: Brokerage board room: everyone selling at once.

**B5_C4** · 233.36–238.12s · data · ledger compare · asset `None`
- Typography: “MONDAY — DOWN NEARLY 13%” (anchor nearly, hold 4.28s ≥ 1.6s); “TUESDAY — NEARLY 12% MORE” (anchor 12, hold 3.66s ≥ 1.6s, persist)
- Sound: stamp-v1; stamp-v2; ticker-v3 (peak clatter)
- Notes: The two day-cards return larger (visual rhyme with B1_C4, code-drawn). Volume C10.

**B5_C5** · 238.12–239.70s · photo · amount reveal · asset `floor-crowd-2`
- Typography: “16.4 MILLION SHARES” (anchor 16, hold 2.02s ≥ 1.2s)
- Sound: ticker-v1 (full roar, then cut)
- Notes: Second floor photograph (distinct file from B1_C1): Black Tuesday’s floor at full stretch. No text — the picture carries it.

**B5_C6** · 240.82–246.02s · typo · claim stack · asset `plate-dark`
- Typography: “FORCED SELLING DOES NOT CARE WHAT A STOCK IS WORTH.” (anchor Forced, hold 5.54s ≥ 4.0s); “IT CARES WHAT THE LOAN IS WORTH.” (anchor It, hold 10.56s ≥ 2.8s, persist)
- Sound: bed: pulse; tick-v3 (single, hard, on LOAN)
- Notes: The two lines stack (upper, then center; LOAN lands gold). Both are the spoken sentences, revealed word-by-word with the voice (read-along).

**B5_C7** · 246.36–254.36s · mech · cause chain · asset `None`
- Typography: “A SALE LOWERS PRICES” (anchor sale, hold 7.8s ≥ 1.6s); “LOWER PRICES TRIGGER NEW CALLS” (anchor triggered, hold 4.96s ≥ 2.0s); “NEW CALLS FORCE NEW SALES” (anchor forced, hold 2.16s ≥ 2.0s)
- Sound: tick-v1; tick-v2; tick-v3 (the loop’s three stations)
- Notes: MECHANISM: the spiral as a three-station loop; each station lights as its clause is spoken (cause → transmission → consequence). Mechanism per C03; no quantities — SCHEMATIC.

**B5_C8** · 254.36–254.36s · mech · cause chain · asset `None`
- Typography: “AND AROUND AGAIN” (anchor sales., hold 1.54s ≥ 1.2s)
- Sound: riser-v2 (loop accelerates)
- Notes: The return pulse travels the loop once more, faster. Same code object as B5_C8 (continuity, not a repeated image).

**B5_C9** · 254.94–260.12s · data · amount reveal · asset `None`
- Typography: “BY MID-NOVEMBER — NEARLY HALF GONE” (anchor half, hold 3.4s ≥ 2.0s)
- Sound: bed: falls away
- Notes: Dow line resumes: 381 anchor to the mid-November “almost half” state (C11) — displayed as the source words it, no invented point value.

**B5_C10** · 260.66–271.38s · typo · claim stack · asset `plate-ledger`
- Typography: “PILE ONE — THE PRICES — HAD COLLAPSED.” (anchor collapsed., hold 9.32s ≥ 2.4s); “NOW FOLLOW PILE TWO: THE LOANS.” (anchor loans., hold 5.66s ≥ 2.4s)
- Sound: motif (chapter turn)
- Notes: Chapter turn on the ledger plate.

### B6 — The ledger

**B6_C1** · 272.02–277.46s · doc · document quote · asset `frb-cover`
- Typography: “FEDERAL RESERVE BULLETIN — NOVEMBER 1929” (anchor November, hold 5.52s ≥ 2.0s)
- Sound: paper-v1 (the Bulletin opens)
- Notes: The Bulletin opens: cover page, then a page-turn crossfade to printed p. 703 in full within the same shot; the camera settles on the left column. No band yet — lines are banded as they are spoken in the following shots. Two distinct page files, one shot.

**B6_C2** · 278.40–286.64s · doc · ledger compare · asset `frb-p703-full`
- Typography: “OUTSIDE LENDERS — $2.0 BILLION OUT” (anchor 2, hold 2.89s ≥ 2.0s)
- Sound: paper-v3; stamp-v3 (ledger line written)
- Notes: BAND A: exactly the spoken sentence’s lines (nonbank lenders −$2,000,000,000). Ledger card writes the line in muted red (money out). C12.

**B6_C3** · 287.54–294.22s · doc · ledger compare · asset `frb-p703-left`
- Typography: “NEW YORK CITY BANKS — $1.0 BILLION IN” (anchor 1, hold 4.21s ≥ 2.8s)
- Sound: clink-v1 (money in); stamp-v1
- Notes: BAND B: exactly the spoken phrase’s lines (“while loans by New York City banks for their own account increased by $1,000,000,000”), per-line OCR boxes. Left-column crop (distinct file). Ledger line in teal (money in). C12.

**B6_C4** · 295.16–300.08s · data · ledger compare · asset `None`
- Typography: “ALL SECURITY LOANS — OCTOBER” (anchor loans, hold 5.02s ≥ 1.6s); “− $2.4 BILLION IN ONE MONTH” (anchor 2.4, hold 3.44s ≥ 2.0s)
- Sound: stamp-v2 (total ruled)
- Notes: The ledger card totals the month (C12). The page’s own −$2.4B band is proven in the sample ProofDoc composition (evidence), keeping the episode’s page file to one narrative use per crop.

**B6_C5** · 300.88–308.54s · doc · ledger compare · asset `frb-p703-right`
- Typography: “FED OF NEW YORK — $150 MILLION LENT” (anchor 150, hold 4.74s ≥ 2.8s); “+$150 MILLION IN BONDS BOUGHT” (anchor bought, hold 3.16s ≥ 2.0s)
- Sound: clink-v2; clink-v3
- Notes: BAND D: the FRBNY sentence’s lines, right column (distinct crop file). Pattern 5 (the Window) in ledger form: reserves move to member banks. C13.

**B6_C6** · 309.70–316.68s · data · split compare · asset `None`
- Typography: “THE BANKS AT THE CENTER STAYED OPEN” (anchor banks, hold 3.32s ≥ 2.8s)
- Sound: bed: first warmth
- Notes: Split compare payoff: prices collapsed / loans called home / center banks open — the three piles, separated at last (C14).

**B6_C7** · 317.14–320.64s · typo · claim stack · asset `plate-dark`
- Typography: “THE STOCK MARKET HAD COLLAPSED.” (anchor collapsed., hold 3.5s ≥ 2.0s); “THE BANKING SYSTEM HAD NOT.” (anchor banking, hold 2.32s ≥ 2.0s)
- Sound: stamp-v3 (first line); motif fragment (second line, gold)
- Notes: Two-beat kinetic pair; the second line lands gold.

**B6_C8** · 321.40–326.18s · photo · timeline · asset `crowd-calm`
- Typography: “FALL 1930 — RECOVERY IMMINENT” (anchor recovery, hold 2.18s ≥ 1.6s)
- Sound: bed: calm street tone
- Notes: A calm 1930 street/exchange crowd (distinct file from B4_C1). C15.

**B6_C9** · 326.64–331.24s · typo · claim stack · asset `plate-dark`
- Typography: “THE GREAT DEPRESSION WAS NOT MADE IN OCTOBER 1929.” (anchor The, hold 4.16s ≥ 3.6s)
- Sound: bed: holds, unresolved
- Notes: The beat’s thesis, word-synced.

### B7 — The legend

**B7_C1** · 332.64–338.58s · photo · claim stack · asset `building-windows`
- Typography: “THE CRASH’S MOST FAMOUS IMAGE” (anchor famous, hold 3.56s ≥ 2.0s)
- Sound: wind-bed (high, thin)
- Notes: A period office facade; the camera tilts up the windows. No person, no fall — the image is the myth’s, handled as an image.

**B7_C2** · 338.58–341.38s · typo · claim stack · asset `plate-dark`
- Typography: “IT DID NOT HAPPEN.” (anchor it, hold 11.82s ≥ 1.6s, persist)
- Sound: stamp-v1 (denial)
- Notes: The refutation lands in two slams (C16).

**B7_C3** · 341.74–350.08s · data · document quote · asset `None`
- Typography: “GALBRAITH WENT THROUGH THE DEATH RECORDS” (anchor records:, hold 7.14s ≥ 2.4s); “OCT–NOV 1929: AMONG THE YEAR’S LOWEST” (anchor lowest, hold 2.42s ≥ 2.4s)
- Sound: paper-v1 (records)
- Notes: Ledger-style record card (C16).

**B7_C4** · 350.72–360.08s · data · ledger compare · asset `None`
- Typography: “MANHATTAN SUICIDES — FOUR WEEKS” (anchor suicides, hold 5.76s ≥ 1.6s); “1929 — 44” (anchor 44, hold 6.88s ≥ 1.2s); “1928 — 53” (anchor 53, hold 3.16s ≥ 1.2s)
- Sound: tick-v1; tick-v2 (the two counts)
- Notes: Two documented counts, compared (C16). Bars share one scale.

**B7_C5** · 360.08–371.25s · data · timeline · asset `None`
- Typography: “17.0 PER 100,000 — 1929” (anchor 17, hold 8.25s ≥ 1.6s); “21.3 — 1932” (anchor 21, hold 4.76s ≥ 1.2s)
- Sound: bed: darkens
- Notes: Two anchors only (C16); the climb is dated to the Depression years, not the crash week.

**B7_C6** · 371.25–378.75s · typo · claim stack · asset `headlines`
- Typography: “A LEGEND NEEDS A DATE.” (anchor legend, hold 9.28s ≥ 2.0s, persist)
- Sound: paper-v2
- Notes: Over the headlines crowd photograph.

**B7_C7** · 379.15–385.95s · typo · claim stack · asset `plate-ledger`
- Typography: “DEBTS THAT SURVIVED THE PRICES” (anchor debts, hold 4.88s ≥ 2.0s)
- Sound: stamp-v2 (entered in the ledger)
- Notes: The cost ledger opens on the ledger plate — bridge into pile three.

### B8 — Pile three: the deposits

**B8_C1** · 386.75–392.77s · photo · amount reveal · asset `coins-2`
- Typography: “PILE THREE — THE DEPOSITS” (anchor deposits, hold 4.92s ≥ 1.6s)
- Sound: paper-v3 (passbook opens); motif fragment
- Notes: FALLBACK (recorded): a US savings-passbook photograph was not obtained in PD sources (only Russian savings books and modern items surfaced) — the pile opens on a saver’s coin macro (Morgan dollar, distinct file): saved money, coin by coin. Escalated by name in the design doc.

**B8_C2** · 392.79–400.27s · mapflow · map route · asset `us-map-b`
- Typography: “NOVEMBER 1930 — CALDWELL & COMPANY, NASHVILLE” (anchor Caldwell, hold 5.9s ≥ 2.0s)
- Sound: whoosh-v2 (map travel south)
- Notes: MAP FLOW: second period US map (distinct edition). Nashville lights; the South is the new region.

**B8_C3** · 400.27–400.27s · mapflow · map route · asset `us-map-b`
- Typography: “AFFILIATES FELL — THEN SCORES OF BANKS” (anchor dragged, hold 2.48s ≥ 2.4s)
- Sound: tick-v1 (Knoxville); tick-v2 (Louisville); bed: spread
- Notes: Documented pulses only along the documented affiliate links (Nashville–Knoxville, Nashville–Louisville, C17); the wider cascade is a soft regional wash (schematic), per the data contract. Same map file as B8_C2 — one continuous map shot in two design cues (counted once in the pool; see design doc note).

**B8_C4** · 400.71–407.23s · typo · amount reveal · asset `plate-dark`
- Typography: “DECEMBER 11, 1930” (anchor December, hold 6.86s ≥ 1.2s); “FOURTH-LARGEST BANK IN NEW YORK” (anchor fourth, hold 3.48s ≥ 2.0s)
- Sound: crowd-bed (dense, anxious); door-v2 (the doors close)
- Notes: FALLBACK (recorded): the Bank of United States run photographs are press-archive images, not in LOC/Commons PD collections (searched both, plus the 1914 Schwenk queue — era-rejected). The shot goes typography-led: dateline + card over the dark plate, crowd room-tone under. Escalated by name in the design doc. C18.

**B8_C5** · 407.71–409.65s · typo · claim stack · asset `plate-dark`
- Typography: “NOW THE FEAR CHANGED ADDRESS.” (anchor Now, hold 2.2s ≥ 2.0s)
- Sound: bed: address changes — motif inverted
- Notes: Kinetic pivot.

**B8_C6** · 409.91–412.47s · typo · claim stack · asset `plate-dark`
- Typography: “NOT WHAT THEIR STOCKS WERE WORTH —” (anchor no, hold 8.02s ≥ 2.4s, persist)
- Sound: tick-v3
- Notes: First half of the question pair.

**B8_C7** · 412.65–418.09s · photo · cause chain · asset `queue-line`
- Typography: “WHETHER THEIR BANK WOULD OPEN TOMORROW” (anchor bank, hold 4.76s ≥ 2.4s)
- Sound: crowd-bed (queue murmur)
- Notes: Depositors in line: they went to find out in person, all at once.

**B8_C8** · 418.09–424.13s · mech · cause chain · asset `None`
- Typography: “A BANK CANNOT PAY EVERY DEPOSITOR ON THE SAME DAY.” (anchor cannot, hold 5.26s ≥ 4.0s); “NOT FRAUD. ARITHMETIC.” (anchor arithmetic., hold 5.36s ≥ 1.2s, persist)
- Sound: clink-v1 (coins run out); stamp-v3 (shutter)
- Notes: MECHANISM (Pattern 1, The Counter): claims wall of deposit slips vs the vault’s coin stack; the queue drains the coins while most slips stay pinned. Ratio is illustrative (no bank-specific figure is sourced) — hatched fills + ILLUSTRATIVE stamp per the data contract.

**B8_C9** · 424.13–428.29s · data · money flow · asset `None`
- Typography: “THE RUNS SPREAD — CASH WAS HOARDED” (anchor runs, hold 3.52s ≥ 2.4s)
- Sound: bed: circulation slows
- Notes: Money-stock gauge introduced full; it falls in the next shot (C19).

**B8_C10** · 428.29–434.45s · data · money flow · asset `coins`
- Typography: “MONEY SUPPLY — DOWN NEARLY 30%” (anchor 30, hold 4.9s ≥ 2.0s); “FALL 1930 → WINTER 1933” (anchor winter, hold 2.1s ≥ 1.6s)
- Sound: clink-v2 (coins into a drawer, hoarded)
- Notes: The gauge falls between the two documented endpoints (C19); coin macro as the hoard visual.

**B8_C11** · 434.79–439.62s · photo · amount reveal · asset `bank-closed`
- Typography: “≈ 9,000 BANKS SUSPENDED” (anchor 9,000, hold 3.45s ≥ 1.2s)
- Sound: door-v1 (one more door)
- Notes: A closed bank door; the count is the source’s own “about” (C20) — ≈ styling.

**B8_C12** · 440.08–447.86s · data · amount reveal · asset `vault`
- Typography: “≈ $1.3 BILLION — DEPOSITORS’ LOSSES” (anchor 1.3, hold 6.85s ≥ 1.6s); “NO DEPOSIT INSURANCE” (anchor insurance., hold 1.52s ≥ 1.2s)
- Sound: bed: vault hush
- Notes: The empty vault behind the loss figure (C20, “about” figures).

**B8_C13** · 448.48–453.86s · photo · amount reveal · asset `soup-kitchen`
- Typography: “24.9% UNEMPLOYED — 1933” (anchor 24.9, hold 4.48s ≥ 1.2s); “ONE WORKER IN FOUR” (anchor one, hold 2.84s ≥ 1.6s)
- Sound: crowd-bed (soup line, quiet)
- Notes: Unemployed men at the Chicago soup kitchen, February 1931 (NARA). Rate is the 1933 average (C21).

**B8_C14** · 454.98–465.54s · typo · claim stack · asset `unemployed`
- Typography: “THE COST WAS BORNE BY THE DEPOSITORS — AND THE JOBLESS.” (anchor depositors, hold 6.02s ≥ 4.0s)
- Sound: bed: resolves, somber
- Notes: The beat’s verdict over the unemployed photograph (designed card summarizing the spoken sentence).

### B9 — Who profited

**B9_C1** · 466.96–471.96s · typo · ledger compare · asset `plate-ledger`
- Typography: “AND WHO PROFITED?” (anchor profited?, hold 5.24s ≥ 1.2s); “THE COLUMN IS ALMOST EMPTY.” (anchor column, hold 2.16s ≥ 2.0s)
- Sound: paper-v1 (ledger page turns)
- Notes: The profit column of the ledger: ruled, and empty.

**B9_C2** · 472.46–476.34s · data · split compare · asset `None`
- Typography: “THE POOL BOUGHT AT $205” (anchor cash, hold 2.56s ≥ 2.0s)
- Sound: clink-v3 (the pool’s cash)
- Notes: HERO 3 build: the pool’s purchase line is drawn at the documented $205 bid (C09).

**B9_C3** · 476.34–482.22s · data · split compare · asset `None`
- Typography: “BY TUESDAY — UNDERWATER” (anchor Tuesday,, hold 6.6s ≥ 1.2s); “DOWN NEARLY A QUARTER IN TWO DAYS” (anchor quarter, hold 4.62s ≥ 2.8s)
- Sound: riser-v2 reversed (the line sinks); bed: sub-bass drop
- Notes: HERO 3: the market line falls through the pool’s line; below the crossing, the frame’s lower half takes the water tint — the purchases are underwater like everyone else’s (C09+C10 arithmetic, waiver W7 recorded at Text Lock).

**B9_C4** · 483.30–487.46s · typo · claim stack · asset `plate-dark`
- Typography: “A FALLING MARKET PAYS THEM BY DESIGN.” (anchor falling, hold 12.04s ≥ 2.8s, persist)
- Sound: tick-v1
- Notes: Short sellers: the mechanism truth (C24).

**B9_C5** · 487.50–497.66s · typo · document quote · asset `plate-parchment`
- Typography: “THEIR FAMOUS FORTUNES REST ON MEMOIRS AND LEGEND” (anchor memoirs, hold 8.5s ≥ 3.2s); “NOT ON RECORDS THAT SURVIVE CHECKING” (anchor records, hold 6.74s ≥ 2.4s)
- Sound: paper-v2
- Notes: The evidence boundary, stated on screen (C24).

**B9_C6** · 497.66–508.26s · data · timeline · asset `None`
- Typography: “41.22 — JULY 8, 1932” (anchor 41.22, hold 3.78s ≥ 1.6s); “89% BELOW THE PEAK” (anchor 89, hold 2.26s ≥ 1.6s)
- Sound: bed: long fall
- Notes: The Dow line completes its fall to the documented bottom (C22).

**B9_C7** · 508.26–515.12s · data · timeline · asset `None`
- Typography: “381 AGAIN — NOVEMBER 1954” (anchor 381, hold 5.74s ≥ 1.6s); “TWENTY-FIVE YEARS.” (anchor years., hold 1.44s ≥ 1.2s)
- Sound: tick-v2 (1954 marker)
- Notes: The timeline stretches to 1954 (C22).

**B9_C8** · 515.12–521.66s · typo · claim stack · asset `bank-closed-2`
- Typography: “THE DEPOSITORS OF 9,000 BANKS
WERE NEVER MADE WHOLE.” (anchor depositors, hold 4.28s ≥ 3.6s)
- Sound: door-v2 (soft, final)
- Notes: A second closed-bank photograph (distinct file from B8_C11).

### B10 — The answer and the hook

**B10_C1** · 521.66–527.94s · typo · claim stack · asset `plate-dark`
- Typography: “SO: WHERE DID THE MONEY GO?” (anchor So, hold 6.28s ≥ 2.4s); “MOST OF IT NEVER EXISTED AS MONEY.” (anchor Most, hold 3.82s ≥ 2.8s)
- Sound: motif fragment
- Notes: The question returns, and the first answer lands.

**B10_C2** · 527.94–534.88s · mech · amount reveal · asset `None`
- Typography: “≈ $126 BILLION — A PRICE” (anchor price, hold 5.76s ≥ 1.6s)
- Sound: paper-v3 (the tag)
- Notes: The price tag object returns (continuity with B2_C8/C10): the last trade, multiplied by every share.

**B10_C3** · 534.88–536.14s · mech · amount reveal · asset `None`
- Typography: “REPRICED” (anchor changed., hold 2.36s ≥ 1.2s)
- Sound: stamp-v1 (REPRICED stamp)
- Notes: When the last trade changed, the tag is stamped REPRICED. Same code object as B10_C2.

**B10_C4** · 536.30–539.98s · typo · claim stack · asset `plate-dark`
- Typography: “NOTHING BURNED.” (anchor burned., hold 4.48s ≥ 1.2s); “NOTHING WAS STOLEN.” (anchor stolen., hold 3.18s ≥ 1.2s); “IT WAS REPRICED.” (anchor repriced., hold 1.76s ≥ 1.2s)
- Sound: stamp-v2; stamp-v3; stamp-v1 (three stamps, never the same take twice in a row)
- Notes: The three-beat slam trio; each lands on its spoken word.

**B10_C5** · 540.94–548.34s · data · money flow · asset `None`
- Typography: “THE BORROWED MONEY WENT HOME” (anchor home:, hold 6.84s ≥ 2.0s); “−$2.0 BILLION IN A SINGLE MONTH” (anchor two, hold 5.9s ≥ 2.4s)
- Sound: clink-v2 (gold path home)
- Notes: Ledger reprise: the October line from B6, now as the answer’s second pile (C12). Code-drawn card; no image repeats.

**B10_C6** · 548.74–559.56s · photo · cause chain · asset `smalltown-bank`
- Typography: “THE DEPOSITS DIED LAST — AND WORST” (anchor died, hold 8.28s ≥ 2.4s)
- Sound: bed: three-year toll, sparse
- Notes: A small-town bank of the era: banks that a rumor could kill.

**B10_C7** · 559.56–568.10s · photo · timeline · asset `bank-holiday`
- Typography: “MARCH 1933” (anchor March, hold 7.98s ≥ 1.2s)
- Sound: door-v1 (doors, nationwide)
- Notes: Bank-holiday America (fallback: fdr photo moves here and C8 uses the holiday sign detail).

**B10_C8** · 568.10–568.10s · photo · document quote · asset `fdr`
- Typography: “FRANKLIN ROOSEVELT — THE NEW PRESIDENT” (anchor Roosevelt,, hold 3.38s ≥ 2.0s)
- Sound: paper-v1
- Notes: Roosevelt, March 1933 (NARA).

**B10_C9** · 569.18–581.42s · typo · claim stack · asset `plate-dark`
- Typography: “NEXT — MARCH 1933: WHICH BANKS REOPEN?” (anchor reopen,, hold 9.41s ≥ 2.4s)
- Sound: motif (unresolved fifth, channel signature)
- Notes: HOOK (lever 12): the end card plants the bank-holiday episode’s question inside the final ~20 s (reveals at B10_S10, ~569 s; holds through the end). Narration already speaks the question; the card is its visual form.
