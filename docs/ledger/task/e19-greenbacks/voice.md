# Episode 19 — Voice record

Episode: **e19-greenbacks** ("The Greenbacks").
Locked narration: `narration.md`, SHA-256
`4fb925cdb4135f98d690cf575b28e8921545ab3e2c42edc6fea4e65416e42e42`
(text_lock sealed 2026-12-11). 1,752 spoken words,
120 sentences, eight sections (Exhibit 84 · Question 92 ·
Rules 261 · Machine 406 · Warning 165 · Break 265 ·
Ledger 337 · Echo 142). Topic, comparison and text lock
precede this stage. TTS trap list: `narration-notes.md`.

## Audio plan and route

- One whole take only — never a splice, patch or section
  swap. Model `gemini-3.8-flash-tts`, voice **Charon**,
  style exactly "Investigative, conversational" (settled
  2026-12-09, unchanged). One request carried the whole
  delivery copy (10,317 synthesis characters, under the
  16,000 cap).
- Spec built by `build/voice/build_spec.py` from the locked
  narration (hash asserted against the text_lock digest
  before extraction; eight section bodies only, headings
  not spoken, no respellings applied). Spec
  `build/voice/spec.json` SHA-256
  `f188b495322b325a38385a374d81a3f8c3a148e50f2342f7479a05ac5ba89867`;
  delivery copy `build/voice/delivery.txt` SHA-256
  `7264fa05ceda6f30697a90fb0119df5bf4080ae544f8e15dabb38c68f738c095`.
  Hygiene lint clean: no soft hyphens, NBSP, zero-width
  characters or tabs; only non-ASCII is the em dash.
- Journal: `build/voice/tts-journal.jsonl` — exactly one
  main DISPATCH (part 1, naming model
  `gemini-3.8-flash-tts`, voice Charon, style
  "Investigative, conversational") and exactly one
  completed main take (OK). No repairs: synthesis_requests
  1, repair_requests 0.

## Result (2026-12-11)

- **Accepted take: main** — the first and only whole-take
  synthesis. Duration **635.66 s** (10 min 35.7 s),
  1,752 words → **165.4 wpm**. Master SHA-256
  `caade96210f3165b1547d9b9ac4c0048c5e1802e29d15f3b95bb51cb96fa7149`
  (`candidates/P1-main.wav` in the runtime voice layer,
  `~/workspace/studio-work/runtime/e19/voice/`; 30,519,440
  bytes, 24 kHz mono).
- **Listening / alignment check:** ASR full-take pass
  (`build/voice/run_asr.py`, report
  `build/voice/asr-report-main.json` SHA-256
  `a3ecbc9a7ce535c7986dc172a2e4f05fd922b5b920210871740af4619b8143da`):
  strict match 1,536 / 1,751 locked tokens (87.7% before
  number folding); 110 deviations, every one an established
  ASR artefact class — number folding (spelled years and
  figures heard as digits, e.g. "eighteen sixty-four" →
  "1864", the peak figure → "$447,300,203.10"), ordinal
  suffixes, insert/delete jitter pairs at chunk joins,
  token splits ("legal tender", "wage earner"), and
  "dollars" absorbed into "$… million" tokens. K26: zero
  impossible-timestamp words excluded.
- **Doubtful loci re-heard on Gemini clips**
  (`build/voice/gemini-clipcheck-main.json` SHA-256
  `1a64553743eb85c50c989dfab3d74d0699f16e58c5b07660d51f696363b7d3a8`),
  each exact against the locked text: "except duties on
  imports and interest as aforesaid" (ASR "accept"), "The
  loss sat with the man who took the note" (ASR "law"),
  "that comparison is an upper bound, not a coin ledger"
  (ASR "isn't upper-bound"), "Secretary Salmon Chase …
  Elbridge Spaulding drafted the legal tender bill, and
  President Lincoln signed it on the 25th of February,
  1862" (ASR "Spalding"), and the EndCard line "Next on
  Time and Ledger, the Volcker Shock" (ASR "Volker").
  Trap list otherwise clean in the ASR stream: "greenbacks"
  one word throughout, spelled years heard as years,
  "legal tender" two words, "customs house" with final s,
  vote counts as counts, "sinking fund" not "syncing",
  long spelled figures exact after number folding.
- **Integrity:** no truncation — the final words "the
  Volcker Shock" are heard at the end of the take. No
  ffmpeg silence over 1.2 s at −50 dB. Integrated loudness
  **−19.22 LUFS**, true peak −0.86 dBTP (sealed-master
  family ≈ −19 to −20.3; E10 level or quieter). Single
  voice, single style, whole take.
- **Alignment / word-sync:** `narration-alignment.json`
  built with the frozen tool (`narration_alignment.py
  build`) from `narration.md` + the accepted take's ASR
  stream (`build/voice/asr-words-main.json`, SHA-256
  `e5d4dad4dd5e2a63581e42f612180c467cc079f189ac7c2c47888a1910c2b7fd`):
  schema narration-alignment/1, 1,662 tokens, 1,635 atoms,
  1,623 tokens matched to the ASR stream,
  `narration_sha256`
  `4fb925cdb4135f98d690cf575b28e8921545ab3e2c42edc6fea4e65416e42e42`
  (the locked narration hash), `alignment_sha256`
  `ed42b70a0da8cda639b7540a3babec711654f09290b6ff1a0b91b0725a7f317d`,
  file SHA-256
  `1ba9ad9447eced0055646830bd88a87850578e7166153f0944e97ef17061d27a`.
  `narration_alignment.py verify` (with `--episode-state`)
  re-derives it from the sealed inputs: **PASS**.
- **Music pick (for the scene-stage mix):** seeded draw
  through `music_bed.pick_track("E19")`: **EBB - Density
  & Time** (`EBB-Density-and-Time.mp3`, SHA-256
  `107b34b0728532172f1ea42dcb57aaff12f7e99322183dd6db7c41e001cf9135`).
  Owner rule: when a track ends, the next rotation track
  goes on the timeline — the bed never runs out before
  the film ends. Mastered mix built by
  `build/build_mix_e19.py main` (REL −13.83 dB, loudnorm
  −14.5 LUFS, timeline 642.16 s incl. the 6.5 s EndCard
  hold) into the runtime samples layer; its record is
  `mix-record.json` beside the mix.
- Working layer archived under `build/voice/` (spec
  builder, ASR runner, clip checker, spec, delivery copy,
  TTS journal, ASR words + report, Gemini clip check).

Next stage: images + scenes + sample. EndCard names
THE VOLCKER SHOCK.
