> **LEGACY — retained in-kit role guidance, not the active Phase 1 front path.** Current creative and editorial direction: `docs/CHANNEL.md`.

> **LEGACY — historical Studio/production workflow.** Do not use its old commands as the active Phase 1 path; see the repository README.md. Preserved for reference.

## V30.2 owner-audio precedence
For new channel work, use OWNER_AUDIO.md (canonical RULES/owner-audio.md): Gemini TTS (gemini-3.8-flash-tts, Charon, Investigative, conversational) plus groq_whisper selected before synthesis by default; owner-supplied WAV and words are an explicit alternative, never an automatic fallback; tolerant-anchor@1 and hash-bound owner listening reviewed-estimate@1. Legacy paths below remain compatibility only. External AI provider APIs are allowed for audio only: Gemini TTS and Groq or OpenAI Whisper ASR, on the free tier only, with each run subject to the existing consent, request-cap and journal gates. Send only the minimum needed data: narration text for TTS and ASR derivative audio for ASR. All other external compute or storage is forbidden: no cloud rendering, no external hosting, and no storing project files or handoffs outside the sandbox and GitHub.

## v17 — Adaptive duration precedence for NEW episodes
9–10 minutes (540–600s) is a planning reference, NOT a duration/word/beat quota. Start with the shortest COMPLETE narrative fulfilling one audience promise: event, causal mechanism, and evidence boundary. Expand only to fix a named comprehension loss, resolve a consequential question, change the meaning of evidence, or allow purposeful visual comprehension. Remove repetition and tangents; split two independent promises instead of compressing both. Never stretch audio, add filler holds, speed-read, or authorize another synthesis just to hit a clock.
Before Checkpoint B and audio, the operator authors the actual-script-bound `.duration-plan.json` under ADAPTIVE_DURATION.md. Every beat needs its new understanding and loss-if-removed; all non-overlap holds and the ending are counted. Justify shorter/reference/longer and assess scope splitting. Independent B audit must bind `duration_plan_sha256`; local structural readiness is NOT semantic approval. New Text Lock and new governed audio planning enforce this.
New hosts use `duration_policy=adaptive-understanding.v1`. Actual decoded narration is assessed against the PRE-audio budget; deviation requires independent, exact-audio/plan-bound editorial reassessment, not automatic regeneration or repeated owner approval solely for duration. Final encoded clock includes the intentionally implemented ending; existing permissions, actual listening/AV review, immutable masters and two-request budget remain. Existing frozen hosts/locks keep their old contract; do not migrate accepted outputs. Legacy 15–20min/2070-word floors and 10–<15min short exceptions below are compatibility ONLY, not current episode targets. See ADAPTIVE_DURATION.md.

## v16 — Mandatory owner-supplied YouTube transcript stop
For a new Time And Ledger YouTube episode, actual bounded YouTube research is required. Historical source research or EDITORIAL_TEST is NOT a waiver of video/content evaluation. Never mark missing research as completed, 0/0 COMPLETE, or local file readiness as research/production readiness. No new fixed channel/video quota or forced outlier/omission requirement is introduced.
Run `python run.py research status PROJECT` at start/resume and before dependent stages. The authoritative state is `youtube_audit` in the EXISTING Brief's `## RESEARCH TO STORY` JSON, not another tracker. Assistant prepares records, not the owner. Research metadata must come from an actually permitted current source or valid supplied export. Reuse it first; only request private API access when new authorized metadata is genuinely needed. Startup does not read keys or call YouTube. An API key does not download competitors' captions.
Once relevant videos are selected, run `python run.py research select PROJECT --brief BRIEF --selection SELECTION_JSON`. It validates supplied metadata references and returns WAITING_OWNER_TRANSCRIPTS, with one batched title/URL/video_id/language list and Persian owner request. SEND THAT LIST AND STOP the dependent research evaluation until the owner supplies the files. Never fetch captions/yt-dlp/timedtext/innertube/ASR as an alternative. Independent historical research and explicitly provisional notes may continue; do not complete research, issue a Text Lock, acquire narration, or render.
Use actual full user-supplied SRT/VTT/TXT, preserving originals in evidence/transcripts/. Assistant checks the declared video/language/full-file association, imports with `python run.py research import-transcript PROJECT --brief BRIEF --video-id ID --file evidence/transcripts/FILE.srt --language en --owner-supplied`, then reads/compares the actual transcript. Import is byte/declared provenance verification, not proof of semantic completeness or owner identity; inspect actual content and tell the owner if truncated/wrong. Importing all files yields WAITING_CONTENT_COMPARISON, NOT completed research.
Assistant writes a content-supported comparison in evidence/youtube/ and binds it with `python run.py research bind-comparison PROJECT --brief BRIEF --file evidence/youtube/comparison.json`. It must bind the exact complete selected transcript hash set, record per-video opening promise, covered topics, scope-limited unanswered/not-established points, a literal supported quote and limitations, and explain a truthful treatment difference. No compulsory contrarian or omission claim. Even SUBTITLES_AND_COMPARISON_READY means ready for actual independent research review, not truth, Checkpoint A/B, production, audio/AV or publication acceptance.
Current formal EpisodePack carries these referenced evidence files in its existing hash manifest plus the ORIGINAL collector-native import/gate/provenance. Native IDs/count must match the selected/imported set. This helper never fabricates collector output or consent. New handoffs with absent audit, zero videos, partial/mismatched files, missing comparison or WAIVED transcripts fail; old accepted episode files are not migrated or reopened. No silent removal of a still-missing selected video or reset of the bound selection is allowed. A changed scope needs an explicit reviewed new Brief version, not a way to erase missing work.
Both canonical and role-export startup/resume report the research dependency. Audio/candidate/delivery stage startup blocks it. Issuing a new text lock and AudioFlow.run enforce it before locks, plans/secrets/provider execution; new-host render guard and formal pack/channel paths retain it. Arbitrary shell actions outside supported tools cannot be made impossible by this kit; no absolute LLM-behavior guarantee is claimed.

