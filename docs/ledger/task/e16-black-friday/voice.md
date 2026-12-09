# Episode 16 — Voice record (Gate 3)

Episode: **e16-black-friday** ("Black Friday 1869: The Corner
and the Vault"). Locked narration: `narration.md`, SHA-256
`e6d9abead5f3f859a7d3a36b6cc541208b01e6df3855b909c5f6acf5485a3eec`
(the text_lock digest, re-verified at spec build). 1,671 words,
98 sentences, eight sections (Exhibit 125 · Question 153 ·
Rules 197 · Machine 205 · Warning 272 · Break 308 · Ledger
214 · Echo 197).

## Audio plan (recorded BEFORE synthesis, per the standing rule)

- **Route:** the frozen dispatcher
  (`TOOLCHAIN/SYSTEM/scripts/python/voice_dispatch.py`), the
  E11–E15 route. Model `gemini-3.8-flash-tts`, voice
  **Charon**, provider `gemini_interactions_tts`, flat style
  exactly "Investigative, conversational". Spec built by
  `build/voice/build_spec.py` (the E15 builder, paths and lock
  hash repointed): spec.json SHA-256
  `8151196f50ae66f1ed4297c7536c48a3bc02ac940fb6daba1a04589ed2f27102`.
- **Requests:** the delivery copy is 9,404 characters — ONE
  main request carries the whole text (the dispatcher's cap
  is 16,000 characters per request); `synthesis_requests` = 1.
  Whole takes only; a proven defect means a whole-take repair
  (r1, r2, …), never a splice, a patch or a section swap.
  Figure-dense text: up to 13 whole-take attempts are budgeted
  for this episode before escalation.
- **Keys, in order:** API-Gemini.txt, API-Gemini-3.txt,
  API-Gemini-4.txt, API-Gemini-5.txt (the E15 order;
  API-Gemini-2.txt is a byte-duplicate of the first and is
  never used; API.txt's AQ-format key is rejected by the
  dispatcher and is never used). On HTTP 429 the dispatcher
  exits 42: the refusal is logged as a FAIL row (an attempt,
  not a synthesis) and the key rotates; the refused key is
  never retried.
- **Spoken figures:** the key figure (claim C21) is read in
  full once, at the Thursday-evening decision in the Break —
  "four million dollars" (exact $4,000,000). Every other
  figure is spoken in its rounded word form in the locked text
  (spoken-figures.json, 40 entries), exact values on screen
  only. The defect loci are the price ladder and the money
  phrases: the Gold Room ladder (opened one forty-three; bids
  one forty-five / one fifty / one fifty-five; peak "one
  sixty-two and a half"; back at one thirty-three), the float
  (fifteen million) against the vault (one hundred million),
  Corbin's one and a half million and fifteen thousand a
  point, the ten-thousand-dollar check, the half-million
  account, the quarter-million bonds, the stake climbing ten
  million toward eighteen million, the six-million selloff
  (one thirty-seven to one thirty-four), the hundred-thousand
  loss and the hundred-thousand delay offer, the
  fifty-thousand bet on two hundred, Thursday's three hundred
  million in contracts and the clearing house's nearly two
  hundred and forty million against a usual seventy, the close
  at one forty-four and a half, the three / five / four million
  of the decision, James Brown's million at one sixty-two and
  five million at one sixty, fifty to sixty million held with
  calls past one hundred million, stocks down twenty percent,
  twelve injunctions, Chicago wheat a dollar forty to
  seventy-seven cents, the profit estimate of eleven to twelve
  million (labelled an estimate in the same breath), and the
  mint price, twenty dollars and sixty-seven cents, twice.
  Dates are digit-form in the text and read as dates: June 15;
  September 2, 7, 12, 22, 23, 24; March 1869; the first of
  March, 1870; January 1879; 1933.
- **Provider limit note:** Google's documented cap for the
  Gemini 3.x TTS models: maximum output 16,384 tokens per
  request ≈ 655 s of audio at 25 audio tokens/second. E15
  measured 586.88 s for 1,597 words (0.3675 s/word); E16
  carries 1,671 words, so the predicted take is ≈614 s —
  under the cap, with little headroom. A truncated take, if
  one comes back, is a provider-limit defect: it does NOT
  authorize a silent split and escalates as the
  single-take-vs-limit decision. The tail check (the script's
  last words heard, last word end vs file duration) runs on
  every take.
- **Hygiene lint [L358]:** run on the delivery copy at spec
  build — **clean**: no soft hyphens, NBSP, zero-width
  characters, tabs or stray breaks; the only non-ASCII
  character is the em dash U+2014 (30 occurrences). Locked
  text untouched; no fixes applied to the TTS input
  (`fixes_applied_to_tts_input`: []).

## Pronunciation dictionary (from the narration text only)

Intended readings for the generation session and for clip-pass
adjudication of doubtful loci. The locked text is never
respelled; these are listening/adjudication references.

### People and places

1. **Gould** (Jay Gould) — "goold".
2. **Fisk** (James Fisk) — read plainly.
3. **Corbin** (Abel Corbin) — "KOR-bin".
4. **Boutwell** (George Boutwell) — "BOUT-well".
5. **Speyers** (Albert Speyers) — "SPY-ers".
6. **Butterfield** (Daniel Butterfield) — read plainly.
7. **Garfield** (James Garfield) — read plainly.
8. **Jennie** (Jennie Corbin) — read plainly.
9. **Horace Porter** — read plainly.
10. **James Brown** — read plainly.
11. **Erie Railroad / Gold Room / Gold Exchange / Tammany
    Hall** — "TAM-uh-nee" for Tammany; the rest plainly.

### Terms

12. **greenbacks** — read plainly.
13. **croquet** — "kroh-KAY".
14. **excoriated** — "ex-KOR-ee-ay-ted".
15. **fictitiousness** — inside Gould's testified quotation of
    Grant (C07); read as written.
16. **Quotations** — Julia Grant's letter (C17) and Gould's
    "I am undone if that letter gets out" (C18) are read as
    the locked text carries them, verbatim.

## Take verdicts

(Recorded below as each whole take is adjudicated by the
two-engine route: Groq Whisper full-take pass, then dual-engine
clip passes — Groq clip + Gemini — at every doubtful locus.)

| Take | Verdict | Basis |
| --- | --- | --- |
| main | DEFECTIVE-DISCARDED | Warning, ~336s: "That letter is where the corner began to die" heard as "That is where the corner began to die" — the word "letter" not audible in any pass (Groq full-take + Groq tight clip + Gemini tight clip, three passes, two engines; the tight-clip word timings leave no slot for it). Every other doubtful locus in main cleared on the second engine (the key figure's "dollars" heard verbatim by Gemini on the tight clip; ditto the vault, Corbin, held and profit "dollars" loci; "the Gold Room's" and "the corner" heard verbatim on Groq clips) |
| r1 | DEFECTIVE-DISCARDED | Machine, ~169s: "Gould tested it in the spring of 1869" heard as "Gold tested in the spring of 1869" — Groq full-take + Groq clip + Gemini clip all omit "it" and render the name "Gold"; the clip word timings leave no slot for "it" between "tested" and "in". Every other doubtful locus in r1 cleared (the letter locus heard verbatim by both engines; the key figure and all "dollars" loci heard verbatim by Gemini; "the crop theory" verbatim on both engines) |
| r2 | ACCEPTED | Groq Whisper full-take pass (strict match 86.17%, every deviation adjudicated to the established ASR artefact classes) + dual-engine clip passes (Groq clip + Gemini) at all seven doubtful loci, each resolving to the locked text — including both earlier defect loci ("Gould tested it in the spring of 1869" and "That letter is where the corner began to die", each verbatim on both engines) and the key figure "four million dollars" verbatim on Gemini; every figure exact; tail complete, no truncation |

## Repair 1

**Defect proof.** The main take was adjudicated defective on 1 proven locus: Warning, ~336s — "That letter is where the corner began to die" heard as "That is where the corner began to die" (Groq full-take + Groq tight clip + Gemini tight clip — three passes, two engines, all omit the word "letter"; the tight-clip timings show "That is where" as three clean tokens with no slot for a fourth word).

**Post-repair verification.** Take r1 was audited by the same route and adjudicated defective on a new locus — Machine, ~169s: "Gould tested it in the spring of 1869" heard as "Gold tested in the spring of 1869" by both engines on the isolated clip, with no timing slot for "it" — see the next repair. The main take's defect locus itself was clean in r1 (both engines verbatim).

## Repair 2

**Defect proof.** The r1 take was adjudicated defective on 1 proven locus: Machine, ~169s — "Gould tested it in the spring of 1869" heard as "Gold tested in the spring of 1869" (Groq full-take + Groq clip + Gemini clip; clip timings: "tested" 0.32s running straight into "in", no slot for "it").

**Post-repair verification.** Take r2 passed the complete audit and stands as the ACCEPTED take: Groq Whisper full-take pass (strict match 86.17%, every deviation adjudicated an ASR artefact of the established classes) + dual-engine clip passes at all seven doubtful loci, each resolving to the locked text — both earlier defect loci verbatim on both engines, the key figure exact, every "dollars" locus heard verbatim by Gemini.

## Result (2026-12-08)

- **Accepted take: r2** — the 3rd whole-take attempt (main +
  r1–r2; `synthesis_requests` = 1, `repair_requests` = 2).
  Duration **597.48 s** (9 min 57.5 s), 1,671 words →
  **167.8 wpm** (inside the sealed-master family band).
  Master SHA-256
  `611496f5d75c8e5d200305a23bb6edb98b9156f1d07c693c18d89094d746978f`.
  All three attempts ran on the first key (API-Gemini.txt);
  no 429 was ever returned (no FAIL rows in the journal), so
  no rotation was needed.
- **Why two takes were defective** — each defect proven by
  two independent listenings (Groq Whisper and Gemini, on
  isolated clips), never on one engine's say-so:
  main — at the Warning's closing sentence (~336 s) the word
  "letter" in "That letter is where the corner began to die"
  is not audible in any of three passes; every other doubtful
  locus in main cleared on the independent engine (Gemini
  hears the key figure's "four million dollars", the vault's,
  Corbin's, the held position's and the profit's "dollars"
  exactly as locked; the apparent "dollars" omissions in the
  Groq stream are its $-form folding, proven by the Gemini
  word-form hearings and by Groq's own tight clip at the held
  locus, which carries a clean "dollars" token).
  r1 — the Machine's rehearsal sentence lost its object:
  "Gould tested it in the spring of 1869" is heard by both
  engines as "Gold tested in the spring of 1869", and the
  clip timings leave no room for the missing word. The
  shifting-locus garble, as expected on a figure-dense text.
- **Listening check [V5] on r2:** Groq Whisper full-take pass —
  strict match 86.17% (1,414 / 1,641 tokens); every remaining
  deviation adjudicated an ASR artefact of the established
  classes (number folding to "$-forms"/digit renderings,
  insert/delete jitter pairs, ordinal suffixes, token merges,
  ASR spellings: "Spires" for Speyers, "Corbyn" for Corbin,
  "Ginny" for Jennie, "coroner" for corner, "monies" for
  moneys — the spoken forms are the words' own
  pronunciations). Seven doubtful loci were re-heard on
  dual-engine clips (Groq clip + Gemini) and every one
  resolved to the locked text, including both earlier defect
  loci and the key-figure sentence "the Treasury would sell
  four million dollars of gold". **Every figure in the
  delivery text is exact** in the heard stream, the key
  figure $4,000,000 included, and the word "dollars" is heard
  at every money locus.
- **Drift + integrity on r2:** NO truncation — the last heard
  words are the script's last words ("…delivered to it
  instead."), the last word starting at 596.94 of 597.48 s.
  No ASR gap over 2.0 s; five ffmpeg silences over 1.2 s
  (longest 1.68 s at 44.6 s — ordinary paragraph pauses).
  Integrated loudness **−19.17 LUFS** (sealed-master family
  ≈ −19 to −20.3). Single voice, single style, whole take
  [V2, V6, V7]. K26: zero impossible-timestamp words in any
  take's pass.
- **Alignment:** `narration-alignment.json` built with the
  frozen tool (`narration_alignment.py build`) from
  narration.md + the accepted take's ASR word stream — schema
  narration-alignment/1, 1,835 tokens / 1,517 atoms,
  `narration_sha256` = the text-lock digest above,
  `asr_sha256` =
  `a4d583ae325afe8802fe9548371a27d99618b3808531434cf834adb6f0e6a3b3`.
  Gate-4 note (v2.12 item 9): the scene preflight's
  corrected-ASR stream must be cross-checked against this
  sealed `asr_sha256` before use.
- Working layer archived under `build/voice/` (spec builder,
  ASR runner, clip checkers, spec, delivery copy).
