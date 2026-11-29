# Gate 3 pre-flight (STAGING) — Episode 11, Morgan–Belmont gold syndicate, 1895

Staged 2026-11-29, BEFORE text lock, by the Gate 3 preparation pass.
**Preparation only: no synthesis has run, no audio plan exists yet, and
nothing in this file authorizes a generation call.** The audio plan
proper binds to the Text Lock receipt before any synthesis [V4,
docs/STAGE_RULES.md] and is built in the generation session, after
the lock. What is staged here is everything that does not depend on
the lock: the instantiated checklist, the delivery-text counts, the
pronunciation dictionary, the single-request limit question, and the
pre-generation status table.

Rule sources read for this staging: docs/STAGE_RULES.md (Voice stage,
V1–V7); TOOLCHAIN/RULES/owner-audio.md (channel audio route);
TOOLCHAIN/RULES/audio-workflow.md (Route B, request-limit doctrine);
TOOLCHAIN/SYSTEM/config/shared/AUDIO_POLICY.json (channel synthesis
config); docs/ledger/task/e8-panic-1792/voice.md (the established
voice-record format and the E1/E7/E8 route precedent); LESSONS L358
(TTS stability checklist) and L359 (flat style).

## 1. Gate 3 checklist for this episode (instantiated)

- [ ] **Lock binding [V4].** Text lock recorded in
  `episode-state.json`; the audio plan binds to the Text Lock
  receipt and to the request caps in code before any synthesis.
  Status: DONE — text lock recorded 2026-11-29 (see §5).
- [ ] **Route [V3].** Gemini TTS via the kit adapter
  (`gemini_interactions_tts`), model `gemini-3.8-flash-tts`,
  channel voice **Charon**; alignment/ASR by Groq Whisper
  (`whisper-large-v3`, `groq_whisper`), selected before synthesis —
  the E1/E7/E8 route, unchanged. Free tier only. The narration text
  is the only data sent to Google; only the ASR derivative (16 kHz
  mono FLAC, silence-split under 25 MB per chunk) goes to Groq.
- [ ] **Style [V2].** ONE flat style for the whole episode —
  exactly "Investigative, conversational" — carried as request
  metadata, identical on every request. No per-section direction,
  no inline bracket tags: the locked text carries none and none are
  added (emphasis by wording alone).
- [ ] **Single take (owner single-take rule, from Episode 11).**
  The whole narration is generated in **ONE main synthesis
  request** carrying the full delivery copy (§2: 9,735 characters).
  `checks.synthesis_requests` = **1** — inside V1's cap of at most
  five planned main requests, so the stage-rule cap is satisfied,
  not waived. **No automatic retries, ever.**
- [ ] **Defect handling [V1/V6].** A take carrying an
  **acoustically proven** defect is regenerated **whole** — the
  single take is the piece; word/sentence splices are retired
  (owner ruling, 2026-11-22). Each regeneration counts separately
  in `checks.repair_requests` and is logged in the voice record
  with its defect proof and post-repair verification. Ceiling:
  **10 whole-take attempts in total; then rotate to the next key**
  (order in §5) and escalate. ASR disagreement alone never
  authorizes a regeneration [K22]; doubtful loci are settled by an
  independent clip pass BEFORE any re-roll decision [L358].
- [ ] **Limit pre-flight.** The single-request limit verification
  in §4 is closed and recorded in the voice record before the
  request is sent. Generation does not start on an unverified or
  insufficient limit.
- [ ] **Hygiene lint [L358].** Character-hygiene lint on the
  delivery copy (soft hyphens, NBSP, zero-width characters, tabs,
  stray breaks). Staged on the draft body: **clean** — none found;
  the only non-ASCII character is the em dash U+2014 (30
  occurrences), as in E1/E7/E8. Re-run on the locked delivery copy
  at plan build; any fix lands in the TTS input layer only, never
  in the locked narration.
- [ ] **Pronunciation dictionary.** §3 of this file is staged and
  travels with the generation session; doubtful renderings of its
  entries are first-line clip-pass loci after the take.
- [ ] **Verification before the stage is recorded [V5].**
  Full-take Groq Whisper ASR adjudication against the locked text
  (bar: **zero genuine deviations** after adjudication, with
  number-form / tokenization / homophone equivalences adjudicated
  as in E1/E7/E8), plus a listen-through of the whole take. Under
  the single take there are no piece joins; the listen-through
  covers the seven section transitions inside the take instead.
