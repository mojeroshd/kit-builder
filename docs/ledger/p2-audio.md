# Task ledger — p2-audio (Phase 2, section 5: audio, TTS & EndCard hygiene)

Step: Backlog — Phase 2 section 5 audio hygiene (PROJECT.md Backlog line), owner-ordered.
Reuse: `audioflow/spoken.py` convert() + `AUDIO_ALIASES.json` (TTS delivery text), `pronounceability_lint.py` (pre-dispatch door), `audioflow.spoken.compare_tokens` (prompt-leak anchor + rate tokens), `small_speaker_check.py` (balance measurement), `deliverable-spec.json` `music` group (balance target, unchanged), `music_bed.py` rotation (bed build). New code only where nothing existed: `voice_hygiene.py` (no prompt-leak, DC-tail or rate-parity tool existed; searched: "leak", "prompt", "preamble", "head trim", "DC", "wpm", "speaking rate").

Base: main `e8ccb48b0a4df4fa3e5170469a0b5e85694b2d74`; local branch `p2-audio` (not pushed — the brief forbids writing to GitHub).

## Goal

Section 5 minus the three items other workers own (validate_shotlist.py EndCard rules, render_chunks.py bake_master_audio, final_gates.py silencedetect — none of those files touched).

## Done

1. **Music bed edges** (`TOOLCHAIN/FROZEN_FORMAT_V1/tools/music_bed.py`): the final-second −60 dB rejection is replaced by a 14-frame `afade=t=in` (30 fps; range 12–16 enforced), a 0.75 s equal-power `acrossfade` (qsin/qsin) between rotation tracks (range 0.5–1.0) and a 2.75 s `afade=t=out` (range 2.5–3.0). The silent-tail guard moved to the second BEFORE the fade-out. The bed record now carries `edges`, `fade_windows` and `bed_body_rms_db` (pooled RMS outside every fade window, before the fade-out). `approved_ratio()` reads the balance target from the one home (spec `music`: REL −13.83 dB ± 1.0, unchanged); `gain_for_ratio()` sets the constant bed gain from the body level. `small_speaker_check.py` excludes the fade windows from both pooled ratio terms (`--bed-record`, else the head/tail fade lengths by default; `--exclude-head-s/--exclude-tail-s 0` disables). Measured on a synthetic 20 s mix set to the target from the body level: −13.70 dB with the record, −13.73 dB with the default exclusion, −14.64 dB if the fades were counted.
2. **TTS delivery** (`voice_dispatch.py`, `audioflow/workflow.py` synthesize(), `audioflow/spoken.py` tts_delivery()): the locked text keeps its digits/spelling (spec hash, cache identity and journal bind it); only the request text is converted by convert() with the channel `AUDIO_ALIASES.json` + project/work-dir aliases; quotation marks and pause tags pass through; an unresolved spoken form refuses before journaling. The DISPATCH row records `locked_delivery_sha256`, `delivery_sha256`, `normalization`, `spoken_readings`. `front_text.py` clean() keeps `<short pause>`/`<medium pause>`/`<long pause>` (bracket and mixed-case forms canonicalized) and still strips every other inline tag. `pronounceability_lint.py`: long-digit-string (7+ digits) is now always high; `BLOCKING_RULES` = season-year-phrase, long-digit-string, decimal-tail at high severity block in voice_dispatch (dry-run included) and synthesize(); a declared key figure stays exempt; CLI `--pre-dispatch` exits 1 on them (pre-lock CLI use still exits 0).
3. **Post-TTS hygiene** (`TOOLCHAIN/SYSTEM/scripts/python/voice_hygiene.py`): `clean` trims a leading prompt leak found by anchoring the part's first three scripted tokens in the ASR words (trim to 0.08 s before the anchor, never before the last leaked word's end, 5 ms fade-in; NO_ANCHOR trims nothing) and strips a trailing DC/clipping burst (trigger |mean| > 0.05 or a clipped run in the final 0.5 s; cut at the burst onset found in 10 ms windows, 5 ms fade-out); writes a new WAV + hash-bound record. `parity` reports Part 1 vs Part 2 speaking rate, |WPM2 − WPM1| / WPM1 ≤ 0.10 — ADVISORY per C03 (new checks advisory by default), never blocks, CLI exit 0.

## Tests

Added: music_bed_negative_tests.py edge/balance expectations (22 new); `TOOLCHAIN/tests/test_tts_delivery.py` (15) and `test_voice_hygiene.py` (13), both default acceptance (registered in front-test-boundary.json and pinned in front_acceptance.ACCEPTED); `test_pronounceability_lint.LintPreDispatch` (4, extended profile like its file). Updated: `test_audioflow.test_tts_request_verbatim` (request now carries the spoken form), `scripts/test_planted_defects` bed coverage (crossfade overlap).

## Open / not done

- Lesson capture (C34–C37) runs on its own `task/lessons-<name>` branch; proposed lesson: mp3 decoders deliver a few ms less than ffprobe's duration per track, so a crossfaded bed must be padded (`apad=whole_dur`) inside its completed fade-out to land on the film length.
- Commits are local only; push/PR/merge left to the coordinator.
