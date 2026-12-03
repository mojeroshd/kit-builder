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
the districts map (S17 MapShot path points), never as boxes.

## Per-section plan (60 entries: 59 content shots + EndCard)

### The Exhibit (cues 001–006, 0.0–53.2 s)
- S01 DocPage 001 — doc-eo6102-p1, BANDED §2 delivery command. HERO.
- S02 KineticStatement 002 — photo-indian-eagle (a gold coin, held).
- S03 KineticStatement 003 — photo-gold-cert-20 (the paper gold ordered in).
- S04 DocPage 004 — doc-eo6102-p3, BANDED §9 penalty (the cue speaks
  "ten thousand dollars… ten years" verbatim).
- S05 KineticStatement 005+006 — photo-double-eagle-1908-rev (the
  document still exists — over the eagle side of the money it governed).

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
- S09 KineticStatement 010+011+012 — photo-fdr-fireside (the double
  question over Roosevelt at the first fireside-chat microphones).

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
- S12 KineticStatement 016+017+018 — photo-gold-cert-20-rev (March 6
  the bank holiday, March 10 the end of the banks' redemption of gold
  certificates — over the orange reverse of the $20 gold certificate
  whose redemption just ended).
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
  map from The Sun, Apr. 3, 1914).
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
- S26 KineticStatement 042+043+044 — doc-farber-opinion (the successor
  machinery quoted in full on printed p.7 of Farber: EO 6260's
  acquisition ban and collector exception, the Act's penalty, GRA §4
  forfeiture).
- S27 KineticStatement 045 — photo-fdr-morgenthau (the record sentence
  — no conviction under Executive Order 6102 itself — over Roosevelt
  and Morgenthau in the inscribed 1934 car photograph).

### The Break (046–053, 316.0–389.6 s)
- S28 DocPage 046 — doc-frbny-gold-moves (FRBNY Twentieth Annual
  Report, printed p.31: the Jan. 31, 1934 proclamation — 59.06 per
  cent, $35 buying rate — and payment at the old $20.67 rate).
- S29 LineChart 047 — CHART A over photo-double-eagle-1908,
  PENDING-CHART-TEMPLATE (see Chart declarations; the cue's "counted
  at $35" is the series' third point; the backing is the 1908 double
  eagle — the coin whose gold content the series prices).
