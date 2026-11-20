# Voice direction — 1873-crime-of-73 E5 (lever 8, first use)

Owner-approved standard (2026-11-20, lever 8): the voice stage writes a
direction layer before any audio is generated. This file is that layer.

- Voice: Charon (channel voice, as E3/E4). Model: gemini-3.8-flash-tts,
  provider route gemini_interactions_tts (same mechanics as E4).
- Per-section styles are passed as `speech_metadata.style` annotations
  (Google AI Studio speech generation: style = emotion, delivery style,
  prosody, pacing, volume in natural language). One style per section,
  following the story's tension arc — NOT the single flat style
  ("Investigative, conversational") used through E4.
- Inline angle-bracket tags in the delivery copy are point-in-time vocal
  directions (e.g. <short pause>, <sigh>). They are directions, never
  spoken. The spoken text itself is strictly verbatim: stripping every
  tag from the delivery copy reproduces the TEXT-LOCKED narration
  byte-for-byte (locked draft SHA-256
  d9bcd7190946c8e70641fa904d60d47b47fc050bfcd6a683e3e552276ade9dbb,
  1,466 words); this was asserted programmatically when the layer was built.

## The arc

Cold open urgent (B1) → exposition measured (B2) → paradox wry (B3) →
forecast grave (B4) → arithmetic building (B5) → transfer inexorable (B6)
→ panic accelerating (B7) → accusation heated (B8) → verdict quiet and
grave (B9) → close resolved and reflective (B10).

## Per-section styles (speech_metadata.style, verbatim)

### B1 — Cold open — the fall (urgent)

Style: Urgent and grave, like the first report of a disaster: brisk, tense delivery with clipped phrasing and rising intensity; volume slightly raised; a documentary narrator who already knows how bad this gets.

### B2 — The Act — a coin missing from a list (measured)

Style: Measured and investigative, calm and precise, like evidence being read aloud: steady pace, lower volume, deliberate weight on the list of coins; quiet menace beneath the surface calm.

### B3 — The ghost coin (wry, curious)

Style: Curious and wry, a puzzle turned over in the light: conversational and unhurried, a hint of dry irony, softer volume, thoughtful pauses; let the paradox land gently.

### B4 — The forecast — open eyes (grave, cold)

Style: Grave and deliberate, cold-eyed: slow, weighty delivery, every claim landed firmly; low, controlled volume; the tone of a verdict being prepared.

### B5 — The price slide — arithmetic (building)

Style: Building momentum, crisp and exact with the numbers: a notch faster and firmer, prices ticking down like a countdown; controlled energy, never rushed.

### B6 — Follow the money — the transfer (inexorable)

Style: Steady and inexorable, a machine described calmly: even pace, heavy stress on who gains and who pays; low volume, iron in the tone.

### B7 — The panic — the hammer (accelerating)

Style: Accelerating and alarmed, events piling up faster than anyone can stop them: quicker pace, rising volume and tension, breathless but always clear; land the short final lines heavily.

### B8 — The accusation — the Crime of '73 (storytelling)

Style: Storytelling with indignation, a legend told with heat: vivid, emphatic delivery; the accusers quoted with real anger; pace varies — quick for the story, slow for the sums of money.

### B9 — The documents — the verdict (quiet, grave)

Style: Quiet, grave and conclusive, the documents speaking for themselves: slow, soft, final; room around the reversal; no heat left, only certainty.

### B10 — The answer back — the pattern set (resolved)

Style: Resolved and reflective, firm rather than loud: measured pace, warm resolve on the political answer, then a sober, lingering close on the final lines.

## Tagged delivery copy (verbatim locked text + direction tags)

### B1

On the morning of September 18, 1873, the most trusted banker in America closed his doors. Jay Cooke had sold the bonds that paid for the Union's armies in the Civil War. If his name was on it, ordinary people bought it. That morning, his firm — buried in an unfinished railroad called the Northern Pacific — suspended payments. Two days later, the New York Stock Exchange shut its doors for the first time in its history. It stayed shut for ten days. What followed was the longest contraction in the American record: sixty-five months, October 1873 to March 1879 — longer than the contraction of the Great Depression itself. <short pause> So how did the money get this fragile? Part of the answer is a law signed seven months earlier, in February — a law almost nobody read, about a coin almost nobody used.

### B2

On February 12, 1873, President Ulysses Grant signed the Coinage Act of 1873. Its title promised housekeeping: "An Act revising and amending the Laws relative to the Mints, Assay-offices, and Coinage of the United States." Inside, the act listed every coin the United States Mint was allowed to strike. <short pause> And in that list, one coin was missing. The standard silver dollar — three hundred and seventy-one and a quarter grains of pure silver, the coin that had defined what a dollar was since 1792 — was simply not there. Anyone holding gold could still bring it to the Mint and have it coined into money on demand. Anyone holding silver could not. Without announcing it, the United States had gone onto gold alone. The newspapers barely stirred. The Atlanta Constitution reported the new law and mentioned its trade dollar and the death of the two-cent piece. The silver dollar's disappearance went unremarked — in part because, by then, the silver dollar had nearly disappeared already.

### B3

