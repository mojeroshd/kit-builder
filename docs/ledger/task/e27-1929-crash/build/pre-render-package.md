# E27 pre-render package (Stage A, no render)
- Script: docs/ledger/task/e27-1929-crash/narration.md (1606 words, 117 sentences)
- Claims: claim-ledger.csv (37) + claim-verification.json
- Audio: runtime/e27/voice/narration-master.wav (587.65s, sha256 0683e15d16b2126141fd758ee32b5d3efa0fc2090cb9887d6f4f8920b1941ac7) + narration-master.mp3; parts runtime/e27/voice/candidates/P1-main.wav 286.57s, P2-main.wav 299.48s
- ASR: Groq whisper-large-v3, 117/117 sentences, zero prompt/style leak; captions build/captions.srt; alignment narration-alignment.json
- Visuals: pool.json 84 assigned unique / pool-full.json 391 candidates; shotlist.json 85 scenes; contact sheets runtime/e27/sheets/assigned-sheet-0.jpg, assigned-sheet-1.jpg, assigned-sheet-2.jpg (labelled, all assigned scenes + EndCard)
- Assets (cropped): runtime/e27/assets/e27-001..084-*.jpg
Reviewers: check typos, wrong dates/numbers, TTS glitches, off-topic/wrong-person/wrong-geography visuals, hook honesty correction.
