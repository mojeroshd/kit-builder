# E27 voice repair log
Synthesis: 2 planned main takes (Part 1 + Part 2, Charon, gemini-3.8-flash-tts).
Repair takes: 18 completed whole-part regenerations recorded in build/tts-journal.jsonl (20 OK rows total minus 2 main), across three defect rounds detailed in build/voice-record.md:
- r2 round (4-reviewer fix-first): script precision + delivery respelling; 3 takes/part measured for F0/centroid, P2-r2a rejected on ASR "new issuers".
- audio fix round2 (within-part voice switches, "gain" heard as "game"): P1-fix2a + P2-r2b chosen; further takes blocked by HTTP 429 daily TTS limit, dispatch stopped.
- audio fix round3 (owner-supplied new token): P1-fix3b + P2-fix3g chosen (closest clean pair); rejected P2-fix3b/P2-fix3d (ASR "issuers"), P1-fix3c ("through" misread); P2-fix3e HTTP 503.
Final master 591.12s sha256 31bc7168cf9476c5cf3946dc19e58590eb16b93ea0a0806cd9a828c92b851278; ASR 117/117 cues, zero prompt/style leak.
