# Voice — Executive Order 6102, 1933 (E13)

## Audio plan (recorded BEFORE synthesis, 2026-12-02)

- **Bound to the Text Lock [V4]:** narration.md SHA-256
  `dac39084d5be4b9dea38f06b3f71ab15042ea4c235c3c0618a0d5c519ce26b13`
  (episode-state.json text_lock record, sealed 2026-12-02;
  re-verified byte-for-byte at spec build — build_spec.py asserts
  the file hashes to the record's digest before extracting
  anything). Locked text: 1,657 spoken words by the extraction
  count, 75 sentences, 8 sections. Delivery copy is the locked
  spoken body verbatim, the eight section paragraphs joined with
  `\n\n`: **9,653 characters** (spec.json sha256
  034cd5653568aa229ff5434d5b7e936e28fc24dfb3375990774a03507b553cb9).
- **Route [V3]:** Gemini TTS via the canonical dispatcher
  (`TOOLCHAIN/SYSTEM/scripts/python/voice_dispatch.py`, v2.12
  item 6 Decision 4), model `gemini-3.8-flash-tts`, channel voice
  **Charon**; alignment/ASR by Groq Whisper (`whisper-large-v3`,
  `groq_whisper`) — the E11/E12 route. Free tier only. The
  narration text is the only data sent to Google; only the ASR
  derivative (16 kHz mono FLAC, silence-split under the size cap)
  goes to Groq.
- **Style [V2]:** ONE flat style for the whole episode —
  exactly "Investigative, conversational" — carried as request
  metadata. No per-section direction, no inline bracket tags.
- **Single take (owner single-take rule, from Episode 11):**
  the whole narration is generated in **ONE main synthesis
  request**. `checks.synthesis_requests` = **1**.
  `max_characters_per_request` = 16,000, above the 9,653-character
  payload. **No automatic retries, ever.**
- **Provider limit verification (closed before dispatch):**
  Google's documented per-request limits for
  `gemini-3.8-flash-tts` are 8,192 input / 16,384 output tokens
  (as verified for E11/E12). Input ≈2,400 tokens — far under.
  Output cap ≈655 s of audio at 25 tokens/second; the take came
  back at 583.91 s — inside the cap, no truncation (the
  alignment below covers the text end to end).

## Result

- **Main take:** `candidates/P1-main.wav`, 583.91 s, SHA-256
  `c813ef59c8a1a90fe99a764511c384621fa20ad4ced154ebd2bb504d4912cc94`,
  dispatched ONCE via the canonical dispatcher (journal:
  `tts-journal.jsonl`, bound in the stage record). Accepted as
  the master (`narration_master.wav`, same bytes, same hash).
  Pace: 170 words/minute.
- **Repairs:** 0. `checks.repair_requests` = **0**. This file is
  the repair log; it records that no repair was needed and why
  (below).

## Listening check [V5] — recorded before the stage record

Three independent passes over the master; every finding
adjudicated by the coordinator:

1. **Groq alignment (word-level):** 1,628 locked tokens, 1,573
   heard, 92.94% strict-matched; the deviation list is dominated
   by Whisper's number folding ($20.67, $18,872,250, 78, 41 …)
   and same-word insert/delete jitter pairs. K26 [V7]: 0
   impossible-timestamp words excluded.
2. **Clip re-checks** (fresh narrow-context Groq passes at the
   four suspect loci): "one hundred dollars" (t≈155) PRESENT —
   the full-file pass had dropped it; "the third step of the
   same staircase" (t≈139) exact. Both cleared as ASR artefacts.
3. **Gemini audio QC pass** (gemini_qc, 1 request of the
   episode's 5): 27 findings, ALL adjudicated artefacts of the
   QC transcript (ordinal suffixes heard as added words,
   number-token normalization, "write up"/"writeup",
   banks/bank's). Two loci were checked across engines:
   - "Bullion Depository" (t≈501): Groq heard "buoyant" twice;
     Gemini's transcript shows NO substitution at the locus.
     Engines disagree; under V6 an ASR disagreement alone does
     not authorize resynthesis, and no acoustic defect is
     proven. Recorded as an ASR artefact.
   - "The Mint's own history" (t≈511): Groq heard "men's own",
     Gemini "mint on" — a naturally reduced phrase, resolved by
     context for a human listener; not a proven misread.
   - "Uebersee Finanz-Korporation": Gemini heard an anglicized
     approximation of the German name; the TTS input is the
     locked text verbatim (no respelling fixes applied, per the
     spec lint record).
   Section joins: none exist — the episode is one continuous
   take; the alignment covers the joins' positions and shows no
   seam anomalies.

## Alignment

`narration-alignment.json` (narration-alignment/1), sealed with
the frozen tool from narration.md + the Groq word stream
(runtime `asr-words.json`, SHA-256 of the stream recorded inside
the artifact): 1,752 narration tokens, 1,542 matched to the ASR
stream. Its `narration_sha256` equals the text_lock digest.
Note for Gate 4 (v2.12 item 9, owed): the scene preflight's
corrected-ASR stream must be cross-checked against this sealed
alignment's `asr_sha256` before cues are built — the E11/E12
defect (preflight stream silently differing from the sealed
stream) is not to be repeated.
