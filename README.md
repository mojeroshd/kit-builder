# Kit Builder — Phase 1

Phase 1 ends at a checked Studio handoff; it does not render or publish video.
See `STATUS.md`, `HANDOFF_SPEC.md`, and `KB_PLAYBOOK.md`. Before each task, also read
`LESSONS.md` and `APPROVALS.md`; afterward append at most three future-useful
lines to `LESSONS.md`. A matching sample rebuild is not factual approval.

For an existing episode, retain its identity, history, accounting and failed
attempts; resume from its own verified checkpoint rather than resetting it.
Checkpoints can be created or restored independently of routine consent or
acceptance; restored projects require fresh consent. Optional Gemini and other
provider routes remain subject to their own paid-service and data-processing
gates. No stored instruction grants execution, rendering or publication consent.
The K-U3 research floor and five new queries are not connected to the K-U2
scorer; neither the target nor median floor is an active gate. See `CURRENT_STATE.md`.

## Clone and acceptance

Authenticate to the private repository when prompted:

```sh
git clone --branch main https://github.com/mojeroshd/kit-builder.git KB_CLEAN
cd KB_CLEAN
```

Prerequisites: Linux x86_64, Python 3.13 with pip, Node, ffmpeg/ffprobe and
OpenSSL; installing Python packages needs network access. From the fresh clone,
this **single command** installs the pinned Phase 1 and test dependencies and
runs acceptance:

```sh
python3 -m pip install --target test-deps -r TOOLCHAIN/SYSTEM/config/shared/front-requirements.lock 'pytest==8.4.2' 'responses==0.26.3' && python3 -B TOOLCHAIN/run.py test
```

Acceptance runs 13 suites and an offline EP2 rebuild in a temporary copy. It
verifies the new handoff and compares its SHA-256 and size to the pinned
document-only baseline in `docs/BASELINES.md`. The original owner-supplied K25
sample is retained in `tests/fixtures/handoffs/EP2_HANDOFF_K25.zip`;
`tests/fixtures/handoffs/EP2_HANDOFF_PRE_K25.zip` is the earlier pre-K25 sample.
Acceptance also compares all 36 entries to historical K25, independently checks
the fingerprint, and allows only the README/manifest differences documented in
`docs/BASELINES.md`. See `tests/fixtures/README.md` and `docs/CLEANUP.md`. No paid API is called
by the check. For the historical full selection, `python3 -B TOOLCHAIN/run.py test
--legacy`; 20 suites remain pending, see `docs/LEGACY_STUDIO_TESTS.md`.

## Handoff releases

