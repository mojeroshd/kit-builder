# E27 voice record
Narration gemini-3.8-flash-tts, voice Charon, style "Investigative, conversational" (speech_metadata only, never spoken — ASR leak check zero).

## audio fix round2 (2026-12-24, reviewer fix-first: within-part voice switches + "gain" heard as "game")
Delivery respelling added: gayn (in-VEST-ers, new ISH-ooz, Glass STEE-gall kept; captions keep correct spelling). New takes generated: P1-fix2a, P2-fix2a, P2-fix2b; further takes blocked by HTTP 429 daily TTS limit (10/day free tier, retry ~13h) — dispatch stopped, no retries.
Per-sentence pitch measured on every candidate (autocorrelation F0 sentence medians via ASR word spans; chunk-step = max sustained shift, 6-sentence rolling median vs previous 6, semitones): P1-fix2a chunk-step 1.36 st (r2 P1 takes 2.81–3.48), F0 median 113.5 Hz, centroid 1043 Hz, thirds 113.1/112.4/117.4. P2-fix2a rejected (ASR "issuers"); P2-fix2b rejected (chunk-step 4.46 st). Chosen P2-r2b, best remaining P2: chunk-step 2.30 st, F0 median 112.3 Hz, centroid 996 Hz (ΔF0 1.2 Hz, Δcentroid 47 Hz vs P1-fix2a).
Two parts: 286.59s + 308.70s, seam 1.6s silence over BLACK OCTOBER chapter card, master 596.89s sha256 14f091c5bef3b578cf10fe9acd7e10b8432d457906508ecd38f3552afce109a9 (wav), mp3 811237d9caf99fbc75733889930d0f4a5ab633933f3d2909d03b036057742543 (runtime/e27/voice/narration-master.wav + .mp3).
Part loudness -19.34 vs -18.81 LUFS; part 2 matched -0.53 dB (limiter 0.89).
ASR: Groq whisper-large-v3 on final master, 1476 words, 117/117 sentences anchored, zero prompt/style leak; gain (not game) @174.4s, investors @280.5s, new issues (not issuers) @544.0s, Glass-Steagall @547.7s verified in transcript.
Captions: build/captions.srt 117 cues rebuilt to new master (same sentence texts). Alignment: narration-alignment.json rebuilt.

## r2 (2026-12-24, 4-reviewer fix-first)
Script precision: "morale of the organizations" -> "organization"; resignation submitted Sun 26 Feb 1933, board accepted it the next day (claim-ledger C33 + claim-verification hashes updated; hook verbatim; 117 sentences). Delivery respelling: in-VEST-ers, new ISH-ooz (Glass STEE-gall kept).
3 takes/part generated and measured (autocorrelation F0 median + spectral centroid): P1 r2a 111.6Hz/1266, r2b 106.6/1274, r2c 112.9/1267; P2 r2a 108.1/1184, r2b 104.8/1151, r2c 112.6/1313. Chosen P1-r2c + P2-r2c (ΔF0 0.3 Hz, Δcentroid 46 Hz — closest pair). P2-r2a rejected on ASR "new issuers".
Two parts: 281.70s + 303.09s, seam 1.6s silence over BLACK OCTOBER chapter card, master 586.39s sha256 b71db517cad9c2edf65d6d2da5c39e1782530102296bd52f444e88d870832162 (wav), mp3 42c5f94d0c9a3cba3fad50d137b98fbc09ce54c948e658cea6eee4e668d56c24 (runtime/e27/voice/narration-master.wav + .mp3).
Part loudness -18.40 vs -19.15 LUFS; part 2 matched +0.75 dB (limiter 0.89).
ASR: Groq whisper-large-v3 on final master, 1476 words, 117/117 sentences anchored in cues, zero prompt/style leak; pronunciation spots verified in transcript (investors, new issues not issuers, Glass-Steagall, bid for large blocks, organization, submitted resignation/board accepted). Whisper dropped $3,481,732 and the .17 of 381.17; Gemini audio transcription of both segments confirms both numbers spoken correctly.
Captions: build/captions.srt 117 cues. Alignment: narration-alignment.json.

## r1 (superseded)
Two parts: 286.57s + 299.48s, master 587.65s sha256 0683e15d16b2126141fd758ee32b5d3efa0fc2090cb9887d6f4f8920b1941ac7. ASR 117/117 zero prompt-leak.
