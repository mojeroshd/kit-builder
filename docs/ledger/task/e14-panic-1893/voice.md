# Voice — The Panic of 1893 (E14)

## Audio plan (recorded BEFORE synthesis, 2026-12-04)

- **Bound to the Text Lock [V4]:** narration.md SHA-256
  `a9e6ceae44befbd67d789bff8672e89eae4179373df641a7b2c9ed3cfcd1d192`
  (episode-state.json text_lock record, sealed 2026-12-04;
  re-verified byte-for-byte at spec build — build_spec.py asserts
  the file hashes to the record's digest before extracting
  anything). Locked text: 1,558 spoken words by the extraction
  count, 118 sentences, 8 sections. Delivery copy is the locked
  spoken body verbatim, the eight section paragraphs joined with
  `\n\n`: **8,812 characters** (spec.json file sha256
  55685dcd353813b882409c8cbd252d158e817b541e026551d84de7be8d96fd27).
  Per-section counts (words / chars / sentences): Exhibit 86 /
  474 / 5; Question 105 / 553 / 9; Rules 169 / 940 / 11; Machine
  344 / 1,893 / 26; Warning 170 / 949 / 10; Break 251 / 1,447 /
  19; Ledger 306 / 1,834 / 28; Echo 127 / 708 / 10.
- **Route [V3]:** Gemini TTS via the canonical dispatcher
  (`TOOLCHAIN/SYSTEM/scripts/python/voice_dispatch.py`, v2.12
  item 6 Decision 4), model `gemini-3.8-flash-tts`, channel voice
  **Charon**; alignment/ASR by Groq Whisper (`whisper-large-v3`,
  `groq_whisper`) — the E11/E12/E13 route. Free tier only. The
  narration text is the only data sent to Google; only the ASR
  derivative (16 kHz mono FLAC, silence-split under the size cap)
  goes to Groq.
- **Style [V2]:** ONE flat style for the whole episode —
  exactly "Investigative, conversational" — carried as request
  metadata. No per-section direction, no inline bracket tags.
- **Single take (owner single-take rule, from Episode 11):**
  the whole narration is generated in **ONE main synthesis
  request**. `checks.synthesis_requests` = **1**.
  `max_characters_per_request` = 16,000, above the 8,812-character
  payload. **No automatic retries, ever.** A take carrying an
  acoustically proven defect is regenerated WHOLE (a repair take
  r<n>), never spliced; ceiling **10 whole-take attempts in
  total, then rotate to the next key** (order: API-Gemini.txt,
  API-Gemini-3.txt, API-Gemini-4.txt, API-Gemini-5.txt;
  API-Gemini-2.txt is a byte-duplicate of the first and API.txt's
  AQ-format key is rejected by Google — neither is used). On
  HTTP 429 the dispatcher exits 42: the refusal is logged as a
  FAIL row (an attempt, not a synthesis) and the key rotates;
  the refused key is never retried.
- **Provider limit verification (closed before dispatch,
  2026-12-04):** Google's documented per-request limits for the
  Gemini 3.x TTS models, re-verified today against Google's
  Firebase AI Logic documentation (the TTS guide's "Limitations
  and requirements" and the supported-models specifications
  table): **maximum input 8,192 tokens; maximum output 16,384
  tokens per request** — the same figures verified 2026-11-29
  for E11 and carried for E13. Input: 8,812 characters ≈ ~2,200
  tokens — far under the cap. Output: at the model's 25 audio
  tokens/second the cap is ≈655 s of audio; the channel voice's
  proven pace on sealed masters (E1 164 wpm, E7 165.1, E8 167.8,
  E13 170) predicts 550–570 s ≈ 13,750–14,250 output tokens for
  1,558 words — inside the cap with roughly 13–16% headroom.
  Truncation would require a pace below ~143 wpm, far outside
  the proven band. A truncated take, if one ever came back,
  would be a provider-limit defect: it would NOT authorize a
  silent split and would escalate as the single-take-vs-limit
  decision.
- **Hygiene lint [L358]:** run on the delivery copy at spec
  build — **clean**: no soft hyphens, NBSP, zero-width
  characters, tabs or stray breaks; the only non-ASCII character
  is the em dash U+2014 (30 occurrences), as in E11/E13. Locked
  text untouched; no fixes applied to the TTS input
  (`fixes_applied_to_tts_input`: []).

## Pronunciation dictionary (from the narration text only)

Intended readings for the generation session and for clip-pass
adjudication of doubtful loci. The locked text is never
respelled; these are listening/adjudication references. Doubtful
renderings of these entries are first-line clip-pass loci after
the take.

### People and firms