## Current standing owner workflow
Read `SINGLE_CHAT_OPERATOR.md` first. Owner-supplied missing transcripts, Google free-only/USD0, one initial narration plan covering up to two normal synthesis calls (not retries), and at most one opening sample <=60s followed by a gated complete native1080 render supersede conflicting routine steps below. No final, independent-review, source, state or process gate is waived.

# AudioFlow — reusable narration and acoustic timing (v13.27 live reference)

## Status and precedence
For NEW projects, use this opt-in module for audio acquisition/alignment instead of the
separate Narration Studio application. Both roles must read this contract. AI2 operates
it; AI1 independently checks locked source, actual audio, timing and current decoded
media. Neither role may supply its own PASS as independent approval. After adoption,
this contract governs acquisition; existing audio-sync, focus, layout, typography,
production readiness and final gates still govern delivery. Protected legacy hosts,
`tts.py`, `tools/align_timing.py`, pins and runtime remain untouched. There is no silent
host migration or upgrade of old timing/consent. This is a reusable module, not an instruction to repair a prior episode.

The executable path is `SYSTEM/scripts/python/audioflow/`; edit it once in the clean
package and rebuild/export. Both role contracts come from this ONE policy file. AI2's
standalone export contains the `audioflow` Python package and optional diagnostic TSX.
All content comes from project inputs: no episode, chapter, English-only text, voice,
model, financial amount, duration or FPS is assumed by the algorithms. The initial
config is an editable template, not an approved production preset.

## Current post-master diagnosis
Startup `run.py workflow start PROJECT` reads actual known metadata and lesson implementations. After a real master, `run.py audio audit-clock --host HOST --timing TIMING` reports ALL changed window durations and schedule overruns before install-diagnostic. It cannot adopt timing, rescale motion, alter audio, approve source or grant render scope.
An ambiguity in ASR numeric/date punctuation is not proof of bad narration. Preserve raw words, source, time provenance and the strict comparator; inspect only affected regions under appropriate review. A rough lexical timeline is explicitly UNVERIFIED, not an independent acoustic or numeric PASS.
Research-registration-only authority and new TTS authority are separate. The episode-specific successful orchestration of native helpers does not establish the whole high-level AudioFlow.run path with mixed authorities. Do not reuse old registrations as dispatch permission; that generic composition remains an explicitly unverified improvement.

## rc10.1 request identity and response boundary
Logical narration acquisition is distinct from exact dispatch/consent identity. Within the
same carried workspace, changing a key environment alias, config filename, run/session
label, or regrouping the same ordered narration cannot erase an unresolved attempt.
The whole acquisition is checked before any turn. No new plan alone authorizes replay.
Use the existing exact-journal-hash reconciliation for one bounded retry; retain the
original binding and record the current dispatch binding. Credentials never enter it.
Validated completed caches may be reused across an env-name alias; model/voice/style
and all other settings are NOT presumed equivalent. Frozen-master identity stays strict.
Old journals are preserved, not rewritten into invented identities. An unresolved legacy
journal without logical identity blocks synthesis until resolved; an already hash-authorized
legacy retry is usable only at its original exact dispatch binding. This conservative
limit does not block unrelated offline work or pretend to be a global account ledger.
Carry the original workspace/journals/caches through the existing continuation packet;
a fresh empty workspace does not prove absence of prior requests. No cross-machine
coordination or missing-state recovery is certified by these local checks.

The current Gemini adapter accepts exactly ONE valid PCM WAV audio part across the
response. Zero/multiple parts are unsupported and rejected, never last-part-selected or
blindly concatenated. The error gives the count, and an already-sent request stays
RECONCILIATION_REQUIRED. No automatic retry, raw-response/credential export, new
provider route, or guessed completion semantics. Multi-part live-provider compatibility
and acoustic completeness remain NOT_RUN; do not claim them from synthetic tests.

## User quick start / شروع سریع
کلید واقعی را فقط در فایل خصوصی محلی یا متغیر محیطی نگه دار؛ به چت یا ZIP نده.
برای صوت آماده، همان فایل نهایی را استفاده کن؛ برای تولید تازه، مدل و صدا را
آگاهانه انتخاب کن. تغییر صدا یا متنِ قفل‌شده یعنی نسخه/پوشهٔ کاری جدید، نه جایگزینی مخفی.
```sh
# From the CLEAN toolchain root; keep the project OUTSIDE this toolchain:
python run.py audio init ../my-project
python run.py audio --help
# Edit ../my-project/audio.project.json and spans.json before continuing.
# In the exported AI2 root the equivalent command prefix is: python -m audioflow
```
Use the source schema `{ "spans": [{"shot_id":"a", "narration":"Your exact approved text."}] }`.
Additional source metadata is allowed and preserved in the original file. IDs are stable,
unique strings, not required to be chapter numbers. No narration paraphrasing/normalization
is written back. Paths in configuration are project-relative, contained and symlink-free.
`language` is `auto` or a supported 2/3-letter lower-case language code; actual provider/model
language support must be checked. `fps` is an explicit integer 1–120; fractional FPS needs a
separate tested adapter. Optional `run_key` must match a Remotion host before installation.

### Route A — existing final master (recommended when already generated)
```sh
python run.py audio plan --project ../my-project/audio.project.json --audio ../my-project/narration.mp3
python run.py audio run --project ../my-project/audio.project.json --audio ../my-project/narration.mp3 --env-file ../my-project/PRIVATE.env --confirm-plan HASH_FROM_PLAN
```
For local ASR/word import no key is read and `--env-file` may be omitted. The master is
copied byte-for-byte, never time-stretched, cropped, crossfaded or silently transcoded.
Actual non-PCM-WAV duration requires installed `ffprobe`. Decoded MP3 playback/encoder
priming and audible anchors still need current-target review, not just a hash match.