- [ ] **Drift and integrity checks.** Decoded duration of the
  accepted take against the X4 duration plan (midpoint 623.3 s,
  budget window 586.6–664.8 s — `x4-duration-plan.md`); pace sanity
  against the sealed-master band (E8 167.8 wpm implied; E1 164;
  E7 165.1). SHA-256 of the accepted master recorded in the voice
  record and bound into the episode-state voice entry. K26 [V7]
  impossible-timestamp ASR exclusions recorded with reasons if any
  occur, and counted as uncovered.
- [ ] **Loudness.** Narration master measured before the voice
  stage is recorded: target **−14.5 LUFS** integrated, acceptable
  band **−15.5 to −14.5 LUFS** — never louder than the level the
  owner heard and approved on Episode 10.
- [ ] **Keys and stops.** Four distinct Gemini projects on file;
  order **A first** (A = API-Gemini.txt, B = API-Gemini-3.txt,
  C = API-Gemini-4.txt, D = API-Gemini-5.txt; API-Gemini-2.txt is a
  byte-duplicate of A and API.txt's AQ-format key is rejected by
  Google — neither is used). On HTTP 429: log the attempt (a
  refusal produces no audio and is not a synthesis), rotate to the
  next key, never retry the refused key. On any 401/403/429 the run
  stops and reports the provider's verbatim message [C18]. Key
  values are never recorded in any file.
- [ ] **Journal and working files.** Working folder
  `~/workspace/studio-work/runtime/e11/voice/` created in the
  generation session; every request journaled before transport
  (`tts-journal.jsonl`), with the plan hash confirmed before
  dispatch (`audio plan` → `--confirm-plan HASH`).

## 2. The text that will be synthesized — counts

Source file: `narration.md` in this packet, SHA-256
`f069436543579f2c2b565edc7646a5a9f8212da076b9f79050fc8ad08c1f064a`
as text-locked 2026-11-29. (The staging pass ran on the pre-fix
draft; the counts below are the locked text's, recomputed after
the red-team fix pass.) Counting method: the eight section bodies were
extracted from the file (headings, the status header, the word-count
table and the Ledger card table excluded — the card is screen text,
never spoken), words counted by whitespace split, characters counted
as Unicode characters of the body text. The per-section word counts
reproduce the file's own word-count table exactly, all eight
sections.

| Section | Words | Chars |
| --- | ---: | ---: |
| The Exhibit | 75 | 422 |
| The Question | 82 | 459 |
| The Rules | 178 | 982 |
| The Machine | 284 | 1,629 |
| The Warning | 147 | 837 |
| The Break | 306 | 1,805 |
| The Ledger | 409 | 2,531 |
| The Echo | 181 | 1,056 |
| **Spoken body** | **1,662** | **9,721** |

- **Delivery copy: 9,735 characters** — the spoken body with the
  eight section paragraphs joined by `\n\n` (7 joins × 2 chars),
  the E1/E7/E8 delivery form. Sentences: 102.
- The whole draft file (apparatus included) is 12,977 characters /
  2,199 words; that is **not** what is synthesized.
- **Transformation at text lock.** The packet `narration.md` is a
  draft-format file. At the lock, the locked script is the spoken
  body above; the delivery copy is that body **verbatim**,
  paragraphs joined with `\n\n` — headings, status header,
  word-count table and the Ledger card are packet apparatus and are
  excluded. (If the front owner-export route is used instead of the
  adapter route of E8, the kit parser and the deterministic
  spoken-en@1 converter produce `AUDIO_HANDOFF/NARRATION_SCRIPT.txt`
  from the locked narration and list unresolved numeric forms in
  `NUMBER_READINGS_REPORT.json` for alias resolution before
  synthesis; the digit-form dates and years in the body — e.g.
  "September 20, 1895", "1890" — are the forms that route surfaces.
  Under the E8 adapter route the body goes verbatim with digit
  dates, as in E1/E7/E8, and the voice reads the years as in §3.)
  Either way, the count certified at plan build is recomputed from
  the **locked** file: any change to the narration between this
  staging and the lock invalidates the counts above and they must
  be re-derived, not carried.

## 3. Pronunciation dictionary (from the narration text only)

Intended readings for the generation session and for clip-pass
adjudication of doubtful loci. The locked text is never respelled;
these are listening/adjudication references (and alias material if
the export route requires them).