Studio downloads the package from [EP2 handoff v2](https://github.com/mojeroshd/kit-builder/releases/tag/ep2-handoff-v2)
(requires access to this private repository). Under **Assets**, download
`EP2_HANDOFF_v2.zip` and `CHECKSUMS.sha256`, then run `sha256sum -c CHECKSUMS.sha256`
in that download directory before extracting. Use release assets, **not** GitHub's
automatic “Source code” ZIP. Read the package README, `GAPS.json` and
`HANDOFF_SPEC.md`; `EXPORTED_WITH_GAPS` is not artwork, factual, render or
publication approval. `K25_COMPARISON.json` contains the complete 36-entry proof;
`CLEANUP_AUDIT.tar.gz` contains acceptance trace ledgers and raw traces.

Maintainers rebuild offline from saved inputs, without provider calls:

```sh
# OUT must not already exist; setup dependencies as above first.
python3 -B TOOLCHAIN/SYSTEM/scripts/python/acceptance_rebuild.py --out OUT
```

This verifies the current ZIP, its unchanged pinned size/hash, every entry
against historical K25, and the independently recomputed fingerprint before
writing the release asset, checksum and comparison. Fixtures retain one
canonical WAV per project; duplicate historical paths exist only in temporary
copies. Old packages remain historical references, not live projects.

## New topic: Phase 1, start to handoff

Run from the repository root. Replace every example variable and prepare the
actual input files; these are not commands that invent research, reviews, or
consent. Each shot matches one sentence and each timed span is at most 30 seconds. Inspect `python3 -B TOOLCHAIN/run.py --help`, `python3 -B
TOOLCHAIN/run.py front --help`, and `python3 -B TOOLCHAIN/run.py front
SUBCOMMAND --help`. `front init` needs a new empty directory; never reuse or
relabel EP2. Each owner decision below must be an actual current message, not an
assumed approval. Stop on a failed check or denial.

```sh
PROJECT="$PWD/NEW_EPISODE"             # new, empty or nonexistent directory
SLUG="new-topic"                        # lowercase letters/digits and hyphens
EPISODE=3                              # positive episode number
python3 -B TOOLCHAIN/run.py front init "$PROJECT" --slug "$SLUG" --episode "$EPISODE"
python3 -B TOOLCHAIN/run.py front setup --verify
```

1. **Research scope and quota — OWNER INPUT; external API, potentially paid.**
   Prepare a topic-specific YouTube metadata-only config inside the project,
   including its database and export paths inside the project; store the API
   key in the environment or a private `.env` beside that config, never in a
   checkpoint. Planning is offline. Show the plan, reservation and possible
   costs to the owner; get an explicit current approval and quota at least the
   displayed reservation. Provider cost/billing authority is separate from
   the front record (`paid_services` is false); do not use a paid service on
   that record alone. Do not retry or expand the quota without new approval.

```sh
CONFIG="$PROJECT/research/config.yaml" # author this before planning
python3 -B TOOLCHAIN/run.py front research plan "$PROJECT" --config "$CONFIG"
# After the actual owner approval; set QUOTA_UNITS, OWNER_MESSAGE, INTENT_REF.
python3 -B TOOLCHAIN/run.py front consent "$PROJECT" --message "$OWNER_MESSAGE" --intent-ref "$INTENT_REF" --quota-units "$QUOTA_UNITS"
python3 -B TOOLCHAIN/run.py front research run "$PROJECT"
python3 -B TOOLCHAIN/run.py front research status "$PROJECT"
python3 -B TOOLCHAIN/run.py front research reference "$PROJECT"
```

2. **Topic and sources — OWNER INPUT.** Show candidates and have the owner
   select the topic, approve the research brief and limitations, and supply the
   requested full English competitor transcripts. Do not use watch pages as a
   transcript source. Compare the supplied files and collect source evidence;
   do not treat video titles as proof. If demand is not established, an
   `EDITORIAL_TEST` needs its own explicit owner permission. For that route,
   prepare a project-relative episode-specific JSON decision file (`EDITORIAL_DECISION`) with `run_key`, `scope` =
   `editorial-test-route`, `decision` = `ALLOW_EDITORIAL_TEST`,
   `topic_check_topic`, `exception`, and the real `owner_message_reference`
   beginning `current-chat:`; after the owner approves that exact document:

```sh
# Only for an owner-approved EDITORIAL_TEST; use the actual document and reference.
python3 -B TOOLCHAIN/run.py project record "$PROJECT" --file "$EDITORIAL_DECISION" --role user --scope editorial-test-route --intent-ref "$EDITORIAL_INTENT_REF"
```

   Use the returned record path/hash in the decision log. Build actual native
   topic-check evidence, transcript evidence, and an EpisodePack input directory;
   the required pack files are defined in `research_bridge.py` and
   `evidence_tools.py`; the saved EpisodePack in `tests/fixtures/ep2/FRONT/`
   is test evidence, not reusable evidence or approval. Use the original native
   gate and provenance when actually available, or the explicit owner-supplied
   transcript provenance route below. Never fabricate or relabel a native gate.
   After the owner-supplied transcript comparison is bound, record the actual
   owner-declared retrieval method and date (not an inferred source):

```sh
python3 -B TOOLCHAIN/run.py research owner-provenance "$PROJECT" --brief "$BRIEF" --date YYYY-MM-DD --retrieval-method 'owner copied from YouTube Show transcript'
```

   Carry `evidence/transcripts/OWNER_TRANSCRIPT_PROVENANCE.json` and the referenced
   exact transcript files into the pack. Put `Transcript origin: owner_supplied`
   in Validation and HANDOFF_README. The manifest binds the declared origin,
   selected video identities, dates and exact file SHA-256; it authenticates neither
   the owner nor transcript completeness. Other evidence and approval gates remain.
   The decision log must use the project-specific
   UNKNOWN accounting reference printed above, not invented zero history.
   Prepare topic-specific claims and draft JSON using the shapes illustrated by
   `tests/fixtures/ep2/FRONT/ledger-9d3e695a9c41a4f5/claims.json` and
   `tests/fixtures/ep2/FRONT/draft-EP2_R2a/spec.json`; source
   wording/status/limitations must match the pack ledger. Pack destination must
   be new and outside the input directory.

```sh
CLAIMS="$PROJECT/research/claims.json"; DRAFT="$PROJECT/research/draft.json"
PACK_INPUTS="$PROJECT/research/pack_inputs"; PACK="$PROJECT/research/EpisodePack.zip"
python3 -B TOOLCHAIN/run.py front ledger create "$PROJECT" --spec "$CLAIMS"
python3 -B TOOLCHAIN/SYSTEM/scripts/python/research_bridge.py pack "$PACK_INPUTS" "$PACK" --project "$PROJECT"
python3 -B TOOLCHAIN/SYSTEM/scripts/python/evidence_tools.py episode-check "$PACK" --project "$PROJECT"
python3 -B TOOLCHAIN/run.py front research bind "$PROJECT" --pack "$PACK"
python3 -B TOOLCHAIN/run.py front draft "$PROJECT" --spec "$DRAFT"
```

3. **Script review — OWNER INPUT.** Send the generated `OWNER_REVIEW_PACKET.json`,
   script, sources and retention report to the owner. Save their actual verbatim
   reply in a project-relative UTF-8 file; use the real reviewer identity (not
   the producer) and current message reference. A requested change is not an
   approval: revise and request review again. Only a genuine approval permits
   Text Lock.

```sh
python3 -B TOOLCHAIN/run.py front prepare-review "$PROJECT" --message-file owner-reply.txt --reviewer-id "$OWNER_ID" --intent-ref "$REVIEW_INTENT_REF" --out owner-answer.json
python3 -B TOOLCHAIN/run.py front review "$PROJECT" --answer "$PROJECT/owner-answer.json"
python3 -B TOOLCHAIN/run.py front text-lock "$PROJECT"
python3 -B TOOLCHAIN/run.py front audio "$PROJECT" export
```

4. **Narration and listening — OWNER INPUT; free tiers only.** The default
   route is Gemini TTS (`gemini-3.8-flash-tts`, Charon, `Investigative,
   conversational`) followed by Groq Whisper, selected before synthesis. After
   Text Lock/export, record the actual bounded owner consent, inspect the plan,
   and use its exact `consent_sha256`. The ASR ceiling is an upper bound; choose
   an appropriate value before approval. At most two TTS requests are permitted;
   no automatic retry, paid call, or provider/manual fallback is authorized.
   Put the API keys in the environment only for the authorized command.

```sh
python3 -B TOOLCHAIN/run.py front consent "$PROJECT" --message "$AUDIO_CONSENT_MESSAGE" --intent-ref "$AUDIO_INTENT_REF" --quota-units 0
python3 -B TOOLCHAIN/run.py front audio "$PROJECT" auto-plan --asr-max-requests 10
# After approval of that exact plan, set PLAN_HASH to its consent_sha256.
python3 -B TOOLCHAIN/run.py front audio "$PROJECT" auto-run --asr-max-requests 10 --confirm-plan "$PLAN_HASH"
```

   The explicit alternative is `front audio "$PROJECT" export --route owner_manual`;
   supply `OWNER_AUDIO/narration_master.wav`, `timing.json`, and `words.json`,
   then run `front audio "$PROJECT" intake --package OWNER_AUDIO` and
   `front audio "$PROJECT" align`. It is never a fallback after an API failure.

   Send the generated listening checkpoints to the owner. Only if they actually
   confirm every checkpoint passed, use `--all-pass` with their verbatim message;
   otherwise use `--results` with actual per-checkpoint results and resolve
   failures before proceeding. Never fabricate a listening pass.

```sh
python3 -B TOOLCHAIN/run.py front audio "$PROJECT" confirm --message "$ACTUAL_LISTENING_MESSAGE" --all-pass
```

5. **Directing and export — OWNER INPUT for supplied catalog/clearances and
   any new action consent.** Create `$PROJECT/DRAFT_SCRIPT_v2.md` with exact
   sentence-matched visual intents and supply `$PROJECT/PLATE_CATALOG.txt`.
   Create the read-only context in a new directory outside the project; author
   `$PROJECT/DIRECTING_INPUTS.json` from it according to
   `TOOLCHAIN/SYSTEM/contracts/handoff-v2/README.md`. Copy the project-relative
   `front_handoff_ledger.file` from `PROJECT.json` into `LEDGER_REL`.
   No pending plate is owner-cleared merely by export. Confirm the current owner
   consent covers export; if not, record a new actual bounded message first.

```sh
python3 -B TOOLCHAIN/SYSTEM/scripts/python/front_handoff_v2.py context --project "$PROJECT" --ledger "$LEDGER_REL" --out "$PWD/directing-context"
python3 -B TOOLCHAIN/run.py front consent "$PROJECT" --message "$EXPORT_CONSENT_MESSAGE" --intent-ref "$EXPORT_INTENT_REF" --quota-units 0
python3 -B TOOLCHAIN/run.py front doctor "$PROJECT"
python3 -B TOOLCHAIN/run.py front handoff "$PROJECT" --out "$PWD/handoffs"
# Use the actual ZIP path printed by the handoff command.
python3 -B TOOLCHAIN/SYSTEM/scripts/python/front_handoff_v2.py verify "$HANDOFF_ZIP"
```

Send the ZIP and its checksum to Studio, never a private key. Gaps, owner-reviewed timing and missing
plates remain explicit; export does not approve factual claims, artwork, render
or publication. After restoration/rebuild, obtain fresh consent; never carry a
grant forward.

New advisor? Start at docs/ADVISOR_START.md.
