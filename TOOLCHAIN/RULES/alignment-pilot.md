# Final-audio timing: choose precision, pilot, then scale

Read before alignment, subtitles, motion cues or timestamp handoff. This is a routed working method and a diagnostic helper, NOT a replacement runtime or a new approval gate.

## Correct text first
When the approved transcript exists, align THAT text to THAT final audio. Do not repeatedly ask ASR to decide what was said. An acoustic candidate can disagree with the text: report the mismatch; do not silently rewrite the approved transcript to match it. ASR is useful for discovering unknown speech, rough localization or independent checking, not as authority over the locked text.

## Representative final-audio pilot
Use a short excerpt of the exact final voice/audio with ordinary speech plus a difficult number/name/pause and a scene boundary where available. Record master hash, crop offset and exact transcript. A short voice diagnostic from a different master is not alignment proof for the final audio.

Start with Gemini timestamped transcription as a small candidate pilot when an authorized, audio-capable Gemini route is available. “Gemini Transcribe” here names a task, not a guaranteed API/model identifier. Consult the current provider documentation and capability; do not pin a copied web model name blindly. It is not mandatory to stall on Gemini if a valid local forced-aligner is available or the provider is inaccessible.

With correct text, compare the candidate against a forced-alignment route suited to the actual requirement. Existing installations/pins first; optional candidates are WhisperX alignment with supplied transcript segments, stable-ts `align` / `refine`, or Montreal Forced Aligner with compatible language/acoustic/dictionary inputs. No mass installation or automatic heavyweight dependency expansion. Check licenses, downloads, hardware and current command compatibility first. This release documents/routes these choices; it does NOT bundle or execute their models.

## Fit the result to the use
- Phrase subtitles: group readable short phrases; verify phrase onsets/ends and actual reading at normal speed. Segment-quality timestamps may suffice; do not pretend they identify each word.
- Scene cuts: verify the relevant spoken boundary with surrounding audio and the actual transition clock; segment grouping alone cannot prove it.
- Word emphasis / number reveals: verify that exact cue acoustically. Unresolved word boundaries cannot drive “measured” precision claims.
Choose the acceptable error for THIS use before scaling the pilot. No universal millisecond claim or fixed UI timing budget. Inspect beginning/middle/end and hard cases after expansion. Preserve the master, raw response, normalized derivative, tool/model settings and offset mapping.

## Zero-duration / unmatched tokens
Keep the raw result. A few zero-duration words are localized uncertainty, not automatic rejection of all well-timed segments. Nor are they measured word boundaries. Use `tools/timing_triage.py` to identify invalid/zero/overlapping rows without deleting or interpolating them. For phrase subtitles, inspect the containing positive-duration phrase on actual audio; for word cues, locally re-align/refine or request narrow listening. Never spread words proportionally and label that acoustic measurement. Preserve punctuation/number normalization maps without changing the spoken master text. An unresolved anchor remains blocked for that cue, not an excuse to erase the rest.

## Existing final boundary
`tools/align_timing.py --words ...` is the existing importer/span builder; its fallback recognizer is not a forced-aligner. Keep its gate and current runtime timing path. Do not import an unchecked candidate as “measured” just because it matches JSON. The diagnostic helper writes no runtime timing, approval or “estimated=false” flag. Final measured gating, exact master/source bindings and genuine audio review remain unchanged. Producer/owner checks and independent review are separate. Revalidate affected anchors after changing audio, text, crop offset or composition clock.

## Upstream references — read during this update; no model execution claimed
- https://ai.google.dev/gemini-api/docs/audio — timestamped audio-understanding output; no promised word-boundary accuracy.
- https://github.com/m-bain/whisperX — alignment API, language models, missing dictionary characters and overlapping-speech limits.
- https://github.com/jianfch/stable-ts — supplied-text align, align_words, refine; zero-duration handling is explicit.
- https://montreal-forced-aligner.readthedocs.io/en/latest/user_guide/workflows/alignment.html — acoustic/dictionary workflows and version-dependent commands.
These are capability references, not copied implementation, benchmarking or evidence of target-audio success.

### Importer consumer correction (AUD-01)
`align_timing.py` now writes UNVERIFIED/estimated candidates with audio, span and raw-word provenance and local diagnostics. It cannot promote imported timestamps to measured alignment. Retain raw input; use the existing separate acoustic-review and production-guard evidence route. See CLIENT_PROFILES.md for consumer boundaries.

## Observed exact local CTC execution and saved-output triage — runbook revision 1

