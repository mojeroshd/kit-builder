# Voice — The Bank Holiday, 1933 (E15)

## Audio plan (recorded BEFORE synthesis, 2026-12-05)

- **Bound to the Text Lock [V4]:** narration.md SHA-256
  `91e27172b35962fafc79e3cfa5ff8ddc28e659c33e191c3cc34d2fcc55987280`
  (episode-state.json text_lock record, sealed 2026-12-05;
  re-verified byte-for-byte at spec build — build_spec.py asserts
  the file hashes to the record's digest before extracting
  anything). Locked text: 1,597 spoken words by the extraction
  count, 115 sentences, 8 sections. Delivery copy is the locked
  spoken body verbatim, the eight section paragraphs joined with
  `\n\n`: **9,228 characters** (spec.json file sha256
  b4afa89ed557f827f946a4732aa5678e6aae92682743b2f64f6da19293f9df1d).
  Per-section counts (words / chars / sentences): Exhibit 105 /
  614 / 9; Question 123 / 688 / 9; Rules 148 / 865 / 12; Machine
  335 / 1,937 / 26; Warning 266 / 1,584 / 21; Break 206 / 1,168 /
  11; Ledger 281 / 1,659 / 18; Echo 133 / 699 / 9.
- **Route [V3]:** Gemini TTS via the canonical dispatcher
  (`TOOLCHAIN/SYSTEM/scripts/python/voice_dispatch.py`), model
  `gemini-3.8-flash-tts`, channel voice **Charon**; alignment/ASR
  by Groq Whisper (`whisper-large-v3`, `groq_whisper`) — the
  E11–E14 route. Free tier only. The narration text is the only
  data sent to Google; only the ASR derivative (16 kHz mono FLAC,
  silence-split under the size cap) goes to Groq.
- **Style [V2]:** ONE flat style for the whole episode —
  exactly "Investigative, conversational" — carried as request
  metadata. No per-section direction, no inline bracket tags.
- **Single take (owner single-take rule, from Episode 11):**
  the whole narration is generated in **ONE main synthesis
  request**. `checks.synthesis_requests` = **1**.
  `max_characters_per_request` = 16,000, above the 9,228-character
  payload. **No automatic retries, ever.** A take carrying a
  proven defect (two independent listenings) is regenerated WHOLE
  (a repair take r<n>), never spliced; ceiling **10 whole-take
  attempts on one key, then rotate** (order: API-Gemini.txt,
  API-Gemini-3.txt, API-Gemini-4.txt, API-Gemini-5.txt;
  API-Gemini-2.txt is a byte-duplicate of the first and API.txt's
  AQ-format key is rejected by Google — neither is used). On
  HTTP 429 the dispatcher exits 42: the refusal is logged as a
  FAIL row (an attempt, not a synthesis) and the key rotates;
  the refused key is never retried.
- **Spoken figures:** this text carries NO digit-form figures.
  Every figure is written in its spoken word form in the locked
  text (spoken-figures.json): the key figure (claim C22) is read
  in full once, in the Ledger — "twelve thousand, seven hundred
  and thirty-seven" (exact 12,737); every other figure is spoken
  rounded, exact values on screen only. The defect loci are
  therefore the figure PHRASES and the names, not digit strings.
- **Provider limit note:** Google's documented caps for the
  Gemini 3.x TTS models (verified for E11/E13/E14): maximum
  output 16,384 tokens per request ≈ 655 s of audio at 25
  audio tokens/second. E14's takes measured ≈645 s for 1,558
  words (≈145 wpm); E15 carries 1,597 words, so the predicted
  take length sits at the cap's edge. A truncated take, if one
  comes back, is a provider-limit defect: it does NOT authorize
  a silent split and escalates as the single-take-vs-limit
  decision. The tail check (the script's last words heard, last
  word end vs file duration) runs on every take.
- **Hygiene lint [L358]:** run on the delivery copy at spec
  build — **clean**: no soft hyphens, NBSP, zero-width
  characters, tabs or stray breaks; the only non-ASCII character
  is the em dash U+2014 (18 occurrences). Locked text untouched;
  no fixes applied to the TTS input
  (`fixes_applied_to_tts_input`: []).

## Pronunciation dictionary (from the narration text only)

Intended readings for the generation session and for clip-pass
adjudication of doubtful loci. The locked text is never
respelled; these are listening/adjudication references.

### People and places

