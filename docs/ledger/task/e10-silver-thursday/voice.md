# Voice — Silver Thursday E10

## Audio plan (recorded BEFORE any synthesis, 2026-11-25)

- **Bound to the Text Lock [V4]:** narration.md SHA-256
  `55323f1f7cd0672c467ef28f25201a527f3b2ce1c7e2c3567ca6d5644d143cf8`
  — the episode-state.json text_lock record's digest is this same
  value; re-verified byte-for-byte at spec build, 2026-11-25.
  Locked text: 1,591 words (spoken body, whitespace count),
  87 sentences (the narration map's authoritative sentence list;
  its concatenation was verified equal to the locked body at spec
  build, modulo exactly three closing quote marks the map's rows
  omit at the ends of the three verbatim quotations — verified
  char-by-char; the locked body governs), 8 paragraphs (P1–P8,
  one per locked section). Delivery copy is the locked spoken body
  verbatim, citation tags `[S#]` stripped (packet apparatus, not
  spoken text), paragraphs joined with `\n\n` as in E1/E7/E8/E9.
- **Route [V3]:** Gemini TTS via the kit adapter
  (`gemini_interactions_tts`, model `gemini-3.8-flash-tts`), channel
  voice **Charon**; alignment/ASR by Groq Whisper
  (`whisper-large-v3`, `groq_whisper`) — the E1/E7/E8/E9 route,
  unchanged.
- **Style [V2, L359]:** ONE flat style for the whole episode —
  "Investigative, conversational" — identical on all requests.
  No per-section direction, no inline tags: the locked text carries
  none and none are added.
- **Requests [V1, K06 as amended 2026-11-22]:** exactly **5 planned
  main synthesis requests**, split at paragraph boundaries (real
  breath points), each exactly ONE API call (adapter guard
  `max_characters_per_request` = 6000; every piece is far under):
  - **Piece 1** — P1–P3 (The Exhibit + The Question + The Rules), 328 words, 1,809 chars, 20 sentences (E10_001–E10_020).
  - **Piece 2** — P4 (The Machine), 309 words, 1,880 chars, 16 sentences (E10_021–E10_036).
  - **Piece 3** — P5–P6 (The Warning + The Break), 472 words, 2,890 chars, 25 sentences (E10_037–E10_061).
  - **Piece 4** — P7 (The Ledger), 334 words, 1,984 chars, 15 sentences (E10_062–E10_076).
  - **Piece 5** — P8 (The Echo), 148 words, 872 chars, 11 sentences (E10_077–E10_087).
  No automatic retries. A refused (429) attempt produces no audio;
  it is logged as an attempt, not a synthesis.
- **Repairs [V1, V6]:** a piece carrying an **acoustically proven**
  defect is regenerated **whole** and counted separately in
  `checks.repair_requests`, each logged below with its defect proof
  and post-repair verification. Word/sentence splices are retired
  (owner ruling, 2026-11-22). ASR disagreement alone never
  authorizes a regeneration [K22]; doubtful loci are settled by
  independent clip passes first [L358].
- **Bache watch (both text reviewers + the lab cold review):**
  the brokerage name "Bache" occurs **12 times** — once in Piece 2
  (P4) and eleven times in Piece 3 (P5 ×4 incl. two possessives;
  P6 ×7 incl. four "Bache Group"). The lab's cold review heard it
  as "Bosh" once (unverified). Requirement: ONE consistent
  pronunciation from first instance to last. Verification: every
  instance's ASR token in the per-piece and master passes, plus
  targeted clip passes on the Piece 2 instance and a sample of
  Piece 3 instances; any wrong or inconsistent instance is an
  acoustically proven defect of its piece → whole-piece repair.
- **Figure check by hand (QC tool rounds at 6 significant
  digits — a verified hole):** the load-bearing figures are
  compared digit-for-digit between the locked text and the
  transcript by the recorder, not by the tool: 195 million ounces;
  19,350 contracts; 96.8 million (ounces and dollars per $1 move);
  $10.80 close; $1.1 billion loan; $702 million Engelhard claim;
  $432 million owed to Engelhard; 28.5 million ounces; $134 million
  Minpeco judgment; $44.6 million Merrill call; $429 million
  unrealized losses at Bache. (All are spoken in word form in the
  locked text.)