- S30 NumberCard 048 — $2,800,000,000 over doc-frbny-goldstock (the
  report's table, printed p.35: "Increment resulting from reduction in
  weight of gold dollar on Jan. 31, 1934: 2,805.5" millions).
- S31 QuoteCard 049 — the ONE QuoteCard (quotes-plan.json): the White
  House statement sentence on Proclamation 2072 ("the balance will be
  converted into the general fund of the Treasury"). Asset-less, per
  the header note (E12 S42 designed path).
- S32 KineticStatement 050a — doc-res-preamble (the June 5, 1933 joint
  resolution, preamble page, 48 Stat. 112).
- S33 DocPage 050b — doc-res-clause, unbanded (govinfo Statutes
  scan, inventory explodes like S19's; framed page, bands-plan.md;
  48 Stat. 113: "declared to be against public policy… discharged
  upon payment, dollar for dollar"; "Approved, June 5, 1933.
  4.40 p.m.").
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
- S37 KineticStatement 054 — photo-double-eagle-1933-rev (Paid: face
  value, in currency not redeemable in gold — the eagle reverse of
  the surrendered coin).
- S38 KineticStatement 055 — doc-perry-syllabus2 (syllabus point 12:
  the Liberty Bond holder who "promised payment in gold of that
  standard, claimed payment after the Government… had withdrawn all
  gold coin").
- S39 DocPage 056+057 — doc-uebersee (Uebersee Finanz-Korporation:
  gold coins of the face value of $1,250,000, "known as double
  eagles", stored with Ladenburg, Thalmann & Co. — and the pivot the
  cue itself makes: "Profited: the Treasury of the United States").
- S41 NumberCard 058 — $2,000,000,000 over doc-gra-fund (GRA printed
  p.341, §10(b): "there is hereby appropriated… the sum of
  $2,000,000,000"; §7's covered-into-the-Treasury clause — the
  revaluation profit's destination — above it on the same page).
- S42 LineChart 059a — CHART B over doc-frbny-reserves,
  PENDING-CHART-TEMPLATE (the Bank's own report; its p.11 chart page
  as texture).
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
- S46 KineticStatement 060c-i — doc-baraban-caption (United States v.
  71.41 Ounces Gold Filled Scrap et al., Claim of Baraban et al.,
  Second Circuit, Jan. 10, 1938 — caption block crop).
- S47 DocPage 060c-ii — doc-baraban (printed p.18: license issued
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
- S51 PhotoFull 064+065a — photo-fort-knox (the United States Bullion
  Depository from outside its gated entrance, 1939). HERO.
- S52 KineticStatement 065b — photo-assay-storage (the depository
  finished in December 1936 and the first gold arrived in January
  1937 — over the shipments' staging point: hundreds of U.S. Mail
  bullion boxes on skids at the New York Assay Office).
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
- S57 KineticStatement 072+073 — doc-nortz (1964, the old
  certificates lawful to hold again, and the long road to 1974 —
  Nortz v. United States, 294 U.S. 317: a gold certificate "is not a
  warehouse receipt… but is currency"; Congress's authority to take
  over all gold coin and certificates).
- S58 KineticStatement 074+075 — photo-supreme-court (the order itself
  had lived less than five months, but the law that followed it stood
  for four decades — the crowd in the Supreme Court's marble hall,
  Oct. 5, 1936, where that law was sealed).
- S60 EndCard — asset-less (E12 precedent). The D9 plant for E14 (the
  Panic of 1893) rides the final narration seconds and the end card.

Cue coverage: 75/75, no cue repeated, no asset repeated (56 pooled
assets, each used exactly once — the builder asserts this).

## Mix table (design-stage, runtime-weighted vs 583.91 s master)

| Class | Shots | ≈Seconds | ≈Share |
|---|---|---|---|
| DocPage (document as subject) | 15 | 179 | 30.7% |
| KineticStatement over documents | 13 | 122 | 20.9% |
| KineticStatement over photos/coins | 20 | 165 | 28.3% |
| PhotoCard / PhotoFull | 2 | 20 | 3.4% |
| NumberCard over documents | 2 | 20 | 3.4% |
| LineChart (pending template) | 2 | 18 | 3.1% |
| MapShot | 1 | 14 | 2.4% |
| QuoteCard | 1 | 15 | 2.5% |
| KineticStatement over case captions | 2 | 12 | 2.1% |
| EndCard | 1 | 6.5 (past master) | — |

Text-page FLAT backing (D15): by construction ≈0 s — every
document-backed KineticStatement rides a page whose own content is
the beat's evidence (caption blocks, syllabus points, statement
tables), and DocPage shots are the subject treatment, which the D15
measure excludes. DocPage subject share ≈30.7% < 40% cap under any
reading.

## Chart declarations (PENDING-CHART-TEMPLATE)

Both chart beats are declared in the shotlist as template `LineChart`
with their full data series and `"pending_chart_template": true`. The
frozen BarChart is BANNED (owner ruling); two-point slopes are
banned. The animated line-chart template is a separate track; these
shots must not be rendered until it lands.

- CHART A (S29, cue 047) — statutory gold price: (1792, $19.39) ·
  (1837, $20.67) · (Jan 31 1934, $35.00) · (1971, $38.00) ·
  (1973, $42.22). Flatness is the story: 141 years inside $1.28, then
  the steps. Dating precision (Gate 1 addendum): $38 agreed Dec. 18,
  1971, enacted Pub. L. 92-268 effective May 8, 1972; $42.22
  announced Feb. 12, 1973, enacted Pub. L. 93-110 effective Oct. 18,
  1973. Callouts on first/peak/last points per the frozen contract.
- CHART B (S42, cue 059a) — FRBNY year-end gold stock, $M: 1929:
  4284 · 1930: 4593 · 1931: 4460 · 1932: 4513 · 1933: 4323 · 1934:
  8238 · 1935: 10125 · 1936: 11258 · 1937: 12760 (claim C47 + Gate 1
  addendum extension). The caveat travels with the beat (cue 059b,
  S43): a dollar-value series — the post-1934 points stand at the new
  $35 valuation and include foreign inflow; they are not ounces.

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

1. 1933 newspaper front pages — NOT sourced: Chronicling America and
   the loc.gov search API both refused this session's fetcher (HTTP
   403). No newspaper beat is faked; the Federal Reserve Bulletin
   pages carry the contemporary-print beats.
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
   at S33; the p.241 page is pooled instead); doc-frbny-imports
   (silver-purchases page, off-beat); photo-fort-knox-vault (1998
   depository exterior — the 1939 LOC photograph covers the
   depository and the modern exterior is not needed);
   doc-uebersee-license (83 F.2d 225, printed p.227 — the license
   application and its 1935 denial; the episode's license beats are
   carried by the Farber and Baraban pages, and the Uebersee beat
   itself rides the facts crop); the unlisted coin/certificate
   reverse files.
