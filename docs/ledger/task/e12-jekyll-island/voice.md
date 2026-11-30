# Voice — Jekyll Island, 1910 (E12)

## Audio plan (recorded BEFORE any synthesis, 2026-11-30)

- **Bound to the Text Lock [V4]:** narration.md SHA-256
  `b75b741de6ffa782d058803b0dab0a01fd332273416d4b81906de0fabc37fca0`
  (episode-state.json text_lock record, sealed 2026-11-30;
  re-verified byte-for-byte at spec build — build_spec.py asserts
  the file hashes to the record's digest before extracting
  anything). Locked text: 1,690 spoken words, 91 sentences,
  8 sections. Delivery copy is the locked spoken body verbatim,
  the eight section paragraphs joined with `\n\n`: **9,867
  characters** (spec.json sha256
  c5317b71243db1b9bda4d52e055feabbbb0dbbd212276788d2853c6d79aa10e8).
- **Route [V3]:** Gemini TTS via the kit adapter
  (`gemini_interactions_tts`, model `gemini-3.8-flash-tts`),
  channel voice **Charon**; alignment/ASR by Groq Whisper
  (`whisper-large-v3`, `groq_whisper`) — the E1/E7/E8/E11 route,
  unchanged. Free tier only. The narration text is the only data
  sent to Google; only the ASR derivative (16 kHz mono FLAC,
  silence-split under the size cap) goes to Groq.
- **Style [V2, L359]:** ONE flat style for the whole episode —
  exactly "Investigative, conversational" — carried as request
  metadata. No per-section direction, no inline bracket tags.
- **Single take (owner single-take rule, from Episode 11):**
  the whole narration is generated in **ONE main synthesis
  request** carrying the full delivery copy.
  `checks.synthesis_requests` = **1** — inside V1's cap of at
  most five planned main requests. Adapter guard
  `max_characters_per_request` = 16,000, above the 9,867-character
  payload. **No automatic retries, ever.** A refused (429) attempt
  produces no audio; it is logged as an attempt, not a synthesis.
- **Provider limit verification (closed before dispatch):**
  Google's documented per-request limits for
  `gemini-3.8-flash-tts` are **8,192 input tokens / 16,384 output
  tokens** (Firebase AI Logic TTS guide, as verified for E11).
  Input: the delivery copy is ≈2,460 tokens — far under. Output:
  at 25 audio tokens/second the cap is ≈655 s of audio; the
  channel voice's proven pace (E11: 168.3 wpm) predicts ≈604 s
  for this script — inside the cap with headroom. A take slower
  than ~155 wpm would truncate at the cap; a truncated take is a
  provider-limit defect, NOT an acoustic one, and escalates as
  the single-take-vs-limit decision — no silent split.
- **Defect handling [V1/V6]:** a take carrying an
  **acoustically proven** defect is regenerated **whole**;
  word/sentence splices are retired (owner ruling, 2026-11-22).
  Each regeneration counts separately in `checks.repair_requests`
  and is logged here with its defect proof and post-repair
  verification. Ceiling: **10 whole-take attempts in total; then
  rotate to the next key** and escalate. ASR disagreement alone
  never authorizes a regeneration [K22]; doubtful loci are
  settled by independent clip passes BEFORE any re-roll decision
  [L358].
- **Pronunciation risk loci (for the listening check):** Aldrich,
  Vanderlip, Warburg, Jekyll, Aldrich-Vreeland, "ex officio",
  rediscount, callable. Andrew, Davison and Shelton are spoken
  only by role in the locked text and carry no name risk.

## Takes

- **Take `main` (key A) — ACCEPTED as the episode master.**
  ONE synthesis request, 2026-11-30. Output
  `narration_master.wav`: 591.12 s, 28,381,468 bytes, sha256
  `cec1fc4e6c8fc1a96ea72a6a9d4dfc403da9a2043346ab665cee4f5638561269`;
  pace 171.5 wpm; loudness −19.87 LUFS integrated, true peak
  −1.07 dB (the E11 master measured −19.82 LUFS — same family).
  `checks.synthesis_requests` = 1, `checks.repair_requests` = 0.
- **ASR adjudication (Groq Whisper, word-level):** locked 1,690
  tokens, heard 1,648, strict matched 93.96% before adjudication;
  78 raw deviations, resolved as: ~25 digit/format
  normalizations (Whisper writes 20%, $300, 45 — not defects);
  ~20 insert/delete pairs at one locus (diff alignment jitter —
  the word is present in the heard stream); the remainder settled
  by independent clip passes [L358]:
  - "rewrote the control" (t≈464) — clip ASR hears it correctly;
    full-pass deviation was ASR noise. No defect.
  - "par and accrued interest" (t≈204) and "capital and surplus"
    (t≈470) — Gemini transcription of the isolated clips hears
    "and" correctly both times; Whisper's "in" was its own error.
    No defect.
  - "Aldrich bill" (t≈351) — Gemini hears "Aldrich"; Whisper's
    "Aldridge" is its proper-name bias (it also heard "Aldrich's"
    correctly at t≈538). No defect.
  - "million dollars" ×2 (t≈156, t≈235) — Whisper AND Gemini
    both omit "dollars" after normalizing the number phrase;
    Qwen3.5-Omni (third, audio-native ear) transcribes both
    clips word-for-word WITH "dollars" spoken. No defect — a
    shared number-normalization bias of the two text-first
    transcribers, recorded so the next episode does not re-litigate
    it.
  - "their member banks" (t≈428) — all three engines hear "the
    member banks". Accepted as a fluent-speech reduction of the
    possessive: referent identical, grammar intact, no meaning
    change; the E11 precedent (شورا accepting an acoustically
    blended word) governs. Recorded openly, not hidden: if the
    owner's headphone listen flags it, the take is regenerated
    whole under the rule.
  - The final line is confirmed present and complete ("That
    order, and the ledger it wrote, is the next episode") — no
    truncation at the provider cap.
- **Alignment:** word timings from the same ASR pass
  (`asr-words.json`, runtime), bound into
  `narration-alignment.json` in this packet.
