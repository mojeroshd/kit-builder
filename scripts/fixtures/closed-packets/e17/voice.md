# Episode 17 — Voice record (Gate 3)

Episode: **e17-panic-1837** ("The Panic of 1837: The Certified
Surplus the Banks Could Not Carry"). Locked narration:
`narration.md`, SHA-256
`c719807deff639bc9efbe2d94d0f4490221dc22b013c81f943f358c716943ef0`
(the text_lock digest, re-verified at spec build). 1,748 words,
93 sentences, eight sections (Exhibit 153 · Question 174 ·
Rules 199 · Machine 176 · Warning 253 · Break 253 · Ledger
255 · Echo 285).

## Audio plan (recorded BEFORE synthesis, per the standing rule)

- **Route:** the frozen dispatcher
  (`TOOLCHAIN/SYSTEM/scripts/python/voice_dispatch.py`), the
  E11–E16 route. Model `gemini-3.8-flash-tts`, voice
  **Charon**, provider `gemini_interactions_tts`, flat style
  exactly "Investigative, conversational". Spec built by
  `build/voice/build_spec.py` (the E16 builder, paths and lock
  hash repointed): spec.json SHA-256
  `1b5c7716bba44343ca8da9a2db88d93ea8fa4fc5e84a809aeec4e98414c6a7f1`.
- **Requests:** the delivery copy is 10,083 characters — ONE
  main request carries the whole text (the dispatcher's cap
  is 16,000 characters per request); `synthesis_requests` = 1.
  Whole takes only; a proven defect means a whole-take repair
  (r1, r2, …), never a splice, a patch or a section swap.
  Figure-dense text: up to ten whole-take attempts are
  budgeted on the first key before any rotation or
  escalation.
- **Keys, in order:** API-Gemini.txt, API-Gemini-3.txt,
  API-Gemini-4.txt, API-Gemini-5.txt (the standing order;
  API-Gemini-2.txt is a byte-duplicate of the first and is
  never used; API.txt's AQ-format key is rejected by the
  dispatcher and is never used). On HTTP 429 the dispatcher
  exits 42: the refusal is logged as a FAIL row (an attempt,
  not a synthesis) and the key rotates; the refused key is
  never retried.
- **Spoken figures:** the key figure (claim C09) is read in
  full once, at the certification in the Exhibit — "thirty-
  seven million, four hundred sixty-eight thousand, eight
  hundred fifty-nine dollars and ninety-seven cents" (exact
  $37,468,859.97). Every other figure is spoken in its rounded
  word form in the locked text (spoken-figures.json, 38
  entries), exact values on screen only. The three money
  figures stay separate in the ear as on the page: the
  certified $37,468,859.97 (full read, once), the preparation
  transfers of about thirty-eight million dollars (some
  twenty-six million of it out of New York), and about
  twenty-eight point one million dollars actually moved. The
  defect loci are the figure-dense passages: New York's share
  (more than five million dollars) and each instalment (more
  than nine million dollars); Van Buren's message figures
  (about ninety-five million → more than a hundred and forty
  million of notes; three hundred and twenty-four million →
  more than four hundred and fifty-seven million of loans);
  the deposit banks (twenty-three chosen of about ninety
  applicants) and the five-million reserve; the Specie
  Circular's nearly three and a half million dollars' worth
  of land; the vault clock (seven point two → two point eight
  → one point five million); the Bank of England's bullion
  (about eight million pounds → toward four million) and its
  rate path (four → four and a half → five percent); the
  cotton arithmetic (three hundred million pounds → over six
  hundred million; about eighteen cents → below ten; brokers
  down thirty to forty percent); the City Bank run (six
  hundred thousand paid out, seven hundred thousand more
  demanded); the Treasury's own accounting (twenty-seven
  million received, another million and more in transit, the
  fourth instalment withheld); the ten-million Treasury-note
  authorization; Biddle's nearly a million pounds in gold at
  four percent; the second bank's barely four percent; and
  the depression ledger (two hundred and forty million of
  mercantile debt → a hundred and fifty-eight million; a
  hundred and ninety-four of seven hundred and twenty-nine
  banks; five states repudiating in part). Dates are
  digit-form in the text and read as dates: June 23 and
  July 11, 1836; January 1 and January 3, 1837; March,
  April 28, May 9–10, May 25, September 4, October 1, 1837;
  May 1838; October 9, 1839; 1840; 1841; 1843.
- **Provider limit note:** Google's documented cap for the
  Gemini 3.x TTS models: maximum output 16,384 tokens per
  request ≈ 655 s of audio at 25 audio tokens/second. E16
  measured 597.48 s for 1,671 words (0.3575 s/word); E17
  carries 1,748 words, so the predicted take is ≈625 s —
  under the cap, with little headroom. A truncated take, if
  one comes back, is a provider-limit defect: it does NOT
  authorize a silent split and escalates as the
  single-take-vs-limit decision. The tail check (the script's
  last words heard, last word end vs file duration) runs on
  every take.
- **Hygiene lint [L358]:** run on the delivery copy at spec
  build — **clean**: no soft hyphens, NBSP, zero-width
  characters or tabs; the only non-ASCII character is the em
  dash U+2014 (27 occurrences). Locked text untouched; no
  fixes applied to the TTS input
  (`fixes_applied_to_tts_input`: []).

## Pronunciation dictionary (from the narration text only)

