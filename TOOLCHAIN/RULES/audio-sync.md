## V30.2 owner-audio precedence
For new channel work, use OWNER_AUDIO.md (canonical RULES/owner-audio.md): Gemini TTS (gemini-3.8-flash-tts, Charon, Investigative, conversational) plus groq_whisper selected before synthesis by default; owner-supplied WAV and words are an explicit alternative, never an automatic fallback; tolerant-anchor@1 and hash-bound owner listening reviewed-estimate@1. Legacy paths below remain compatibility only. External AI provider APIs are allowed for audio only: Gemini TTS and Groq or OpenAI Whisper ASR, on the free tier only, with each run subject to the existing consent, request-cap and journal gates. Send only the minimum needed data: narration text for TTS and ASR derivative audio for ASR. All other external compute or storage is forbidden: no cloud rendering, no external hosting, and no storing project files or handoffs outside the sandbox and GitHub.

# AUDIO_SYNC — narrator ↔ Remotion timing contract

Operator renders inside the current Notion environment. AI2 delivers episode source. Audio is outside the Markdown gate.

## Timestamps

**Final timing requires measured evidence OR explicit reviewed-estimate@1 validation.** Owner-audio timing remains estimated/perceptually reviewed; 138 wpm estimates alone are draft preview only.

## Current operator order
The new-project acquisition route is AUDIO_WORKFLOW.md through run.py audio; never call legacy tts.py/stitch merely because this schema exists. Reuse the exact frozen master and actual scoped source review. No new synthesis to repair ASR punctuation or captions.
1. Before audio: workflow start discovers known selected-host/model/runtime prerequisites. Installation/import/model/browser/Node local-audio-fetch are separate capabilities; missing evidence is not a failed version.
2. After actual audio: keep its original hash and decoded clock. Choose precision for the actual use; lexical placement may be labelled estimated/UNVERIFIED but never measured by assertion.
3. Run `python run.py audio audit-clock --host HOST --timing TIMING`. Inspect every changed window and interval conflict before the fail-closed installer. Replan motion/reveals/holds explicitly; do not scale an approved schedule or master.
4. Formal final timing uses the existing measured timing/guard route. A separately authorized experimental copy may use approximate timing and real audio with explicit limitations; it never overwrites final timing, unlocks final props or transfers production approval.
5. src/data/timing.json remains the one formal runtime import and gate target. Diagnostic/test timings must have distinct names/locations and truthful status. Audio/timing/source changes retain their own scopes and review obligations.

## timing.json schema (final)

```json
{
  "schema_version": "1.0",
  "run_key": "RUN-YYYYMMDD-slug-e1",
  "pipeline_version": "Pipeline v4.2",
  "fps": 30,
  "estimated": false,
  "stitch_gap_ms": 120,
  "audio": {
    "mode": "master",
    "file": "audio/narration.wav",
    "duration_seconds": 552.0
  },
  "spans": [
    {
      "shot_id": "1.1",
      "narration": "Exact verbatim span text from storyboard.",
      "start_seconds": 0.0,
      "end_seconds": 4.2
    }
  ],
  "notes": "Aligner source and token coverage. Gaps are checked against stitch_gap_ms."
}
```

Rules: verbatim narration; finite, non-negative, ordered timestamps; full coverage; no overlaps; `duration_seconds` > 0; `run_key` matches headers; fps matches meta (30 default). Final gates block gaps larger than `stitch_gap_ms` + 10 ms. A non-final timing check warns on a larger gap.

## How Remotion uses timing

1. Preview `resolveTiming()` may use `timing.estimated.json`; final props set `final: true`, which throws unless `src/data/timing.json` is measured.
2. `durationInFrames` from `audio.duration_seconds`.
3. **One Sequence per contiguous composition window** (HOLD/group merged). BUILD continues the same window. Non-adjacent HOLD/BUILD re-entry is rejected by the gate.
4. Formal final `<Audio>` follows measured final timing. Explicit experimental audio lives in a separate labelled composition; no final-guard bypass.
5. Motion: `useCurrentFrame()` relative to the window.
6. **v4.2 transitions:** neighbouring windows overlap by half a transition on each side, centred on the narration
   boundary, so the cut still lands on the word; the visible window starts `lead` frames early and its
   `buildFrames` are shifted by the same lead. Timing files and spans are unchanged.
7. **No sound effects (docs/RULES.md [S27]):** sound is narration plus music only — no SFX of any kind, and the
   horn motif is banned forever. The music bed covers the whole film: when a track ends, the next rotation track
   is placed on the timeline (owner rule, 2026-12-10). No `public/sfx/` hits mount at window boundaries or
   anywhere else; a mix carrying sound effects is a defect, not a variant.

HOLD = extend the active window. BUILD = continue it and morph one locked element. Non-adjacent re-entry is unsupported.

## Estimated timing (AI2)

`python check.py export-storyboard 02_STORYBOARD.md --out 04_REMOTION_EPISODE/src/data`
Uses LIMITS `speech_words_per_minute` (138).

## Timestamp AI brief

```text
Align attached narrator audio to these spans.
Return ONLY timing.json schema_version 1.0 fps 30.
spans[]: shot_id, narration (verbatim), start_seconds, end_seconds.
Full coverage; ordered; non-overlapping.
audio.mode=master; audio.file=audio/narration.wav;
audio.duration_seconds = measured length (>0).
estimated=false. Copy run_key from spans.json.
```

Attach: master audio + spans.json.


**Required focus contract (v13.19):** Before visual planning, construction or review, read `SKILLS/explanatory-motion/single-focus-contract.md`. One primary semantic event at a time; finish, settle and allow its read before the next. Related parts may co-animate; unrelated/ambient motion is still. This supersedes conflicting legacy multi-cue defaults, not identity, timing locks or gates.

Check actual narration anchors, stable native text and rendered clearance. A declared non-overlap schedule alone does not prove actual focus. Do not introduce early numerical extents, extra clocks, unapproved audio edits or open-ended optional polish.

{{shared:shot-typography-routing}}


## Alignment method precedence
Before the timestamp operator order above, read `ALIGNMENT_PILOT.md`. Use the exact final-audio pilot, correct supplied-text alignment and use-dependent precision. The legacy timestamp AI brief describes output shape only; it does not authorize a model to assert measured timestamps without actual audio validation. `tools/timing_triage.py` is diagnostic, never a replacement for align_timing.py or final timing gates.