### Route B — intentional new TTS
Configure `tts.provider=gemini_interactions_tts`, explicit current `model`, `voice`,
`api_key_env=GEMINI_API_KEY`, request text limit and optional separate `style` metadata.
Use the official provider's current model/voice documentation; no model fallback.
Select local/cloud acoustic alignment BEFORE synthesis (not words_import); `groq_whisper` is an acoustic alignment selection. For Groq with a new unbounded TTS master, set an explicit `alignment.max_requests` cap before synthesis; dispatch stops if the resulting derivative needs more chunks.
```sh
python run.py audio plan --project ../my-project/audio.project.json
python run.py audio run --project ../my-project/audio.project.json --env-file ../my-project/PRIVATE.env --confirm-plan HASH_FROM_PLAN
```
Omitting `--audio` means intentional synthesis, NOT implicit replacement of an existing
imported master. Input/config/source changes invalidate the plan hash. Plans state the
provider destinations and maximum requests; no price is guessed. The explicit run with
that hash authorizes those provider requests/costs, not any install, publication or rerun.
Provider caches lower request count; there are no automatic HTTP retries. Include the exact current plan and disclosure in Checkpoint B under WORKFLOW.md before
external requests. That bounded approval covers synthesis followed by prepared local ASR
without another routine check-in; it does not waive the executable consent hash, request
ceiling, privacy or budget gates. Sending narration/audio to a provider is disclosure.
An uncertain paid request after interruption is NOT idempotent: inspect/reconcile provider
billing and the workspace before any manual retry; do not assume a timeout was free.

Default TTS generation is one coherent turn over all spans, not one voice clip per shot.
Split only when the full narration exceeds the explicitly configured provider/model input
limit. AI2 prepares the grouping autonomously from locked 01_SCRIPT.md beat boundaries or
major paragraph transitions, never from shot count or a mid-thought character cut. Do not
ask the owner to group spans. Do not invent a provider limit or silently alter locked text.

AudioFlow's existing runtime validates explicit `tts.turn_groups` and the request limit;
it does not autonomously parse 01_SCRIPT.md or compute those groups. AI2 prepares
`tts.turn_groups` before `audio plan`, e.g. `[["a","b"],["c"]]`, covering every source ID
exactly once in order. The ordinary no-groups default remains one coherent request.
If an entire span exceeds the configured limit, fix the source representation only
under existing input/approval rules; never silently split a frozen narration or change
its text. Provider token limits, where applicable, also require the actual documented
model limit; this adapter has no provider tokenizer. Existing explicit groups remain a
compatibility interface and are not rewritten. For new work AI2 must not supply
unnecessary multiple groups. A proposed runtime auto-chunker was reverted because
protected byte gates rejected it; this policy does not claim that implementation exists.
The join is verbatim text separated by two newlines. Splits may affect prosody: review the
voice, don't just approve hashes.
Only PCM WAV responses with identical format can be joined. `stitch.gap_ms` is explicit
(default 0), recorded at sample offsets; no resampling, crossfade or speed change.
Generated audio is then frozen and alignment runs on THAT actual complete master.

## Four alignment adapters — not a Gemini-only forced-alignment claim
Configure exactly one `alignment` object:
1. **Local**: `{ "provider":"faster_whisper_local", "model_path":"models/whisper", "device":"cpu", "compute_type":"int8" }`.
   Prepare/install faster-whisper and its model weights deliberately in the execution
   environment; put prepared weights in that project-contained directory. No automatic
   installation, download, language substitution or hidden cloud call. License/hardware/
   language suitability remain operator checks. A bounded live English/CPU reference has now
   run successfully; see the v13.27 section below. This is not universal backend validation.
2. **Cloud**: `{ "provider":"openai_whisper", "model":"whisper-1", "api_key_env":"OPENAI_API_KEY" }`.
   Separate OpenAI key/account is required; a Gemini key does not supply this service.
   The adapter requests verbose word timestamps, never a text-only substitute. It sends a 16 kHz mono lossless FLAC derivative, never the master. Maximum
   original input 25,000,000 bytes; oversized synthesized WAV blocks ASR after generation (no
   silent lossy proxy/chunking). Prefer prepared local ASR for long masters. Supported
   formats here: mp3/mp4/mpeg/mpga/m4a/wav/webm. Account/provider limits may be stricter.
3. **Groq free tier**: `{ "provider":"groq_whisper", "model":"whisper-large-v3", "api_key_env":"GROQ_API_KEY", "free_only":true }`. The operator must select an actual Free-tier account; the flag is a declaration, not independent tier verification. The consent-bound plan includes the exact maximum requests. Only 16 kHz mono lossless FLAC derivatives are uploaded, bound by SHA-256 to the immutable master. Files at or over 25,000,000 bytes are split at detected silences, with recorded sample offsets; no valid split means stop. Chunks are journaled and cached individually, then word times are merged onto the master clock. No automatic retry, paid fallback, or provider switching. A 401/403 pre-processing rejection is recorded as not processed/no cost with the verbatim error; it does not authorize a retry. For active owner-audio commands, see RULES/owner-audio.md; tolerant-anchor@1 and listening remain unchanged.
4. **Import**, existing audio only: `{ "provider":"words_import", "words_file":"words.bound.json" }`.
   File must exist before planning and contain:
   `{ "audio_sha256":"EXACT_MASTER_FILE_SHA256", "words":[{"word":"Your","start":0.8,"end":1.1}] }`.
   Bind against the supplied original master bytes, not a different recording or excerpt.
   The file's identity is included in consent/cache keys. A claimed provider label or file
   hash alone is not proof of timestamp accuracy/origin.

No adapter is forced alignment in the linguistic/phonetic sense: ASR emits observed word
intervals and the module binds matching source characters to those existing intervals.
It NEVER creates word times by text/word/syllable count, interpolates missing words,
shrinks narration or marks a result VERIFIED because a service returned JSON.

Strict comparison must cover the complete source and observed text after case/Unicode
and ordinary-punctuation normalization. Decimals, numeric ranges and currency signs are
not removed to make mismatches pass. Mismatch blocks: inspect actual speech and ASR,
then use explicit `comparison_aliases`, e.g. `{"1.5":"one point five"}`, ONLY when that
is the actual pronunciation. Original source/audio remain unchanged. Punctuation-only
ASR tokens, overlapping intervals, or one token crossing two source spans block rather
than inventing boundaries. Unicode handling is conservative, NOT guaranteed for every
language/tokenizer; test the language/model and use reviewed segmentation as needed.
ASR JSON is retained before comparison so corrections need not repay for acquisition.

