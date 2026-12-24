# E27 voice record
Narration gemini-3.8-flash-tts, voice Charon, style "Investigative, conversational" (speech_metadata only, never spoken — ASR leak check zero).
Two parts: 286.57s + 299.48s, seam 1.6s silence over BLACK OCTOBER chapter card, master 587.65s sha256 0683e15d16b2126141fd758ee32b5d3efa0fc2090cb9887d6f4f8920b1941ac7 (runtime/e27/voice/narration-master.wav + .mp3).
Part loudness -19.04 vs -18.36 LUFS; part 2 matched -0.68 dB.
ASR: Groq whisper-large-v3 both parts, 1473 words, 117/117 sentences anchored in cues; key numbers verified in word stream. Gemini listen attempt returned HTTP 503 (recorded, not claimed).
Captions: build/captions.srt 117 cues. Alignment: narration-alignment.json.
