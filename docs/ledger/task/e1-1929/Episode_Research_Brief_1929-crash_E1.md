# Episode Research Brief — 1929-crash E1 (packet copy)

TOPIC DECISION: chosen by the owner himself on 2026-11-08
(«موضوع قسمت اول را انتخاب می‌کنم: سقوط ۱۹۲۹» — recorded in
`docs/ledger/task/real-first-topic-ranking.md`); this packet is the
REBUILD of that episode to current standards under the owner's
full-autonomy directive (kit docs/DECISIONS.md, 2026-11-19/20). No new
topic decision was taken. The prior opening-stage work (E1_R1 draft,
S001–S010, claims C1–C5 of `1929-opening-01-inputs/claims-ledger.json`)
was read first and reused: its angle (separate market value, broker
credit and bank deposits; chronology is not causation) is the spine of
this rebuild, its five claims were re-verified and absorbed into the
new ledger (C01, C04, C12, C13, C18), and its recorded gaps were
filled with new primary-source research. Prepared 2026-11-20.

---

# E1 Research Brief — The Crash of 1929: Where Did the Money Go?

## Topic decision and rationale

**Topic:** The Wall Street Crash of October 1929 — told as a
follow-the-money audit, not a timeline drama. The episode separates
the three things the familiar story mixes into one pile: stock
*prices* (a number, not cash), the *loans* borrowed against them
(real money, callable), and bank *deposits* (real money, which died
later and elsewhere, 1930–33).

**Rationale (one line):** Every strong competitor tells the crash as
either a dramatic week (BBC, Extra History) or a one-man morality
tale (Investigate Money); none follows the October 1929 credit ledger
line by line — the month the outside lenders pulled $2 billion out
while New York's banks and the New York Fed put real money in — and
none gives the honest answer to "who profited": the record's column
is almost empty, while the cost column is filled by depositors and
the jobless of 1931–33, people who mostly never owned a share.

**Arc fit:** E1 is the channel's first episode by the owner's
original numbering and the earliest twentieth-century story in the
current run. Its closing hook plants the next episode's question:
the March 1933 bank holiday and the reopening/guarantee decisions
(the 1933 bank holiday was already flagged as a visual-rich lead in
the 2026-11-08 topic ranking).

**Central question:** When the market "lost" billions in October
1929, where did the money actually go — and who, in the end, paid?

**Viewer promise:** Follow three piles separately. Pile one, the
prices: $126 billion of paper value (an estimate) that was repriced,
not stolen. Pile two, the loans: about $22.1 billion of real borrowed
money (an estimate) that was called home — $2 billion of it in a
single month, on the Federal Reserve's own contemporary record.
Pile three, the deposits: the real savings that died bank by bank
from November 1930 to 1933 — about 9,000 banks, about $1.3 billion of
depositor losses, a money supply down nearly 30 percent, and
unemployment at 24.9 percent. Plus the two famous legends tested
against the records: the jumping brokers (no wave — the death
records say so) and the great winners (the column is almost empty).

## The honest-numbers discipline (documented / estimated / folklore)

- **Documented (primary or official record):** NBER peak August
  1929; the October 1929 broker-loan movements and the New York
  Fed's $150M + $150M (Federal Reserve Bulletin, Nov 1929, p. 703);
  Dow closes and percentages (Federal Reserve History / FRED);
  Caldwell and Bank of United States (Federal Reserve History);
  ~9,000 suspensions and ~$1.3B depositor losses (FDIC official
  history); money supply −~30% (Federal Reserve History); 1933
  unemployment 24.9% (Lebergott series, ERP 2018 Table B-11).
- **Estimated (labelled as estimates in the narration):** market
  value ≈$126B and margin loans ≈$22.1B (Borowiecki, Dzielinski &
  Tepper 2023) — the narration says "researchers estimate" and
  "about" every time.