And here is the strange part: on the day it was deleted, the silver dollar was already a ghost. Silver was dear. The metal inside a silver dollar was worth slightly more than a dollar itself, so no sensible person carried silver to the Mint to be coined at a loss. In eighty years, the Mint had struck barely eight million silver dollars, out of a hundred and forty-five million dollars of silver coin of every kind. Since 1853, even the smaller silver coins had been lightened and closed to free coinage; the dollar was the last silver coin a citizen could still demand from his own metal. The dollar coin was a definition on paper, not a coin in anyone's pocket. Deleting it, that February, changed nothing that anyone could see. Which raises the obvious question: how does deleting a ghost become a crime?

### B4

Because the men who deleted it could see what was coming. The bill had been drafted at the Treasury, by John Jay Knox, with the Mint's own experts, and it sat before Congress for almost three years — printed, debated, and available to anyone who cared to read it. And its drafters forecast, in writing, what was coming: the great silver mines of the West, above all the Comstock Lode in Nevada, were producing so much silver that its price would fall. When it fell, the ghost coin would come back to life — owners of cheap silver would rush to the Mint and demand dollars for it. The act closed that door before the rush began. Milton Friedman, no enemy of the gold standard, put it plainly a century later: the omission was intentional. <short pause> This was not a clerical slip. It was a decision, taken with open eyes.

### B5

Then the world did exactly what the drafters expected. Germany, newly united, adopted gold in 1871 and began selling off its silver. The Western mines poured out more metal every year. Silver's price slid: about a dollar thirty an ounce in 1873, a dollar sixteen by 1876, and on down — with brief recoveries — for twenty years. Now run the arithmetic on the deleted coin. In 1873, the silver in a dollar was worth a dollar. By 1876, it was worth ninety cents. Had the Mint's door still been open, anyone could have bought silver for ninety cents, coined it into a dollar, and paid a dollar's worth of debt — a ten-cent profit on every dollar, printed by law. By 1894, the silver in a dollar was worth forty-nine cents. In 1876, Western producers did exactly what the drafters had foreseen: they carried their bullion to the Mint to have it coined. And there they learned what Congress had done three years before. The Mint no longer coined silver dollars. The door was shut, and it would stay shut.

### B6

Now follow the money. With silver gone, every debt in America — every mortgage, every railroad bond, every farm loan — was in practice a gold debt. And prices in gold dollars fell, year after year, for a generation. A falling price is not a neutral thing. It is a transfer. If you owe a thousand dollars, and prices fall by a third, you must sell far more wheat, more cotton, more labor to raise the same thousand — while the man you owe collects dollars that buy more than the dollars he lent. <short pause> The creditor won this era without lifting a finger. The debtor paid for it without signing anything. And note what did not collapse: production. America's real output grew through the decade. This was not a failure to make things. It was a machine for deciding who the making enriched.

### B7

Onto this slow squeeze, the panic dropped like a hammer. In May 1873, Vienna's stock market crashed, and European investors dumped the American railroad bonds they had been buying for a decade. The railroads could not refinance. Cooke could not sell the Northern Pacific's bonds. And in September, he fell. At least a hundred banks failed across the country. By 1879, some eighteen thousand businesses had gone bankrupt, among them eighty-nine railroads. And Washington's answer was to tighten further: in 1875, Congress committed the country to resume gold payments in 1879 — a promise that required the money to stay scarce, and dear. A country with no central bank — Jackson had killed it, forty years before — had no one whose job was to stop the bleeding. <short pause> Sixty-five months of it. Somebody, the country decided, had to be to blame.

### B8

Out of those years came a name for the law of February 1873: the Crime of '73. In August 1876, Congressman Richard Bland told the House: "The act of February 12, 1873 was a fraud, because its title gave no clue to the real intent of the act." Two years later, Congressman William Kelley — the man who had carried the bill through the House — admitted: "I was ignorant of the fact it would demonetize the silver dollar." And the story grew a villain. Ernest Seyd, a London bullion expert who had advised on the bill, was said to have crossed the Atlantic with a hundred thousand pounds — about five hundred and fifty thousand dollars — from British bondholders, to bribe Congress into killing silver. The charge was repeated on the floor of the House in 1890. For a generation of farmers and miners, it was simply what had happened.

### B9

There is only one problem. The documents point the other way. Seyd's own analysis of the bill, submitted at a congressman's request, argued for keeping the silver dollar as legal tender. Seyd was an ardent believer in the two-metal system; he objected, in writing, to the very demonetization he was accused of buying. No trace of the bribe money has ever been found. And the bill itself was the opposite of a midnight job: nearly three years in Congress, in print, its gold-standard purpose discussed by the men who wrote it. <short pause> So there was no crime in 1873. There was something quieter, and in its way colder: a forecast, a closed door, and a country that found out about both only when the bill arrived.

### B10

The politics, in the end, answered back. On February 28, 1878, Congress passed the Bland–Allison Act over President Hayes's veto — overriding a president to force the Treasury to buy two to four million dollars of silver every month and coin it back into dollars. Silver returned. But note the difference: no longer because a citizen had the right to bring his silver to the Mint — only because the government chose to buy, in amounts the government chose. The fight was not finished. It ran on to 1896, to William Jennings Bryan and his Cross of Gold. But the pattern was set in 1873: the most consequential money decisions are rarely the loud ones. No bribe. No burglary. <sigh> Just a coin missing from a list — and a generation left to pay the difference.
