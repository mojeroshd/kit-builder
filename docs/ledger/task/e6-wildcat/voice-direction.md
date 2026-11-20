# Voice direction — 1837-wildcat E6 (lever 8)

Owner-approved standard (2026-11-20, lever 8): the voice stage writes a
direction layer before any audio is generated. This file is that layer.

- Voice: Charon (channel voice, as E3/E4/E5). Model: gemini-3.8-flash-tts,
  provider route gemini_interactions_tts (same mechanics as E5).
- Per-section styles are passed as `speech_metadata.style` annotations, one
  style per section following the story's tension arc — NOT the single flat
  style used through E4.
- Inline angle-bracket tags in the delivery copy are point-in-time vocal
  directions (e.g. <short pause>). They are directions, never spoken. The
  spoken text itself is strictly verbatim: stripping every tag from the
  delivery copy reproduces the TEXT-LOCKED narration byte-for-byte (locked
  narration.md SHA-256 78cd394e59cc520958c099c8be89c28a44f6e8067124739265450f7ffbf34c70,
  1,497 words); this was asserted programmatically when the layer was built.

## TTS-stability techniques applied (vetted external review, 2026-11-20)

1. **Baseline clause:** every section style ends with the same constant
   clause — "Throughout, keep a measured pace and crisp, clear enunciation,
   with every word fully articulated." — while the arc wording still differs
   per section.
2. **Mid-request placement:** judged-unstable phrases (watch list below) all
   sit in the MIDDLE of their section request, never at a request boundary;
   no section begins or ends on a watch-list phrase.
3. **Character-hygiene lint:** the narration was linted before generation
   for soft hyphens, non-breaking spaces, zero-width characters, tabs and
   stray line breaks inside phrases. Findings: NONE — the locked text is clean ASCII plus em dashes (U+2014).
   Any fix would be applied to the TTS input layer only, never to the
   locked narration.
4. **Pre-planned cut points:** sentence boundaries for every section are
   recorded in the run's direction.json, so a defective passage can be
   re-rolled as the smallest sentence unit and spliced at a natural pause
   instead of re-rolling a whole section.

## Watch list — judged-unstable loci (two-pass ASR adjudication required)

- B1 "tenpenny nails" (rare compound).
- B3 "Alpheus Felch" (proper name; recurs B5/B7/B10).
- B6 "specie certificates" / "specie" (archaic; risk of "species").
- B8 "Exchange Bank of Shiawassee" (proper name); the number clusters
  thirty-nine / eighty-four / forty-four thousand, twenty-two thousand,
  thirty-eight thousand, seventy thousand against five thousand.
- B9 "a million to a million two" (idiom); "forty-two banks under injunction";
  "thirty-nine cents on the dollar".
- B10 the quoted epitaph "is tried and exploded."

## The arc

Cold open urgent and forensic (B1) → backstory measured (B2) → the statute fair, then foreboding (B3) → the boom quickening (B4) → the storm and the loophole grave (B5) → the specie theater cynical and methodical (B6) → the watchdog tense (B7) → the findings grave and evidentiary (B8) → the ending a somber accounting (B9) → the verdict reflective and resolved (B10).

## Per-section styles (speech_metadata.style, verbatim)

### B1 — Cold open — the boxes at Jackson (urgent, forensic)

Style: Urgent and grave, a crime scene described as it is uncovered: brisk, tense delivery, clipped phrasing, rising intensity as each box is opened; volume slightly raised; a documentary narrator who already knows what is under the silver. Throughout, keep a measured pace and crisp, clear enunciation, with every word fully articulated.

### B2 — Backstory — the killing and the law (measured)

Style: Measured and explanatory, a historian laying out the board before the game begins: steady, unhurried delivery, clear weight on the dates and the turning points; calm, with quiet foreboding underneath. Throughout, keep a measured pace and crisp, clear enunciation, with every word fully articulated.

### B3 — The rules on paper (fair, then foreboding)

Style: Fair-minded and precise, a statute read on its merits: even, deliberate delivery, genuine respect for the safeguards as they are listed; then a darker, slower shade on the warning nobody heeded. Throughout, keep a measured pace and crisp, clear enunciation, with every word fully articulated.

### B4 — The boom (quickening, incredulous)

Style: Quickening and incredulous, a boom gathering speed: brighter, faster delivery as the banks multiply; a note of dry amazement at banks planted in the deep woods; energy controlled, never breathless. Throughout, keep a measured pace and crisp, clear enunciation, with every word fully articulated.