- **Keys:** four distinct projects on file (A = API-Gemini.txt,
  B = API-Gemini-3.txt, C = API-Gemini-4.txt, D = API-Gemini-5.txt;
  API-Gemini-2.txt is a byte-duplicate of A and API.txt's AQ-format
  key is rejected by Google — neither is used). Order: **A first**,
  rotating A → B → C → D on HTTP 429 (log the attempt, rotate,
  never retry the refused key — owner rotation rule).
- **Hygiene lint [L358]:** run on the delivery copy before
  synthesis — **no forbidden characters** (soft hyphens, NBSP,
  zero-width, tabs: none); non-ASCII inventory: 6 × U+2014 (em
  dash), as in prior episodes. Locked text untouched; no fixes
  needed or applied.
- **Verification [V5]:** per-piece Groq Whisper ASR on arrival
  (token diff against the locked piece text; the bar is zero
  genuine deviations after adjudication — number-form /
  tokenization / homophone equivalence adjudicated as in
  E1/E7/E8/E9); assembly by plain concatenation (gap 0);
  full-master ASR adjudication against the locked text;
  **word_sync_audit** over the full narration vs the master;
  **gemini_qc** routine passes (scripts/gemini_qc.py, working
  models gemini-3.5-flash / 3.5-flash-lite; the 3.8 consolidated
  pass is deferred by standing decision — the known false-positive
  shape, a fully word-form decimal heard correctly, is annotated
  as a known shape, never regenerated for); join check at the
  four piece joins (pause/level/pace at each join scored against
  the episode's internal paragraph boundaries as the null
  distribution, per the L359 acceptance change); K26 [V7]
  impossible-timestamp exclusions recorded if any occur.
- **Counting rule (fail-closed):** `checks.synthesis_requests`
  counts the planned main takes only (5); whole-piece regenerations
  of proven-defective pieces count separately as
  `checks.repair_requests` with this file as the repair log.

Working files: `~/workspace/studio-work/runtime/e10/voice/`
(spec.json, tts-journal.jsonl, candidates/, parts/, ASR reports).

## Execution record (2026-11-25) — SEALED: the Bache defect is closed by the alias repair