Digit-containing source quantities receive candidate cues. Qualitative phrases and
spelled-out quantities require project `cues`, e.g.:
```json
{"id":"mix.equal", "shot_id":"a", "quote":"equal parts", "display":"Equal shares", "occurrence":0}
```
Quotes identify literal locked-source phrases. Explicit cues can replace contained auto
numeric cues. `display`/aliases are operator proposals, not semantic truth validation.
ASR word granularity means two concepts within one token share a candidate anchor;
never claim phoneme-level/frame-accurate speech on that basis. Review against audio.

## Outputs / private-key boundary
`.audioflow/` is a PROJECT workspace, excluded from source exports:
- `audio-lock.json`, `master.*`: frozen master identity and actual duration.
- `tts-cache/`, `asr-cache/`: input-bound resumable acquisition; not approval evidence.
- `proposals/<identity>/`: timing.proposed.json, words.proposed.json, cues.proposed.json,
  result.json. `latest.json` points to the latest successful proposal.
- `run.lock`: interruption/concurrency stop; inspect before manual recovery.

Every proposal has `estimated=true` where applicable, `alignment_status=UNVERIFIED`,
`production_ready=false`, `publish_ready=false`. Digests demonstrate current integrity,
not independent authenticity/listening. Failed runs may leave prior proposals/caches;
never treat an old latest.json as current after a failure. Consumers recheck hashes.
Source and frozen audio changes require a NEW explicit workspace/audio version.

`PRIVATE.env.example` has EMPTY placeholders. Copy it locally to `PRIVATE.env` (prefer
restricted owner-only permissions), or use environment variables. Only NAME=value is
accepted: no shell evaluation/interpolation. The CLI never accepts key values as args.
Keys are sent only to their selected fixed HTTPS endpoint, never redirects. Reports/logs
omit keys and raw provider errors; no auto-upload of env to a provider. Workspace paths
cannot contain the chosen private env. The manager refuses registered `.env`/`.key`
payloads; this is not general-purpose secret scanning. Do NOT ZIP the project, cache,
private env, provider responses or audio indiscriminately. Keep private source/media
access scoped even when it contains no API key.

## Controlled Remotion adoption — data first, not a render button
1. Produce/review the proposal. Author the host's actual shot grouping, one-focus events,
   attention/reading holds and exact window durations on the proposed single audio clock.
   Never stretch old layout or narration to fit. Related concepts may share a shot only
   when their relationship earns it. Recheck fonts/meaning/scale/clearance independently.
2. Install existing production_guard into that host, preserve original source IDs/text,
   matching FPS and Run Key, contiguous composition ownership and cut/match-cut with
   zero transition frames. This adapter rejects other transitions; it does not redesign.
3. Explicitly scope/invalidate OLD sample approval via its owner first. Installer refuses
   any nonempty sample_approval and final/measured timing. It refuses duration mismatch
   rather than silently rescaling schedules. `motion.entry_frames/min_read_frames` are
   project choices, NOT a universal reading-speed guarantee.
```sh
python run.py audio install-diagnostic --project ../my-project/audio.project.json --host ../my-project/04_REMOTION_EPISODE --replace-estimated
```
This backs up and installs the SAME UNVERIFIED timeline to both current runtime paths
`src/data/timing.json` and `timing.estimated.json` (one clock), source-bound cue candidates
in the existing motion plan and a hash-named public audio copy. It never overwrites source,
measured timing, voice, pinned dependencies, focus schedules or a different audio adapter.
4. Bind each literal and equivalent revealing geometry to its current ProductionCue ID.
   Cues/reading intervals still need focus/layout/semantic validation. Installing data does
   NOT wrap arbitrary JSX or prove actual source consumption. No render is dispatched.
5. **Draft audio caveat**: legacy skeleton preview intentionally MUTES estimated audio.
   The supplied `src/AudioFlowDiagnosticNarration.tsx` is an OPTIONAL draft-only mount;
   explicitly wire it ONCE at episode frame zero, outside shot/lead transforms:
   `<AudioFlowDiagnosticNarration enabled={withAudio && !final} final={final} />`.
   Ensure no competing narration Audio mounts. This helper refuses enabled final-mode use
   and accepts only explicit UNVERIFIED estimated audio. Existing final/measured mount is
   unchanged. Do not change `estimated` to false just to hear a preview. Current-target
   native build, decoded actual audio presence/duration and bounded sync review are REQUIRED.
6. Run existing production_guard inspect --phase diagnostic, then a proper bounded render.
   Independent AI1 checks actual speech/anchors, current media, quantities, geometry,
   typography, stable text and comprehension. Full rollout still uses readiness + unchanged
   final gates, and explicit appropriately scoped user consent. There is NO automatic
   proposal-to-measured promotion command in this candidate. Review alone is not publication.

## Historical offline evidence and continuing limits
The original v13.25/v13.26 module/repair tests used synthetic PCM and injected transports.
Those releases did NOT perform live API, real-model or native-host validation. Their
records in tests/audioflow-evidence/ and tests/audioflow-fix-evidence/ remain
historical offline evidence, not the latest execution claim. The v13.27 live reference
below adds one real route; it does not retroactively turn synthetic tests into live tests.
ASR mapping, hashes, typechecking and rendering do not independently verify speech
anchors, understanding, rights or publication readiness.

## v13.26 — four audit repairs, no new approval scope
- Complete PCM is read and checked, including RIFF availability, declared data frames and
  incomplete trailing interleaved frames. Header duration alone is NOT acceptance. This applies
  to imported/frozen masters, fresh TTS, cached TTS and diagnostic adoption. Invalid WAV never
  falls through to an ffprobe header-duration fallback. Nothing repairs or rewrites invalid audio.