Intended readings for the generation session and for clip-pass
adjudication of doubtful loci. The locked text is never
respelled; these are listening/adjudication references.

### People and places

1. **Van Buren** (Martin Van Buren) — "van BYOO-ren".
2. **Woodbury** (Levi Woodbury) — "WOOD-ber-ee".
3. **Biddle** (Nicholas Biddle) — read plainly.
4. **Niles' Register** — "NYLZ".
5. **Hermitage** — read plainly.
6. **Wall Street / New Orleans / Philadelphia / Baltimore /
   Boston / New England** — read plainly.

### Terms

7. **specie** — "SPEE-shee" (hard c).
8. **instalment** — the text's spelling; read "in-STAWL-ment".
9. **deposite** — period spelling inside the C24 quotation;
   read as "deposit".
10. **uncollectable** — read as written.
11. **overaction** — Van Buren's own word, inside the C27
    quotation; read as written.
12. **Quotations** — the Specie Circular's stated object
    (C13), the suspension resolution (C24) and the three
    Van Buren fragments (C27) are read as the locked text
    carries them, verbatim.

## Take verdicts

(Recorded below as each whole take is adjudicated by the
two-engine route: Groq Whisper full-take pass, then dual-engine
clip passes — Groq clip + Gemini — at every doubtful locus.)

| Take | Verdict | Basis |
| --- | --- | --- |
| main | ACCEPTED | Groq Whisper full-take pass (strict match 90.24%, every deviation adjudicated to the established ASR artefact classes) + dual-engine clip passes (Groq clip + Gemini) at all seven doubtful loci, each resolving to the locked text — the key figure heard complete and exact by both engines ($37,468,859.97, folded digit form), the "dollars" word-form verbatim on Gemini at the New York share locus, "that moved" and "took coin" verbatim on both clips, "correspondents" verbatim on both clips, the C24 quotation's "deposite" read as "deposit" on both clips, "stopped with it, mid-flight" verbatim on Gemini (Groq's "stuffed" on both its passes adjudicated a Groq-side artefact on the inverted construction — the independent engine hears the locked word clean), "thinned" verbatim on the Groq clip; every figure exact; tail complete, no truncation |

## Result (2026-12-09)

- **Accepted take: main** — the 1st whole-take attempt
  (`synthesis_requests` = 1, `repair_requests` = 0; no repairs
  were needed and none are recorded). Duration **628.86 s**
  (10 min 28.9 s), 1,748 words → **166.8 wpm** (inside the
  sealed-master family band). Master SHA-256
  `56c9031fc713d2bd05568a79bd1257ef60f4eaaadb0593f9ae3e53707821916d`
  (`candidates/P1-main.wav` in the runtime voice layer). The
  attempt ran on the first key (API-Gemini.txt); no 429 was
  returned (no FAIL rows in the journal), so no rotation was
  needed.
- **Listening check [V5] on main:** Groq Whisper full-take
  pass — strict match 90.24% (1,553 / 1,721 tokens); every
  remaining deviation adjudicated an ASR artefact of the
  established classes (number folding to "$-forms"/digit
  renderings — the key figure included, heard complete as
  37,468,859.97 — insert/delete jitter pairs, ordinal
  suffixes, token splits, ASR spellings: "installments" for
  instalments, "uncollectible" for uncollectable, "Herman"
  for Hermann, "correspondence" in the full pass for
  correspondents). Seven doubtful loci were re-heard on
  dual-engine clips (Groq clip + Gemini) and every one
  resolved to the locked text, the key figure included.
  **Every figure in the delivery text is exact** in the
  heard stream, and the three money figures stay separate
  in the ear: the certified figure read in full once, the
  preparation transfers at about $38 million (some $26
  million out of New York), about $28.1 million actually
  moved.
- **Drift + integrity on main:** NO truncation — the last
  heard word is the script's last word ("it."), ending at
  628.88 of 628.86 s. No ASR gap over 2.0 s; one ffmpeg
  silence over 1.2 s (1.23 s at 143.6 s — an ordinary
  paragraph pause). Integrated loudness **−19.68 LUFS**
  (sealed-master family ≈ −19 to −20.3). Single voice,
  single style, whole take [V2, V6, V7]. K26: zero
  impossible-timestamp words in the pass.
- **Alignment:** `narration-alignment.json` built with the
  frozen tool (`narration_alignment.py build`) from
  narration.md + the accepted take's ASR word stream —
  schema narration-alignment/1, 2,047 tokens / 1,630 atoms,
  `narration_sha256` = the text-lock digest above,
  `asr_sha256` =
  `76e389db84904d0996b54c23a2799e83d1e71c4f58b21ea978e39806265ab8ff`.
  Gate-4 note (v2.12 item 9): the scene preflight's
  corrected-ASR stream must be cross-checked against this
  sealed `asr_sha256` before use.
- **Music pick (for the Gate 4 mix):** drawn through the
  toolchain's `music_bed.py --episode E17` (seeded draw over
  the hash-verified bank, recorded here, not chosen by
  hand): **AETHER - Density & Time**
  (`AETHER-Density-and-Time.mp3`, track SHA-256
  `c7cb325db2715f38c0486a33b9930e7353e12df1829a39c46a459f0a5704ce3a`).
- Working layer archived under `build/voice/` (spec builder,
  ASR runner, clip checkers, spec, delivery copy).
