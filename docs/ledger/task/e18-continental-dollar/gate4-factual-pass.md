# E18 Continental Dollar — D16 fresh-eyes factual pass (Gate 4)

Reviewer: independent subagent, did not build this episode.
Date: 2026-12-10. Packet: narration.md (locked), claim-ledger.csv
(C01–C28), claims.md (incl. banned B1–B10), banned-claims.json,
shotlist.json (93 shots), pool.json (84 assets), build/design.md,
narration-claims.md, spoken-figures.json, quotes-plan.json.
Stills: runtime/e18/scenes/stills-sheet-1.jpg … stills-sheet-4.jpg
(all four viewed; shot ids E18_01–E18_93).

## Verdict: FAIL

Three blocking factual defects reach the screen. All are small and
fixable without touching the episode's argument; one of them (B-3)
also implicates a locked narration sentence, so the fix needs a
parent/owner decision on re-locking that line. Everything else —
numbers, quotes, banned claims, licences, portrait labels, EndCard —
checks out, with advisory notes below.

## Blocking findings

### B-1. E18_42 — a genuine note is shown as the counterfeit example
- Shot E18_42 (asset photo-counterfeit-note) sits on the sentence
  "How much fake paper circulated, nobody knows; the estimates are
  disputed, and this episode will not invent a total."
- pool.json identity_as_read is honest in the record: "GENUINE
  Continental Currency thirty-dollar bill, Philadelphia November 2,
  1776 … no verified counterfeit example was sourced, this is not a
  counterfeit."
- But nothing on screen says that. The still (sheet 2) shows the
  genuine $30 bill full-frame under the "fake paper" line, so the
  viewer is shown a genuine note as if it were the counterfeit
  paper under discussion. The honest pool record does not reach the
  viewer. Fix: swap the backing, or label it on screen as a genuine
  bill of the copied denomination.

### B-2. E18_62 — the wrong letter is shown as evidence
- Shot E18_62 (asset doc-letter-manuscript) sits on "Two days later,
  the day Madison wrote, Congress asked the states to revise the
  laws forcing people to take the old bills for debts…"
- pool.json identity_as_read: "Manuscript letter of George
  Washington to Nicholas Cooke, Cambridge, 6 April 1776."
- The still (sheet 3) shows that manuscript full-frame under the
  Madison / March 20, 1780 line. A viewer reasonably takes the
  document on screen to be the Madison letter or Congress's
  March 1780 circular (C15/C16); it is neither — wrong author,
  wrong year. The tiny credit line does not cure a document-as-
  evidence mismatch. Fix: replace with a non-document backing or
  the actual March 1780 document.

### B-3. E18_28 — the 1779 emission figure contradicts the ledger
- Shot E18_28 is a NumberCard2 counting to $63,000,000 labelled
  "1778 · AND 1779" (claim tag C03), on the narration "Sixty-three
  million in 1778, and nearly as much again in 1779."
- Ledger C03: 1775 $6M; 1776 $19M; 1777 $13M; 1778 $63M; "1779
  balance to $200M net new." C04: net new total $200M. The ledger's
  own arithmetic gives 1779 ≈ $99M net (200 − 6 − 19 − 13 − 63),
  not "nearly as much again" as $63M; 6+19+13+63+~63 = ~164 ≠ 200.
- So the card (63M tied to both years) and the locked narration
  sentence both contradict C03/C04. This is the one finding that
  cannot be fixed in the shotlist alone: either the narration line
  is re-locked to the ledger's form (1779 as the balance, no
  per-year figure — spoken-figures.json already carries no 1779
  figure), or the ledger claim is re-verified and corrected with a
  source. The card label must not tie $63M to 1779 either way.

## Advisory findings

Numbers and labels
- A-1. E18_66 counts 40 → 100 and rests on exactly "100 /
  HUNDRED FOR ONE" (C06, Jan 1781 = 100) while the narration says
  the bills "fell past a hundred for one." The figure traces to the
  ledger but understates the sentence it sits on; no date is shown
  for the 100. Consider ">100" styling or a Jan 1781 label.
- A-2. Derived figures presented without an on-screen marker:
  E18_07 $195,000,000 and E18_05 97.5¢ are arithmetic on C15/C14,
  declared as derived in narration-claims.md and carried in C15's
  claim_value. The derivation is transparent from the spoken
  200M/5M and 40-for-1, so this is a note, not a defect.