### People and firms

1. **J. P. Morgan** — initials as letters: "JAY-pee MOR-gun".
2. **J. S. Morgan** — "JAY-ess MOR-gun"; the London house — must
   not blur into J. P. Morgan.
3. **August Belmont** (and "the younger Belmont") — "AW-gust
   BEL-mont", stress on BEL.
4. **Rothschild / the Rothschilds of London** — anglicized
   "ROTH-child(z)"; not "ROTH-sheeld".
5. **Cleveland** (President Cleveland) — "KLEEV-lund".
6. **John G. Carlisle** — "kar-LYLE"; not "CAR-lizzle".
7. **William M. Stewart** — "STOO-ert".
8. **William Jennings Bryan** — "JEN-ings BRY-un".
9. **William McKinley** — "muh-KIN-lee".
10. **Sherman** (Sherman Silver Purchase Act) — "SHER-mun".

### Places

11. **Nevada** (Senator Stewart of Nevada) — "neh-VAD-uh", short
    a; not "neh-VAH-dah".

### Terms

12. **syndicate** — noun stress: "SIN-di-kut"; not the verb form
    "sin-di-KAYT".
13. **bullion** ("in coin and bullion") — "BUL-yun"; never
    "billion". (A proven unstable locus in E5 — first-line
    clip-pass check.)
14. **participations** — "par-tiss-ih-PAY-shunz".
15. **coinage** ("free coinage of silver") — "KOY-nij".
16. **at par** ("would take at par") — "pahr".
17. **"Closed."** — the book's closing word (the episode's one
    verbatim quotation, X7): read as the plain word "closed",
    inside its sentence, no special emphasis.
18. **Cross of Gold** (Bryan's speech) — read plainly as the
    proper name "the Cross of Gold".

### Numbers, rates and dates

19. **four point nine two five percent** — the digits after the
    point are read one by one ("nine two five"); never "nine
    hundred twenty-five". This is the booked profit rate on the
    participations.
20. **The payoff figure** — "one million, five hundred
    thirty-four thousand, five hundred sixteen dollars and
    seventy-two cents": read exactly as written, cents included —
    in The Ledger it is the payoff figure; read exactly as
    written, cents included.
21. **seventeen dollars and eighty cents the ounce** — the
    declared reading of the contract price ($17.80441/oz); keep
    "eighty cents", do not expand the precise rate.
22. **one and three-quarter percent** — as written; not "one
    point seven five percent".
23. **three-quarter-percent commission** — as written.
24. **Bond prices** — "a hundred and twelve cents on the dollar";
    "just under a hundred and four and a half"; "just over a
    hundred and eleven cents on the dollar": read exactly as written (declared
    approximations of 112 / 104.4946 / 111.166); never converted
    into dollars.
25. **sixteen to one** — Bryan's silver ratio, read as written.
26. **Dates and years** — digit years are read as year pairs:
    1895 "eighteen ninety-five", 1892 "eighteen ninety-two",
    1893 "eighteen ninety-three", 1894 "eighteen ninety-four",
    1896 "eighteen ninety-six", 1890 "eighteen ninety". Full
    dates: "September 20, 1895" → "September twentieth, eighteen
    ninety-five"; "July 1, 1894" → "July first, eighteen
    ninety-four"; "February 8" → "February eighth"; "June 24" →
    "June twenty-fourth"; "July 8" → "July eighth"; "July 9" →
    "July ninth"; "September 11" → "September eleventh";
    "September 20, 1895" (the closing) as above.

## 4. The single-request limit question (must be closed before generation)

The single take sends **one request carrying 9,735 characters**
(the delivery copy of §2; the style travels as request metadata,
not inside the text payload). Two distinct limits must both hold,
and they are not the same thing:

1. **The kit adapter guard** — `max_characters_per_request` in the
   episode's audio plan. This is a configured guard, set
   explicitly in the plan: the channel policy default is 16,000
   (`AUDIO_POLICY.json`); E8's five-piece plan chose 6,000. For
   E11 the plan must set it **≥ 9,735**. The guard alone proves
   nothing about the provider.
2. **The provider's real per-request input limit** for
   `gemini-3.8-flash-tts` — the limit that actually decides whether
   the single take is possible. The rules forbid inventing a
   provider limit and require the actual documented model limit:
   the adapter has no provider tokenizer, so a limit the provider
   states only in tokens cannot be converted by guesswork
   (TOOLCHAIN/RULES/audio-workflow.md, Route B).

