# Episode 9 comparison stage (M1 + M2) — 1971: the gold window

Run key: `e9-1971-gold-window` · Comparison retrieved and read 2026-11-24,
against the topic packet `00_PLAN.md`. Purpose (owner's standing definition):
learn what angles the strongest existing treatments covered, what weaknesses
and gaps they have, and what errors they made — so our angle is chosen
against facts, not tone.

## Selection (surveyed 2026-11-24 via yt-dlp search metadata)

The field was surveyed by view count and direct relevance to the 1971
decision itself. The three retrieved transcripts are the field's reach
leaders that actually treat 1971:

| # | Video | Views (2026-11-24) |
|---|---|---|
| T1 | Johnny Harris — "Gold Explained, Finally" | 5,651,431 |
| T2 | Economics Explained — "Was Dropping The Gold Standard A Mistake?" | 1,872,794 |
| T3 | How Business Worked — "WTF Happened In 1971?" | 1,344,432 |

Surveyed but not retrieved (M1 cap is three): the closest structural
analogue to our format is TheDeclassifiedPast, "Why Gold Was $35 in 1971"
(1,572 views) — its public chapter list (Camp David, Triffin, "who paid")
mirrors our section map almost exactly, but at ~1.6K views it is not one of
the field's strong treatments; noted here from its public description only,
no transcript retrieved. Next tier: a Daniel Mitchell lecture, "Nixon Ends
Bretton Woods International Monetary System" (456,791 views, lecture
recording); Investigate Money (96,360). Everything else on the topic is
under ~165K views.

## M1 — retrieval record

Retrieval method (all three): `youtube-transcript-api` (Python, venv at
`runtime/tmp/ytdlp-venv`) against the video's English caption track; saved
verbatim, one caption snippet per line with its start timestamp, under
`runtime/e9/comparison/`. (yt-dlp watch-page extraction was bot-blocked
from this host; the transcript-API route was used instead.) Retrieval date
for all three: **2026-11-24**.

### T1 — Johnny Harris, "Gold Explained, Finally"
- Channel: Johnny Harris · Video ID: `JMObz0Dgq7M`
- URL: https://www.youtube.com/watch?v=JMObz0Dgq7M
- Views: 5,651,431 (yt-dlp search metadata, 2026-11-24) · Duration: 32:16 ·
  Uploaded 2025-10-24
- Caption track: English, creator-supplied (manual) · 835 snippets · 6,959 words
- File: `comparison/t1-johnny-harris.txt`
- SHA-256: `17e0a1f01c36ef648d0ed93deda3c795eea3141c080d9d0413a96bc3a13e1b01`

### T2 — Economics Explained, "Was Dropping The Gold Standard A Mistake?"
- Channel: Economics Explained · Video ID: `S-6WNmL26wE`
- URL: https://www.youtube.com/watch?v=S-6WNmL26wE
- Views: 1,872,794 (yt-dlp search metadata, 2026-11-24) · Transcript span 00:00–16:44
- Caption track: English, auto-generated · 493 snippets · 3,772 words
- File: `comparison/t2-economics-explained.txt`
- SHA-256: `a51555b8ca9296187d209f37c16df076c3c111f3ee7ca49eb22d87afbe8b7035`

### T3 — How Business Worked, "WTF Happened In 1971?"
- Channel: How Business Worked · Video ID: `HchNA3a9L5E`
- URL: https://www.youtube.com/watch?v=HchNA3a9L5E
- Views: 1,344,432 (yt-dlp search metadata, 2026-11-24) · Duration: 18:24
- Caption track: English, auto-generated · 433 snippets · 3,258 words
- File: `comparison/t3-how-business-worked.txt`
- SHA-256: `355de0c4eb99fa49080b4f22cd52ecee0c70f9a0848a8e3c0b9126fe226bfb53`

---

## M2 — T1: Johnny Harris, "Gold Explained, Finally" (32 min)

**Angles covered.** A psychology-of-money arc, not a 1971 video: gold's
cosmic origin and properties → belief turns metal into money → coins,
conquest, gold rushes → paper banknotes and bimetallism → the classical
gold standard → the Fed's creation (1913) → the 1920s boom and the
Depression → 1933 → Bretton Woods (from ~23:04) → the $35 promise →
redemptions → 1971 → the fiat era and a balanced debate about the Fed →
today's central-bank gold buying and Bitcoin. 1971 is the climax of the
arc but receives roughly ninety seconds (24:43–25:50), including a clip of
Nixon's own voice reading the suspension sentence.

