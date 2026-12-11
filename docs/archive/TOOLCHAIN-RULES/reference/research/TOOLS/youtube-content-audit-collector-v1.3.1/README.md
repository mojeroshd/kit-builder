# youtube-content-audit-collector 1.3.1

A local, read-only TypeScript CLI that collects public YouTube source material with
[`youtubei.js`](https://www.npmjs.com/package/youtubei.js). It preserves evidence for later analysis; it does **not**
generate sentiment, topics, summaries, recommendations, or strategic conclusions.

This C11.4 local maintenance patch pins `youtubei.js` **18.2.0**, npm registry gitHead
`78375cbf808544d91b0d5df99529a20f4a5a18eb`. Package/lock, runtime provenance constants and installed dependency agree; pinned build/offline tests passed. Original collector package identity 1.3.1 remains; this is not a claimed upstream release. No live caption/bot/403 resolution or audience benchmark was established. See the current delivery QA ledger for fresh evidence and limits; historical release/rollback bundles are not included.

`bundle --comment-selection stratified` is opt-in; likes remains default. Replay context is bounded (50 cues / 2000 characters) with explicit truncation. This is retrieval context, not private retention or causal evidence. Both changes preserve the native transcript gate.

## Safety model

- Anonymous public collection is the default.
- The CLI exposes no comment, reply, reaction, subscription, playlist, upload, watch-history, or account mutation.
- Secrets are accepted only through environment variables, never CLI arguments.
- `.env` is ignored. Logs and sanitized raw responses redact known secret fields and signed media URLs.
- Cookie authentication carries account and privacy risk. Leave it disabled unless anonymous public access fails,
  use a low-value account if you accept that risk, and never share the cookie.
- The collector never downloads the full video. It does download thumbnails (and storyboards, opt-in) with a size cap, and can spawn a local `yt-dlp` binary as a transcript fallback (disable with `--no-yt-dlp`).

## Windows setup: PowerShell

1. Install the current Node.js LTS release from <https://nodejs.org/>.
2. Open PowerShell.
3. Extract the ZIP with File Explorer, then change into the project directory:

```powershell
cd "$HOME\Downloads\youtube-content-audit-collector-v1.3.1"
```

4. Install the exact dependencies from `package-lock.json`:

```powershell
npm ci
```

5. Build:

```powershell
npm run build
```

6. Run the environment check:

```powershell
node .\dist\cli.js doctor --output .\youtube_audit_source_pack
```

7. Create `videos.txt` (one video ID or URL per line; the IDs below are only an example):

```powershell
@'
gxaEcwIZv9I
vdJXX_NQNEk
dgyMYYlL7M4
7p7apIpQm9U
1Ka-s-ssApc
i4dnLrZ-IPw
uw3OzIl_5XU
lPxGDB0GUmM
Q-0gmK2mR8E
3XPH5pJPSjA
i7l6GdmwZGk
v2BX-uIznsI
'@ | Set-Content -Encoding utf8 .\videos.txt
```

8. Collect:

```powershell
node .\dist\cli.js collect --input .\videos.txt --output .\youtube_audit_source_pack
```

To make local SRT, VTT, or JSON3 files the deterministic final transcript
fallback:

```powershell
node .\dist\cli.js collect --input .\videos.txt --output .\youtube_audit_source_pack --transcript-dir .\transcripts
```

To import local transcripts into an existing source pack without recollecting
comments or metadata:

```powershell
node .\dist\cli.js import-transcripts .\youtube_audit_source_pack --transcript-dir .\transcripts
```

9. If interrupted, read `run_id` from `youtube_audit_source_pack\manifest.json`, then resume:

```powershell
node .\dist\cli.js resume YOUR_RUN_ID --output .\youtube_audit_source_pack --transcript-dir .\transcripts
```

10. Validate:

```powershell
node .\dist\cli.js validate .\youtube_audit_source_pack
```

11. Regenerate the deterministic summary:

```powershell
node .\dist\cli.js report .\youtube_audit_source_pack
```

12. Create the final ZIP:

```powershell
Compress-Archive -Path .\youtube_audit_source_pack\* -DestinationPath .\youtube_audit_source_pack.zip -Force
```

## Windows setup: Command Prompt

Run each command separately:

```bat
cd /d "%USERPROFILE%\Downloads\youtube-content-audit-collector"
```

```bat
npm ci
```

```bat
npm run build
```

```bat
node dist\cli.js doctor --output youtube_audit_source_pack
```

```bat
node dist\cli.js collect --input videos.txt --output youtube_audit_source_pack
```

```bat
node dist\cli.js import-transcripts youtube_audit_source_pack --transcript-dir transcripts
```

```bat
node dist\cli.js resume YOUR_RUN_ID --output youtube_audit_source_pack --transcript-dir transcripts
```

```bat
node dist\cli.js validate youtube_audit_source_pack
```

```bat
node dist\cli.js report youtube_audit_source_pack
```

```bat
powershell -NoProfile -Command "Compress-Archive -Path '.\youtube_audit_source_pack\*' -DestinationPath '.\youtube_audit_source_pack.zip' -Force"
```

To edit `videos.txt` from Command Prompt:

```bat
notepad videos.txt
```

## Commands

```text
yt-audit doctor [--output PATH]
yt-audit collect [VIDEO_ID_OR_URL...] --input videos.txt --output PATH [options]
yt-audit resume RUN_ID [--output PATH]
yt-audit import-transcripts OUTPUT --transcript-dir PATH
yt-audit waive-transcripts --run RUN_ID -o PATH --videos IDS|all-missing --operator NAME --reason "..." [--yes]
yt-audit validate PATH
yt-audit report PATH
yt-audit bundle VIDEO_ID --output PATH
yt-audit heatmap-peaks VIDEO_ID --output PATH [--threshold 0.75]
yt-audit comment-insights VIDEO_ID --output PATH [--top 20]
```

`bundle` writes one prompt-ready text file under `PATH/analysis/` containing
selected metadata, the transcript, top comments ordered by public likes, replay
heatmap peaks, and explicit data caveats. `heatmap-peaks` merges adjacent
above-threshold markers into useful time ranges. `comment-insights` is
deliberately rule-based: it retrieves high-like comments, top-level questions,
and explicit YouTube links without pretending to perform sentiment analysis.

After `npm link`, `yt-audit` is available directly:

```powershell
npm link
yt-audit doctor
```

Important collection options:

```text
--transcript-language en   (preferred language; matches code or language name, e.g. en, English, Deutsch)
--transcript-fallback any|none
--transcript-dir DIRECTORY
--comments all|none
--top-comment-pages NUMBER
--newest-comment-pages NUMBER
--max-comments NUMBER
--include-replies / --no-include-replies
--max-reply-pages NUMBER
--related-limit NUMBER
--delay-ms NUMBER
--resume / --no-resume
--refresh
--download-thumbnails / --no-download-thumbnails
--download-storyboards
--no-related
--include-public-author-metadata
--no-yt-dlp
--verbose
```

Video IDs that start with `-` must be passed through `--input` (a file), not as positional arguments.

Defaults collect both TOP_COMMENTS and NEWEST_FIRST, all exposed continuations, all reply continuations, the
highest-resolution thumbnail, and up to 20 related/watch-next items. Requests are sequential with a 1,250 ms
continuation delay and bounded exponential retry. Safety limits are optional.

Transcript acquisition is ordered: `VideoInfo.getTranscript()`, direct
in-memory timedtext download, optional local `yt-dlp`, then local SRT/VTT/JSON3
import. Signed timedtext URLs are never persisted. No unofficial YouTube
transcript method is permanently reliable, so local import remains the final
deterministic safety net.

## Transcript Gate, exit codes, and waivers

Every collect/import writes `transcript_gate.json` with `gate: BLOCKED | COMPLETE | WAIVED`. Per-video status is one of
`available`, `imported`, `needs_review` (cues exist but completeness is unproven or looks partial), `bot_wall`,
`no_captions`, `captions_disabled`, `private_or_removed`, `rate_limited`, `error`. `report`, `bundle`,
`heatmap-peaks` and `comment-insights` recompute the gate and refuse while it is `BLOCKED`.

Exit codes: `0` ok; `2` integrity/validation failure (takes precedence); `3` transcript gate blocked.

`import-transcripts` matches `<video_id>[.<lang>].(srt|vtt|json3)` files case-sensitively. The language is taken from the
filename tag; without a tag the track is stored as `und` (never assumed English) and a warning is recorded. The import is
all-or-nothing: nothing is written if any file fails to parse.

`waive-transcripts` is a human decision: it asks for typing `WAIVE` on a TTY (use `--yes` only in a deliberate
non-interactive context). The waiver is stored in `waivers/` and the gate honours it only when a matching record exists
there, so editing `transcript_gate.json` by hand does not bypass the gate.

## Input

Accepted inputs:

- bare 11-character video IDs;
- `youtube.com/watch?v=...`;
- `youtu.be/...`;
- `/shorts/...`, `/embed/...`, and `/live/...` YouTube URLs.

Malformed lines and duplicate canonical IDs are errors; they are never silently skipped.

## Output and provenance

The package contains per-video normalized JSON/JSONL/CSV/text artifacts, sanitized raw response data, page/thread
checkpoints, a run manifest, a validation report, a deterministic summary, and combined files. Normalized artifacts
carry schema version `1.0`, extractor version, `youtubei.js` version, Node version, run ID, UTC extraction timestamp,
video ID, and method/sort provenance where relevant.

`validate` reports `integrity_valid` separately from `collection_status`.
Structural validity does not imply that transcripts or comments were
completely available.

Default comment artifacts exclude commenter display name, channel ID/profile URL, and avatar URL. Use
`--include-public-author-metadata` only when the research purpose justifies collecting those public identifiers.

## Public-data limitations

- YouTube's internal InnerTube API is undocumented by YouTube and can change without notice. YouTube.js parser/API
  changes can temporarily break fields or continuations.
- “No continuation remained” means only that the retrieved public continuation chain ended. It does not prove that
  YouTube exposed every existing comment. Interpret the result as “all comments exposed through the retrieved public
  continuation chains.”
- TOP_COMMENTS and NEWEST_FIRST are separate, non-exhaustive surfaces. Raw observations remain separate; the union is
  deduplicated only by `comment_id`.
- A displayed reply count can differ from retrievable replies. The thread manifest records both.
- Relative publication text such as “2 months ago” is preserved exactly. The collector does not invent an ISO date.
- Transcript availability, language labels, ASR indicators, chapters, cards, annotations, end screens, heatmaps,
  storyboards, and related items vary by video and session. Missing fields are `null` or explicitly unavailable.
- No transcript or comment translation is performed.
- Related/watch-next items are environment- and session-dependent and are not a search dataset.
- **This is YouTube’s publicly exposed replay/heatmap signal. It is not private audience-retention data.**
- Private, deleted, age-gated, region-restricted, members-only, or otherwise blocked videos may be unavailable without
  authentication and may remain unavailable even with it.
- Resume reuses completed per-video checkpoints without duplication. If interrupted inside a continuation chain, the
  current video may replay already seen public pages before deterministic finalization. Partial checkpoints are
  recollected; only fully complete requested components are reused.

## Optional environment variables

Copy `.env.example` to `.env`, then set values locally only if anonymous access fails:

```powershell
Copy-Item .env.example .env
notepad .env
```

Supported names:

```text
YOUTUBE_COOKIE
YOUTUBE_PO_TOKEN
YOUTUBE_VISITOR_DATA
YT_AUDIT_TIMEZONE
YT_AUDIT_GENERATE_SESSION_LOCALLY
YT_DLP_PATH
YT_DLP_COOKIE_FILE
YT_AUDIT_CACHE_DIR
YT_AUDIT_SMOKE_VIDEO_ID
```

The session cache lives in the OS cache directory (`YT_AUDIT_CACHE_DIR`, else `%LOCALAPPDATA%` / `$XDG_CACHE_HOME`), never inside the output pack, so zipping a pack cannot leak it.
When sharing a pack, zip only the output folder and exclude `.env`, `node_modules` and any hidden directories.

Never put secrets in command arguments, source files, issues, chat, screenshots, or output packages. `doctor` reports
only whether optional values exist.

## Development and QA

```powershell
npm run qa   # prettier + eslint + tsc + tests
npm run build # refreshes dist/
```

The live smoke test is disabled by default:

```powershell
$env:RUN_LIVE_SMOKE = "1"
npm run test:smoke
```

It performs public read-only retrieval only. Offline tests use fixtures/mocks and do not require YouTube.

## License

Project code is provided under the MIT License. Third-party attribution is in `THIRD_PARTY_NOTICES.md`. Dependency
licenses remain their authors' property.

## Scoped official Data API snapshot compatibility patch

`normalizeDataApiMetadata` in `src/data-api.ts` (runtime: `dist/data-api.js`) is a **pure offline adapter**, not a new network/collect command. Pass exact UTF-8 JSON snapshot bytes shaped as `{ "item": <one official videos.list item>, "fetched_at": <original ISO observation> }`, a context `{ videoId, runId, normalizedAt }`, and optionally the analogous one-item channels.list snapshot bytes. Retain those exact bytes beside the derived evidence. Parent cache containers should also retain their original identity/hash. Checksums bind bytes, not authenticity of the original HTTP exchange. Never feed arbitrary scraped data under this source label.

The explicit method is `YouTubeDataAPI.v3.videos.list`. `api_provenance.videos_list` is mandatory and records original `observed_at` plus exact-byte SHA-256. Subscriber counts require the matching separately observed `channels_list` receipt; hidden/missing counts stay null. Local `extraction_timestamp` is normalization time, NOT a refreshed API observation. `youtubei_version` is the installed compatibility-library version, not an Innertube collection claim. Invalid IDs, observations, duration syntax, unsafe counters and mismatched channel identities fail fast.

Legacy Innertube metadata remains valid and must not carry API provenance. API metadata must remain `may_be_incomplete: true`; unsupported flags are null. Caption/badge empty arrays are compatibility containers, not observations of absence; merchandise can now be null. Category IDs are not converted into invented category names. Older readers restricted to Innertube do not support this new source method; use the patched schema, not source relabelling. Schema version remains 1.0 with an additive source-method compatibility extension; the package version is not a claim of an upstream release.

Once a derived, honestly scoped source pack exists, the existing `import-transcripts` and package validator can use it unchanged. This adapter does not fabricate an original collector acquisition run, collect comments/heatmaps/AV, authenticate supplied captions, approve relevance, waive needs-review, or open production. Placeholder component files must be explicitly disabled/not-collected and the collection must remain partial.

Offline regression without dev dependencies (Node >=24):

```bash
node --test tests/data-api.native.test.mjs
```

The native suite exercises API normalization, required provenance, legacy compatibility, actual local import/validation, and rejection of overlong captions; fetch is forbidden. The normal Vitest suite, pinned TypeScript build, lint and formatting QA remain separate checks. Running the native suite is not a substitute for claiming those checks passed.