**How it is verified (generation session, before dispatch):** read
the model's current official provider documentation, record the
documented per-request input limit **and its source** in the voice
record, and confirm it accommodates 9,735 characters with the
style metadata carried separately. **No synthesis probe is run at
pre-flight**: a probe would burn scarce per-project daily quota
and prove nothing the documentation does not state (L358: no probe
requests were burned in E6).

**Fail-closed outcome:** if the documented limit is below 9,735
characters, or cannot be established from the documentation, the
single take does **not** start and no silent split is made. The
conflict — the owner's single-take rule against the model's real
limit — escalates to the coordinator/owner as a decision (V1's
five-piece method exists in the stage rules, but adopting it for
this episode is a decision, not an improvisation).

## 5. What must exist before the generation session — status

| # | Requirement | Status |
| --- | --- | --- |
| 1 | Text lock recorded in `episode-state.json` (topic + comparison already sealed 2026-11-29; text_lock recorded 2026-11-29 after the X1 re-check of the red-team fix pass returned LOCK-READY) | **Done** |
| 2 | Audio plan bound to the Text Lock receipt, request caps in code [V4] | **Waits for text lock** (built in the generation session) |
| 3 | X4 duration plan bound to the script | **Ready** — `x4-duration-plan.md` (623.3 s midpoint; window 586.6–664.8 s) |
| 4 | X7 quotes plan | **Ready** — `x7-quotes-plan.md` + `quotes-plan.json`; the single quote `Closed` sits inside The Exhibit's first paragraph and is spoken within the take like any other word (the QuoteCard itself is a scene-stage artefact) |
| 5 | Delivery-copy counts (words/chars/sentences) | **Staged here** (§2); recompute from the locked file at plan build |
| 6 | Pronunciation dictionary | **Staged here** (§3) — 26 entries |
| 7 | Character-hygiene lint [L358] | **Staged** on the draft body (clean; U+2014 ×30 only); re-run on the locked delivery copy |
| 8 | Single-request limit verification (§4) | **Open** — closed in the generation session from the provider's documented limit, before dispatch |
| 9 | Gemini keys A–D and Groq key on file (values never recorded) | **Ready** |
| 10 | Alignment route selected with an explicit ASR request cap in the plan (`groq_whisper`, `whisper-large-v3`, free tier) | **Ready as a decision**; the cap number is set in the audio plan (item 2) |
| 11 | Working folder `~/workspace/studio-work/runtime/e11/voice/` + request journal | Generation-session step |
| 12 | Loudness/duration/ASR verification tooling (the E1/E7/E8 route's checks) | **Ready** (established route, unchanged) |

**Blockers beyond the pending text lock:** only item 8 is
genuinely open — the documented per-request limit for
`gemini-3.8-flash-tts` must be established at plan build; if it
cannot accommodate the full 9,735-character take, Gate 3 stops for
a coordinator/owner decision instead of splitting silently.
Nothing else blocks: route, voice, style, keys, alignment,
duration plan and quotes plan are all settled or staged.

## Coordinator addendum — documented provider limits (verified 2026-11-29)

Source: Google's Firebase AI Logic TTS guide for the Gemini API (covers
`gemini-3.8-flash-tts`; page last updated 2026-11-18), "Limitations and
requirements": **maximum input 8,192 tokens; maximum output 16,384 tokens
per request.** Token-based, not character-based — the character caps quoted
by third-party resellers are their own wrappers, not the Gemini API.

Applied to this episode:
- Input: the delivery copy is 9,735 chars ≈ ~2,430 tokens — far under the
  8,192-token input cap. No input-side risk.
- Output: at the model's 25 audio tokens/second, the 16,384-token output
  cap is ≈ 655 seconds of audio per request. The X4 window is
  586.6–664.8 s, but the channel voice's proven pace on sealed masters
  (E1 164 wpm, E7 165.1, E8 167.8) predicts ≈ 594–608 s ≈ 14,850–15,200
  output tokens — inside the cap with roughly 8–10% headroom.
- Edge condition, recorded in advance: a take slower than ~150 wpm would
  reach the output cap and return truncated. A truncated take is a
  provider-limit defect, not an acoustic one: it does NOT authorize a
  silent split. It escalates as the single-take-vs-limit decision exactly
  as the pre-flight's fail-closed rule states.
