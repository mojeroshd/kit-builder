# E18 full-film cold review triage (2026-12-11)

Film: final.mp4 sha256
1115b0af866d420deea5fc452fe6caabac3d00d829189b20cb980c2ee0db2f0f,
621.48 s, render run 48704744687 (success; determinism 93/93,
check_render PASS, final_gates PASS, LUFS -14.68, TP -1.36,
flash ADVISORY-FAIL non-blocking per owner ruling 2026-11-30).
Review copy: one 480p encode, 17,374,247 bytes, same copy for
every reviewer.

## Route run: Gemini API (gemini_qc.py)

Budget: 4 of 5 episode requests spent (video, audio, text,
audio re-run). Verdict FAIL on the audio transcript diff only.

- Video pass (gemini-3.8-flash): well-composed, visually
  clear. One minor finding: Federal Hall engraving allegedly
  repeated at 07:32 and 08:27.
  REJECTED with evidence: shotlist binds photo-federal-hall.jpg
  exactly once (shot at 506.874 s = 08:27); the 07:32 shot
  (451.607 s) is photo-treasury-1790.jpg, a different building
  engraving. No image repeats in the episode.
- Text pass (gemini-3.5-flash-lite): all claims fully
  supported by the provided sources. No findings.
- Audio pass: first run diffed against narration.md including
  its unspoken header/section labels (30 findings, mostly
  metadata). Re-run against the spoken text only (1,732 words):
  16 findings, all ASR normalization — "twenty-second" heard
  as "22nd", "twenty-ninth" as "29th", "hundred and
  ninety-five million" as "195,000,000", spoken "dollars"
  where the script writes "$", "waggon" as "wagon", dropped
  unstressed words in the model transcript. No misread figure,
  date or name: every script number is present in the heard
  set with the same value. REJECTED as transcript artifacts;
  the sealed narration alignment (word_sync PASS in preflight)
  is the binding evidence.

Accepted defects: none. Fixes required: none.

## Route run: Qwen web (Qwen3.7-Plus, 2026-12-11)

Same 480p copy (17,374,247 bytes) uploaded via chat.qwen.ai.
Verdict: NO factual errors, NO audio defects, no text
overlap/framing issues. Notes only, both ACCEPTED as
advisories, zero blocking: counting animations' intermediate
numbers flash fast (design choice); 07:12 background document
is illegible texture (atmosphere backing, acceptable).

## Advisory findings carried (not cold-review defects)

- face_overlap FAIL 204 findings, zoom_framing FAIL 30
  findings — advisory under the lean contract, recorded in
  the bound preflight record.
- flash ADVISORY-FAIL (4 non-exempt flashes within 0.300 s,
  edges 75.267–75.567 s in run 48684498104) — report-only
  per owner ruling 2026-11-30; no flash content work.
- Advisory shadow checks small_speaker_check and
  unexpected_text_scan NOT_RUN at the join (inputs not
  supplied by the workflow) — non-blocking, recorded.
- D16 advisories A-1..A-12 accepted non-blocking at Gate 4.
