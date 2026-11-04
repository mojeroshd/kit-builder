> **LEGACY — historical Episode 2 audio instructions.** The old four-shot count below does not describe the final sentence-shot handoff. For active Phase 1 use the repository README.md and the current narration export.

# Episode 2 — make the owner audio package

## 1. Generate the narration
1. Open [Google AI Studio](https://aistudio.google.com/) and sign in. Open its speech / text-to-speech tool. Check the available free quota and any charges before generating; free access and model availability depend on your account.
2. Choose a Gemini text-to-speech model, **single speaker**, voice **Charon**. Put `Investigative, conversational` in the separate style/direction field; do not paste it into the words to be spoken.
3. Open `NARRATION_SCRIPT.txt`, copy the entire text into the speech text box, and generate it once. The kit planned one request; if the tool cannot accept the whole script, stop and ask for a split at a chapter boundary. Do not silently change voice or words.
4. Listen through the result. Check names, amounts, skipped phrases and the ending against the script. Download the full narration as a complete, uncompressed **PCM WAV**. Name it exactly `narration_master.wav`. If the tool downloads another audio format, use a free audio editor such as Audacity to export WAV (PCM); do not alter the spoken words. Do not change the WAV after making timing files.

## 2. Make word and shot timing
Kreuger used **Groq Whisper `whisper-large-v3` word timestamps** and an owner web app. The app's name, link and source code are **not available here**, so its exact buttons and whether its free allowance covers this episode cannot be verified. Please send the app link or source, or use the same app you used for Kreuger and share its instructions. Do not reuse Kreuger's timing files or invent times. Plain Groq transcription output alone is **not** the kit's required `timing.json`.

The app needs the final WAV and the locked episode's shot data (`NARRATION_SHOTS.json`; four shots: `B1_C1`, `B2_C1`, `B3_C1`, `B4_C1`). Its output must include:
- `words.json`: UTF-8 JSON with `words` entries containing each spoken `word`, `start`, and `end` in seconds, measured from this exact WAV.
- `timing.json`: UTF-8 JSON with the WAV's SHA-256, actual duration, 30 fps, rounded frame counts, timestamp source/model, generation time, and all four shot boundaries in order, covering the whole audio without gaps. `SCHEMAS.md` in the kit shows the complete field names and a real Kreuger excerpt; that excerpt is not valid Episode 2 timing.
- If the app produces `timing_report.json` and `groq_raw.json`, keep them as well. Any listening results must be your actual checks, never automatic approvals.

## 3. Send the files
Put `narration_master.wav`, `timing.json`, and `words.json` in `EPISODE_2/OWNER_AUDIO/`. Include the optional report/raw files if available. If you cannot access that folder, attach the files here and the agent can place them there. Keep the locked script unchanged. The kit must verify and align these files before Studio handoff.
