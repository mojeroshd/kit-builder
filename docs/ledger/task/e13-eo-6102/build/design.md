# E13 — Gate 4 design (EO 6102, 1933)

Status: design for the scene/sample stage, written 2026-12-02 from
the locked narration (digest dac39084…), the sealed voice (master
583.91 s, sha c813ef59…) and the sealed alignment. Item-9
cross-check before any cue work: sha256 of the corrected-ASR source
stream (runtime voice/asr-words.json) =
d65b4bd9354561356adf2cc7a17d811970d437845db8819abf1498b74a0d5c519ce26b13
== the sealed alignment's asr_sha256 — PASS (see build/make_cues.py
log; E12's record carried this defect, E13's does not).

Grammar (frozen validator, read before designing): KineticStatement,
NumberCard and the chart templates REQUIRE a real visual backing —
asset-less typography shots cannot validate. Every shot below carries
a distinct pool asset; no image repeats (obverse/reverse faces and
region crops are distinct pool assets, E11/E12 precedent). The single
QuoteCard is asset-less: the frozen QuoteCard plate is centred and
cannot clear a full-frame photograph's face, and E12's S42 ruling —
after its portrait backing failed the face gate with no adjudication
path — settled the bare card on the series' banked black-gold
backdrop as the designed path. E13 follows it exactly (reveal starts
≤0.5 s in, per the validator's asset-less cap). The EndCard is
asset-less (E12 precedent).

Heroes (D1): S01 the order itself (EO 6102 p.1, banded §2); S25 the
Campbell holding page (the requisition power sat with the Secretary
alone); S51 the Bullion Depository full-bleed. Series motif (D2): the
period map returns once (S17) and the ledger frame carries the Ledger
section. Flows (D3): the member-bank → Reserve Bank chain is drawn on
the districts map (S17 MapShot), never as boxes. (Fix round
2026-12-03: S17's drawn polyline was REMOVED — the 12-point
chain read as a meaningless zigzag and the muted-probe route
question failed outright; the flow is now carried by the map
itself under the narration, the form the MapShot contract
declares optional. See the S17 entry.)

## Per-section plan (60 entries: 59 content shots + EndCard)

### The Exhibit (cues 001–006, 0.0–53.2 s)
- S01 DocPage 001 — doc-eo6102-p1, BANDED §2 delivery command. HERO.
- S02 KineticStatement 002 — photo-indian-eagle (a gold coin, held).
- S03 KineticStatement 003 — photo-gold-cert-20 (the paper gold ordered in).
- S04 DocPage 004 — doc-eo6102-p3, BANDED §9 penalty (the cue speaks
  "ten thousand dollars… ten years" verbatim).
- S05 KineticStatement 005 — doc-postdispatch-19330405 (REVISED at
  the stills stage, owner decision 2026-12-02: the St. Louis
  Post-Dispatch front page of April 5, 1933 — the day the order was
  signed — printing the order's full text under the headline
  "PRESIDENT FORBIDS HOLDING GOLD OR CERTIFICATES OF GOLD IN EXCESS
  OF $100". Cue 005's own words introduce a document; the shot now
  shows one. Form: KineticStatement over the full page (the frozen
  DocPage grammar centres its zoom target, so it cannot aim at the
  top-left headline without an excerpt crop that would hide the
  page; the episode's full-document KS form — S10, S24 — carries
  it instead), focal on the masthead/headline band, plate low so
  the headline stays visible. Rights: evidence use inside the
  video only, never thumbnail/promotion — the pool record carries
  the note verbatim. REFRAMED at the Gate 4 cold-review fix round
  (2026-12-03): the first framing took the page's top strip
  full-width — the gold headline's left edge clipped at the frame
  edge while the unrelated mayor headline and portrait sat
  complete at equal weight (frame-verified on the final still;
  the cold reviewer flagged the same frame). Focal moved to the
  gold story block (0.17, 0.085) and a camera override
  (1.02/+1 → 1.18/+9, both ends on the line scale = 1 + 0.02·tx)
  pins the window's left edge to the page's left edge while the
  right edge tightens to 0.85 of the page: the gold headline —
  complete, with margin — the penalty subhead and the "Text of
  President's Order" column dominate; the mayor headline is cut
  mid-line at the right edge and its portrait is cropped by the
  frame bottom. Same asset, framing/focal/camera only.)
- S05b KineticStatement 006 — photo-double-eagle-1908-rev (the
  auditor's-ledger programme line, over the eagle side of the money
  it governed; split from S05 at the cue boundary — no token split,
  no band re-grounding: S05 carried no band).

### The Question (007–012, 53.2–99.5 s)
- S06 PhotoCard 007 — photo-bank-run (Guardian Trust / National City,
  Detroit, Feb. 1933; the file is 587×477 → PhotoCard only, never
  full-bleed).
- S07 DocPage 008 — doc-bulletin-review (Federal Reserve Bulletin,
  Apr. 1933, p.209: the $1,225,000,000 return flow, $645,000,000 of it
  gold coin and gold certificates).
- S08 NumberCard 009 — $760,000,000 over doc-bulletin-760 (Bulletin
  p.213: "On March 31 the total amount of gold and gold certificates
  outside the Treasury and the Federal reserve banks was
  $760,000,000" — printed on the page; the same page reprints the order).
- S09 KineticStatement 010 — photo-fdr-fireside (the double
  question posed over Roosevelt at the first fireside-chat
  microphones; groups mode — the short cue's own tail is too
  tight for words mode).
- S09b KineticStatement 011+012 — doc-res-preamble (the question's
  two halves over the preamble of the June 5, 1933 joint
  resolution, 48 Stat. 112 — Congress rehearsing the emergency
  the question asks about). Split at the validator's statement
  caps (40 words / 220 chars per statement).

### The Rules (013–024, 99.5–180.6 s)
- S10 KineticStatement 013+014 — doc-eba-p2 (Emergency Banking Act
  printed p.2: the §11(n) delivery machinery; marginalia "Hoarding,
  etc., deemed an offense. Penalty.").
- S11 DocPage 015 — doc-eba-p1, unbanded (the frozen measurer
  merges this DJVU statute page's whole Title I block into a single
  inventory box, so no §2 band can be grounded — framed page
  presentation, reason recorded in bands-plan.md; the §5(b) amendment
  text — "export, hoarding, melting, or earmarking of gold or silver
  coin or bullion or currency" — is the page's lower block).
- S12 KineticStatement 016 — photo-gold-cert-20-rev (March 6, the
  bank holiday and the bar on paying out gold — over the orange
  reverse of the $20 gold certificate).
- S12b KineticStatement 017+018 — doc-eo6073 (March 10, the end of
  the banks' redemption of gold certificates, and 6102 as the
  third step — over the first page of Executive Order 6073
  itself, March 10, 1933, as printed in the appendix to the
  respondent's brief in Norman, 294 U.S. 240: the Secretary
  licensing member banks to reopen, applications through the
  Federal Reserve Banks). Split at the statement caps.
- S13 KineticStatement 019+020+021 — photo-gold-escort (the definition
  of hoarding over gold moving through the recognized channels, under
  motorcycle escort).
- S14 KineticStatement 022+023 — photo-double-eagle-1907 (the $100 and
  collector exemptions over a 1907 high-relief double eagle — the coin
  a collector could lawfully keep).
- S15 DocPage 024 — doc-eo6102-p2, BANDED §4 payment term; the cue's
  "$20.67 in practice" tail rides the same page.

### The Machine (025–032, 180.6–243.8 s)
- S16 KineticStatement 025+026+027 — photo-gold-unload (the deadlines;
  gold hauled off a mail truck at night under guard).
- S17 MapShot 028+029 — map-fed-sun (member banks passed everything up
  to their Federal Reserve Bank: district flows on the 1914 districts
  map from The Sun, Apr. 3, 1914). PATH REMOVED at the Gate 4
  cold-review fix round (2026-12-03): the declared 12-point route
  drew a zigzag scribble across the districts (northeast → Arkansas
  → Wisconsin → Kentucky → Indiana → Tennessee → Pennsylvania → a
  long jump to the west coast) that communicated nothing — the
  pack's muted-probe route question for this shot failed outright.
  The MapShot contract makes props.path optional end to end
  (contracts.json required_props []; validator check_path_points
  returns on an absent path; layout and renderer draw only when a
  path exists), so the shot now carries NO path: the districts map
  itself, on its camera drift, under the two cues (Treasury paid
  transport costs; member banks passed gold up to their district
  Reserve Bank). Template, asset, cues, timings and credit are
  unchanged, so the mix table below is unchanged.
- S18 KineticStatement 030 — photo-gold-train (the Secretary's Dec. 28,
  1933 call-in; gold moving to the Treasury by rail, Fort Knox transfer
  photo, USPS).
- S19 DocPage 031 — doc-gra-vesting, unbanded (measurer's line
  inventory explodes on the govinfo Statutes scan — 1,618 phantom
  lines; framed page, bands-plan.md; §2(a): title to the Reserve
  Banks' gold coin and bullion vests in the United States).
- S20 KineticStatement 032 — doc-thomas (AAA Title III §43: the price
  reset by proclamation, inside limits Congress had written — "To Coin
  Money and to Regulate the Value Thereof").

### The Warning (033–045, 243.8–316.0 s) — Campbell
- S21 KineticStatement 033 — doc-campbell-caption (Campbell v. Chase
  Nat. Bank of City of New York / United States v. Campbell, District
  Court, S.D. New York, Nov. 16, 1933 — caption block crop).
- S22 DocPage 034 — doc-campbell-facts (the opinion's own facts, right
  column of printed p.158: thirteen bars bought and deposited at
  Chase; fourteen more).
- S23 DocPage 035 — doc-campbell-letter (printed p.164: his Sept. 16,
  1933 demand letter and the bank's refusal citing the Executive
  Orders of April 5, April 20 and August 28, 1933).
- S24 KineticStatement 036+037+038+039 — doc-campbell-summary (printed
  p.174: §2 returns power vs §3 requisition power; §3 of the Aug. 28
  order as the first count's basis).
- S25 DocPage 040+041 — doc-campbell-holding, unbanded (the
  two-column reporter page's inventory slices/merges its columns;
  framed page with the focus on the passage, bands-plan.md; printed
  p.175: the requisition power "was lodged only in the Secretary of
  the Treasury… and not in the President"). HERO.
- S26 KineticStatement 042 — doc-farber-opinion (the surrender of
  Campbell's bars under the Secretary's December order, over the
  Farber opinion page).
- S26b KineticStatement 043+044 — doc-norman (never charged under
  6102; the indictment rested on 6260 — over the syllabus page of
  Norman v. Baltimore & Ohio R. Co., 294 U.S. 240, the Gold
  Clause Cases' charter: gold-clause bonds are contracts for
  money, and the June 5 resolution read 'in its legislative
  setting'). Split at the statement caps.
- S27 KineticStatement 045 — photo-fdr-morgenthau (the record sentence
  — no conviction under Executive Order 6102 itself — over Roosevelt
  and Morgenthau in the inscribed 1934 car photograph).

### The Break (046–053, 316.0–389.6 s)
- S28 DocPage 046 — doc-frbny-gold-moves (FRBNY Twentieth Annual
  Report, printed p.31: the Jan. 31, 1934 proclamation — 59.06 per
  cent, $35 buying rate — and payment at the old $20.67 rate).
- S29 AnimatedLineChart 047 — CHART A over photo-double-eagle-1908
  (converted 2026-12-03, see Chart declarations; the cue's "counted
  at $35" is the series' third point; the backing is the 1908 double
  eagle — the coin whose gold content the series prices).
- S30 NumberCard 048 — $2,800,000,000 over doc-frbny-goldstock (the
  report's table, printed p.35: "Increment resulting from reduction in
  weight of gold dollar on Jan. 31, 1934: 2,805.5" millions).
- S31 QuoteCard 049 — the ONE QuoteCard (quotes-plan.json): the White
  House statement sentence on Proclamation 2072 ("the balance will be
  converted into the general fund of the Treasury"). Asset-less, per
  the header note (E12 S42 designed path).
- S32 DocPage 050 — doc-res-clause, unbanded (govinfo Statutes
  scan, inventory explodes like S19's; framed page, bands-plan.md;
  48 Stat. 113: "declared to be against public policy… discharged
  upon payment, dollar for dollar"; "Approved, June 5, 1933.
  4.40 p.m."). The resolution's preamble page (48 Stat. 112) is
  sourced but not pooled — the operative page carries the cue.
- S34 KineticStatement 051+052 — doc-norman-p241 (Norman syllabus
  point (f): private contracts understood as made subject to the
  Government's rightful authority; point (e): ownership of gold coin
  subject to public-policy limits).
- S35 DocPage 053a — doc-perry (Perry syllabus region crop, 294 U.S.
  330: the Joint Resolution unconstitutional as to the Government's
  own obligations).
- S36 KineticStatement 053b — doc-perry-p332 (syllabus point (a): the
  repudiation unconstitutional but no recovery beyond the loss
  actually suffered; the $1.69-for-$1 demand refused).

### The Ledger (054–063, 389.6–497.7 s)
- S37 KineticStatement 054a — photo-double-eagle-1933-rev (Paid:
  face value, in currency not redeemable in gold — the eagle
  reverse of the surrendered coin; the cue's first 29 tokens).
- S37b NumberCard 054b — $14.33 over doc-frbny-imports (the
  difference per ounce, counted as it is spoken, over printed
  p.8 of the FRBNY 1934 annual report — the price increase
  stimulating new gold production; the frozen NumberCard's
  12-char value cap is why S30/S41 count in millions). Split at
  the statement caps (the cue alone is 45 words).
- S38 KineticStatement 055 — doc-perry-syllabus2 (syllabus point 12:
  the Liberty Bond holder who "promised payment in gold of that
  standard, claimed payment after the Government… had withdrawn all
  gold coin").
- S39 DocPage 056+057 — doc-uebersee (Uebersee Finanz-Korporation:
  gold coins of the face value of $1,250,000, "known as double
  eagles", stored with Ladenburg, Thalmann & Co. — and the pivot the
  cue itself makes: "Profited: the Treasury of the United States").
- S41 NumberCard 058 — $2,000 MILLION over doc-gra-fund (GRA printed
  p.341, §10(b): "there is hereby appropriated… the sum of
  $2,000,000,000"; §7's covered-into-the-Treasury clause — the
  revaluation profit's destination — above it on the same page).
- S42 AnimatedLineChart 059a — CHART B over doc-frbny-reserves
  (converted 2026-12-03, see Chart declarations; the Bank's own
  report; its p.11 chart page as texture).
- S43 KineticStatement 059b — doc-frbny-statement (the caveat in the
  Bank's own statement of condition: gold certificates $266,839,000.00
  at Dec. 31, 1933 → $1,836,675,210.83 at Dec. 31, 1934 — valuation
  and inflow, not ounces).
- S44 KineticStatement 060a — photo-assay-truck (Bore the cost: the
  savers who had kept gold outside the banks — a mail truck leaving
  the New York Assay Office under police escort).
- S45 DocPage 060b — doc-farber (indictment paragraph crop: Gus
  Farber, diamond and jewelry merchant of San Francisco, acquired
  thirteen genuine $20 gold coins, under Executive Order No. 6260).
- S47 DocPage 060c — doc-baraban (printed p.18: license issued
  June 1, 1934, revoked September 24, 1934; the borrowed license; the
  pasteboard box of gold coins seized; forfeiture under §§3–4 of the
  Gold Reserve Act).
- S48 DocPage 060d — doc-ruffino (printed p.697: approximately 78.50
  troy ounces of gold bullion, estimated .840 fine; six months in
  jail and a $500 fine).
- S49 KineticStatement 061+062 — doc-frbny-liabilities (Unknown: no
  official total exists; the surviving figures are dated components —
  over the Bank's own liabilities statement, the figures' home).
- S50 KineticStatement 063 — photo-indian-eagle-rev (who walked away
  clean: the exemptions used lawfully — the collectors' coin kept).

### The Echo (064–075, 497.7–583.91 s)
- S51 PhotoFull 064 — photo-fort-knox (the United States Bullion
  Depository from outside its gated entrance, 1939). HERO.
- S52 KineticStatement 065 — photo-assay-storage (the depository
  finished in December 1936 and the first gold arrived in January
  1937 — over the shipments' staging point: hundreds of U.S. Mail
  bullion boxes on skids at the New York Assay Office). Cue 065
  rides this backing whole: the frozen narration model admits no
  full-cue + trailing-partial shot.
- S53 KineticStatement 066 — photo-gold-cert-10000 (the Mint's "coin
  bars resulting from the melting of gold coins" over the Series 1934
  $10,000 gold certificate — Chase portrait, Morgenthau signature;
  the series private ownership of which was itself unlawful).
- S54 KineticStatement 067+068 — photo-double-eagle-1933 (the one coin
  that stands apart: the 1933 double eagle, obverse).
- S55 KineticStatement 069 — photo-double-eagle-1907-rev (seizure,
  Treasury settlement, and the record sales — the type's eagle
  reverse).
- S56 KineticStatement 070+071 — photo-gold-cert-10000-rev (the ban
  outlived its author; the 1961 extension to gold held abroad — the
  certificate's orange reverse).
- S57 KineticStatement 072 — doc-nortz (1964, the old certificates
  lawful to hold again — Nortz v. United States, 294 U.S. 317: a
  gold certificate "is not a warehouse receipt… but is currency";
  Congress's authority to take over all gold coin and
  certificates).
- S57b KineticStatement 073 — photo-fort-knox-vault (the last day
  of 1974, gold lawful again — over the depository's present-day
  exterior, 1998, declared modern: the gold stayed; the freedom
  came back). Split at the statement caps.
- S58 PhotoCard 074+075 — photo-supreme-court (title "THE ORDER:
  FIVE MONTHS", subline "THE LAW: FORTY YEARS" — the closing
  cues ride a card, not a statement: their combined 50 words
  exceed the statement caps; the crowd in the Supreme Court's
  marble hall, Oct. 5, 1936, where that law was sealed).
- S60 EndCard — asset-less (E12 precedent). The D9 plant for E14 (the
  Panic of 1893) rides the final narration seconds and the end card.

Cue coverage: 75/75, no cue repeated, no asset repeated (60 pooled
assets, each used exactly once — the builder asserts this).

## Mix table (AS BUILT — from the validated shotlist, vs 583.91 s master)

| Class | Shots | Seconds | Share |
|---|---|---|---|
| DocPage (document as subject) | 16 | 171.3 | 29.3% |
| KineticStatement over documents | 15 | 126.9 | 21.7% |
| KineticStatement over photos/coins | 19 | 176.6 | 30.2% |
| NumberCard over documents | 4 | 35.0 | 6.0% |
| PhotoCard | 2 | 23.0 | 3.9% |
| AnimatedLineChart | 2 | 20.8 | 3.6% |
| MapShot | 1 | 13.6 | 2.3% |
| QuoteCard (asset-less) | 1 | 14.7 | 2.5% |
| PhotoFull | 1 | 2.1 | 0.4% |
| EndCard | 1 | 6.5 (past master) | — |

Total: 62 entries (61 content + EndCard), 60 pooled assets, each
used exactly once; 75/75 cues covered exactly once. Frozen
validator: PASS (see the Gate 4 record; re-run after the
2026-12-02 newspaper revision: PASS — 62 shots, 60 unique
assets, 34 statements, 0 adjudicated differences).

Text-page FLAT backing (D15): by construction ≈0 s — every
document-backed KineticStatement rides a page whose own content is
the beat's evidence (caption blocks, syllabus points, statement
tables), and DocPage shots are the subject treatment, which the D15
measure excludes. DocPage subject share 29.3% < 40% cap under any
reading.

Validator fix round (recorded): the first build failed the frozen
validator with 25 violations in five classes — (1) statements over
the 40-word / 220-char caps: five shots split at cue/token
boundaries over five newly pooled backings (res-preamble,
eo6073 — sourced for this fix from the Norman brief appendix,
norman, frbny-imports, fort-knox-vault) and the closing pair
re-templated as a PhotoCard; (2) word-by-word tail rests under
the 0.3 s static-first minimum: two shots converted to groups
mode (the groups tail rule binds the last group's onset) and one
short cue likewise; (3) NumberCard values over the 12-char cap:
the two billion-dollar cards count in millions with a MILLION
DOLLARS label, and a fourth card ($14.33, the per-ounce
difference) was split out of cue 054; anchor windows widened to
satisfy the 1.2 s count-span and final-hold rules; (4) focal/face
audits: the three coin-relief focals and the gold-unload guard's
focal set to their recorded face boxes; (5) asset binding: the
Fort Knox PhotoFull's pool line re-bound to cue 064 alone after
the narration-model split. Rebuilt: PASS with zero violations.

Stills-stage fix round (recorded 2026-12-02): the first stills
sweep exercised the frozen layout on every DocPage for the first
time and two pan-zoom assignments proved unrepresentable. (1) S34
(doc-perry, a near-square page, aspect 1.0132): pan-zoom splits
the focus along its LONGER screen axis — x for this page — and
both halves share the height-bound fill, so both derived zooms
clamp to the 1.5 floor and the zoom change is 0 < 0.25. The
portrait S32 (doc-res-clause) satisfies the same split along y.
The two shots swap moves: S32 pan-zoom, S34 push-in — the
no-adjacent-repeat rule still holds (…S31 pan-v, S32 pan-zoom,
S34 push-in, S38 pan-v…). Refinement from the preflight round:
S32's pan-zoom rendered in the pilot but failed the toolchain
still_preflight manifest on the same containment check as S44
(the pilot's vendored layout and the toolchain layout disagree
on this geometry; the preflight is the authority) — S32 keeps
pan-zoom at zoom 1.7, like S44. (2) S44 (doc-baraban): the pan-zoom
landing at the clamped 1.5 zoom cannot contain the focus's last
half (the focus was sized for the declared 1.3 zoom) — the shot
keeps its pan-zoom but at zoom 1.7, whose smaller focus
(0.588²) the landing window holds (trialled in data.json; the
landing frame was viewed and reads well). Lesson, general:
assign pan-zoom only where the page geometry leaves the landing
zoom genuinely above the floor for both halves of the split —
near-square and wide pages fail the x-split, and a focus sized
above the floor zoom fails containment; the layout, not the
design table, is the first place this is visible, so future
designs should trial DocPage moves at design time — against the
TOOLCHAIN layout (the still_preflight manifest), not only the
pilot's vendored copy, which disagreed on S32.

## Chart declarations (CONVERTED to AnimatedLineChart, 2026-12-03)

Both chart beats were declared at design time as template `LineChart`
with `"pending_chart_template": true` and were not rendered while
pending. The animated line-chart template was then ADMITTED to the
library and merged into this branch (merge 3cd88b1 of eba7319), and
on 2026-12-03 both shots were converted to template
`AnimatedLineChart` in the admitted contract's exact input shape
(integer-year x, label, value, valueText on first/peak/last, claim
per point, unit, breakFromPrevious on Chart B's 1934 point). The
frozen BarChart is BANNED (owner ruling; the E13+ ban is live in
the validator on this branch); two-point slopes are banned.
Conversion verified: the shotlist diff against the pre-conversion
build touches ONLY E13_33 and E13_45, and the frozen validator
PASSes with the chart shots included. Both shots' stills are
rendered and verdicts recorded in stills-verdicts.md.

- CHART A (S29 → E13_33, cue 047) — statutory gold price: (1792,
  $19.39, C50) · (1837, $20.67, C14) · (Jan 31 1934, $35.00, C28) ·
  (1971, $38.00, C51) · (1973, $42.22, C52). Flatness is the story:
  141 years inside $1.28, then the steps. Dating precision (Gate 1
  addendum): $38 agreed Dec. 18, 1971, enacted Pub. L. 92-268
  effective May 8, 1972; $42.22 announced Feb. 12, 1973, enacted
  Pub. L. 93-110 effective Oct. 18, 1973. Callouts on first/peak/
  last points per the frozen contract. Title "THE PRICE OF GOLD,
  BY LAW"; source "COINAGE ACT 1792 · GOLD RESERVE ACT 1934 ·
  PUB. L. 92-268 (1972) · PUB. L. 93-110 (1973)".
- CHART B (S42 → E13_45, cue 059a) — FRBNY year-end gold stock, $M:
  1929: 4284 · 1930: 4593 · 1931: 4460 · 1932: 4513 · 1933: 4323 ·
  1934: 8238 · 1935: 10125 · 1936: 11258 · 1937: 12760 (all points
  claim C47 + Gate 1 addendum extension). The 1934 point carries
  breakFromPrevious {kind: "revaluation"} — that segment draws
  dashed with its note on screen. The caveat travels with the beat
  (cue 059b, S43): a dollar-value series — the post-1934 points
  stand at the new $35 valuation and include foreign inflow; they
  are not ounces.
  Stills-stage correction (2026-12-02): the chart's props.source
  is what the frozen layout renders as the chart's credit; the
  full declaration first written there (123 chars) measured
  1,951 px and escaped the frame in the preflight manifest. The
  source now reads "FEDERAL RESERVE BANK OF NEW YORK · 1934";
  the full declaration stands in this entry, and the caveat in
  cue 059b's narration, as designed.
  Conversion correction (2026-12-03): the break note reads
  "Revalued to $35". The golden's full note ("Revalued at $35 an
  ounce — the price changed, not the pile") renders clear at
  1080p but cannot be placed clear inside the plot at 540p,
  where label sizes floor at 22 px while the geometry scales
  (bisected against the 540p manifest: the full note and even
  "Revalued at $35/oz" fail; the 15-char form passes). The full
  caveat remains in cue 059b's narration, as designed.

## Face-gate fixes at the conversion stage (2026-12-03)

The conversion unblocked the still_preflight face-overlap layer,
which then ran end to end for the first time. Nine shots flagged;
the full account is in stills-verdicts.md (addendum) and
face-adjudications.json. The three design changes:

- S6 / E13_07 (PhotoCard, photo-bank-run): focal y 0.45 → 0.71 and
  a pure-pan camera override {scale 1.0→1.0, tx +10→−10} — a crowd
  face sat under the card plate, and the small backing at the
  default zoom is below the face gate's resolution floor.
- S9 / E13_10 (photo-fdr-fireside): focal y 0.50 → 0.57 — the
  lower statement plate covered 20.9% of FDR's face box.
- S13 / E13_16 (photo-gold-escort): statement zone center →
  lower — the centre plate stack sat on a small escort member's
  face (eye at frame 0, fully covered from plate 2).

Four flagged faces are depictions (engraved banknote portraits ×2,
a halftone portrait printed on the newspaper page, a detector
false positive on a coin's date numeral) and stand on the recorded
adjudications in face-adjudications.json. Two cross-check flags
(E13_31, E13_47) traced to stale pre-renumbering probe stills and
cleared after a full stills re-render — see the verdicts
addendum. Final preflight: ALL LAYERS PASS, record written
(233287235ac634a5…).

Episode-branch toolchain fix (flagged for the chart re-landing on
main): the admitted validator contradicts itself for a
document-backed AnimatedLineChart — the F4 document policy
requires props.band_none on a document-class asset in any
non-DocPage template, while the chart's strict grammar (validator
and layout) rejects band_none as undeclared; the admission
goldens use a photo asset, so the two checks never fired
together. On episode/e13 only, "band_none" is admitted in the
AnimatedLineChart prop sets of validate_shotlist.py and
src/animated-line-chart.mjs (a declaration, not a visual prop;
the layout ignores it). E13_45 is the exercising shot.

## D-rules compliance

- D4 rights: every pooled asset is public domain (works of the US
  Government; LOC / NARA / Smithsonian National Numismatic Collection
  scans; Harris & Ewing via LOC) — verified per asset in
  manifest-docs.md / manifest-photos.md. No AI images of real people,
  real places or documents anywhere (D5); archival evidence carries
  its credit on its own shot (D5) from the pool record.
- D4 period: 1933 beats ride 1933–1941 material (±10 y). One
  declared exception class: the coin/certificate studio photographs
  are modern photographs of period objects (NNC), identified as such
  in their credits.
- D6 holds: caption/statement holds ≥ words ÷ 2.5 s, floor 1.2 s,
  computed by the builder from the sealed alignment atoms.
- Camera moves: DocPage moves are assigned per page geometry in
  spec.py — banded pages take push-in or pan-zoom only (banded pan-v
  travel derives from the band alone); pull-out is closed to portrait
  pages; no two adjacent DocPage shots share a move type.
- Credits bottom-left with the vertical gold bar (frozen caption
  grammar). No text-only matte shots. No repeated image.
- Case.law scans carry burned-in black redaction boxes on parts of
  some pages: pooled pages and regions are only those whose used area
  is fully legible, verified by viewing each one; the two caption
  assets are crops of the caption blocks alone.

## Sourcing gaps (named, not substituted)

1. 1933 newspaper front pages — SUPERSEDED 2026-12-02 (owner
   decision): the St. Louis Post-Dispatch front page of April 5,
   1933 was sourced via the Internet Archive microfilm collection
   (the Chronicling America route remains refused, HTTP 403) and
   integrated at S05 as doc-postdispatch-19330405 — evidence use
   inside the video only, never thumbnail/promotion.
2. Proclamation 2072's own printed page — the Statutes proclamations
   part is not in the govinfo package used; its substance is carried
   by the FRBNY report p.31 paragraph (S28) and the QuoteCard (S31).
3. Executive Order 6260's own printed page — not sourced standalone;
   its text is evidenced on the Farber opinion page (S26), which
   quotes the order.
4. The Secretary's Dec. 28, 1933 order as a printed document —
   carried by narration over the rail-movement photograph (S18); the
   Aug. 28, 1933 order is cited on the Campbell letter page (S23).
5. Solo portraits of Woodin, Woolsey and Morgenthau Jr. — REJECTED
   after viewing: the Commons Woodin file is 220×300 (unusable); the
   Woolsey item is a modern photograph of a painting (rights
   unclear); the Harris & Ewing file LCCN2016858622 titled
   "Morgenthau" is Henry Morgenthau SR., not the Secretary of 1933 —
   using it would be a factual error. S27 uses the verified FDR +
   Morgenthau Jr. photograph instead.
6. Sourced but NOT pooled: doc-norman (294 U.S. 240 — its
   dollar-for-dollar syllabus duplicates the resolution text shown
   at S33; the p.241 page is pooled instead);
   doc-baraban-caption (94 F.2d 17,
   printed p.17 — the forfeiture page, p.18, carries the Baraban
   beat alone); doc-uebersee-license (83 F.2d 225, printed p.227 — the license
   application and its 1935 denial; the episode's license beats are
   carried by the Farber and Baraban pages, and the Uebersee beat
   itself rides the facts crop); the unlisted coin/certificate
   reverse files.
