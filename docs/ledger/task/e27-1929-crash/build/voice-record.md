# E27 voice record
Narration gemini-3.8-flash-tts, voice Charon, style "Investigative, conversational" (speech_metadata only, never spoken — ASR leak check zero).

## r2 (2026-12-24, 4-reviewer fix-first)
Script precision: "morale of the organizations" -> "organization"; resignation submitted Sun 26 Feb 1933, board accepted it the next day (claim-ledger C33 + claim-verification hashes updated; hook verbatim; 117 sentences). Delivery respelling: in-VEST-ers, new ISH-ooz (Glass STEE-gall kept).
3 takes/part generated and measured (autocorrelation F0 median + spectral centroid): P1 r2a 111.6Hz/1266, r2b 106.6/1274, r2c 112.9/1267; P2 r2a 108.1/1184, r2b 104.8/1151, r2c 112.6/1313. Chosen P1-r2c + P2-r2c (ΔF0 0.3 Hz, Δcentroid 46 Hz — closest pair). P2-r2a rejected on ASR "new issuers".
Two parts: 281.70s + 303.09s, seam 1.6s silence over BLACK OCTOBER chapter card, master 586.39s sha256 b71db517cad9c2edf65d6d2da5c39e1782530102296bd52f444e88d870832162 (wav), mp3 42c5f94d0c9a3cba3fad50d137b98fbc09ce54c948e658cea6eee4e668d56c24 (runtime/e27/voice/narration-master.wav + .mp3).
Part loudness -18.40 vs -19.15 LUFS; part 2 matched +0.75 dB (limiter 0.89).
ASR: Groq whisper-large-v3 on final master, 1476 words, 117/117 sentences anchored in cues, zero prompt/style leak; pronunciation spots verified in transcript (investors, new issues not issuers, Glass-Steagall, bid for large blocks, organization, submitted resignation/board accepted). Whisper dropped $3,481,732 and the .17 of 381.17; Gemini audio transcription of both segments confirms both numbers spoken correctly.
Captions: build/captions.srt 117 cues. Alignment: narration-alignment.json.

## r1 (superseded)
Two parts: 286.57s + 299.48s, master 587.65s sha256 0683e15d16b2126141fd758ee32b5d3efa0fc2090cb9887d6f4f8920b1941ac7. ASR 117/117 zero prompt-leak.