This is the tested existing route, not a new alignment/approval path. Read this section before discovering another ASR/aligner, installing packages, rerunning inference, or asking an owner to resend the full master. Documentation revision only; executable kit release remains v22.3+handoff-fix.local.2.

### Scope and exact versions

Observed on Linux x86_64, Python 3.13.15, isolated torch==2.6.0+cpu and torchaudio==2.6.0+cpu. Bundle: WAV2VEC2_ASR_BASE_960H; official checkpoint basename wav2vec2_fairseq_base_ls960_asr_ls960.pth. Observed checkpoint SHA-256: 488fd4f16de84438ffc945334278c1b9fb9b7159a806c1080b16111a958c945d (hash of the downloaded bytes, not a claimed publisher-signed digest). Model source: https://download.pytorch.org/torchaudio/models/wav2vec2_fairseq_base_ls960_asr_ls960.pth . No NumPy is required by this worker; its optional missing-NumPy warning was nonblocking in the observed run. Current environment metadata must bind all installed distributions and actual torchaudio shared libraries. Retain the metadata; do not rebuild a guessed environment from two version strings.

Successful order in the recorded case: verify the delivered archive/master/script/timing hashes -> inspect the existing ctc_audio/ctc_worker contract -> install the two exact CPU pins in a separate venv under explicit current permission -> download the official model once and record its actual hash -> freeze environment packages and library hashes -> preserve original source and create a separately documented punctuation-only model-text derivative -> prepare and execute one 33.26-second two-chunk pilot -> inspect actual retained emissions/greedy comparison -> prepare and execute remaining bounded groups serially -> write saved-report review axes -> inspect all saved outputs locally -> package only unresolved short excerpts -> run existing renderer preflight. The original 24 kHz mono master stayed unchanged; 16 kHz WAVs were analytical derivatives with exact one-time crop-offset mapping. There were 12 real model forward calls covering 23 source chunks. These were diagnostic results, not acceptance.

Historical install command, NOT a standing install grant:
```bash
python -m venv "$CASE/venv"
"$CASE/venv/bin/python" -m pip install --index-url https://download.pytorch.org/whl/cpu 'torch==2.6.0+cpu' 'torchaudio==2.6.0+cpu'
```
If the prepared environment/checkpoint or saved results already exist, verify and reuse them. This runbook never grants download, installation, model execution, spending, synthesis or render authority. No version fallback. No admin CLI route.

### Existing front door and safe resume

Use the canonical source kit, not a hand-copied production subtree. Build creates local role exports without dependency installation:
```bash
set -euo pipefail
python -B "$KIT/run.py" build
python -B "$KIT/run.py" check
python -B "$KIT/run.py" audio audit-clock --host "$HOST" --timing "$HOST/src/data/timing.json"
```

For a NEW, explicitly scoped, bounded operation only, the existing CLI forms are:
```bash
python -B "$KIT/run.py" audio ctc-audio-prepare --request "$REQUEST"
# Read the actual returned prepared.plan.json path and consent_sha256.
# Inspect the plan and record applicable CURRENT scope before execution.
python -B "$KIT/run.py" audio ctc-audio-run --prepared-plan "$PREPARED_PLAN" --confirm-plan "$CURRENT_PLAN_SHA256"
```
The observed real inference used the same prepare_existing_audio / execute_prepared functions through the retained prepare_pilot.py and run_remaining.py scripts plus one direct pilot execute_prepared call. The two CLI parser/help forms were checked separately; do not describe help checks as another inference execution. Each operation is one attempt. Never rerun an operation with execution.started.lock / worker.started.lock; inspect saved artifacts instead. No automatic retry after failure.

Saved-output-only resume, executed successfully through this front door:
```bash
python -B "$KIT/run.py" audio ctc-status-view --report "$SAVED_CTC_REPORT" --output "$NEW_REVIEW_DIRECTORY" --listening-audio "$EXISTING_ANALYTICAL_WAV" --listening-sha256 "$ACTUAL_WAV_SHA256"
```
This writes separate review axes/tasks only. It loads no model, recalculates no CTC path, and grants no review or production eligibility. Existing output directories are immutable; select a new review-output directory rather than overwrite them. The model-emission files, acoustic clock geometry, original report and hashes must remain available. If only a source/review ZIP was restored, do not assume old runtimes, secrets, raw ASR words, original proposals or permissions survived.

### Local ambiguity triage before another listening request

Use ctc_review_axes.separate_axes and the retained same-emission greedy word runs. Keep boundary declaration, spelling comparison, repeated-word occurrence ownership and acoustic quality separate. Every original issue remains in its original report.