- A-3. "About" dropped on screen: E18_29 "77% OF CONGRESSIONAL
  SPENDING" (narration/ledger: about 77%, C04) and E18_74 "3%
  TURNED IN UNDER THE 1790 TERMS" (about 3%, C19) read as exact.
  E18_77 keeps "ABOUT $80,000,000" in the label but the resting
  value $2,000,000 carries no "about"/"in silver" qualifier, though
  the narration says "about two million in silver" (ledger exact:
  $80,527,631 / $2,013,191, C21).
- A-4. E18_13: the $2,000,000 / "JUNE 22, 1775" card (C01) is
  backed by a Continental $3 bill whose face is dated May 10, 1775
  (pool identity and still, sheet 1, both show the May date) —
  a visible date mismatch under the first-emission card.
- A-5. E18_07: the $195M card is backed by a Virginia state bill
  ($8, Oct. 7, 1776, "ASSEMBLY" legible in the still; pool identity
  honestly says "a state bill, not bundles of notes"). Wrong issuer
  as the backdrop for the Continental total; the credit line names
  Virginia paper money, which is why this is advisory, not blocking.
- A-6. QuoteCards E18_41 and E18_52 show exact substrings of the
  planned quotes (counterfeit advertisement, C11; Washington
  waggon line, C08) truncated at the front with no ellipsis.
  E18_78 puts the narration's own "So who paid?" in QuoteCard form
  attributed to "THE LEDGER" — not a historical quotation; harmless
  if read as a chapter card, worth a conscious decision.

Identity / era (pool record honest; screen implies era)
The pool identities are unusually candid — later paintings, modern
photographs and earlier-century works are declared as such in
identity_as_read. The findings below are therefore about what the
viewer is shown, not about a dishonest record. They also contradict
build/design.md's claim that "Every image is from the story's own
era (1775–1790…)", which should be corrected in the design record.
- A-7. Clearly later/modern images under era narration: E18_74
  modern archive shelving (3% card), E18_73 early-20th-century
  note-destruction machine under "redeemed by the states and
  burned", E18_87 HABS survey photograph of the Assembly Room under
  the Aug. 16, 1787 Convention line, E18_63 1901 Liberty Bell
  engraving, E18_85 "Washington in 1800" Capitol view under the
  1790 settlement, E18_86 Howard Chandler Christy's later
  Constitution-signing painting under a settlement sentence (before
  the narration reaches the Convention), E18_64 later Betsy Ross
  flag painting under the historians-disagree line, E18_57 1883
  Conestoga wagon painting, E18_43 Washington's grand entry into
  New York, Nov. 25, 1783 (evacuation day, per pool) under the
  doubtful-bill/counterfeiting line.
- A-8. Earlier-century / non-American atmosphere presented as the
  story's world: E18_59 Bruegel "The Harvesters" (1565), E18_46
  Metsu baker (c.1660s), E18_27 Teniers money changer, E18_53 Metsu
  man writing a letter under "And Franklin, the same month…" (the
  figure can be taken for Franklin), E18_33/E18_47/E18_67/E18_79/
  E18_80 Hogarth London scenes, E18_10 Covent Garden crowd, E18_38
  Rotterdam exchange, E18_65 Dutch tax collectors in earlier dress,
  E18_24 Dietrich farmer family (1749), E18_35 Zenger-trial
  courtroom under the tender-law line, E18_75 British-port dock
  scene under state remittances, E18_30 Gray's Ferry 1789
  Washington-reception arches under "the states printed roughly as
  much again."
- A-9. Anachronistic or mismatched objects: E18_60 Great Seal
  (c.1782) under the March 1780 "Then Congress made it official";
  E18_66 1787 Fugio cent under the post-1780 fall to 100-for-1;
  E18_77 1787 Brasher gold doubloon (museum label legible) under
  Hamilton's silver-value card; E18_50 Spanish gold doubloons as
  backdrop to a silver-dollar price chart; E18_05 1776 Continental
  Dollar coin (pewter pattern) under a line about the bills' loss;
  E18_14 Mitchell map of 1755 under the twelve-colonies pledge
  (subject right, pre-war); E18_21 later Maryland State House trade
  card under requisitions.