- Eight-bit PCM is unsigned: inserted gap samples are 0x80; signed 16/24/32-bit gaps are zero.
  Existing turn sample bytes/format/channels and explicit gap length remain unchanged.
- result.json now explicitly records alignment_inputs.imported_words_sha256 and
  alignment_inputs.local_model_sha256. Installer compares them to CURRENT inputs before
  any host changes, even when latest.json points to a successful run preceding a failed run.
  Missing/changed inputs stop installation without requesting paid ASR. Old proposals missing
  this provenance are not installable: explicitly regenerate a review proposal using the same
  frozen master. Valid content-bound cloud/import caches can be reused without a new API call.
- Local model identity hashes the actual relative filenames and bytes of ALL regular files
  in the prepared directory, with bounded-memory hashing. Empty directories, symlink files/
  directories and special entries are rejected; prepare actual local copies deliberately. No
  download, replacement or model execution occurs during planning/digest checks. The digest
  binds consent, local-ASR cache, proposal provenance and installation; acquisition rechecks it.
  Changing weights/tokenizer/config in place invalidates the prior plan and cache. Existing
  unbound local caches are NOT adopted. Keep model files stable throughout the run: hashing
  is not a filesystem snapshot or protection against adversarial concurrent mutation. Large
  models require real I/O to verify; mtime/path-only shortcuts are intentionally not used.

The historical v13.26 repair's tests did not execute legacy FFmpeg video-fixture regression,
live APIs, real local weights, native TSX or listening. See the current release report for executed counts,
not historical 833-pass claims. Production/full rollout/publication remain blocked as before.


## Live-tested operating reference (v13.27)
This is the SINGLE reusable recipe for this reference; edit this policy once and rebuild
both role exports. It is opt-in guidance, NOT a changed init default, mandatory English
voice/model, automatic installation, or hidden project preset. All actual narration,
IDs, language, FPS, quantities, aliases, style, shot grouping and motion remain PROJECT
inputs. The test's water content, cue times, 21-second length and paired-tank scene must
NEVER be copied as generic project requirements.

### Explicitly exercised route and environment
| Part | Recorded successful reference | Boundary |
| --- | --- | --- |
| TTS | Gemini `gemini-3.8-flash-lite-tts`, stock voice `Kore` | One successful synthesis; recheck provider availability, voice/language, user consent and current plan. No silent fallback. |
| Source | One coherent turn; English; verbatim spans; gap 0 ms | Not a requirement to use English, one turn, zero gap or that voice for every project. |
| ASR | `faster-whisper==1.2.1`, `ctranslate2==4.8.3`, CPU/int8 | Real local model executed; no speech sent to a cloud ASR provider. Not phonetic forced alignment. |
| Audio decoding | `av==16.1.0` in an isolated Python 3.13.14 venv | Initial PyAV 19.0.1 failed on `metadata_errors`; 16.1.0 resolved THIS tested environment. This is an explicit compatibility recipe, not a universal supported-version matrix. |
| Local model | `Systran/faster-whisper-base.en`, revision `3d3d5dee26484f91867d81cb899cfcf72b96be6c` | Explicit prepared download; English-specific weights, not a multilingual project default. |
| Native host | Remotion 4.0.546; React 18.3.1; TypeScript 5.6.3; Chromium executable set explicitly | Existing protected production pins were not changed. Do not substitute installed host defaults. |
| Presentation | Local Inter; one finite semantic event at a time; common volume scale; quiet holds | Related level changes and transfer arrow share ONE earned event. Not permission for unrelated co-animation. |

The prepared local model content digest in this reference is
`2d44226f8bd9e3a38b1189993616d23824a901e6f88f7c386370dbe8b449b3b5`.
It binds the five downloaded regular files listed in the evidence. A different deliberately
prepared model/directory must get its OWN digest/plan, not be forced to match this one.
The tested optional ASR environment can be prepared deliberately in a separate venv with
`pip install faster-whisper==1.2.1 av==16.1.0 ctranslate2==4.8.3` under the standing dependency authority in CHANNEL_EXECUTION.md. This
is not a self-executing installer or a complete cross-platform/transitive lockfile. Keep
it separate from protected Remotion/legacy dependency files and record actual versions.

### Recovery and handoff learned from the real run
1. Complete source/project choices and consent planning BEFORE synthesis. Keep credentials
   in the local private env boundary. Never copy private keys into evidence or exports.
2. If TTS succeeded but local ASR failed, FIRST inspect audio-lock.json, frozen master hash,
   complete PCM and original TTS/source settings. Correct only the isolated ASR environment
   under that same standing dependency authority. Recompute the current plan; reuse that frozen master/cache. Do NOT
   resynthesize or alter narration to repair an ASR dependency error. Missing/uncertain
   lock/provider completion still requires reconciliation, not an automatic paid retry.
3. Compare ALL source text against real observed words. This reference needed explicit
   project aliases `{"1":"one","2":"two"}`; original source/audio stayed unchanged.
   These aliases are NOT global defaults, missing-word repairs or proof that ASR heard
   the number correctly. Inspect actual speech if a comparison remains ambiguous.
4. Author actual shot grouping, finite cue events and reading holds on the proposal clock.
   Keep quantity and equivalent geometry together; use a mathematically common scale.
   Equivalent linked parts may co-animate for one viewer task. Independent tasks may not.
5. Adopt diagnostic data explicitly and mount diagnostic narration ONCE at episode frame
   zero, draft only. Check the current native host with exact pins, typecheck, diagnostic
   inspection and a proper bounded render. Do not change estimated/UNVERIFIED to hear audio.
6. Decode the ACTUAL MP4 fully and check audio/video streams, duration, frame count, actual
   numeric displays, geometry, font readiness and stable reading. In this reference,
   five one-second waveform comparisons found zero-sample best offsets in their bounded
   searches (correlations >0.998); this checks sampled audio placement, NOT speech-to-visual
   alignment or continuous perceptual sync. All-frame mathematical volume conservation
   was checked separately; it is not an independent semantic/media verdict.
