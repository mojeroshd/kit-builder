# Episode 15 — Gate 2 Factual Pass (independent check of the narration draft)

Checked: narration-draft.md against claim-ledger.csv (C01–C35),
spoken-figures.json (22 entries), text-usage-map.md and
gate1-verification.md (verdicts + banned list B1–B9). Sentence by
sentence. The draft was not edited; fixes are named for the lock.

**Findings: 2** (one factual, must fix before lock; one discipline,
minor). Everything else is clean, per check below.

---

## Findings

### F1 — FACTUAL (must fix): the February 18 letter is given to the wrong man (Warning)

Sentence as drafted:

> "On March 1, the New York Federal Reserve Bank's gold reserve
> fell below the forty percent the law required, and its
> president told Washington he would no longer take
> responsibility for running it. **Hoover had begged him to act:
> a ten-page handwritten letter on February 18 asked for a
> calming statement, and none came.**"

Problem: "him" lands on the New York Fed's president (Harrison,
C05). The ten-page handwritten letter of February 18 is C07's
letter — Hoover wrote it to **Roosevelt**, urging a public
statement; C05 records no Hoover appeal to Harrison (Harrison
spoke to Governor Meyer and Secretary Mills). As written, the
passage fuses C05 and C07 into one false scene: the listener
hears that Hoover begged Harrison, by letter, and was refused —
and the next sentence ("On March 3 he asked Roosevelt to join in
closing the banks") then reads as a second, separate approach.
The usage map traces the two sentences to C05 and C07 separately;
the draft's pronoun merges them.

Exact fix (one word): change

> "Hoover had begged **him** to act:"

to

> "Hoover had begged **Roosevelt** to act:"

The paragraph then reads true to both claims: Harrison refuses
responsibility (C05); Hoover had begged Roosevelt by letter and
got no statement (C07); on March 3 he asked Roosevelt again, in
person, and was refused (C07).

### F2 — DISCIPLINE (minor): two Break sentences carry no claim id

Sentences as drafted:

> "And the queues ran the wrong way: deposits came in faster
> than withdrawals went out. People stood in line to hand cash
> back."

Problem: the usage map itself traces these to "research brief
§7, the reopening narrative of C23's sources (George 2025)" —
no claim id of their own. Every other factual sentence in the
draft traces to a claim; these two rest on the brief. The
substance is not in doubt (net inflow is entailed by C23's
confirmed $1.2 billion returned / more than half of hoarded
currency redeposited within two weeks, same source), so this is
a ledger-discipline gap, not a factual error.

Exact fix: add one claim to claim-ledger.csv at lock — the
reopened banks took in more than they paid out in the reopening
days, source George 2025 (the source already carried for C04,
C19, C23) — and cite its id for these two sentences in the
usage map. No text change needed.

---

## Check 1 — Traceability: CLEAN apart from F1/F2

Every factual sentence traces to a claim with status confirmed,
or to a corrected claim used in its corrected form only:

- Corrected claims in corrected form: C01 (Griswold, not
  Balzar; holiday from November 1, twelve days), C12
  (Proclamation 2040 dated March 9; the March 10 instrument
  carried as "the next day, an executive order", C13), C16/C27
  (see Check 3).
- Unresolved claims absent: C31 (no clearing-house city count
  is spoken — "the banks of the clearing-house cities" only),
  C32 (no 13,770), C33 (no day-by-day licence counts).
- Dropped claims absent as assertions: C34 nowhere; C35
  nowhere — its correction is used once, in the Ledger's
  "insurance did not exist yet," exactly as gate1 W-5 records
  it (the March Act contains no insurance). That is the
  correction, not the dropped claim.
- C18 declined (no audience figure — see B9). C09 not used
  (see the recommendation below).
- Notes, not findings: the Exhibit 's "nine days" is framing
  arithmetic on C11 (March 6) + C19 (March 15), as the usage
  map declares; the Ledger's "five days after the reopening
  ended" is C21's own count on the same March 15 end date.

## Check 2 — Spoken figures vs the plan: CLEAN

All 22 spoken-figures.json entries were matched against the
text, word form for word form:

- Key figure in full, once, in the Ledger: "twelve thousand,
  seven hundred and thirty-seven" (12,737, C22). It appears
  nowhere else in any form.
- Every rounding is direction-true: 1,350 → "more than
  thirteen hundred"; 2,293 → "nearly twenty-three hundred";
  1,453 → "nearly fifteen hundred"; 5,387 → "more than five
  thousand"; 7,350 → "more than seven thousand"; 15.34% →
  "more than fifteen percent"; 90% → "about ninety percent";
  $1.8B / $1.2B / $630M / $7.5M / $10M / 40% / 73–7 / 38
  minutes / 36 hours all spoken exactly as the manifest
  prescribes. No rounding changes any meaning.
- Small counts spoken as counted (25 / 37 / 48 states, twelve
  banks, twelve days, eight days, eleven days, ten-page
  letter) all match their claims (C06, C01, C03, C25, C07).

## Check 3 — Banned claims B1–B9: CLEAN (scan executed)

The toolchain scan (validate_shotlist.check_banned_claims,
kit main lib-2.21 tree) was run over the draft body with a
35-pattern structured form of E15's B1–B9, in episode-15
record mode (episode ≥ 15: markers never excuse; only
per-occurrence refutation records do).

- Without refutation records: **5 hits, all inside the two
  planted refutation sentences** — B2 ×2 ("435 to nothing",
  "96 to nothing", Machine) and B1 ×3 ("four thousand banks
  failed in the bank holiday" and its sub-forms, Ledger). No
  hit anywhere else: no B3–B9 assertion form exists in the
  text.
- With the two refutation records below: **0 violations.**

Same-breath discipline verified by reading, not just by scan:

- **B1** — "You will hear it said that four thousand banks
  failed in the bank holiday" is corrected in the same breath:
  the examination's nearly 4,000 that did not pass (C21) and
  the year's about 4,000 suspensions, most recorded by
  mid-March (C26), named as two different ledgers.
- **B2** — "435 to nothing / 96 to nothing" is corrected in
  the same breath: "Neither count exists. The House took no
  roll call at all. The Senate's vote, recorded that evening,
  was seventy-three to seven" (C15/C16).
- **B7** — corrected structurally as designed: the Exhibit
  puts the signature thirty-six hours after the oath (C11)
  and the Question establishes the states had already shut or
  restricted nearly everything (C06), one section before the
  signature's consequences are told.
- Near-miss paraphrase read: Balzar is never named (B3);
  Proclamation 2040 is dated March 9 and March 10 is the
  executive order (B4); no FDIC or insurance is credited to
  the Act — the text states the opposite (B5); the four days
  are only ever the proclamation's window, with the March 9
  continuation and the March 13–15 reopening kept distinct
  (B6); losses are "heavy losses" and years of waiting, never
  "lost everything" (B8); the chat's audience is never
  counted (B9).

**Lock-time requirement (recorded for the packet):** the
packet's banned-claims.json must carry these two
per-occurrence refutation records, or the sealed scan fails
in record mode:

- B1 — sentence: "You will hear it said that four thousand
  banks failed in the bank holiday"; refuting sentence:
  "That one sentence merges two different counts".
- B2 — sentence: "You will sometimes read that the House
  passed it 435 to nothing, and the Senate 96 to nothing";
  refuting sentence: "Neither count exists".

## Check 4 — Quotations verbatim: CLEAN

One verbatim quotation in the draft, the fireside sentence
(C17): "I can assure you that it is safer to keep your money
in a reopened bank than under the mattress." — character-for-
character the claim's source wording. The only other quoted
material is the B2 popular counts, quoted to be refuted
(Check 3). "Until further notice" is running paraphrase of
C12's "until further proclamation," not presented as a
quotation.

## Check 5 — The two "4,000" counts: CLEAN — never merged

The examination count is always "nearly four thousand"
(C21) — "Nearly four thousand banks never reopened at all,
or reopened only after reorganisation" and "The nearly four
thousand is the examination's count." The calendar-year count
is always "about four thousand suspensions across all of
1933" (C26). The two spoken forms are the manifest's two
distinct entries; the only place the bare number appears is
inside the quoted B1 sentence, which the same breath takes
apart. No sentence anywhere applies one count's words to the
other population.

## Check 6 — The C09 judgement: RECOMMEND KEEP AS IS

Do not restore the inaugural "fear itself" sentence. Reasons:

1. **The episode's angle is the examination, not the
   rhetoric.** Its argument is that a famous sentence did not
   reopen a single bank — reading eighteen thousand sets of
   books did. Quoting the most famous sentence of the century
   would hand the episode's centre back to the very thing it
   is arguing was not the mechanism.
2. **The one quotation the draft carries is the on-theme
   one.** The fireside sentence (C17) is about reopened banks
   specifically, and the draft builds its Break on it ("he
   said the sentence the whole week turned on"). A second
   quotation, eight days earlier in the story, would set up a
   rival centrepiece and blur that line.
3. **The oath already does its work as timing.** "Roosevelt
   had been president for thirty-six hours" is the fact the
   episode actually uses — the speed of the signature — and
   it quietly corrects B7. The quotation would add
   recognition, not information, and costs roughly a count's
   worth of words against the Ledger.

The expectation objection (a casual listener may wait for the
line) is real but is not evidence; the series' discipline —
the document over the cliché — is the better master here.

---

*Pass run 2026-12-05. Scan harness and the E15 pattern file
were run from the lib-2.21 toolchain tree
(TOOLCHAIN/FROZEN_FORMAT_V1/tools/validate_shotlist.py);
scan output: run 1 = 5 hits (the two refutations only),
run 2 with the records above = 0 violations.*