**What it explains well.** The belief frame is genuinely clarifying, and
the Bretton Woods bargain — dollars as king because foreign governments
could swap them for gold at $35 — is stated cleanly in about ninety
seconds. It is honest about scholarly disagreement throughout.

**Gaps against the packet.** Triffin: never named; the dilemma is not even
described — the drain is just "printing more money… the world catches on."
Claims-vs-gold arithmetic: none — no figures of any kind for the gold
stock or foreign claims, no 1961 crossover, no ratio. Camp David: absent.
Britain's $3B request: absent. The Aug 15 package: only the convertibility
sentence appears; the wage/price freeze and the import surcharge are never
mentioned. Smithsonian aftermath ($38, $42.22, floats): absent — the video
jumps from 1971 to the present day. The Ledger: absent — instead of who
paid and who profited, the back half debates whether the Fed is competent.
London Gold Pool and the other defences: absent.

**Proven errors** (checked against the packet's named sources):
1. [25:07] Interviewee: *"And the Treasury ran out of gold and we shut
   the gold window in 1971."* The Treasury had not run out. Roughly $10B
   of gold — under 10,000 tonnes, but far from zero — remained in August
   1971; the window was closed pre-emptively because foreign claims stood
   at roughly three times the stock. Sources: Federal Reserve History,
   "Nixon Ends Convertibility…"; Office of the Historian gold-stock
   figures (both named in the packet).
2. [21:01–22:04] On 1933: the government *"could now print as much or as
   little money as they wanted to guide the economy's behavior"* and
   *"This is called fiat money… It started in 1933."* 1933–34 ended
   domestic redemption and private ownership only; the dollar remained
   officially convertible into gold at $35/oz for foreign governments
   until 1971 — as this same video correctly describes at 23:04 onward.
   The 1933-fiat claim contradicts the video's own Bretton Woods section
   and the record. Source: Federal Reserve History, "Creation of
   Bretton Woods"; the $35 redemption promise 1944–71 (packet seed claim).

**Imprecisions / folklore (not counted as proven errors).**
[16:52–17:03] Post-1913, "you couldn't just go to the bank and exchange
your paper for gold" — domestic redemption in fact continued until 1933.
[25:00] France "apparently sends a Navy ship" to New York to demand gold —
hedged by Harris himself ("apparently"); the warship story is undocumented
in Federal Reserve History and the Office of the Historian (see synthesis).
[23:20] Bretton Woods gathered "a couple dozen countries" — 44
delegations attended.

---

## M2 — T2: Economics Explained, "Was Dropping The Gold Standard A Mistake?" (~17 min)

**Angles covered.** An evaluation, not a narrative: cold open on the
Aug 15, 1971 announcement → "was it a mistake?" → how Bretton Woods worked
→ why fixed rates strain (the shock-absorber analogy) → Vietnam-era
borrowing, the overvalued dollar, French redemptions → a full-reserve vs
fractional-reserve explainer → "the preemptive decision was taken to
suspend" (~06:12) → a long pros/cons audit: trade ease, financial
repression, price stability, the Depression evidence, why the 1970s
inflation wasn't the gold exit's fault, gold's unequal distribution, the
arbitrage problem with returning at an off-market price, money-supply
growth (GDP 1951–71 vs 1971–91), and the closing argument that gold's
value is also belief.

**What it explains well.** The best mechanism account in the field: why a
peg removes the exchange-rate shock absorber, and how a fractional-reserve
gold promise dies by run dynamics. It correctly states that convertibility
was available to foreign participants only, "not regular everyday
Americans" [02:22]. It steel-mans both sides of the return-to-gold debate.

**Gaps against the packet.** Triffin: never named — the run logic is
described generically, with no 1960 warning and no warner. Arithmetic:
none — "america simply didn't have enough gold to honor all of these
transfers endlessly" is as close as it gets; no stock figure, no claims
figure, no 1961 crossover, no 3× ratio. Camp David: absent — the decision
has no scene, no room, and no people beyond Nixon's name in the cold open
(Connally and Volcker never appear). Britain's $3B request: absent. The
Aug 15 package: only the suspension; freeze and surcharge never mentioned.
Smithsonian aftermath: absent. The Ledger: the financial-repression
section [07:28–09:10] is the only ledger-like passage in the whole field —
savers lose, borrowers and indebted governments gain — but it is abstract
and unattached to 1971's actual parties; foreign official holders, the
episode's first payers, never appear in that role. London Gold Pool:
absent.

**Proven errors:**
1. [01:45] *"The gold standard as it existed up until 1971 was first
   introduced in 1944."* 1944 introduced the Bretton Woods gold-exchange
   system; gold standards long predate it — the US was on gold through
   the nineteenth century (Gold Standard Act 1900) and the $35 price
   itself dates to the Gold Reserve Act of 1934. Source: Federal Reserve
   History, "Creation of Bretton Woods."
2. [00:27] The decision *"preceded two decades of record-high inflation
   in the us where prices are increasing by double digit percentages
   year on year."* US annual CPI inflation reached double digits in only
   four years — 1974, 1979, 1980, 1981; most years of the 1970s and 1980s
   were single-digit. Source: BLS CPI annual averages, via FRASER.
3. [00:15–00:24] Gold "more than tripled" in five years, so *"the
   american dollar lost more than two-thirds of its value."* The
   inference conflates gold's repricing from the abandoned $35 parity
   with the dollar's value. Against other currencies, the Federal
   Reserve's trade-weighted measures (H.10, via FRASER) show a fall on
   the order of a quarter at the late-1970s trough — and US consumer
   prices rose roughly 40% over 1971–76, not the tripling a two-thirds
   loss of value would require.

**Not alleged:** [05:19] "a speech standard" is an auto-caption garbling
of "specie standard," a caption artifact, not the creator's error.

---

## M2 — T3: How Business Worked, "WTF Happened In 1971?" (18 min)

**Angles covered.** A debunk of the wtfhappenedin1971 chart folklore:
the opening montage of post-1971 divergence charts (wages vs productivity,
housing, inequality) → Nixon's suspension clip → "there is a little bit
more to it than that" → a Bretton Woods explainer → de Gaulle and the
"exorbitant privilege" → French conversions and the gold drain → why we
can't go back → the post-1971 gold price → inflation existed under Bretton
Woods too → money-supply growth → "what else changed in the 1970s?" (GDP
also took off; the real accelerants were 1980s Thatcher/Reagan policies)
→ the charts' inflection is really ~1980, and compounding data naturally
forms hockey sticks → verdict: the 1971 narrative is oversold.

**What it explains well.** The hockey-stick critique is the single best
analytical move in the field, and the video is right that several famous
charts bend around 1980, not 1971. It correctly gives 44 countries and
three weeks for Bretton Woods, correctly states that only central banks
could convert and that Americans could not own gold — and that Americans
have more right to own gold today than before 1971.

**Gaps against the packet.** Triffin: absent entirely. Camp David: absent
— the most dramatic scene in the story, a secret weekend that decided the
world's money, is never mentioned. Connally appears only as a name inside
the archival clip. Britain's $3B request: absent. The Aug 15 package: only
the convertibility sentence; the 90-day freeze and the 10% surcharge —
two-thirds of what Nixon actually announced that night — are never
mentioned. Smithsonian aftermath: absent. Arithmetic: gestured at ("far
more dollars in circulation than the US Fed had the reserves to convert";
"burned through about half of their total reserves") but no series, no
dates, no 1961 crossover, no ratio. The Ledger: displaced rather than
filled — the video's answer to "who paid" is a general inequality story
whose villains are 1980s policies, not the parties of 1971. London Gold
Pool, swap lines, the Bundesbank's May 1971 float: all absent.

**Proven errors:**
1. [10:26] *"Immediately following the suspension of gold
   convertability, the price of gold relative to the dollar shot up by
   almost 1,000%."* It did not. Gold averaged about $41 in 1971 and ended
   the year near $44; a ~1,000% rise (to roughly $450) was not reached
   until 1979, and the $850 peak came on Jan 21, 1980. Source: LBMA gold
   price series (named in the packet).
2. [04:35] The conference created *"the International Monetary Fund, the
   predecessor to the World Bank and World Trade Organization."* The IMF
   is the predecessor of neither: Bretton Woods created the IMF and the
   World Bank (IBRD) side by side, and the WTO descends from the GATT of
   1947. Source: Federal Reserve History, "Creation of Bretton Woods."

**Folklore asserted as fact:** [08:01] De Gaulle's successor *"President
Pompedu, would eventually sail a battleship into New York Harbor to
collect the gold owed to them."* No such event appears in Federal Reserve
History or in the Office of the Historian's record; French conversions
were settled by earmarking gold at the Federal Reserve Bank of New York.
The tale circulates widely in weaker sources — which is exactly why it
survives — but as narrated here, a named president sails a named warship
into a named harbour, and none of it is documented. (Harris, T1, repeats
a softer version hedged with "apparently.")

**Imprecisions.** [05:26] "The American Fed… demanded that their own
people hand over almost all the gold they owned" in 1933 — the surrender
was to the Treasury under Executive Order 6102; US monetary gold was
Treasury gold, not the Fed's (the same slip recurs at [08:12], "the US
Fed had the reserves"). [12:07] "The price of oil rose sharply on the
announcement" — the sharp oil shocks were October 1973 and 1979; the
1971–72 devaluation adjustment for oil was about 8.5% (Geneva I,
Jan 1972). [07:47] De Gaulle "called this the extraordinary privilege" —
the phrase is the *exorbitant* privilege, associated with his finance
minister Valéry Giscard d'Estaing.

---

## Synthesis — the field, the gaps, and our difference

**What the field covers.** All three explain the Bretton Woods bargain
clearly and in almost identical terms (currencies pegged to the dollar,
the dollar pegged to gold at $35, convertibility for governments only).
T2 owns the mechanism (why pegs strain, how fractional-reserve promises
die by runs). T1 owns the long psychology (belief as money's substrate).
T3 owns scepticism about the post-1971 folklore charts. Two of the three
(T2, T3) even close on the same metaphor — gold as "training wheels" —
which shows how completely the field has converged on verdict language.

**What nobody covers.** Across 13,989 words of competitor transcript, the
following packet elements appear **zero times**: Robert Triffin and his
1960 warning; Camp David, Aug 13–15, 1971; Britain's $3 billion
gold-cover request; the wage-and-price freeze (EO 11615); the 10% import
surcharge (Proclamation 4074); the Smithsonian Agreement and the $38
revaluation; the second devaluation to $42.22; the London Gold Pool; and
any number at all for the gold stock or the foreign claims — no 1961
crossover, no ~3× ratio, no 20,000-to-under-10,000 tonnes. The Aug 15
decision exists in the field only as one quoted sentence; the room where
it was decided, the trigger that forced its timing, and two-thirds of the
package announced that night are invisible. And no competitor fills the
Ledger with the actual parties: the field's nearest approach (T2) is an
abstract savers-vs-borrowers passage that never names the foreign
official holders who were 1971's first payers.

**Recurring errors and folklore.**
- *The French warship.* T1 repeats it hedged; T3 asserts it with a
  president and a battleship. Undocumented in the primary record — the
  field's most durable legend.
- *The empty vault.* T1 says outright that "the Treasury ran out of
  gold." The truth — roughly $10B remained, against claims of roughly
  three times that — is more damning and more interesting: the window was
  closed by arithmetic, not by an empty room.
- *Regime conflation.* T1 dates fiat money to 1933; T2 dates the gold
  standard itself to 1944. The field cannot keep the three regimes
  separate: the classical standard, the 1933 domestic break, and the
  1944–71 official window.
- *Gold-price drama detached from the series.* T3's "almost 1,000%
  immediately" and T2's "the dollar lost two-thirds of its value" both
  dissolve against the LBMA series and the Fed's trade-weighted data.
- *"Temporary" as garnish.* All three quote or touch the word; none makes
  it the question. T3 spends it on a Watergate joke.

**Our truthful treatment difference.** Our episode is built from the
elements the field omits, each bound to the packet's named sources:
1. **The arithmetic is the plot.** The two FRASER lines — the gold stock
   falling from ~20,000 tonnes toward under 10,000 while foreign claims
   pass it (~1961) and reach roughly 3× cover by August 1971 — drawn as
   the episode's central chart. No competitor shows a single one of
   these numbers.
2. **The Warning has a name and a date.** Triffin told Congress in 1960,
   on the record, exactly how the system would end; the episode's spine
   is that the ending was predicted, in writing, eleven years early.
3. **The decision is an event, not a sentence.** Britain's $3B request
   (with the Aug 11/Aug 12 disagreement carried openly, per the packet),
   the secret Camp David weekend, and the *full* Aug 15 package —
   suspension, freeze, surcharge — not just the one quoted line.
4. **The aftermath is dated.** Smithsonian $38 (Dec 1971), $42.22 (1973),
   floats, gold re-legalised Dec 31, 1974 — and the statutory price still
   $42.22 today (31 U.S.C. 5117(b)), so "temporary" is measured against
   the statute book, not asserted.
5. **The Ledger is filled with the real parties.** Foreign official
   holders paid; the US Treasury and post-1974 gold holders profited;
   frozen wage earners and peg-defending central banks bore the cost;
   Nixon and Connally walked away clean; the counterfactual — what a
   completed gold run would have cost — is marked unknown, as the packet
   requires.
6. **Error discipline.** No warship, no empty vault, no 1933 fiat: the
   three claims the field repeats most are the three our script checks
   against Federal Reserve History, the Office of the Historian, and the
   LBMA series before a word is narrated.