- A repeated word flag alone is not proof of incorrect speech or timing. A unique surrounding exact source/greedy context can locate the occurrence for diagnostic triage, without verifying its phonetic boundary.
- Source-neighbor words in a padded crop are not narration insertions. Unknown crop-edge declarations are not detected clipping.
- Split/join spellings and apostrophes can be distinguished from content changes without another listen. Closed, explicitly documented homophone cases are spelling uncertainty, not a way to establish pronunciation or exact timing. Never introduce silent aliases into locked text or production timing.
- Compare each proposed scene cut with its retained neighboring word envelopes. A cut lying between envelopes is only model-based support; CTC grid positions are not ground-truth phonetic edges. No confidence threshold, interpolation or proportional spreading can create VERIFIED.
- Retain unresolved lexical/cut questions with source time, expected text, actual observed model spelling and reason. Crop only those contexts from the unchanged master, at original speed/sample rate. For a five-file upload limit, a discontinuous compilation of ONLY those excerpts is allowed as a clearly labelled review derivative: preserve each original PCM slice, document inserted silence, compilation/master hashes and the piecewise sample mapping. Do not resend the full master or ask for a full-script review when the unresolved scope is local.
- If the reviewer cannot actually listen, keep UNVERIFIED. A targeted listening result applies only to its excerpts and questions, not to the entire video, all source transcripts, historical archive integrity or any permission.

Observed local result: 22 proposed internal scene cuts fell between retained neighboring greedy word envelopes; zero cuts were independently verified. Local triage left 24 questions in 22 short excerpts (46.120125 seconds of original PCM; 67.120125-second review compilation including 21 one-second silent separators). This is a case result, not a reusable acceptance threshold. 92 limited route-control tests passed separately; they are synthetic/offline tests, not the real-model executions.

### Continue only through existing renderer gates

```bash
python -B "$KIT/.work/AI2_Pipeline_Agent/production_guard.py" inspect "$HOST" --phase rollout --out "$NEW_PREFLIGHT_REPORT"
# Only after the existing current-scope, source, alignment, sample/media and native gates pass:
python -B "$KIT/.work/AI2_Pipeline_Agent/production_guard.py" render "$HOST" --candidate-full
```
In the observed case, rollout preflight remained BLOCKED by estimated timing, missing hash-bound verified inspection and incomplete sample/actual-media acceptance. There was no new full render. Do not promote diagnostic words, rewrite estimated flags, expand a 33-second approval, switch render policy, use raw Remotion or hide the blocker. The exact pinned rendering runtime was also absent from the recovered environment; its old metadata is not installation evidence. Current no-install scope does not permit restoring it silently.

Evidence and documentation smoke checks: QUALITY/LOCAL_CTC_RUNBOOK_1/REPORT.json. Prior full-suite failures and historical UNKNOWN records stay untouched; this runbook does not claim a new all-green full suite.

## Audio access, ingestion and timestamp scope

Establish the actual review route before asking for a full-file manual review. A model family being multimodal does not establish that this tool/session received acoustic input. Metadata, a text fallback, a screenshot of a model selector, playback launched elsewhere and ASR text are not equivalent to this reviewer hearing audio.

If a session explicitly has no supported listening path, do not repeatedly resend/chunk the same audio there. If a cross-session attachment lookup fails non-retryably, use one supported permission-bound attachment route when available; do not publish private files or guess IDs.

A clearly labeled audio-review-only MP4 with a static card can be an ingestion diagnostic under actual scope. Record whether audio was re-encoded, its timeline/offset mapping, source/derivative hashes and inspected duration. A reported successful AAC-proxy review is not direct PCM review, a real episode video review, measured word alignment, or an authenticated provider receipt. ZIP distribution and extracted-file upload are separate: verify the target UI supports the actual upload format before asking the owner to repeat it. At most one bounded diagnostic per new concrete failure; no automatic repeated packaging/model loop.

For an authorized transcription API, preserve actual structured word annotations and the raw response. A transcript plus model-written time labels, segment intervals, or a web UI toggle is not proof of word timestamps. If annotations are absent, keep the transcript and report timestamps unavailable; do not interpolate or create timed-caption precision claims. The discussed Gemini Transcribe API and local supplied-text aligners remain conditional candidates, not installed/tested adapters or permanent bans. Check current official schema, access, privacy, quota and settings only when a real request is in scope. Never read a supplied key merely because it exists.

Reuse the locked text and saved acoustic outputs. Resolve only material disagreements at their original source offsets. Do not regenerate narration, repeat a complete owner hearing, or broaden a crop review merely to repair ASR spelling or missing model identity. Keep source, listening, alignment and whole-video judgments separate.
