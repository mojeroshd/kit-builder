# Episode 20 — Voice record

Episode: **e20-volcker-shock** ("Volcker Shock Explained:
When Mortgage Rates Hit 18%"). Locked narration:
`narration.md`, SHA-256
`4484db4c235ec98c7d34eedd41a79234e892fc048fc8a8e62fe244feca8f9365`
(text_lock sealed 2026-12-12). 1,696 spoken words,
113 sentences, eight sections (Exhibit 146 · Question 96 ·
Rules 286 · Machine 209 · Warning 336 · Break 312 ·
Ledger 198 · Echo 113).

## Audio plan and route — 2-part narration

- **Two parts, per owner verdict 2026-12-12** (single-take
  second half sounded robotic; the 2-part test sounded
  natural). Split inside Warning at the breath/turn before
  "Farmers paid on a slower fuse." (cue 55 of 113):
  part 1 = cues 1–54, 875 words, 5,409 chars; part 2 =
  cues 55–113, 821 words, 5,069 chars. Seamless join:
  20 ms fades + 0.4 s sentence gap, no word splice.
- Model `gemini-3.8-flash-tts`, voice **Charon**, style
  exactly "Investigative, conversational" (settled
  2026-12-09, unchanged), both parts.
- Honest record: the main-branch 2-part rule update
  (agent 28893318) had **not landed on main** as of
  2026-12-12 (`origin/main` held only the E19 catalogue
  commit beyond this branch's base). The adaptation was
  therefore made on this episode branch in the same
  commit set: `voice_dispatch.py` allows 1–2 planned
  parts and one main dispatch per part (3-part plan and
  second main for the same part refused; tests updated,
  8/8 green), the `single_take` line validator accepts
  completed mains for parts [1] or [1,2] with exactly
  one main DISPATCH per part, and `docs/RULES.md` K06 +
  `docs/PRODUCTION-LINE.md` station 4 carry the owner
  verdict wording (item name `single_take` kept for
  sealed records).
- Spec built by `build/voice/build_spec.py` from the
  locked narration (eight section bodies only, headings
  not spoken, no respellings). Spec `build/voice/spec.json`
  SHA-256
  `0091743a8b5d1b58b8c9fdbd647d6c2c82684e6ce1222d88dfbf3fd179649305`;
  delivery copy `build/voice/delivery.txt` SHA-256
  `7fdc19496d15424ace96422009307ef4d42b7bc2afed1dde5d845eada7ebf562`.
- Journal: `build/voice/tts-journal.jsonl` — exactly one
  main DISPATCH + one completed main (OK) per part,
  naming model `gemini-3.8-flash-tts`, voice Charon,
  style "Investigative, conversational". No repairs:
  synthesis_requests 2, repair_requests 0.

## Result (2026-12-12)

- Part 1 main: 302.96 s, SHA-256
  `17e994da19226a957e1d04a29b39f07aa20169803dd699aedab4b5e730c24f27`.
- Part 2 main: 296.61 s, SHA-256
  `4747d1b295db1260a0817791a7108f82dc0c9e7f122e135ba35b432edac47a07`.
- Joined master `narration-master.wav` (runtime voice
  dir): **599.97 s**, SHA-256
  `772a087cc9afcef6443bacdc0065c656187dd3a14f7c4cddd5d69096d95e28ee`.
- ASR (Groq whisper-large-v3, 3 chunks): 1,524 heard
  words, 0 impossible-timestamp exclusions. Deviations
  are ASR formatting only (digits for spelled-out
  numbers, hyphenation) plus minor ASR word-order
  artifacts; no mispronounced figure or name found.
  Report: `build/voice/asr-report-main.json`.
- Sealed alignment `narration-alignment.json`
  (schema `narration-alignment/1`): 1,586 narration
  tokens, 1,514 matched to the ASR stream; unmatched
  tokens are headings/status text and ASR-format
  number tokens, recorded not dropped.