1. **Roosevelt** (Franklin Roosevelt) — "ROH-zuh-velt".
2. **Hoover** (President Hoover) — "HOO-ver".
3. **Woodin** (Secretary Woodin) — "WOOD-in".
4. **Wingfield** (George Wingfield) — "WING-feeld".
5. **Griswold** (Morley Griswold) — "GRIZ-wald".
6. **Comstock** (Governor William Comstock) — "KOM-stok".
7. **Wingfield banks / Nevada / Michigan / Detroit** — read
   plainly.
8. **Henry Ford / General Motors / Chrysler** — read plainly.

### Terms

9. **Proclamation 2039 / 2040** — "proclamation twenty
   thirty-nine" / "twenty forty" (written in the text as
   "Proclamation 2039" / "number 2040" — read as year-style
   numbers, the only digit-form tokens in the text).
10. **conservators** — "kon-SER-vuh-torz".
11. **scrip** (emergency scrip) — "skrip".
12. **fireside chats** — read plainly.
13. **section 11(n)** — written "section 11(n)"; intended
    "section eleven (n)".

### Figure phrases (the defect loci of this text)

14. **Key figure, read in full once (Ledger):** "twelve
    thousand, seven hundred and thirty-seven" — all four groups
    must be heard, in order.
15. **Rounded counts:** "more than eighteen thousand" (×3,
    Exhibit/Question/Ledger), "twenty-five states", "thirty-seven",
    "all forty-eight", "more than thirteen hundred", "nearly
    twenty-three hundred", "nearly fifteen hundred", "nearly
    eleven thousand", "nearly four thousand" (×2 senses — the
    examination's count and, distinguished in the text, "about
    four thousand suspensions"), "just over fourteen thousand",
    "more than five thousand", "more than seven thousand".
16. **Money phrases:** "one point eight billion dollars",
    "seven and a half million dollars", "ten million dollars'
    worth", "one point two billion dollars", "six hundred and
    thirty million dollars" (×2, Ledger and Echo), "forty
    percent", "about ninety percent", "more than fifteen
    percent".
17. **Vote and time:** "seventy-three to seven" (the Senate's
    recorded vote), "thirty-eight minutes", "thirty-six hours",
    "half past eight".
18. **Dates and years** — digit years read as year pairs:
    1933 "nineteen thirty-three", 1932 "nineteen thirty-two",
    1917 "nineteen seventeen", 1930/1931 "nineteen thirty /
    thirty-one". Full dates: "March 6, 1933" → "March sixth";
    "October 31, 1932" → "October thirty-first"; "February 14"
    → "February fourteenth"; "February 18" → "February
    eighteenth"; "March 1" / "March 3" / "March 4" / "March 9" /
    "March 12" / "March 13" / "March 31" read as ordinals.
| Take | Verdict | Basis |
| --- | --- | --- |
| main | DEFECTIVE-DISCARDED | Ledger, ~460.9s: six hundred and thirty million dollars in coin and certificates heard as the word "dollars" not audible in any pass — Groq full-take + Groq clip + Groq tight clip (zero acoustic gap after "million") + Gemini clip — four passes, two engines, all omit the word |
| r1 | DEFECTIVE-DISCARDED | Exhibit, ~2.7s: March 6, 1933 heard as March 6, 1939 — Groq full-take + Groq clip + Gemini clip — two independent engines hear 1939 on the isolated clip; Ledger, ~512.8s: in the collapse before the holiday heard as and the collapse before the holiday — Groq clip + Gemini clip both hear "and" for "in" |
| r2 | ACCEPTED | Groq Whisper full-take pass (strict match 92.91%, every deviation adjudicated to the established ASR artefact classes) + dual-engine clip passes (Groq clip + Gemini) at all ten doubtful loci, each resolving to the locked text; every figure exact including the key figure 12,737; tail complete, no truncation |

## Repair 1

**Defect proof.** The main take was adjudicated defective on 1 proven locus: Ledger, ~460.9s — six hundred and thirty million dollars in coin and certificates heard as the word "dollars" not audible in any pass (Groq full-take + Groq clip + Groq tight clip (zero acoustic gap after "million") + Gemini clip — four passes, two engines, all omit the word).

**Post-repair verification.** Take r1 was audited by the same route and adjudicated defective — Exhibit, ~2.7s: March 6, 1933 heard as March 6, 1939 — Groq full-take + Groq clip + Gemini clip — two independent engines hear 1939 on the isolated clip; Ledger, ~512.8s: in the collapse before the holiday heard as and the collapse before the holiday — Groq clip + Gemini clip both hear "and" for "in" — see the next repair.

## Repair 2