- A-10. Documents: E18_69 shows the 1828 Treasury report table
  (Doc. No. 107) reproducing the June 28, 1780 scale, captioned
  name-only "SCALE OF DEPRECIATION OF CONTINENTAL CURRENCY" with
  no date; pool identity says the page's columns cover 1777 dates,
  while the narration cites Mar. 1778 1.75-for-1 to Mar. 1780
  40-for-1 (C17) — the values spoken are not the values on the page
  shown. E18_83 Providence Gazette, Aug. 9, 1777 (pool: "not the
  occupied-New-York paper") under the counterfeiting-unknown line
  can be taken for the advertisement's paper. E18_15 DocPage bill
  is a genuine Nov. 2, 1776 $8 Continental whose printed promise
  matches the quoted text — correct as evidence.
- A-11. Portraits: PhotoCard labels are correct — JAMES MADISON
  (E18_03), JOHN ADAMS (E18_17), GEORGE WASHINGTON (E18_51),
  ALEXANDER HAMILTON (E18_76), OLIVER ELLSWORTH (E18_88) all match
  the person shown in the stills and the pool identity. But
  Franklin's portrait at E18_45 carries no name label, against
  design.md's "every portrait carries a readable name label"
  (Franklin is named in that list). Adams (Gilbert Stuart,
  c.1800–1815) is labelled "JULY 1776" and Madison is a later BEP
  engraving labelled "MARCH 20, 1780" — the sublines are the
  quotation/letter dates, declared as later portraits in the pool;
  a viewer may read them as portrait dates.

Licences
- A-12. All 84 pool assets carry an open licence in the record:
  Public domain ×70, CC0 ×8, CC BY 4.0 ×5, CC BY 2.0 ×1
  (photo-gold-coins). No non-open licence found. The six CC BY
  assets (photo-coin-scale, photo-gold-coins, photo-ledger-book,
  photo-ledger-book-2, photo-quill-ink, photo-street-crowd) carry
  on-screen credit lines naming the source; the licence name itself
  is not in the credit text. Limitation: pool.json records no
  source URL per asset, so licences could be checked for type but
  not re-verified against the original source page from this packet.

## What checked clean

- Numbers: all 15 NumberCard2 cards and the 5-point AnimatedLineChart
  (E18_50: Jan 1777 1.25 → Jan 1778 4 → Jan 1779 8 → Oct 1779 30 →
  Jan 1780 42.5, C06, titled "ONE SILVER DOLLAR — THE PHILADELPHIA
  PRICE", source line "BEZANSON · PHILADELPHIA SERIES") trace to a
  claim-ledger row via their claim tag and match the narration
  sentence they sit on — except B-3 above. Hero pair E18_04 counts
  200,000,000 → 5,000,000 (C15) with both figures labelled.
- Kinetic text: every KineticStatement is verbatim from the locked
  narration (machine-checked); no on-screen date or figure appears
  that is not in the narration/ledger, other than B-3/A-1–A-4.
- Quotes: all 8 QuoteCards are exact substrings of quotes-plan.json
  texts with correct attribution and date (Adams July 1776 C28,
  Congress Jan. 1776 C12, New York Apr. 1777 C11, Franklin "later"
  C10 — correctly undated, Washington Apr. 1779 C08, Franklin
  Apr. 1779 ×2 C09). Ellsworth subline and Constitution kinetic
  text match C25/C26.
- Banned claims B1–B10: none asserted on screen or in narration.
  Machine scan of narration + all shot props/credits for the
  banned-claims.json patterns and for 241 / 231,552 / hyperinflation
  / wallpaper / worthless / repudiated / barber / suit of clothes:
  zero hits. In substance: the design promise is stated (B1), the
  $200M net total is used (B2), counterfeiting is "one pressure
  among several — not the whole story, and never the only cause"
  with volume explicitly unknown and no figure (B3, B5), the
  historians' disagreement is stated as unsettled (B4, E18_64),
  the 1790 settlement is facts only (B6), losers are named
  throughout (B7), "not worth a continental" carries no date (B8,
  E18_68), no anecdotes (B9), no "hyperinflation" label (B10).
- Assets: 84 asset shots, 84 unique assets, no repeats, every pool
  asset used exactly once, every shot asset present in the pool.
- EndCard E18_93 names THE GREENBACKS ("NEXT / THE GREENBACKS /
  The Civil War currency that reopened the door.") — as required.
- Stills sheets 1–4 viewed in full; the images shown match the pool
  identity_as_read descriptions (the mismatches above are
  identity-vs-line, not identity-vs-image).