All synthesis ran on key A (project API-Gemini.txt): five main
requests completed with zero refusals, no rotation needed, plus
six whole-piece repairs of Piece 3 (below; repairs 5–6 under the
coordinator's alias decision). No automatic retries.
Every request carried the identical flat style; no inline tags
anywhere. Recorder timestamps UTC; `tts-journal.jsonl` in the
working folder carries the full log (a byte-identical copy sits in
this packet).

### Request log

| # | UTC | Piece | Take | Result |
|---|-----|-------|------|--------|
| 1 | 22:43:30 | 1 | main | completed — ACCEPTED, 109.20 s, SHA-256 `656727f8…613` |
| 2 | 22:44:01 | 2 | main | completed — ACCEPTED, 102.72 s, SHA-256 `cee52311…e5b` |
| 3 | 22:44:38 | 3 | main | completed — REJECTED (proven Bache defect, see repair log), 176.67 s, SHA-256 `b6ccf16f…2e1` |
| 4 | 22:45:11 | 4 | main | completed — ACCEPTED, 112.94 s, SHA-256 `1b0779fd…c8e6` |
| 5 | 22:45:27 | 5 | main | completed — ACCEPTED, 53.04 s, SHA-256 `029d19e4…fa7` |
| 6 | ~22:52 | 3 | repair1 | completed — REJECTED (same defect), 174.09 s, SHA-256 `b7dfa052…3d` |
| 7 | ~23:02 | 3 | repair2 | completed — ACCEPTED as the provisional master take (least-bad; defect reduced, not cured — see repair log), 174.82 s, SHA-256 `ac73f364…19e4` |
| 8 | ~23:12 | 3 | repair3 | completed — REJECTED (same defect), 180.87 s, SHA-256 `6f4fe747…5d` |
| 9 | ~23:22 | 3 | repair4 | completed — REJECTED (uniform but wrong third vowel), 179.11 s, SHA-256 `cd51991d…41d` |
| 10 | 23:01:14 | 3 | alias1 (repair 5) | completed — REJECTED (alias input; 7/11 formant passes, Warning cluster heard as "Baird", one instance unproven — see repair log), 178.61 s, SHA-256 `a9bbd233…d1` |
| 11 | 23:05:48 | 3 | alias2 (repair 6) | completed — ACCEPTED (alias input; 11/11 instances in the /eɪ/ family, dual-ASR + formants — see repair log), 179.54 s, SHA-256 `78150912…874` |

Counts: `synthesis_requests` = **5** (the planned mains);
`repair_requests` = **6** (all Piece 3, whole-piece, logged below).
Zero splices.

### Repair log [V1/V6] — Piece 3, the Bache pronunciation (CLOSED — alias repair, 2026-11-25)

**The bar:** the founder's own stated pronunciation — Jules Bache
told *The Literary Digest* his name was pronounced **"Baitch", a
rhyme with "aitch"** (Funk, *What's the Name, Please?*, 1936;
carried on the Jules Bache reference article) — i.e. /beɪtʃ/, and
ONE consistent pronunciation across all 12 instances (Piece 2 ×1,
Piece 3 ×11). Piece 2's main take meets it: its single instance
measures F1 439 Hz / F2 1881 Hz, inside the voice's own /eɪ/
reference cluster ("fail" F2 1588, "they" F2 1799).

**Defect (acoustically proven, not ASR disagreement alone):**
in Piece 3's main take, two independent Groq Whisper passes
(full-piece and isolated clips) transcribe all 11 instances as
"Bosch"/"Botch", and formant measurement puts every instance's
vowel in the /ɒ/ family (F2 896–1148 Hz across two measurement
methods) — a different word-shape from Piece 2's /beɪʃ/ and from
the documented "Baitch". This is the "Bosh" hearing the lab's
cold review reported.

**Repairs:** Piece 3 regenerated whole four times. Outcomes,
each verified by full-piece ASR + per-instance formants:
repair1 — /ɒ/ again (11/11). repair2 — SPLIT: all 7 Break (P6)
instances flipped to the /eɪ/ family (F2 1693–2057, Whisper
"Beige"/"Baish", trajectory-confirmed) and the first Warning
(P5) instance with them, but the remaining 3 Warning instances
("did Bache fail", "Bache's capital", "Bache's own situation")
stayed /ɒ/ (F2 896–1020, onset-trajectory confirmed).
repair3 — /ɒ/ again (11/11). repair4 — uniform but a third
vowel, /æ/ (Whisper "Bash" 11/11), still not "Baitch" and still
inconsistent with Piece 2.

**State after repairs 1–4:** five Piece 3 draws produced zero
takes with all 11 instances in the /eɪ/ family; the reading
flips per region, not per take. Re-rolling was exhausted as a
reasonable route, and repair2 sat in a provisional master as
the least-bad take (8/11). The stage stayed unsealed pending a
decision above the voice stage.

**Coordinator decision (2026-11-25) — the alias repair:**
regenerate Piece 3 whole with a **synthesis-input
pronunciation alias**: in the string sent to the TTS, "Bache"
is respelled **"Baitch"** and "Bache's" **"Baitch's"** — the
founder's own documented pronunciation. **The locked narration
does not change**; the alias exists only in the synthesis
input for this piece (tooling: `gen_alias.py` in the working
folder; the journal lines for both alias takes carry an
`input_alias` field). At most two alias takes were authorized;
each counts as a repair request under the counting rule.

**repair5 (alias1) — REJECTED.** 7/11 instances pass the
calibrated formant rule on the Whisper spans (method below),
but the Warning cluster is heard as "Baird" in two independent
ASR acquisitions (full-piece + isolated clips), and the
"Bache's own situation" instance stays unproven — one /ɒ/
window and no /eɪ/ window anywhere in its neighbourhood.

**repair6 (alias2) — ACCEPTED, 11/11 in the /eɪ/ family.**
Verified exactly as the prior rounds, by two independent
methods. (a) Dual ASR: the full-piece Groq pass and isolated
clip passes render every locus in the /eɪ/ family — "Bates",
"Bates'", "Beige", or "Bache" itself — with zero
Bosch/Botch/Bash/Baird renderings anywhere in the piece.
(b) Formants: an LPC-envelope classifier (dense 20 ms grid
over each token; the /eɪ/ call requires a low F1 peak
200–620 Hz together with an F2 peak 1850–2650 Hz, the voice's
own /eɪ/ signature) whose decision rule was first calibrated
on the 53 known instances of the earlier takes — Piece 2's
anchor, repair2's 8 /eɪ/ and 3 /ɒ/, the /ɒ/ takes main/
repair1/repair3, repair4's /æ/ — with zero errors. On the
Whisper spans it passes 7/11 outright; the remaining 4 loci
have Whisper spans offset up to ~0.15 s from the syllable's
energy, and on energy-aligned trajectories each shows the
/eɪ/ signature (dedicated /eɪ/ windows inside the syllable;
at the weakest locus, "to Bache Group in lieu", an in-span
F2 of ≈2010–2050 Hz with no competing-family window, plus
"Beige"/"Bates" from the two ASR acquisitions). Word-level
audit of the piece against its locked text: zero genuine
deviations outside the name loci (every figure digit-exact —
$44.6M call, $429M losses, $44M calls, $100M loan, $50,
$30,000→$60,000, $10.80 close, 9M/3M ounces); strict match
89.15%, the same band as the other accepted pieces.

The provisional master on repair2 is superseded; everything
below is complete and verified on the final master.

### Doubtful loci settled WITHOUT repair (ASR-side) [L358/K22]

Settled by independent clip passes, token-span/duration
evidence, or the sibling piece passes — full detail in the
packet's `voice-adjudications.json`:
- P2 "buying"→"buy" and "accounts"→"account": clip passes agree
  with the full pass, but the "buying" token span is 0.76 s (the
  full two syllables) and "accounts sat" is an /s/+/s/ cluster
  merger — reductions, not omissions.
- P4 "pledged"→"pledge" (unreleased final /d/ before /s/) and
  "conspiring to corner" (a 0.22 s reduced function-word token
  is physically present between the content words).
- P3 "What the brothers offered" and P5 "metal"×2: clip passes
  hear both cleanly — full-pass artifacts.
- Master-pass-only garbles disproven by the piece passes on the
  exact accepted bytes: "filings in" (master: "filing since"),
  "firm" (master: "form"), "at fifty" (master: "$50,000,000").
- Name/initialism spellings: Engelhard→"Engelhardt",
  Minpeco→"Mimpeko", Comex→"Comax" (once), "E.F."→"Yef"/"Jeff"
  (initialism renderings; two sibling takes + Piece 2 render the
  initials cleanly).

### Per-piece verification (accepted takes)

| Piece | Words | Duration | Pace | Strict ASR | Genuine deviations after adjudication |
|-------|-------|----------|------|-----------|----------------------------------------|
| 1 main | 328 | 109.20 s | 180 wpm | 97.56% | 0 |
| 2 main | 309 | 102.72 s | 180 wpm | 78.32% | 0 |
| 3 alias2 | 472 | 179.54 s | 158 wpm | 89.15% | 0 (Bache defect closed by the alias — see repair log) |
| 4 main | 334 | 112.94 s | 177 wpm | 79.70% | 0 |
| 5 main | 148 | 53.04 s | 167 wpm | 95.95% | 0 |

Sentence count and order match the locked text in every piece
(87 sentences). The strict percentages are depressed by this
text's number density (each spoken figure collapses 4–7 locked
tokens into one ASR token), as in E9.