### B5 — The storm and the loophole (darkening, grave)

Style: Darkening and grave, a storm breaking and a door quietly unlocked: slower, heavier delivery; the panic landed hard, and the legislature's shelter spoken with cold, deliberate irony. Throughout, keep a measured pace and crisp, clear enunciation, with every word fully articulated.

### B6 — The theater of specie (cynical, methodical)

Style: Cynical and methodical, a catalogue of tricks read from the commissioners' own report: dry, exact delivery, each device landed flatly, letting the fraud condemn itself; no heat, only precision. Throughout, keep a measured pace and crisp, clear enunciation, with every word fully articulated.

### B7 — The watchdog (tense, cat-and-mouse)

Style: Tense and watchful, a cat-and-mouse chase along night roads: restrained urgency, hushed at the traveling coin, firmer at the officers ready to swear; suspense held in a level voice. Throughout, keep a measured pace and crisp, clear enunciation, with every word fully articulated.

### B8 — The findings (grave, evidentiary)

Style: Grave and evidentiary, the reports read into the record: slow, weighty delivery, every figure given its full value; quiet horror at the empty safes; the return to Jackson spoken like a verdict. Throughout, keep a measured pace and crisp, clear enunciation, with every word fully articulated.

### B9 — The ending (somber accounting)

Style: Somber and accounting, a reckoning read out after the fire: measured, subdued delivery, the counts and the losses stated plainly, without flourish; an epitaph's restraint. Throughout, keep a measured pace and crisp, clear enunciation, with every word fully articulated.

### B10 — The verdict (reflective, resolved)

Style: Reflective and resolved, the argument weighed and closed: thoughtful, unhurried delivery, honest doubt at the opening question, firmness at the answer; a sober, lingering close on the final line. Throughout, keep a measured pace and crisp, clear enunciation, with every word fully articulated.

## Tagged delivery copy (verbatim locked text + direction tags)

### B1

Early in 1838, in Jackson, Michigan, state bank commissioners walked into the Jackson County Bank and asked to see the coin. Beneath the counter stood nine boxes — a thousand dollars in each, the teller said. He chose one and opened it: silver half dollars, full to the brim. Then a commissioner chose a box himself. On top lay a thin skin of silver. Underneath it: lead, and tenpenny nails. They opened the rest. Six more were the same. In the last, under the silver, lay window glass, broken into small pieces. The bank's books told the same story another way: the customers' names were written in pencil. Their balances were written in ink. <short pause> How did a brand-new state, with a brand-new banking law, end up with vaults full of nails?

### B2

Start five years before the law, with a killing this channel has covered. In 1832, Andrew Jackson vetoed a new charter for the national bank; in 1836, the old charter expired, and the United States was left with no central bank at all. Banking now belonged to the states. Michigan had been a state for barely seven weeks when, on March 15, 1837, it passed the first free banking law in American history. The old way required a special act of the legislature for every bank. Michigan abolished the charter queue. Any twelve freeholders in any county could form a bank — no special act, no vote in the capital. Meet the rules written in the statute, and you could print money. The question was whether anyone would ever check what was inside.

### B3

And the rules, on paper, were not foolish. A bank's capital had to be between fifty thousand and three hundred thousand dollars. All of it had to be subscribed, and thirty percent of it paid in — in real money, gold or silver — before the doors could open. The owners had to post security for the bank's debts and notes: mortgages on Michigan land, or the signed bonds of their neighbors, held by the state. And if a bank failed to pay a note in coin — on demand, or within thirty days after — the law dissolved it. In the state House, the bill passed with almost no resistance. Four men voted no. One of them, a young representative from Monroe named Alpheus Felch, rose and stated his conviction that it would end in disaster. <short pause> Nobody listened. Keep his name in mind.

### B4

What happened next happened fast. At the start of 1837, Michigan had nine banks. By the end of the year there were eighteen; two months later, forty. Within about a year, forty-nine associations had organized under the law and some forty actually opened, carrying nearly four million dollars of nominal capital. The commissioners themselves admitted they could not be sure how many banks had ever opened. Many were planted in remote, almost inaccessible places — a counter in the deep woods, far from any trade. That was not an accident. A banknote is a promise to pay coin at that counter — worth less the harder it is to collect. The word the era coined for such banks apparently came from Michigan: wildcat — banks set down, as the saying went, where the wildcats roamed. <short pause> What none of them had planned for was the spring of 1837.

### B5