7. Obtain actual user feedback on that clip and independent AI1 speech/current-media review.
   Keep their scopes separate. Recheck new languages, voices, models, text, runtime or hosts;
   do not require repeated broad toolchain audits merely because a new project exists.
   Current-target verification and a representative sample remain necessary before rollout.

### Evidence, user feedback and approval boundary
Canonical maintenance evidence: `tests/audioflow-live-reference/REFERENCE.json`,
`sample.mp4` and `sample-source-evidence.zip`. These are maintainer/reference artifacts,
NOT auto-exported provider inputs; when an independent media review is requested, supply
current source/media explicitly. Role exports receive this SAME complete recipe; AI2
operates it and AI1 reviews independently as before.

The original master is 21.24 s; bounded export is frames 0–635, 636 frames at 30 fps,
21.2 s of video (AAC/container approximately 21.205 s). Its omitted final tail is after
the last ASR-mapped word at 20.44 s. Do not generalize this range or crop future narration.

The user responded “عالی بود” to the rendered sample and authorized recording this
successful route. This is sample-only positive qualitative feedback, not an authenticated
AI1 review, a precise listening protocol, approval of every anchor, all future projects,
full rollout or publication. No `sample_approval`, measured timing or reviewer identity
was manufactured. `estimated=true`, `alignment_status=UNVERIFIED`, `production_ready=false`
and `publish_ready=false` remain. Full rollout/final delivery keeps ALL existing gates.

The cloud OpenAI adapter, real multilingual ASR, arbitrary provider/voice/model combinations,
long-form drift, adversarial concurrent model mutation and exact acoustic/phonetic anchors
remain outside this live reference. Producer native execution and sampled image inspection
are recorded; independent listening/media review has NOT been performed.

## Optional integration candidate — numeric provenance and retained-emission CTC

This section is a maintenance candidate, not a new production approval. Existing init,
three acquisition providers, default legacy comparison, pins, approval ownership and
readiness/final/install gates are unchanged. No old result is silently upgraded.

### Token-boundary-aware numeric comparison (explicit opt-in)
Set `"comparison_mode":"token_decimal_v1"` in the project config. Omitting it retains
legacy behavior. The config change invalidates prior plan consent; it does not require
new ASR when the existing immutable acquisition cache is valid. Source/audio/raw words
remain unchanged. `comparison.proposed.json` records original observations, original
source character ranges, per-comparison-character token ownership and boundary joins.
Only explicit leading numeric punctuation can join decimal fragments such as `$1` +
`.4`; separate digit tokens are never merged into a larger number. Trailing punctuation
splits are ambiguous and block. Currency, signs, ratios (including colon), ranges,
percent, locale punctuation and precision remain distinct; there is no float conversion,
number spelling, unit conversion or project alias. Unsupported tokenization blocks.
Candidate cues use the existing original-token interval envelope, not invented subword
times. Invalid original intervals continue to block without repair.

### Optional CTC diagnostic adapter: retained-emission inspection
`audioflow.ctc_review` provides `ctc-plan --request REQUEST.json` (read-only) and
`ctc-review --request REQUEST.json --confirm-plan HASH`. Canonical-root prefix:
`python run.py audio`; exported AI2 prefix: `python -m audioflow`.

This adapter uses a stdlib log-space CTC Viterbi trellis on ALREADY acquired emissions.
It has no model loader, provider, install/download, inference or ASR acquisition path.
It is explicitly NOT a drop-in provider for `run` or `install-diagnostic`. Live acoustic
acquisition remains outside this adapter and requires the separately consented,
identity-bound existing-audio operation described below. Offline fixtures and retained evidence do not qualify a new
model/language/environment. No new production pin or universal confidence cutoff is set.

A request uses `schema_version: audioflow.ctc-request.v1`, contained relative paths
`master_file`, `excerpt_file`, `source_file`, `transcript_file`, `observations_file`,
`output_directory`, explicit `master_offset_s`, `maximum_excerpt_seconds`,
`maximum_frames`, `maximum_target_tokens`, `transcript_transform`, and
`boundaries: {start: complete|incomplete|unknown, end: complete|incomplete|unknown}`.
The transcript is ONLY the intended bounded text, not automatically full edge sentences.
Supported transforms are `identity_words` and explicitly selected
`upper_sentence_periods` (non-numeric text only). Vocabulary and word separator are
recorded, not assumed; unsupported characters block.

The observation schema `audioflow.ctc-observations.v1` retains `log_probs`, `labels`,
`blank_id`, `word_separator`, `sample_rate_hz`, `input_samples`, `stride_samples`,
`receptive_field_samples`, `master_offset_s`, `decoded_master_duration_s`, exact
`master_sha256` / `excerpt_sha256`, `model_identity`, and `provenance` of the ORIGINAL
acquisition. A wrapper around old emissions must say it is a wrapper and retain the
original artifact hashes; it is never a fresh acoustic observation. Hash bindings are
integrity checks, not independent authentication. Decoded-master duration is a recorded
acquisition claim, not a new full-master decode by this adapter.

Plans bind request/source/audio/transcript/observation bytes and model/provenance claims.
Run checks current consent and rechecks before writing an immutable report. Valid mono
PCM and lattice geometry, finite normalized log probabilities, scope and target length
are required. No floors, silent score conversion or guessed intervals are used.

Raw forced paths/scores are retained even when unsupported. Word support is screened
against greedy collapse of the SAME emissions; disagreement, repeated-word ownership,
and incomplete/unknown edge words remain unresolved with `candidate_interval: null`.
A positive raw forced interval or greedy agreement is NOT transcript/boundary proof.
Scores are uncalibrated diagnostics; no threshold is inferred from a single excerpt.
Only acoustic stride-grid envelopes and local/master seconds are emitted, adding the
recorded offset once; no duration/frame-count stretching or video-frame conversion.

Reports have a separate `audioflow.ctc-diagnostic.v1` schema and never write production
timing, normal words/cue proposals, asr-cache or latest pointers. They have no host
installation route. All intervals, including user-presence-confirmed phrases, remain
UNVERIFIED. Weak/truncated forced words stay rejected/unresolved, not padded or repaired.
Independent review and all existing rollout/final gates remain required.