### Master (final — built on Piece 3 alias2)

- Assembly: ffmpeg concat demuxer, stream copy, gap 0 (no
  processing of any kind). The sum of the five accepted piece
  durations equals the master duration exactly.
- **Master:** `~/workspace/studio-work/runtime/e10/voice/narration_master.wav`
  — WAV PCM 24 kHz mono, **557.44 s**, SHA-256
  `b9b341de1b017ff7740ed92e78f4376aa3dc0bc5b0e2c1ec25659b27cc826189`.
  Implied pace **171.2 wpm** (1,591 words). (The provisional
  master on repair2 — 552.72 s, SHA-256 `f5bbd378…02` — is
  superseded; its report is preserved in the working folder as
  `asr-report-provisional-repair2.json`.)
- **Full-master ASR adjudication [V5]:** a fresh acquisition
  on the final master (the provisional chunk cache was set
  aside, not reused): strict token match 86.37% (1,369/1,585
  normalized tokens); **zero genuine deviations** after
  adjudication — all 121 listed items classify as number-form
  (values exact), alignment-jitter pairs, name/initialism
  spellings, tokenization merges, the adjudicated reductions
  above, master-pass artifacts disproven by the piece passes
  on the exact accepted bytes (the dropped "January" at the
  P2|P3 seam, "position's size" merged, "size" at the Hunts'
  locus — all present in the piece passes), or the Bache alias
  spellings ("bates"/"batess", or an exact "bache" match, at
  the 11 loci). Delta against the provisional master's report:
  outside the Piece 3 span every difference is a re-segmented
  jitter/number-form item of the same loci, and the old
  master's "$50,000,000" garble at "at fifty" is gone (now a
  clean "50"). **K26 [V7]: zero impossible-timestamp words —
  no exclusions.** Report: `asr-report.json` in the working
  folder. (The scene stage's word_sync_audit runs against the
  shotlist when it exists; the voice-stage narration↔master
  token audit is this diff.)