1. **Cleveland** (President Cleveland) — "KLEEV-lund".
2. **Morgan** (Morgan's house) — "MOR-gun".
3. **Belmont** (August Belmont's house) — "AW-gust BEL-mont",
   stress on BEL.
4. **Baring Brothers** — "BAIR-ing"; the London house.
5. **Lebergott** — "LEE-ber-got"; his estimate is flagged in the
   text as an estimate, the name is a watch item because ASR
   engines mangle it.
6. **Sherman** (Sherman Silver Purchase Act) — "SHER-mun".
7. **Comptroller of the Currency** — "con-TROL-er", the
   official's title, read plainly.

### Terms

8. **syndicate** — noun stress: "SIN-di-kut"; not the verb form
   "sin-di-KAYT".
9. **bullion** ("gold coin and bullion") — "BUL-yun"; never
   "billion". (A proven unstable locus in E5/E13 — first-line
   clip-pass check.)
10. **receivership / receivers** — "ree-SEE-ver-ship"; the
    failed firms "passed into receivers' hands".
11. **Cordage** (National Cordage Company) — "KOR-dij".
12. **Philadelphia and Reading Railroad** — "Reading" as
    "RED-ing", the railroad's name.
13. **clearing house** — read plainly; the New York clearing
    house's loan certificates.

### Numbers, rates and dates

14. **Figures are read digit-exact as written**, cents
    included: $62,315,400; $41,340,181; $155,931,002;
    $83,042,347; $58,633,295.71 ("fifty-eight million, six
    hundred thirty-three thousand, two hundred ninety-five
    dollars and seventy-one cents"); $58,538,500;
    $64,873,024.06 (cents "oh six"); $65,116,244.62;
    $1,534,516.72; $31,907,221; $45,117,738; $74,108,149;
    $97,011,330; $107,571,230; $150,000,000; $125,000,000;
    $100,000,000 (inside Cleveland's quoted sentence, read
    plainly as part of the quotation); $54,000,000 /
    $49,000,000 / $147,000,000; $41,500,000 / $38,300,000.
15. **168,674,682.53 fine ounces** — the digits after the point
    are read one by one ("point five three"); never "fifty-three
    hundredths" merged into the integer.
16. **18.4** (Lebergott's 1894 estimate) — "eighteen point
    four" in every 100 workers; never "eighteen percent" alone
    and never rounded.
17. **Counts as written:** 3,500,000 ounces; 4,500,000 ounces a
    month; 158 national banks suspended; 86 resumed; 65
    insolvent; 7 in examiners' hands; 503 banks of every kind
    suspended (suspensions, not failures — the distinction is
    the sentence's point and must stay audible).
18. **Dates and years** — digit years read as year pairs:
    1893 "eighteen ninety-three", 1895 "eighteen ninety-five",
    1894 "eighteen ninety-four", 1890 "eighteen ninety",
    1879 "eighteen seventy-nine", 1897 "eighteen ninety-seven",
    1900 "nineteen hundred". Full dates: "February 8, 1895" →
    "February eighth, eighteen ninety-five"; "February 20,
    1893" → "February twentieth"; "May 5" → "May fifth";
    "June 17, 1893" → "June seventeenth"; "October 31, 1893" →
    "October thirty-first"; "November 1, 1893" → "November
    first"; "September 30" → "September thirtieth"; "July 1,
    1894" → "July first"; "June 24, 1895" → "June
    twenty-fourth"; "July 8, 1895" → "July eighth"; "September
    20, 1895" → "September twentieth".

## Result (2026-12-04)

- **Accepted take: r12** — the 13th whole-take attempt (main +
  r1–r12; `synthesis_requests` = 1, `repair_requests` = 12).
  Duration **645.05 s** (10 min 45.1 s), 1,558 words → **144.9
  wpm** (inside the locked text's "about ten to eleven minutes"
  target). Master SHA-256
  `406d86b17a48acd96e25a80e52dfe22417b195308d65fdb951531cfcb3aa5203`.
  Keys: attempts 1–10 on API-Gemini.txt, attempts 11–13 on
  API-Gemini-3.txt after the brief's rotate-and-continue rule;
  no 429 was ever returned (no FAIL rows in the journal).
- **Why twelve takes were defective** — every one carried a
  PROVEN digit or year garble, each confirmed by two independent
  ASR passes (Groq full-take + clip, or Groq + Gemini QC):
  main — silver total 168,674,682.53 heard as 168,647,682.53
  (triple-confirmed); r1 — silver 168,644,682.53 and reserve
  $64,873,324.06; r2 — liabilities $83,042,247; r3 — silver
  168,674,482.53 and "summer of 1894"; r4 — February bonds
  $58,632,295.71 and the year again; r5 — the year alone (its
  figure table was otherwise perfect); r6 — liabilities
  $80,042,247 and the year; r7 — silver 168,644,682.53;
  r8 — silver cents .25 and liabilities 247; r9 — liabilities
  247 and the year; r10 — silver 644, February bonds
  $58,333,295.71, the year; r11 — the Exhibit bond figure
  $62,315,400 with the "four hundred" group dropped (Groq full
  pass + clip + the one served Gemini QC pass all render it
  short; every other take renders it in full at that locus).
  The pattern: the model garbles roughly one long figure per
  take at a shifting locus, and "In the summer of 1893" flipped
  to 1894 in six of thirteen takes. The stage bar — zero genuine
  deviations after adjudication — was held throughout; no take
  was spliced, ever.
- **Listening check [V5] on r12:** Groq Whisper full-take pass —
  strict match 94.96% (1,451 / 1,528 tokens); every remaining
  deviation adjudicated an ASR artefact of the established
  classes (number folding to "$-forms"/"million" renderings,
  insert/delete jitter pairs, ordinal suffixes, token merges).
  **Every figure in the delivery text is digit-exact** in the
  heard stream, cents included — verified in the full pass and
  re-verified by targeted clips at the three loci that killed
  earlier takes (silver total at ~184 s: groups 168,674,682
  exact; "summer of 1893" at ~430 s: correct; Exhibit
  $62,315,400 at ~8 s: rendered in full). Gemini QC: the
  episode spent **4 of its 5 requests** (main, r1, r2, r11
  served); the r12 pass was attempted twice and failed
  provider-side both times (HTTP 503, 0 requests consumed —
  the same outage class that hit r3 and r5), so r12's audit
  closed on the dual Groq passes, the standard that convicted
  r3's year flip. Dictionary watch items: bullion heard clean
  at both loci, never "billion"; Reading present (Gemini's
  "redding" on r11 confirms the intended RED-ing); Lebergott
  rendered "Levergat's" — the ASR spelling class that brackets
  the intended reading in every take, locus sentence intact;
  syndicate at all four loci; "record it" verbatim in the Groq
  stream.
- **Drift + integrity on r12:** NO truncation — the last heard
  words are the script's last words ("…for it at once."), the
  last word ending at 644.78 of 645.05 s. No ASR gap over
  2.0 s; one ffmpeg silence over 1.2 s (1.27 s at 434.2 s, an
  ordinary paragraph pause). Integrated loudness **−19.7
  LUFS** (sealed-master family ≈ −19). Per-window pitch
  medians 99–120 Hz across 22 windows with the family's gentle
  downward drift and no step change; window pace varies with
  content density only. Single voice, single style, whole
  take [V2, V6, V7].
- **Alignment:** `narration-alignment.json` built with the
  frozen tool (`narration_alignment.py build`) from
  narration.md + the accepted take's ASR word stream — schema
  narration-alignment/1, 1,641 tokens / 1,517 atoms,
  `narration_sha256` = the text-lock digest above,
  `asr_sha256` =
  `e2d6f8db94635b13c28765fe179735cf91b87a72cc5d1fea72dce8b25e93b724`.
  Gate-4 note (v2.12 item 9): the scene preflight's
  corrected-ASR stream must be cross-checked against this
  sealed `asr_sha256` before use.
- Working layer archived under `build/voice/` (spec builder,
  ASR runner, clip checker, drift audit, spec, delivery copy,
  accepted take's ASR report + drift record, the served r11
  QC report and r12's 503 record). Full per-take evidence
  (all thirteen candidates + per-take ASR/QC files) lives in
  the runtime voice folder; the packet carries the journal
  (`tts-journal.jsonl`, 13 dispatch rows) and this record.

## Repair 1

**Defect proof.** The main take garbled the silver total:
168,674,682.53 fine ounces heard as 168,647,682.53 (674→647).
Proven three ways — Groq full-take pass, a Groq clip pass at
the locus, and the served Gemini QC transcript all render the
same wrong digits.

**Post-repair verification.** r1 was audited by the same full
route (Groq full pass + Gemini QC). The silver locus and the
reserve figure both failed there — see Repair 2.

## Repair 2

**Defect proof.** r1 garbled two figures: the silver total
heard as 168,644,682 and $64,873,024.06 heard as
$64,873,324.06 — Groq full pass and Gemini QC agree on both.
("Record it" and "had lent", flagged by one engine each, were
adjudicated ASR artefacts on the agreeing passes.)

**Post-repair verification.** r2's full audit found every
figure digit-exact except the liabilities — see Repair 3.

## Repair 3

**Defect proof.** r2 garbled the suspended banks' liabilities:
$83,042,347 heard as $83,042,247 — Groq full pass, Groq clip
and Gemini QC all agree. Every other figure, the silver total
included, was digit-exact.

**Post-repair verification.** r3's Groq full pass flagged the
silver total a third way (168,674,482.53) and "summer of 1893"
as 1894; the clip pass confirmed the year. Gemini QC was
attempted and failed provider-side (HTTP 503, 0 requests
consumed) — see Repair 4.

## Repair 4

**Defect proof.** r3 said "summer of 1894" for the locked
"summer of 1893" — the Groq full pass and an independent clip
pass agree; the silver total was also heard garbled
(168,674,482.53, full pass).

**Post-repair verification.** r4's full pass plus clips proved
a February-bond garble and the year flip again — see Repair 5.

## Repair 5

**Defect proof.** r4 garbled the February bond figure
($58,633,295.71 heard as $58,632,295.71, 633→632 — full pass
and clip agree) and flipped "summer of 1893" to 1894 a third
time. Its $83,042,347 flag was a difflib merge artefact; the
raw stream shows the figure intact.

**Post-repair verification.** r5's full pass was the first
perfect figure table of the stage, but the summer year flipped
again — see Repair 6.

## Repair 6

**Defect proof.** r5 flipped "In the summer of 1893" to 1894 —
the fifth agreeing Groq reading of that locus across three
takes (full passes + clips), while the same engine transcribed
1893 correctly at a dozen other loci in the same files:
adjudicated a systematic synthesis slip at this one sentence,
not ASR normalization. Every figure in r5 was digit-exact.

**Post-repair verification.** r6's full pass showed the worst
deviation count of the stage, including a two-group liabilities
garble — see Repair 7.

## Repair 7

**Defect proof.** r6 garbled the liabilities to $80,042,247
(two digit groups wrong) and flipped the summer year again
(sixth agreeing reading). Its silver total was exact.

**Post-repair verification.** r7's full pass cleared the year
and every figure except the silver total — see Repair 8.

## Repair 8

**Defect proof.** r7 garbled the silver total alone:
168,674,682.53 heard as 168,644,682.53 (full pass). The summer
year was correct and every other figure exact.

**Post-repair verification.** r8's full pass garbled two
figures — see Repair 9.

## Repair 9

**Defect proof.** r8 garbled the silver cents (.53 heard as
.25) and the liabilities again ($83,042,347 → $83,042,247),
full pass. The summer year was correct.

**Post-repair verification.** r9's full pass repeated the
liabilities garble and the year flip — see Repair 10. r9 also
exhausted the 10-attempt budget on the first key.

## Repair 10

**Defect proof.** r9 garbled the liabilities a third time
(347→247) and flipped the summer year again; its silver total
was exact. (A "February 20, 1993" full-pass flag was not
dual-confirmed and is not counted.)

**Post-repair verification.** r10 was the first take on the
rotated key (API-Gemini-3.txt, per the rotate-and-continue
rule). Its full pass garbled three loci — see Repair 11.

## Repair 11

**Defect proof.** r10 garbled the silver total (644 again),
the February bond figure ($58,633,295.71 heard as
$58,333,295.71) and the summer year — full pass.

**Post-repair verification.** r11's Groq full pass was fully
clean (best strict match of the stage, 95.03%) and its clips
confirmed the year — but the one served Gemini QC pass caught
a dropped digit group the Groq passes had folded — see
Repair 12.

## Repair 12

**Defect proof.** r11 dropped the "four hundred" group from
the Exhibit bond figure: $62,315,400 rendered short at that
locus by the Groq full pass ("$62.315 million"), by a Groq
clip, and by the served Gemini QC transcript (62,315,000) —
while every other take renders the figure in full there.
Dual-engine agreement: the group is absent from r11's audio.

**Post-repair verification.** r12 passed the complete audit:
Groq full pass with zero genuine deviations after adjudication
(every figure digit-exact, the summer year correct, the last
heard words the script's last words), targeted clips at the
three lethal loci (silver groups exact at ~184 s; "summer of
1893" at ~430 s; $62,315,400 in full at ~8 s), drift/integrity
clean (no gap over 2.0 s, −19.7 LUFS). The Gemini QC pass on
r12 was attempted twice and failed provider-side (HTTP 503,
0 requests consumed; episode QC spend closes at 4 of 5), so
the acceptance stands on the dual Groq passes — the standard
that convicted r3. r12 is the ACCEPTED master (see Result).