### Optional existing-audio acquisition candidate (not a production provider)
`ctc-audio-prepare --request REQUEST.json` decodes a bounded sample-index excerpt,
creates a separate PCM16 analytical copy and identity-bound consent plan. It does NOT
import Torch, load a model or execute inference. `ctc-audio-run --prepared-plan PLAN.json
--confirm-plan HASH` permits exactly one new local acoustic forward call, then delegates
to the existing `ctc_review` adapter. Prefixes are the same as above. Neither command is
called by default `plan`, `run`, `install-diagnostic`, TTS or any release/final gate.

Request schema `audioflow.existing-ctc-request.v1`:
- `files`: contained relative `master`, `source`, `checkpoint`, `environment` paths;
  `expected_sha256`: exactly those four selected unchanged file identities.
- `source_selection`: `format: text`, or `format: spans_json` with explicit `id_key`,
  `text_key`, and unique bounded `ids`. No episode vocabulary, identifiers or paths
  are coded in the module. Full source provenance is retained; selected text is exact.
- `python_executable` and `python_version`: the explicit pre-prepared isolated Python.
  Environment JSON records `python_executable`, exact installed `packages`, and
  `shared_libraries` entries with `filename` and `sha256`. Preparation checks actual
  stdlib distribution metadata and library bytes, without importing the model.
- `decoding`: integer `sample_rate_hz`, mono `channels`, `decoded_master_samples`,
  inclusive `start_sample`, exclusive `end_sample`; explicit existing absolute
  `ffmpeg_executable`/`ffprobe_executable`. Decoded length is a recorded acquisition
  claim, not a new full-master decode. No fast-seek clock or container duration is used.
- `alignment`: explicit `bundle: WAV2VEC2_ASR_BASE_960H`, `language: en`, `sample_rate_hz:
  16000`, `torch_version: 2.6.0+cpu`, `torchaudio_version: 2.6.0+cpu`, plus positive
  `maximum_excerpt_seconds`, `maximum_frames`, `maximum_target_tokens`,
  `worker_timeout_seconds`, `threads`, `transcript_transform`, and both `boundaries`.
  These optional worker compatibility requirements are NOT replacements for protected
  production pins. Unsupported models/languages/characters fail; no substitution.
- Optional `phrases`: unique `id` and literal unique selected-source `quote`. A phrase
  candidate is null if any constituent word is unresolved. A raw forced envelope is
  diagnostic only, not proof that all constituent speech was present.
- `output_directory`: new contained operation directory, never an input ancestor.

The worker loads the selected local checkpoint with strict state matching, explicitly
checks installed bundle/vocabulary/version identity and prohibits Python socket requests.
There is no install, download, hub model loader, cloud, paid service, resynthesis or ASR
rerun. NumPy-free PCM decoding uses the existing CPU Torch environment. Raw logits and
log-softmax tensors/JSON are retained before alignment; worker/job/model/config/source/
audio hashes bind provenance. No inference rerun is needed to inspect these emissions.
An execution-start lock makes a failed/timeout/interrupted attempt terminal: inspect
retained outputs and obtain a new bounded decision instead of retrying automatically.

Sample mappings are explicit: decoded-master sample indices select the listening WAV;
resampling is a separate hash-recorded derivative without time stretch/padding. Master
seconds = decoded start / decoded rate + analytical index / analytical rate, offset once.
Acoustic frames are the model stride lattice, NOT video frames or verified boundaries.
No derived video indices are supplied. Edge energy is only a review lead, never proof
of complete speech. Complete sentences should be selected with surrounding padding;
unknown/clipped edges remain explicitly unknown/incomplete. Surrounding source text is
still a hypothesis until listening review, not automatically confirmed by a forced path.

Outputs remain UNVERIFIED, production_ready=false, publish_ready=false. No installed
production timing/cache/latest pointer, model approval, independent review, host adoption
or full-episode rollout is implied. The previous weak forced BORROWING boundary remains
unresolved; this path does not rewrite prior evidence or financial comparison behavior.
Offline tests use synthetic PCM and a mocked worker; they do NOT establish live model
execution success. A separately authorized actual bounded pass remains necessary.


### Optional saved-evidence review axes (no inference or acceptance)
`ctc-status-view --report REPORT.json --output NEW_DIRECTORY` projects a saved
`audioflow.ctc-diagnostic.v1` report into `audioflow.ctc-review-axes.v1`. This opt-in
view does not run the model, recompute the CTC path, change boundary declarations,
modify the old report or change any legacy candidate/pin/gate/default behavior.
Runtime code is project-neutral. No aliases, pronunciation dictionary or models are
installed. It is NOT a normal timing provider or review-acceptance endpoint.

Separate axes:
- Boundary review: records request start/end declarations. Unknown is not evidence
  of clipping. Complete/incomplete are recorded claims, not authenticated review.
  Human listening tasks are emitted separately; no claim is changed by this module.
- Lexical comparison: exact same-emission greedy spelling match/disagreement and
  affected sequence segments. Disagreement does not prove incorrect speech, a bad
  acoustic boundary or a homophone. Pronunciation relation stays NOT_ASSESSED.
- Acoustic alignment quality: raw scores, stride-grid geometry and independently
  retained acoustic warnings. Scores remain uncalibrated; no new universal threshold.
  Invalid geometry has no diagnostic interval and is never repaired. A warning can
  coexist with exact spelling or with any boundary declaration.
- Repeated-word occurrence ownership is independently reported as ambiguous where
  flagged in the legacy report; exact spelling cannot resolve ownership.

`raw_forced_interval` is preserved. `diagnostic_interval` exposes only a geometrically
valid raw forced envelope FOR INSPECTION, including when legacy candidate_interval is
null. It is not acceptance. Legacy assessment/issues/candidate_interval are copied
unchanged. `reviewed_interval` and `production_consumable_interval` are always null;
there is no production-consumer eligibility or auto-promotion API.

