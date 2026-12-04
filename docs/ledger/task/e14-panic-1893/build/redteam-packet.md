You are an independent red-team reviewer for a documentary narration script (Time And Ledger, Episode 14: The Panic of 1893). You did not write this text. Your job is to attack it before it is locked. Be adversarial and specific; do not praise.

TASK — three passes:
1. CLAIM TRACE: every figure, date, quantity and quotation in the narration must trace to a row of the claim ledger below (claims C1–C27, verdicts CONFIRMED / CORRECTED / UNRESOLVED / DROPPED). Flag: any number or date with no ledger row; any number that differs from its row (including by rounding that is not signalled by "about"/"more than"); any use of an UNRESOLVED claim (C16, C23) or the DROPPED claim (C27); any quotation that is not verbatim in its cited source as quoted in the ledger record (the one planned quotation is Cleveland's "$100,000,000 has been regarded as an adequate amount to accomplish its object").
2. BANNED LIST: the following must not be asserted, including by paraphrase or implication: B1 "over 500 banks failed"; B2 "25% unemployment in 1893" or any unemployment figure without an estimate label; B3 a reserve of ~$65M in early 1895; B4 a syndicate profit of ~$4.34M or the 112¼ price stated as profit; B5 any Dow Jones percentage move for 1893; B6 "$100M reserve required by the Resumption Act"; B7 "Morgan rescued/saved the country" as narration (attributed contemporary opinion only); B8 any precise figure for gold actually shipped from Europe under the contract; B9 the Sherman Act stated as the single cause of the panic. Note: the narration quotes the "500 banks" form once in order to correct it — judge whether the correction is unambiguous or whether it still plants the false figure.
3. STORY CRAFT: judge against these items: (a) one clear thesis a first-time viewer can restate; (b) every section transition motivated; (c) documents/evidence named, not decoration; (d) numbers dramatized (anchored in time/place/consequence), not listed; (e) the Ledger section names who paid, who profited, who bore the cost, with unknowns marked unknown; (f) no claim stronger than its source; (g) written for the ear (sentences survive being heard once); (h) the ending earns its callback. Flag weak items with the exact sentence.

OUTPUT: a numbered findings list. For each finding: severity (BLOCKER / SHOULD-FIX / NOTE), the exact narration sentence or figure, the ledger row it violates or the craft item it fails, and the minimal fix. End with one verdict line: LOCK, FIX-THEN-LOCK, or REWRITE. If a pass is clean, say so explicitly for that pass.

=== NARRATION (narration.md) ===
# Episode 14 — The Panic of 1893 (narration)

Series position: Episode 14. Prequel to Episode 11 — this episode
ends on the February 8, 1895 gold contract that Episode 11 opens
with.
Status: text for the governed text lock, 2026-12-04.
Target duration: about ten to eleven minutes at the series pace.
Source discipline: every claim, figure and date traces to
claim-ledger.csv (Gate 1 verified record, gate1-verification.md);
banned claims B1–B9 excluded; the two UNRESOLVED claims (C16,
C23) do not appear.

## Exhibit

On February 8, 1895, the Treasury of the United States signed a
contract it never expected to sign. The government would sell
$62,315,400 of its own bonds — not to the public, but to a
private syndicate of bankers in New York and London. In return,
the bankers would deliver 3,570,000 ounces of gold coin, at
least half of it drawn from Europe. The Treasury's gold reserve
— the fund standing behind every paper dollar in the country —
was down to $41,340,181. This is the story of how it emptied.

## Question

No war did this. No foreign enemy did this. The United States
of 1893 was rich and at peace — and within two years its gold
reserve would fall so low that the President of the United
States would sit across a table from a private banker and ask
for gold. Nobody stole the gold. Nobody burned it. It left
through the front door, lawfully, a note at a time. Every
paper dollar in the country rested on one assurance: the gold
is there. How does a
government run out of gold in peacetime, slowly, in public,
under its own laws? The answer is a machine — and Congress
built it.

## Rules

Start with the rules, because the rules are the story. Since
1879, the United States had redeemed its paper money in gold
coin on demand. Behind that promise stood a fund — the gold
reserve, built up since 1879 for exactly this promise. It
existed for one purpose: so that any holder of the
government's paper could be paid in gold on the day he asked.
No statute fixed its size. President Cleveland, in his annual
message of December 1894, put the custom into one sentence:
"$100,000,000 has been regarded as an adequate amount to
accomplish its object." Regarded. Not required, not enacted —
regarded. A custom was the only lock on the door. Then, in
July 1890, Congress added a second rule. The Sherman Silver
Purchase Act ordered the Treasury to buy silver — 4,500,000
ounces of it, every month, at the market price — and to pay
with a new paper note. The law let the Secretary of the
Treasury redeem that note in gold or in silver, as he chose.
In practice, the Treasury paid gold. Every time.

## Machine

Now watch the machine run. The Treasury buys the silver and
pays with the new notes. The notes go out into the country.
But a note is a promise, and its holder can walk into the
Treasury and demand coin. He asks for gold — gold is what the
world accepts. The Treasury pays him gold, out of the reserve.
And then the note does not die. By law it is reissued, and it
can be presented again. And again. Cleveland described the
loop himself, in the message that called Congress into special
session in August 1893: a note paid out for silver, presented
for gold, sent out again — an endless chain. The purchases did
not pause for doubt, either. Month after month, in good times
and bad, the order stood: buy the silver, issue the note. The
machine ran a little over three years. In that time the
Treasury bought 168,674,682 ounces of silver and issued
$155,931,002 in notes against it. Between May 1892 and July
1893 alone, more than $54,000,000 of the notes went out — and
$49,000,000 came back out of the reserve in gold paid for
their redemption. The silver stayed in the vaults. The gold
walked out the door. And the reserve told the story in public,
one dated figure at a time. In March 1893 it stood at about
$101,000,000. In April it fell below the hundred-million line
for the first time since the fund was established:
$97,011,330. Cleveland wrote that the decline itself was the
danger. Every newspaper reader could watch the fund shrink,
and every holder of paper could do the arithmetic of fear: if
the gold runs out, the last man in line is paid in silver.
Rational men joined the line early. The machine needed no
villain. It needed only its own rules — and time.

## Warning

The warnings came in order. The railroads — the largest
industry in the country — had been built ahead of their
traffic, on borrowed money. In November 1890 the great London
house of Baring Brothers nearly failed over Argentine loans,
and European investors grew shy of American paper. Then, on
February 20, 1893, the Philadelphia and Reading Railroad could
not pay its debts and passed into the hands of receivers. A
failure that size does not stay in one ledger. Every bank that
had lent to the road, every town that lived by it, felt the
ground move. In the interior, depositors were already drawing
out their money and hoarding it. Until that winter, the
shrinking reserve had been
Washington's problem — a number in a Treasury statement. Now
it became a question asked at every bank counter in the
country: is my money still there?

## Break

In the first days of May 1893, the stock market broke. On
May 5, the National Cordage Company — the rope trust, a market
favourite — failed and passed into receivership. Credit, which
is only trust with a date on it, vanished. Then the banks
began to close their doors. Across the country, depositors
queued for their money; banks suspended cash payments;
currency went into hoards and mattresses. The suspensions
fell hardest on the West and the South, where the banks were
smallest and the nearest help far away. Count the damage
the way the Comptroller of the Currency counted it, for the
year ending October 31, 1893: 158 national banks suspended.
86 of them reopened when the fear passed. 65 were gone for
good — placed in the hands of receivers, owing $83,042,347.
You will find a larger number in most tellings of this story:
500 banks, failed. The record does not say that. The 500 comes
closer to the count of banks of
every kind that suspended at some point in those months —
most of them briefly, most of them reopening. The truth is
smaller, and in a way worse: the system did not collapse. It
froze. And so the banks improvised. On June 17, 1893, New
York's clearing house began issuing emergency paper of its own
— loan certificates the banks would accept from one another
when nothing else would serve. $41,500,000 were issued;
$38,300,000 were outstanding at the peak; every dollar was
redeemed by November 1. America had no central bank. In the
summer of 1893 it had a fund, a custom — and an improvisation.

## Ledger

Now the ledger: who paid, who profited, and who bore the cost.
Cleveland got his repeal. He had called Congress into special
session that August to demand it, and on November 1, 1893, the
silver-purchase clause was struck from the law and the machine
stopped buying. By December 1894, Cleveland could tell
Congress the machine's full account: more than $147,000,000 in
gold had been paid out of the Treasury redeeming the
silver-purchase notes. The depression did not stop. It ran on toward
1897, and the reserve — no longer drained by the chain — was
drained instead by a frightened country's demand for gold.
Twice in 1894 the Treasury sold bonds to refill the fund:
about $58,600,000 in February, and about $58,500,000 in
November. Watch the fund anyway. January 1894: $74,108,149.
July 1, 1894: $64,873,024. February 8, 1895: $41,340,181. The
bond sales had bought months. They had not bought safety. So
the Treasury signed the contract this episode opened with. The
syndicate — Morgan's house in New York, Belmont, and their
European partners — delivered 3,570,000 ounces of gold coin,
at least half of it obtained in Europe, and undertook to
protect the reserve from being drained again. The Treasury
paid with $62,315,400 of 4 percent bonds. Who profited? The
syndicate's own account book answers to the cent:
$1,534,516.72, divided among the American members in September
1895. What the European account earned, the book does not
state. That figure is unknown. Who bore the cost? The
depositors who queued. The borrowers who were called. The
workers of a four-year depression in a country that kept no
official count of its unemployed — the standard later estimate
puts 1894 above 18 in every 100 workers, and it is an
estimate, not a count. And who walked away clean? The
machine's authors. The silver law was repealed as though it
had been a weather event. No account was ever rendered for
the chain itself.

## Echo

The contract held. By July 8, 1895, the reserve stood at
$107,571,230 — above the old line again. The fund had
recovered. The argument had not: it would consume the presidential
election of 1896 and put William Jennings Bryan at the head
of the President's own party, and the question beneath it — whose
money the dollar really was — would outlive everyone in this
story. The lessons were written down the slow way. In 1900,
the law finally did what custom never could, and set a gold
reserve in statute. Twenty years after the panic, the country
built the institution it had improvised in a fortnight in June
1893. But begin where the paper begins. A reserve is a promise
with a number on it. In 1893, America watched the number fall
— in public, month by month — and learned what a promise is
worth on the day everyone asks for it at once.

=== CLAIM LEDGER (claim-ledger.csv) ===
claim_id,claim,source,status
C01,"Sherman Silver Purchase Act: Act of July 14 1890, ch. 708, 26 Stat. 289; Treasury to buy 4,500,000 oz silver monthly; paid in Treasury notes of 1890 redeemable in gold or silver coin at the Secretary's discretion",CRS R41887 fn. 28; Cleveland special-session message Aug 8 1893,confirmed
C02,"Bland-Allison Act: Feb 28 1878, ch. 20, 20 Stat. 25; purchase $2-4M of silver monthly and coin into silver dollars",CRS R41887 fn. 27,confirmed
C03,"Coinage Act of 1873: Feb 12 1873, ch. 131, 17 Stat. 424; omitted the standard silver dollar; 'Crime of 1873' is a political label",CRS R41887 text and fn. 26,confirmed
C04,"Repeal of the Sherman Act: Act of Nov 1 1893, ch. 8, 28 Stat. 4; repealed the purchasing clause only; notes already issued not cancelled",CRS R41887 fn. 29; Director of the Mint AR 1893,confirmed
C05,"Gold Standard Act: Act of Mar 14 1900, ch. 41, 31 Stat. 45; sec. 2 reserve fund of $150,000,000 in gold coin and bullion",Statutes at Large vol. 31 pp. 45-46 (govinfo); CRS R41887 fn. 32,confirmed
C06,"Philadelphia and Reading Railroad failure: Feb 20 1893 (debt over $125,000,000)","Noyes, Great Epochs in American History; FRASER classroom chronology. NOTE: Carlson FEDS 2002-11 prints Feb 26 - outlier, rejected",confirmed
C07,National Cordage Company failure: briefs say May 4 1893 - CORRECTED to May 5 1893 (receivership); May 4 was the stock break and loan calls,Noyes (1909); Federal Reserve FEDS 2002-11; HistoryLink File 1972,corrected
C08,Stock-market crash: May 5 1893,Frank Leslie's Illustrated Newspaper contemporary caption; Noyes; FEDS 2002-11,confirmed
C09,Special session of Congress convened Aug 7 1893 (Cleveland proclamation June 30 1893; his message Aug 8 1893),"Cleveland proclamation and message, full texts (Wikisource)",confirmed
C10,NY Clearing House loan certificates from June 1893: first issued June 17 1893; total issued $41.5M; max outstanding $38.3M; all redeemed by Nov 1 1893,"Leonard, Journal of Financial Crises 4(2) 2022 (Yale YPFS); Sprague, History of Crises (1910) NYCH table",confirmed
C11,"Morgan-Belmont contract Feb 8 1895: 3,500,000 oz standard gold coin at $17.80441/oz; bonds issued $62,315,400; gold coin and bullion received $65,116,244.62",E11 sealed ledger: House Report 53-1824; Carlisle AR 1895,confirmed
C12,"Briefs: reserve fell to approx. $65M in early 1895 - CORRECTED: reserve on Feb 8 1895 was $41,340,181; $65M matches Jul 1 1894 reserve ($64,873,024.06) and the contract gold ($65,116,244.62)",E11 sealed ledger: Carlisle AR 1895,corrected
C13,"$100M reserve: NOT a statutory requirement under the Resumption Act; a benchmark 'regarded as adequate' (Cleveland). Reserve first fell below $100M in April 1893: $97,011,330",Cleveland annual message Dec 1894 (Messages and Papers),corrected
C14,"Reserve when Carlisle took office, March 1893: $100,982,410","Ford, The Cleveland Era (1919) - secondary; use as approx. $101M or attributed",confirmed
C15,"Reserve January 1894: $74,108,149 (Jan 12-13 1894); Aug 1893 approx. $96M; Sept 30 1893 approx. $93M","Carlisle letter Jan 12 1894, printed in Harper's Encyclopedia of United States History",confirmed
C16,Reserve on Jan 1 1893 / June 30 1893 / Jan 1 1895 / June 30 1895 (briefs list as unverified),"UNRESOLVED: FRASER AR 1893 located (title 194 item 5539), reserve table not extracted this pass; confirmed spine in gate1-verification.md suffices",unresolved
C17,"Total silver purchased under the Sherman Act: 168,674,682.53 fine ounces; cost $155,931,002; Treasury notes issued in payment $155,931,002.00 (Aug 13 1890 - Nov 1 1893)","Treasury statement in Senate Document, 56th Congress (govinfo SERIALSET-03846); Cleveland annual message",confirmed
C18,"Cleveland message Aug 8 1893: Sherman notes issued May 1 1892 - July 15 1893 'a little more than $54,000,000'; about $49,000,000 paid in gold for redemption; total issued to July 15 1893 more than $147,000,000",Cleveland special-session message Aug 8 1893 full text; identical to E11 sealed claim C22,confirmed
C19,"Briefs: 'over 500 banks failed in 1893' - CORRECTED: OCC FY ended Oct 31 1893: 158 national banks suspended, 65 to receivers, 86 resumed, liabilities $83,042,347; all bank types May-Aug 1893: 503 suspensions (most resumed); Bradstreet's via Fed: approx. 575 failed or suspended","OCC AR 1893 (FRASER) and AR 1918 retrospective; Wicker, EH.net encyclopedia; Carlson FEDS 2002-11",corrected
C20,Unemployment '18% in 1894' - CORRECTED: traces to Lebergott's retrospective estimate of 18.4% for 1894 (1893: 11.7%); no official statistic existed; usable only as a labelled estimate,Lebergott series via Historical Statistics of the United States,corrected
C21,The depression continued until 1897; the repeal did not end it,NBER chronology (double-dip to June 1897); Encyclopedia of Arkansas,confirmed
C22,Baring crisis of November 1890: Baring Brothers near-insolvency on Argentine exposure; Bank of England-organized guarantee fund; drained European capital and preconditioned 1893,Britannica; Bank of England research blog; Yale YPFS case study,confirmed
C23,Legal Tender Cases (1871) 79 U.S. 457; Juilliard v. Greenman (1884) 110 U.S. 421 - background citations in briefs,UNRESOLVED: not independently opened this pass; background only - verify before on-screen use,unresolved
C24,"Mechanism: 1890 notes redeemable in coin at the SECRETARY's discretion (not the holder's option), redeemed in gold in practice; redemption drained the reserve; suspension of cash payments followed in 1893",Cleveland message Aug 8 1893; Yale JFC NYCH case study,confirmed
C25,"1894 bond issues: #1 $58,633,295.71 (5%, 10-year, dated Feb 1 1894); #2 $58,538,500 (November 1894). Harper's '$50,000,000' is the advertised offering size","E11 sealed ledger: United States Bonds and Currency (Treasury, 1915)",confirmed
C26,"Syndicate profit: American syndicate booked profit 4.925% = $1,534,516.72 on $31,157,700 participations, distributed Sept 20 1895, plus 1.75% interest; European account not stated in Vol. 1",E11 sealed ledger: J.P. Morgan Syndicate Books Vol. 1 (ARC 108) printed pp. 23-24,confirmed
C27,'Unemployment reached 25% in 1893' - DROPPED: no primary or standard-series anchor; Lebergott's 1893 estimate is 11.7%,Gate 1 verification pass - see gate1-verification.md C20/C27,dropped
