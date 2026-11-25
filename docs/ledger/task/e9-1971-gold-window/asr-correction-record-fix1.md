# ASR correction record — fix batch 1 (post-full-render), 2026-11-25

Second correction to `runtime/e9/voice/asr-words.json` (the voice
stage's Groq whisper-large-v3 word atoms). The first correction
(four atoms, E9_07/41/42/45) is recorded in
`asr-correction-record.md`. This record covers SIX further atoms of
the same proven defect class, all in the episode's closing passage
(cues E9_105–E9_108, 552–566 s). They did not corrupt the sealed
render — the passage rode the EndCard, which derives no text or
timings from ASR — but the post-cold-review tail restructure (see
`full-fix1-report.md`) puts the passage on a words-mode
KineticStatement, whose text and reveal times ARE derived from
these atoms, so the corruption has to be corrected at the source
first, exactly as in the first correction.

## The defect class (proven at the first correction)

Whisper stamps some words with a correct END but a start up to
~1.3 s too early (the atom's span swallows the preceding word(s)
and/or the pause). Sorting atoms by start then mis-orders the
spoken sequence. Evidence standard, per atom: the atom's END
equals the next atom's start in a clean chain, and/or an
independent fresh ASR of the sealed master (repo tool
`runtime/e9/voice/clip_asr.py`, whisper-large-v3, clip 550.0 +
16.0 s of `narration_master.wav`, run 2026-11-25 for this record)
places the word at the corrected position.

## The six atoms

| # | atom (file order) | old start–end | new start | evidence |
|---|---|---|---|---|
| 1 | "No" (idx 1399, before "problem.") | 550.541–552.161 | **552.08** | junk merged span covering the previous sentence's tail + the pause; fresh ASR onset measured 552.06, end 552.161 = "transcript" start in both streams. Measured-onset correction (the jumped-atom rule has no clean referent: the atom sits before "problem." in file order but is spoken ~1.04 s after "problem." ends). Recorded as 552.08, inside the fresh stamp's own granularity: the word-sync pairing window of the one shot consuming this atom (E9_51) opens at shot start − 0.1 s = 552.067, and 552.06 would fall 7 ms outside it |
| 2 | "And" (after "him") | 553.141–554.121 | **553.601** | end 554.121 = "this" start in both streams; corrected start := end of "it" (553.601), the last atom it jumped ("saying", "it") |
| 3 | "What" (after "believe") | 555.461–556.901 | **555.961** | end 556.901 = "is" start (fresh ASR 556.92); corrected start := end of "did" (555.961), the last atom it jumped ("he", "did") |
| 4 | "And" (after "record is") | 558.181–559.541 | **558.661** | end 559.541 = "the" (of "the word") start in both streams; corrected start := end of "speech" (558.661), the last atom it jumped ("the", "speech") |
| 5 | "The" (before "suspension") | 559.901–561.581 | **560.86** | end 561.581 = "suspension" start in both streams. The jumped-atom rule gives 560.381 (end of "speech") — a zero pause before a new sentence, the same implausibility as atom 1; the fresh ASR (clip 558.5 + 8.0 s, run for this record) measures the onset at 560.86, inside the pause the junk span absorbed. Measured onset recorded |
| 6 | "The" (before "window") | 562.621–564.361 | **564.28** | end 564.361 = "window" start in both streams. The jumped-atom rule gives 563.021 (end of "temporary") — again a zero pause before the closing sentence; the fresh ASR measures the onset at 564.28. Measured onset recorded (also keeps the atom inside the word-sync pairing window of E9_52, which opens at 564.267) |

Each corrected atom is also REPOSITIONED in the array to its
start-sorted position (word_sync_audit pairs tokens in file order
and never sorts — the first correction's second layer). No other
atom is touched: the atom multiset is otherwise identical (1,442
atoms), and after the correction the whole array has zero
start-order inversions, re-verified by script.

The file is not bound by the voice seal (the seal binds voice.md
and the TTS journal only — established at the first correction).
This correction is a disclosed post-scene_sample-seal input change;
its downstream effect is confined to the rebuilt closing statement
shots E9_51/E9_52 (the only shots deriving from cues E9_105–E9_108).
