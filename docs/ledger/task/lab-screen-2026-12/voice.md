# Voice — lab screening (The Rescue, by the Numbers)

- **Plan (recorded before synthesis):** narration locked by the lab
  design §1 (packet narration.md, SHA-256
  796c69815ade59429609e557b38cff7909d4fd74231c0f6052e7e913772a5d70);
  533 spoken words, 37 sentences, 3,216 delivery characters — far
  under the dispatcher's 16,000-char single-request ceiling and the
  model's documented output cap. Route: Gemini TTS via the canonical
  dispatcher (TOOLCHAIN/SYSTEM/scripts/python/voice_dispatch.py),
  model gemini-3.8-flash-tts, voice **Charon**, one flat style
  ("Investigative, conversational"). ASR: Groq whisper-large-v3.
- **Single take (standing rule):** ONE main synthesis request.
  `candidates/P1-main.wav`, 186.68 s, SHA-256
  5c54e7c39e696910928f8da87b278e02bfb046c6c52beb3f7a203a6c2bf6ad07,
  accepted as the master (narration_master.wav, same bytes).
  Pace 171 wpm. **Repairs: 0.**
- **ASR adjudication:** Groq stream 478 atoms; strict token match
  432/533 = 81.05%. All 50 deviations are Whisper artefacts, none a
  proven acoustic defect: 38 replacements are number folding
  (spoken number phrases collapsed to digit/currency atoms, e.g.
  "two billion eight hundred five million dollars" -> "$2,805,000,000";
  amounts and order verified correct in context), 3 "dollars"
  deletions are absorbed into the currency atoms, and the remaining
  insert/delete pairs are same-word difflib jitter (begun, advance,
  numbers, stabilization — each present once in the stream). K26:
  0 impossible-timestamp words.
- **Alignment:** narration-alignment.json sealed with the frozen
  tool (544 file tokens, 476 matched to the ASR stream); verify
  re-derives and PASSes. Item-9 cross-check at cue build: PASS
  (cue stream sha == sealed alignment asr_sha256).
- **Corrected ASR:** scenes/asr-corrected.json derived from the
  sealed stream (never edited): 533 entries, 483 tokens matched,
  50 interpolated, 83 artefact forms dropped — log in
  scenes/asr-corrected-log.json.
