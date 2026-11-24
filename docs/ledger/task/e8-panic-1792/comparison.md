# Episode 8 competitor comparison — Panic of 1792

Method (rule M1): the strongest existing YouTube treatments were retrieved
with `yt-dlp` (agent retrieval) on 2026-11-24 and read in full from their
caption tracks. The `.en-orig.vtt` files proved byte-identical duplicates of
the `.en.vtt` files and were removed (E7 precedent); kept transcripts are in
`transcripts/` with plain-text extracts alongside. View counts and runtimes
are as returned by yt-dlp on the retrieval date. Factual errors below were
checked against this packet's sources (source-map.md, S1–S8).

**Field verdict first: the topic is essentially unowned on YouTube.** No large
channel has treated the Panic of 1792; the most-viewed treatment found has
1,255 views. Two further treatments were found but not transcribed (M1 caps
the comparison at three): "America's First Stock Market Crash: The Panic of
1792" — Before WallStreet (`WAV9FjwZEKo`, 2 views, 9:30) and "5.30 The
Financial Panic of 1792" — The Political History of the United States podcast
(`C_fC-JEsCEU`, 86 views, 37:53).

## V1 — "William Duer and the Panic of 1792", Founder of the Day

- Video: `z8vGfcK7pgE` · 1,255 views · 8:07 · transcript SHA-256
  `1927c8890fac9148e18cccc42da434fd36aea485148e94e4d6e16b39316412d8` (~2,835
  caption words, inflated by rolling-caption duplication).
- **Angle: biography.** Duer's life carries the video — army service, the
  Caribbean, Congress, army contracts, the marriage, the Scioto land scheme
  and the "French 500", prison and death. The crash is an episode in the life,
  not a mechanism.
- **Errors and gaps (checked against S1–S8):**
  - Claims Hamilton "starts the stock exchange" with the Bank of New York and
    other banks a few weeks after the panic. **Wrong:** the Buttonwood
    Agreement was the 24 brokers' own pact (May 17, 1792), not Hamilton's
    creation (S6, S1).
  - The BUS subscription mechanics are garbled ("you needed to buy some
    securities if you wanted to pay off your bonds") — the actual gear
    (installments payable three-quarters in sixes, S1) is never explained, so
    the corner's logic is invisible.
  - Calls the panic "what we would call a depression today". **Contradicted by
    the scholarly record:** no discernible recession; output grew every year
    1790–96 (S1, S3).
  - The Scioto/French-500 material is Duer-adjacent but loosely conflated with
    the 1792 crash itself.
  - **No crash dates, no prices, no sinking fund, no Seton, no numbers at all;
    Duer's creditors are never named as people who bore a cost.**

## V2 — "The Panic of 1792: America's First Wall Street Crash That Shaped Finance", Finance Historian Official

- Video: `_xLeayLyT2M` · 45 views · 11:58 · transcript SHA-256
  `6085de1e676d20e7ea666397de38a51e75758489482d01063c39d61794b06624` (~4,050
  caption words).
- **Angle: generic explainer.** AI-narrated survey — speculation was bad,
  Hamilton was decisive, lessons were learned. No documents, no dates, no
  mechanism.
- **Errors and gaps:**
  - States the Bank of the United States' creation was "in many ways a direct
    response to the financial instability that the panic of 1792 had exposed".
    **Chronologically false:** the BUS was chartered in February 1791 and
    opened in December 1791, before the panic (S1).
  - Says speculators were left holding "worthless paper". **False:** sixes
    fell about 25% and recovered; holders were made whole by the recovery
    (S1).
  - Claims the panic devastated the whole economy ("ripple effects reached
    every corner"; possibly "a much deeper recession or even a depression").
    **Contradicted by S1/S3** (growth every year 1790–96).
  - Hamilton's rescue is a vague "negotiated a deal… federal government to
    provide financial backing… infusion of government support" — **no sinking
    fund, no collateral plan, no 7% penalty rate, no commission fight, no
    March 9, no Macomb, no Buttonwood, no Duer's fate, no creditors.**

## V3 — "1792: The Secret Pact That Built Wall Street's First Crash", Ledger Noir

- Video: `kvihh48as9w` · 8 views · 4:22 · transcript SHA-256
  `722ea510f1f12eadece826e6fcea528a474a3c72e50a87be57edb3dbd196a026` (~1,229
  caption words).
- **Angle: conspiracy.** A "secret pact/cartel" of insiders supposedly built
  the crash.
- **Errors and gaps:**
  - **The core chronology is inverted:** the Buttonwood Agreement (May 17) is
    presented as the pact that "set the stage for the first great financial
    collapse" — the crash came in March; the agreement was a response to it
    (S6, S1).
  - "Banks failed." **False:** no U.S. bank failure occurred until 1809 (S1).
  - "Insiders like Duer's creditors eventually recovered their money."
    **Contradicts the record:** Duer died insolvent in debtors' prison; his
    creditors were not made whole (S4, S8).
  - "Issuing $80 million in bonds" — unsourced and loose; the funded domestic
    conversion was $64.5 million (S1).
  - "He promised investors 4% monthly returns" — unsourced in this packet's
    sources.
  - The trigger is given as "the Bank of New York refused to renew his loans"
    — a mechanism error against the scholarly account (BUS credit contraction
    plus the Livingston specie drain, S1/S4).
  - The mob-dragged-partner anecdote is unverified in the captured sources.
  - **Gets right:** the March 23 prison date, the ~25% fall, the 24 brokers,
    the fixed quarter-percent commission.

## The gap, and our owned angle

Every existing treatment does one of three things: Duer's biography (V1), a
generic morality tale (V2), or a conspiracy built on an inverted chronology
(V3). **None of them follows the leverage chain end to end** — the new national
bank's credit flood, Duer and Macomb's mutually endorsed notes, the corner in
the very bonds every bank shareholder needed for his installments, the rivals'
specie squeeze, and the chain of defaults through the endorsement web. **And
none of them settles the ledger**: who paid, who profited, and who bore the
cost.

Our angle, in the channel's follow-the-money frame: **the system was rescued
and the speculator was not.** Hamilton refused Duer personally — "act with
fortitude and honor" — while saving the market around him with a rescue
designed in dated, documented steps (the March 19 collateral call, the secret
March 22 Bagehot letter, the Sunday March 25 authorization, purchases spread
across upwards of eighty sellers for $243,000 — less than the smaller 1791
trial run). The cost landed where the narration's Ledger puts it: on Duer
(everything, then his freedom, then his life in a cell), on Macomb, on Walter
Livingston's $203,000, and on the unnamed lenders whose recovery is honestly
marked **unknown**. The documents themselves carry the episode — Hamilton's
February 10 warning, the secret March 25 letter, and the one-page Buttonwood
text that closes it.
