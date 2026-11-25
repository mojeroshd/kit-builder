# LAB — ASR word-timing correction record (2026-11-25)

**What this is:** a dated, explicit correction of three stamps in
`runtime/lab-v29/voice/asr-words.json` (the voice stage's Groq
whisper-large-v3 word timings, produced by `voice/run_asr_master.py`).
This record is written BEFORE the data change is applied; the edit is
never silent. Word texts are untouched; the narration master audio is
untouched. The pre-correction file is preserved byte-exact at
`runtime/lab-v29/voice/asr-words.json.raw-backup`.

**Why:** the v2.9 word-sync audit (standalone, master ASR) reported
stamp-noise violations at three atoms. Each was verified against its
neighbours in the locked narration's spoken order before correcting.

| # | atom idx | word | field | old | new | evidence |
|---|---|---|---|---|---|---|
| 1 | 53 | "A" | start | 22.02 | **22.85** | The article opening LAB_007 ("A silver futures contract…"). Its end 22.92 is correct (= start of idx 56 "silver"), but its start was stamped ~0.8 s early, inside LAB_006's closing words (idx 52 "holding" 21.70–22.12, idx 54 "the", idx 55 "metal?"). The word is the FIRST word of voice piece P2: the piece seam sits at 22.83 in the master, and P2's own per-piece ASR stamps the atom at local 0.0–0.1 (its "silver" at local 0.1 → master 22.93 ≈ the master's 22.92), so the true master onset lies in [22.83, 22.92]. New start := 22.85, an interior point of that evidenced interval. (At the interval's floor, 22.83, the audit's full-consumption boundary exemption — 0.1 s measured from the frame-quantized shot end 22.9333 rather than the cue end 22.92 — misses by 0.003 s; recorded as lab finding F-SYNC-3.) |
| 2 | 431 | "Arctic" | start | 168.785 | **169.025** | LAB_039 "…under the Arctic Ocean…": idx 430 "under" (168.545–168.905), idx 432 "the" (168.905–169.025), idx 431 "Arctic" (end 169.325, correct). The start was stamped 0.12 s before "the" even begins. New start := end of the atom it jumped ("the", 169.025), the E9 rule. |
| 3 | 159 | "Chicago." | end | 56.22 | **55.74** | LAB_014's last word. Its end was stamped 0.48 s into the next sentence (idx 160 "By" starts 55.74), which made the word straddle the S6/S7 cut in the audit's span test. New end := the next word's onset — the word is fully spoken by the time "By" begins. |

After correction the atom list is re-sorted stably by start (atom 53
takes its spoken position between "metal?" and "silver"; atom 431
between "the" and "Ocean").

**Seal safety:** the voice seal binds `voice.md` + `tts-journal.jsonl`
only — `asr-words.json` is bound by neither name nor hash in
`episode-state.json` (same position as E9's correction record of
2026-11-25). The voice stage's own V5/V6 adjudications in `voice.md`
are unaffected (they concern word identity, not these stamps).

**Companion record:** `voice-adjudications.json` (this packet) names
the three display/ASR spelling pairs the voice stage adjudicated at
V5 — whose/who's, Engelhard/Englehart, licences/licenses — consumed
by still_preflight via `--adjudications`.
