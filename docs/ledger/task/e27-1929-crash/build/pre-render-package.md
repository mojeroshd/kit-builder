# E27 pre-render package (Stage A, no render)
- Script: docs/ledger/task/e27-1929-crash/narration.md (117 sentences; r2 fixes: organization singular, resignation submitted 26 Feb / board accepted 27th)
- Claims: claim-ledger.csv (37) + claim-verification.json
- Audio: runtime/e27/voice/narration-master.mp3 (586.39s, sha256 42c5f94d0c9a3cba3fad50d137b98fbc09ce54c948e658cea6eee4e668d56c24) + narration-master.wav (sha256 b71db517cad9c2edf65d6d2da5c39e1782530102296bd52f444e88d870832162); Charon r2c+r2c pitch-matched, seam ~283.3s
- ASR: 117/117 sentences, zero prompt/style leak; captions build/captions.srt; alignment narration-alignment.json (master 586.39s)
- Visuals: pool-full.json 426 candidates (84 assigned unique, licence bound to original LOC/Commons page, each viewed); shotlist.json 85 scenes retimed to narration-alignment.json cue spans (EndCard 586.39-591.39s); image fixes part1 shots 01-44 (n101-n119) + part2 shots 45-84 (n120-n136 + pool reassignments, borders cropped)
- Contact sheets: runtime/e27/sheets/assigned-sheet-0.jpg, assigned-sheet-1.jpg, assigned-sheet-2.jpg (labelled, 84 assigned in order + EndCard, rebuilt 2026-12-24)
- Assets (cropped): runtime/e27/assets/e27-001..084-*.jpg
Reviewers: check typos, wrong dates/numbers, TTS glitches, off-topic/wrong-person/wrong-geography visuals, hook honesty correction.
- Fix round2 (2026-12-24): audio P1-fix2a+P2-r2b master 596.89s mp3 sha256 811237d9, ASR 117/117 zero leak, gain/investors/new issues/Glass-Steagall verified; TTS 429 daily limit after 3 new takes. Images 26/84 changed, dHash min Hamming 10 all pairs, pool 444, charts 44/47 clean diagrams. Shotlist retimed EndCard 596.89-601.89s.