- **Folklore (named and tested, never asserted):** the suicide wave
  (refuted by Galbraith's tabulation and the NYC medical examiner's
  contemporary count); "everyone lost everything" (the crash's
  direct losers were the leveraged; the mass cost arrived 1930–33
  through banks and jobs); the great short-seller fortunes (memoir
  and legend, no records at scale in the consulted sources — claim
  C24 is an explicit evidence-boundary statement).

## Sources

- **S1 — NBER, "US Business Cycle Expansions and Contractions"**
  (nber.org). https://www.nber.org/research/data/us-business-cycle-expansions-and-contractions
  — peak August 1929 (1929Q3), trough March 1933 (1933Q1);
  contractions start the month after a peak. Capture:
  `sources/nber.txt`.
- **S2 — Borowiecki, Dzielinski & Tepper, "The great margin call"**,
  Economic History Review (2023), pp. 820–822.
  https://kjb.staff.sdu.dk/pdfs/The%20great%20margin%20call.%20Borowiecki%2C%20Dzielinski%20and%20Tepper.%20EHR%2C%202023.pdf
  — market value ≈$126B at the beginning of October 1929; margin
  loans ≈$22.1B at the end of September 1929. Both are estimates.
  (Reused from the prior E1 ledger, claim C2.)
- **S3 — Federal Reserve Bulletin, November 1929**, "Review of the
  Month", printed p. 703 (PDF p. 5), FRASER.
  https://fraser.stlouisfed.org/files/docs/publications/FRB/1920s/frb_111929.pdf
  (full PDF SHA-256
  f9470198562b3f6b777f2cd0682c4b933f2524ec0b7d9281393cc050e40bc348;
  page capture `sources/frb-111929-p703.txt`) — nonbank broker loans
  −$2,000,000,000 during October; NYC banks' own-account broker
  loans +$1,000,000,000; FRBNY discounts +$150,000,000 and government
  securities purchases +$150,000,000 during the crash week.
- **S4 — Federal Reserve History, "Stock Market Crash of 1929"**
  (federalreservehistory.org).
  https://www.federalreservehistory.org/essays/stock-market-crash-of-1929
  — Dow sixfold 63 → 381; peak close 381.17 on Sept 3, 1929 (FRED);
  Fisher's "permanently high plateau"; margin typically 10% down;
  August 1929 discount rate 6%; Black Monday nearly −13%, Black
  Tuesday nearly −12%; mid-November almost half gone; July 8, 1932
  close 41.22, 89% below peak; peak regained Nov 23, 1954; Mitchell
  coalition buying blocks at high prices; NY Fed containment;
  recovery appeared imminent by fall 1930. Capture:
  `sources/fedhistory-crash.txt`.
- **S5 — Wikipedia, "Wall Street Crash of 1929"** (orientation;
  NYSE volume record and crash-week detail with the article's own
  citations). https://en.wikipedia.org/wiki/Wall_Street_Crash_of_1929
  — 12.9M shares Oct 24 (record); market −11% at the Oct 24 open;
  ticker hours late; bankers' meeting (Lamont, Wiggin, Mitchell);
  Whitney's bid of $205 for 25,000 U.S. Steel shares; Oct 24 close
  −6.38 points (−2.09%); Oct 28 −12.82%; Oct 29 −11.73% on 16.4M
  shares; ticker ran until ~7:45 p.m.; Babson's Sept 5 prediction.
  Capture: `sources/wiki-crash.txt`.
- **S6 — Federal Reserve History, "Banking Panics of 1930-31"**.
  https://www.federalreservehistory.org/essays/banking-panics-1930-31
  — Caldwell collapse (Bank of Tennessee closed Nov 7, 1930;
  correspondent cascade); Bank of United States ceased operations
  Dec 11, 1930, fourth-largest bank in New York City; hoarding and
  reserve accumulation shrank the money supply. Capture:
  `sources/fedhistory-panics.txt`.