**Defect proof.** The r1 take was adjudicated defective on 2 proven locusi: Exhibit, ~2.7s — March 6, 1933 heard as March 6, 1939 (Groq full-take + Groq clip + Gemini clip — two independent engines hear 1939 on the isolated clip); Ledger, ~512.8s — in the collapse before the holiday heard as and the collapse before the holiday (Groq clip + Gemini clip both hear "and" for "in").

**Post-repair verification.** Take r2 passed the complete audit and stands as the ACCEPTED take: Groq Whisper full-take pass (strict match 92.91%, every deviation adjudicated to the established ASR artefact classes) + dual-engine clip passes (Groq clip + Gemini) at all ten doubtful loci, each resolving to the locked text; every figure exact including the key figure 12,737; tail complete, no truncation.

## Result (2026-12-05)

- **Accepted take: r2** — the 3rd whole-take attempt (main +
  r1–r2; `synthesis_requests` = 1, `repair_requests` = 2).
  Duration **586.88 s** (9 min 46.9 s), 1,597 words →
  **163.3 wpm** (inside the sealed-master family band).
  Master SHA-256
  `0df223a0d1dafa31c4797552b4d655fe14dd6481d84de26accafe49a02a9aea7`.
  All three attempts ran on the first key (API-Gemini.txt);
  no 429 was ever returned (no FAIL rows in the journal), so
  no rotation was needed.
- **Why two takes were defective** — each defect proven by two
  independent listenings (Groq Whisper and Gemini, on isolated
  clips), never on one engine's say-so:
  main — at the Ledger's money-return sentence (~460.9 s) the
  word "dollars" in "six hundred and thirty million dollars in
  coin and certificates" is not audible in any of four passes
  (Groq full-take, Groq clip, a Groq tight clip showing zero
  acoustic gap after "million", and a Gemini clip); every other
  doubtful locus in main cleared on the independent engine
  (Gemini hears "that matter", "that March", "section eleven
  n", "counters", "scrip" and the spoken "dollars" at the
  $1.2B and Echo $630M loci exactly as locked).
  r1 — the opening sentence's year flipped: "March 6, 1939"
  for March 6, 1933, heard by both engines on the isolated
  clip; and "and the collapse" for "in the collapse" at
  ~512.8 s, likewise heard by both engines. The year flip is
  the E14 defect class, at a shifting locus, as expected.
- **Listening check [V5] on r2:** Groq Whisper full-take pass —
  strict match 92.91% (1,467 / 1,579 tokens); every remaining
  deviation adjudicated an ASR artefact of the established
  classes (number folding to "$-forms"/digit renderings,
  insert/delete jitter pairs, ordinal suffixes, token merges,
  ASR spellings: "script" for scrip and "Wooden" for Woodin —
  the spoken form is the name's own pronunciation, the E14
  Lebergott class). Ten doubtful loci were re-heard on
  dual-engine clips (Groq clip + Gemini) and every one
  resolved to the locked text, including "to sign alone",
  "The Treasury read the lists", "That one sentence merges",
  "the forty percent the law required", and the key-figure
  sentence "the Treasury's own count stood at 12,737 banks
  open again". **Every figure in the delivery text is exact**
  in the heard stream, the key figure 12,737 included, and
  the word "dollars" is heard at every money locus.
- **Drift + integrity on r2:** NO truncation — the last heard
  words are the script's last words ("…had not been examined
  yet."), the last word ending at 586.47 of 586.88 s. No ASR
  gap over 2.0 s; three ffmpeg silences over 1.2 s (1.24 s at
  133.8 s, 1.24 s at 256.1 s, 1.23 s at 380.0 s — ordinary
  paragraph pauses). Integrated loudness **−20.3 LUFS**
  (sealed-master family ≈ −19 to −20.3). Single voice, single
  style, whole take [V2, V6, V7]. K26: zero
  impossible-timestamp words in any take's pass.
- **Alignment:** `narration-alignment.json` built with the
  frozen tool (`narration_alignment.py build`) from
  narration.md + the accepted take's ASR word stream — schema
  narration-alignment/1, 1,715 tokens / 1,539 atoms,
  `narration_sha256` = the text-lock digest above,
  `asr_sha256` =
  `6cffec0a17c1273338027c70bbdeaa6fc1a6f9e1c3806123bc94d0c8cb100d7c`.
  Gate-4 note (v2.12 item 9): the scene preflight's
  corrected-ASR stream must be cross-checked against this
  sealed `asr_sha256` before use.
- Working layer archived under `build/voice/` (spec builder,
  ASR runner, clip checkers, spec, delivery copy, take
  dispositions rendering).