- **Figure check BY HAND (digit-for-digit, locked text vs
  transcript — the QC tool rounds at 6 significant digits):**
  all eleven load-bearing figures EXACT — 195 million ounces
  (×2), 19,350 contracts, 96.8 million (ounces; dollars per $1
  move), $10.80 close (×2), $1.1 billion loan (and the distinct
  other $1.1 billion), $702 million Engelhard claim, $432 million
  owed to Engelhard, 28.5 million ounces, $134 million Minpeco
  judgment, $44.6 million Merrill call, $429 million unrealized
  losses. Every other figure in the text likewise exact in the
  piece passes (123M, 340M, $721,000, $142,000, $30,000→$60,000,
  $100M, $44M, $2.1B, $1.75B, $3.35B, $6.6B, $9.8B, 20M,
  $2.80/$3.10, 10,000, $9, $35, $50, $5, 9M oz, 3M oz, $10M).
- **Gemini QC (scripts/gemini_qc.py):** text pass OK — "Checked
  43 claims. The script is fully supported by the provided
  sources." Audio pass: first attempt HTTP 503 (provider demand,
  key B); retry on key A completed — 33 findings, **all
  adjudicated false** on triage: transcript-style artifacts of
  the QC route (ounces→"oz" ×9, possessive spellings,
  initialism tokenization "e f"→"ef" ×2) and the tool's
  script-side number-parser artifacts (the script's "two dollars
  eighty" parsed as num<2> num<83> num<10> against the correctly
  heard $2.80/$3.10; "a hundred and forty-two thousand" split
  against the correctly heard 142,000; the aggregate number/unit
  tripwires fed by the same artifacts) — every underlying value
  verified exact by the two Groq acquisitions and the hand check
  above. The word-form-decimal family is annotated here as the
  known false-positive shape per the harvest-9 F3 precedent.
  Reports: `qc-report.json`, `qc-audio-retry.json` in the
  working folder. (The QC audio pass ran on the provisional
  master; the final master differs from it only inside Piece 3,
  whose audio the two Groq acquisitions above verify in full —
  the QC triage conclusions stand.)
- **Join check [V5/L359]** (`join-seam-analysis.json`, re-run
  on the final master): join pauses 0.26 / 0.60 / 0.72 / 0.75 s
  against internal paragraph-boundary pauses measured the same
  way (0.56 / 0.98 / 0.84 s) — natural paragraph pauses, none
  clipped (gap-0 stream copy of complete takes), none
  excessive. Level steps at the joins (+1.28 / +1.30 / +1.65 /
  −0.25 dB, 3 s windows) are small. The 12-word rate step at
  the P1|P2 join (3.03 → 2.10 wps) reflects P1's brisk close
  against P2's measured opening inside the episode's own
  internal variation (internal windows span 2.54–3.75 wps);
  pace alone authorizes no regeneration [V6]. No seam
  signature; no correction.

### Attestations — RECORDED with the stage seal, 2026-11-25

- V1 (counts): recorded — `synthesis_requests` 5,
  `repair_requests` 6, the TTS journal bound by hash
  (`tts-journal.jsonl`, byte-identical to the working folder's
  journal; its alias lines carry the `input_alias` disclosure).
- V2 (flat style): satisfied — one style string on all eleven
  requests.
- V3 (route): satisfied — kit Gemini TTS adapter, Charon;
  Groq Whisper alignment.
- V4 (plan bound to the Text Lock receipt before synthesis):
  satisfied — the plan above, hash re-verified at spec build,
  committed to the packet (9cc41b8) before the first synthesis
  call.
- V5 (listening check + join listen-through): satisfied — the
  checks are DONE and recorded above, and with the alias
  repair the stage's acceptance bar (zero genuine deviations,
  one consistent documented pronunciation of "Bache" across
  all 12 instances) is met.
- V6 (repairs whole-piece only): satisfied — six repairs,
  each the whole of Piece 3, each on the acoustically proven
  defect logged above; the two alias repairs changed only the
  synthesis input, never the locked text, and are disclosed
  in the repair log and the journal.
- V7 (K26): satisfied — zero exclusions occurred.