- **S7 — Federal Reserve History, "The Great Depression"**.
  https://www.federalreservehistory.org/essays/great-depression
  — money supply fell by nearly 30 percent, fall 1930 to winter
  1933; bottom in March 1933, banking system collapsed, national
  banking holiday declared. Capture:
  `sources/fedhistory-depression.txt`.
- **S8 — FDIC, "The FDIC's First Fifty Years"** (official FDIC
  history, FRASER text).
  https://fraser.stlouisfed.org/files/text/publications/fdic/firstfiftyyears_history.txt
  — "From the stock market crash in the fall of 1929 to the end of
  1933, about 9,000 banks suspended operations, resulting in losses
  to depositors of about $1.3 billion"; ~4,000 closures in the first
  months of 1933; bank holiday March 6, 1933. Capture:
  `sources/fdic-fifty.txt`.
- **S9 — Galbraith, The Great Crash 1929** (suicide statistics), as
  reported in History.com, "1929 Stock Market Crash: Did Panicked
  Investors Really Jump From Windows?" and the book's full text
  (archive.org). https://www.history.com/articles/stock-market-crash-suicides-wall-street-1929-great-depression
  — US suicides in Oct/Nov 1929 among the lowest months of 1929;
  NYC chief medical examiner Charles Norris: 44 Manhattan suicides
  in four weeks vs 53 in the same period of 1928; US suicide rate
  17.0 per 100,000 (1929) → 21.3 (1932).
- **S10 — Economic Report of the President 2018, Table B-11**
  (Lebergott-based historical labor series, govinfo).
  https://www.govinfo.gov/content/pkg/ERP-2018/pdf/ERP-2018-table11.pdf
  — 1933 civilian unemployment 12,830 thousand = 24.9 percent.
  Corroborated by Romer (1993), JEP Table 1 (FRASER).

## Claim ledger

Full ledger: `Episode_Claim_Ledger_1929-crash_E1.csv` — 24 claims
(C01–C24), every narration claim and number mapped to a claim, every
direct quotation verified as an exact substring of its captured
source (the two spoken quotations: Fisher, C07; Babson, C06 — both
mechanically verified 2026-11-20). The prior E1 ledger's C1–C5 are
absorbed: old C1 → C01; old C2 → C04; old C3 → C12; old C4 → C13;
old C5 → C18.

## Titles and thumbnail concepts (K24 — three pairings, one ★)

1. **★ "Where Did the Money Go? The Crash of 1929"** — Thumbnail
   concept: Black Tuesday on the exchange floor — a sea of brokers
   under a rain of ticker tape, one giant hand stamping three
   ledger piles PRICES / LOANS / DEPOSITS, the first pile already
   toppling. In-image text: "WHERE DID THE MONEY GO?" — the
   episode's central question, and the promise the narration
   literally answers pile by pile.
2. **"The Crash Didn't Cause the Depression. The Banks Did."** —
   Thumbnail concept: a 1930 bank-run queue stretching from a
   marble bank door, a hand-lettered CLOSED sign, the date stamp
   "1930" in gold. In-image text: "THE BANKS DID IT" — truthful to
   the episode's thesis (the Depression's depth came from the
   1930–33 banking collapse), and a genuine argument with the
   familiar story.
3. **"Sixteen Million Shares: The Day the Ticker Couldn't Keep
   Up"** — Thumbnail concept: the NYSE visitors' gallery on Black
   Tuesday, the ticker machine spewing an endless paper ribbon
   over the crowd, clock reading 7:45. In-image text: "16 MILLION
   SHARES, ONE DAY" — the documented record volume of October 29,
   1929 (C10).

Recommendation: pairing 1 — it asks the exact question the episode
is built to answer and promises the three-pile ledger treatment no
competitor offers. (Concepts only; the owner makes the images with
Nano Banana at the publication stage, per the standing thumbnail
priority rule.)

## Next-episode hook (planted in B10)

March 1933: Roosevelt closes every bank in America; the next
episode asks which banks were allowed to reopen and whose deposits
the United States would guarantee — the 1933 bank holiday and the
birth of deposit insurance.