Optional `--annotations FILE` uses `audioflow.ctc-review-annotations.v1`, binding the
saved report SHA-256 and an `annotations` list. Each entry has explicit `axis`, integer
`word_index`, exact `word`, contained `evidence_file`, `evidence_sha256`, and a key/index
list `evidence_path` selecting the retained note object. Evidence is copied as data,
never authority to mark review complete. Missing evidence, mismatched identities or
ambiguous ownership block. Notes cannot silently move between words or axes.
No automatic low-score cutoff is derived from this one sample. Absence of annotations
is not evidence that acoustic quality passed: the status remains uncalibrated/unreviewed.

Optional `--listening-audio WAV --listening-sha256 HASH` binds the unchanged review
artifact. Duration/channel/hash checks do not independently authenticate its master
mapping. Human tasks bind report/audio identity and request whole-excerpt edge review,
reviewer identity/role, local/master observation range, finding/rationale and uncertainty.
Possible findings are complete / clipped / uncertain, separately from spelling and
boundary precision. Findings are review records only. This command cannot apply them.
No fixed-duration cuts, new audio extraction, model pass or timestamp editing is needed.
All new outputs are UNVERIFIED, production_ready=false, publish_ready=false.


## Early cloud-size feasibility correction
New unbounded TTS followed immediately by the OpenAI Whisper adapter is refused at plan time, before keys or synthesis requests. The TTS adapter cannot guarantee an advance output-byte ceiling; a duration estimate is not such a guarantee. Select a genuinely prepared local adapter for the commissioned end-to-end generation, or deliberately acquire a master under its own consent first and inspect its exact size before choosing cloud ASR. Already frozen TTS masters within the limit remain reusable; oversized ones block before any new external request. Existing-audio OpenAI ASR, local ASR and hash-bound word import remain available under their real prerequisites. The OpenAI adapter has no chunking or lossy compression; no resynthesis, provider fallback or owner consent waiver is added. Groq uses the separately consented derivative and silence-splitting route described above.

## Scoped maintenance qualification — no AudioFlow runtime change
Resolve current project-local PROJECT_CONSENT.json under WORKFLOW.md before asking the same Google
processing question. Processing consent does NOT replace audio plan/confirm-plan, bounded
request authorization, credentials or B. Only the explicitly bounded diagnostic PRELISTEN
exception may precede B; full production still waits for separate owner B approval.
Existing input/settings-bound caches, resume of acquired segments and saved ASR are retained.
Reuse only when exact text, synthesis settings/model/voice, audio and relevant tool identity
match. Cache existence does not transfer approval; text/settings changes invalidate review.
No new retries/concurrency/provider calls or AudioFlow runtime changes in this maintenance.
No token/request-to-currency calculations or estimate approval questions. Request/quota and
privacy/authorization controls remain; historical usage and unknown states are not reset.
The inherited 3.8 TTS naming claims are not supplied authoritative provider metadata. Verify
exact model/API/modalities/limits before a later separately authorized execution; no fallback.



## Alignment method precedence
Before the timestamp operator order above, read `ALIGNMENT_PILOT.md`. Use the exact final-audio pilot, correct supplied-text alignment and use-dependent precision. The legacy timestamp AI brief describes output shape only; it does not authorize a model to assert measured timestamps without actual audio validation. `tools/timing_triage.py` is diagnostic, never a replacement for align_timing.py or final timing gates.


## Durable ambiguous-request state — TAL-03 (supersedes handled-failure replay assumptions)
Before actual cloud transport, AudioFlow writes and fsyncs a content-bound attempt
record under WORKSPACE/request-attempts/. No key, header, request payload or provider
exception is persisted. NOT_SENT preparation creates no sent-attempt record; once the
transport boundary is entered, any missing/invalid response or cache-write failure is
conservatively RECONCILIATION_REQUIRED. This is distinct from the run.lock: releasing
a handled-failure lock is not permission to replay. Existing valid successful caches
remain reusable without new paid requests. No automatic retries are added.

Inspect billing/provider history and the exact local attempt. Then, only for a justified
bounded retry, run:
`python -m audioflow reconcile-request --project audio.project.json
--attempt-file request-attempts/FILE.json --expected-sha256 EXACT_CURRENT_HASH
--decision NOT_CHARGED_RETRY --evidence "local evidence reference"`
Use CHARGED_RETRY_AUTHORIZED only when a fresh charged attempt is explicitly authorized.
Each reconciliation permits one request, retains prior attempts, and does not waive
current plan confirmation or grant production/publication acceptance. Do not include
credentials or confidential account details in the evidence string. A crash during
reconciliation/write can require manual inspection; no crash-proof distributed billing
or provider idempotency is claimed. No cloud probe is necessary for the offline tests.

## Profile-aware diagnostics and lock ordering
Checkpoint B independently audits text before any PRELISTEN synthesis. Text Lock unlocks
storyboard/pack checks; Listen Lock later binds actual complete human/AI listening evidence.
Select diagnostic_host explicitly or use adopted PROJECT.host. audio plan rejects unsupported
profile/audio contracts before spending; install-diagnostic rechecks the same host/profile.
For authored-explanatory-svg@1 install the exact profiles/authored-svg adapter, not the generic
runtime helper. Fully decode the frozen master at its original sample rate/channels. Adopt it
into the unchanged-imported-master clock with origin:tts (or imported), original byte SHA,
decoded sample count, zero offset, speed 1, one clock and UNVERIFIED timing. No audio rewrite,
re-stitch, synthesis retry, measured-alignment claim or media acceptance is implied.

### v14 prerequisite — no model/version roulette
Default render runtime comes from canonical run.py setup --project PROJECT, reusing validated existing files before any consented --fetch; this does not install an ASR model or optional Python stack. The selected ASR branch must stop with one concrete missing-profile/model diagnosis if no exact verified profile exists. Do not pip-install guessed versions, change provider/model or regenerate accepted speech to repair environment issues. Existing audio/accounting/ambiguity/consent gates remain unchanged.