But the wildcats were born into a storm. That spring, the Panic of 1837 broke over the country. Bank after bank in New York and the East stopped paying out coin — suspended, in the language of the day — and Michigan's banks suspended too. Under Michigan's own statute, a bank that would not redeem its notes was supposed to die. Instead, in June 1837 the legislature legalized the suspension until the following May — and then did something fateful: it extended the shelter to banks that had not even opened yet. <short pause> A bank could now be born already excused from paying. Felch records that an attempt to limit the shelter to banks that truly held their thirty percent in coin was voted down. So the banks kept opening — and the coin that was supposed to be inside them did not have to exist.

### B6

So the thirty percent became theater. The commissioners later laid out the tricks in print. There were "specie certificates" — paper receipts swearing coin had been deposited, when in case after case it had not. There were stock notes: the owners' own IOUs, counted as if they were coin. And there was real coin — borrowed for the occasion, exhibited, and handed back. At the Oakland County Bank, five thousand borrowed dollars were paid in three separate times and counted as fifteen thousand. Lending coin to start banks became a business of its own — in the commissioners' words, "an ordinary traffic," and the same money set bank after bank in motion. The Jackson County Bank itself had used a ten-thousand-dollar specie certificate — paper standing in for coin, of a kind the commissioners kept finding with nothing behind it.

### B7

At the end of 1837, the legislature tried to build a watchdog. A new law created three bank commissioners, ordered to visit every bank at least once in three months, count the specie themselves, and put the directors under oath. One of the three was Alpheus Felch — the man who had voted against the law. <short pause> Now he had to police it. The banks, meanwhile, policed the commissioners. Their movements were watched, and the coin began to travel: rushed along the roads ahead of the inspectors, carried by night — and sometimes, arriving too late, handed in through the back door of the banking house while an examination was already in progress. The well-filled boxes turned up at bank after bank, and at every stop an officer stood ready to swear the money belonged there.

### B8

What the commissioners found, when the coin stayed still long enough to count, filled their reports. Books were kept to lie: one bank's records showed thirty-nine thousand dollars of notes out; the true figure was over eighty-four thousand — more than forty-four thousand of it handed to two men, and for nearly half of it, no entry was ever made and no security taken. The Exchange Bank of Shiawassee opened its safe to show seven copper cents and a little paper — against twenty-two thousand dollars of its notes. The Bank of Sandstone had never held any specie at all: more than thirty-eight thousand dollars of debts, and no assets of any kind. <short pause> And at Jackson there were the boxes — a bank seventy thousand dollars in debt, with not five thousand dollars of assets to answer for it. The commissioners went to the courts: by April 1838, injunctions had closed both banks, and a receiver had taken over at Jackson.

### B9

The ending came quickly. In April 1838, the legislature froze the law for new banks; a year later, it barred new ones outright. By December 1839, the attorney general counted forty-two banks under injunction, and only four of the free banks were still operating, alongside three older chartered banks and one branch. The commissioners had reckoned, back in January 1839, that the public was left holding, at a low estimate, near a million dollars in notes of insolvent banks — paper that could not be cashed. Modern scholarship, working from the attorney general's figures, puts the losses of the noteholders at roughly a million to a million two — the failed banks' paper redeemed at about thirty-nine cents on the dollar.

### B10

So were they all swindlers? The honest answer is narrower — and worse in a different way. One later study of the Michigan experience argues that the true wildcats — banks organized with no intention of ever paying — were perhaps a dozen. On that reckoning, wildcat banking's own damage was about three hundred and fifty thousand dollars. The rest of the wreckage was made by the panic, by security that turned out to be inflated farmland, and by the state itself: first excusing the banks from paying, then blocking collection of the debts owed to them — wrecking sound banks along with reckless ones. But the name stuck. The ledgers argue about causes; what the country remembered was the boxes at Jackson. A banknote is a claim about a box somewhere that nobody can see. Michigan let anyone make that claim, and sent three men to check whether it was true. In 1845, Michigan's supreme court voided the security mortgages and declared the law unconstitutional as a creator of corporations. Felch, looking back forty years later, wrote the epitaph: the notion that banks without real capital, or a currency that can never be redeemed, can relieve from debts or insolvency — "is tried and exploded." New York, meanwhile, had passed its own free banking law back in 1838 — and demanded harder security: state bonds or real mortgages, not neighbors' promises. <short pause> The lesson was never that banking should be a monopoly. It was that a promise is only as good as what someone has actually counted.
