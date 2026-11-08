> Scope: setup and commands. Active rules: docs/RULES.md.

# Kit Builder — Phase 1

Phase 1 ends at a checked Studio handoff; it does not render or publish video.
Active rules: `docs/RULES.md`; lessons: `TOOLCHAIN/RULES/experience-journal.jsonl`.
Current status: `docs/ADVISOR_HANDOFF.md`. See `STATUS.md`, `HANDOFF_SPEC.md`,
`KB_PLAYBOOK.md`, and `APPROVALS.md` for setup, interfaces and project context.

## Clone and acceptance

Authenticate to the private repository when prompted:

```sh
git clone --branch main https://github.com/mojeroshd/kit-builder.git KB_CLEAN
cd KB_CLEAN
```

Prerequisites: Linux x86_64, Python 3.13 with pip, Node 22+, npm and
ffmpeg/ffprobe and OpenSSL; installation and cloning require network access. Run the
bootstrap from the initial kit-builder clone:

```sh
python3 -B scripts/bootstrap_sandbox.py --token-file /path/to/owner-supplied-token-file
```

Omit `--token-file` when `/data/.kit-builder-secrets/setup-token` already
exists. `--workspace /absolute/existing/path` selects another sandbox root;
the command prints its resolved canonical paths. Both complete clones and the
external locked dependencies are under `kit-sandbox` there. It safely reuses an
existing owner-only token, never stores credentials in Git configuration, and
uses the local `Notion AI` identity by default (`--git-name` and `--git-email`
identify a different agent). When remote branch heads change, a rerun fetches the new tracking refs; with
unchanged inputs it leaves the workspace unchanged. Existing mismatched or partial
installations stop without deletion. The token belongs to the owner and is never deleted here.

The bootstrap cannot modify its parent shell: source the printed `activate.sh`
in each shell that uses the external Python and Node packages. To run Git with
command-scoped credentials, use the printed helper, for example:

```sh
python3 -B /data/kit-sandbox/kit-builder/scripts/bootstrap_sandbox.py git --repo kit-builder -- fetch origin
```

Use `--workspace` for a nondefault sandbox, and `--repo studio` for Studio.
The helper accepts only fetch, pull, push and ls-remote and only supplies the
credential to HTTPS github.com. Run acceptance from the prepared kit checkout:

```sh
source /data/kit-sandbox/activate.sh
cd /data/kit-sandbox/kit-builder
python3 -B TOOLCHAIN/run.py test
```

Studio inputs and provider credentials still require their own documented
verification and approvals; bootstrap does not authorize rendering or release.

The optional no-cost credential check uses the same honest provider transport and
sends one models-list request, with no retries or audio. Supply the respective key
in the process environment, never as a command argument:

```sh
python3 -B scripts/provider_models_check.py gemini --model gemini-3.8-flash-tts
python3 -B scripts/provider_models_check.py groq --model whisper-large-v3
```

A models-list success does not establish the account tier or remaining quota.

Acceptance runs the currently registered suites and an offline EP2 rebuild in a temporary copy. It
verifies the new handoff and compares its SHA-256 and size to the pinned
document-only baseline in `docs/BASELINES.md`. The original owner-supplied K25
sample is retained in `tests/fixtures/handoffs/EP2_HANDOFF_K25.zip`;
`tests/fixtures/handoffs/EP2_HANDOFF_PRE_K25.zip` is the earlier pre-K25 sample.
Acceptance also compares all 36 entries to historical K25, independently checks
the fingerprint, and allows only the README/manifest differences documented in
`docs/BASELINES.md`. See `tests/fixtures/README.md` and `docs/CLEANUP.md`. No paid API is called
by the check. For the historical full selection, `python3 -B TOOLCHAIN/run.py test
--legacy`; see `docs/ADVISOR_HANDOFF.md` for the current status.

## Handoff releases

Studio accepts handoffs through the current pinned Consumer verification in
[`HANDOFF_SPEC.md`](HANDOFF_SPEC.md). The frozen
[EP2 handoff v2](https://github.com/mojeroshd/kit-builder/releases/tag/ep2-handoff-v2)
is a historical release; do not replace it. Release assets, not automatic source
ZIPs, carry the verified packages. Export is not factual, artwork, render or
publication approval.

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

Current implementation note: numeric quota grants and the audio plan request ceiling
are still required by code. Their interaction with the standing provider decision is
backlog in `PROJECT.md`; do not bypass the existing controls.

Run from the repository root. Replace every example variable and prepare the
actual input files; these are not commands that invent research, reviews, or
consent. Each shot matches one sentence and each timed span is at most 30 seconds. Inspect `python3 -B TOOLCHAIN/run.py --help`, `python3 -B
TOOLCHAIN/run.py front --help`, and `python3 -B TOOLCHAIN/run.py front
SUBCOMMAND --help`. `front init` needs a new empty directory; never reuse or
relabel EP2. Each owner decision below must be an actual current message, not an
assumed approval. On a failed check, follow C04–C06: continue safe discovery without bypassing any gate, and stop at a real refusal or denial.

```sh
PROJECT="$PWD/NEW_EPISODE"             # new, empty or nonexistent directory
SLUG="new-topic"                        # lowercase letters/digits and hyphens
EPISODE=3                              # positive episode number
python3 -B TOOLCHAIN/run.py front init "$PROJECT" --slug "$SLUG" --episode "$EPISODE"
python3 -B TOOLCHAIN/run.py front setup --verify
```

1. **Research scope and quota — OWNER INPUT; free-tier external API only.**
   Prepare a topic-specific YouTube metadata-only config inside the project,
   including its database and export paths inside the project; store the API
   key in the environment or a private `.env` beside that config, never in a
   checkpoint. Planning is offline. Obtain the required current approval of the
   research scope. The agent uses the kit's documented per-run caps without
   asking the owner, never above the provider's free-tier daily limit. The current code still
   requires a numeric grant covering the reservation; if its approval gate cannot
   be satisfied without asking the owner to approve that amount, stop and record
   the gap in the `PROJECT.md` Backlog. Do not bypass the gate or retry automatically.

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
   select the topic and approve the research brief and limitations. Select at
   most three competitor videos and send the owner one message with their URLs,
   titles, channels and durations; wait for their full transcript files. Label
   them `owner_supplied`. Do not download YouTube captions or transcripts or use
   watch pages as a transcript source yourself. Collect comments and compare the
   supplied transcripts and other available evidence;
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
   owner-declared retrieval method and supply date (when the owner gave the file to the kit, not the original download date):

```sh
python3 -B TOOLCHAIN/run.py research owner-provenance "$PROJECT" --brief "$BRIEF" --supply-date YYYY-MM-DD --retrieval-method 'owner copied from YouTube Show transcript'
```

   Use the exact value `unknown (owner-stated)` for `--original-download-date` only if the owner says it is unknown; quote it in the shell. Omit that option if not stated. The legacy `--date` option is an alias for the supply date.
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
   wording/status/limitations must match the pack ledger. Every SUPPORTED claim
   needs a source ID and a source locator containing `exact quote: ` followed by
   non-whitespace quotation text; bind a valid EpisodePack with eligible captured sources
   before creating a draft or recording its review. Pack destination must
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

If only a previously reviewed claim ledger’s source fields were corrected, keep the old ledger and approvals unchanged, bind the corrected pack, then run `front draft "$PROJECT" --spec "$DRAFT" --source-rebind-from FRONT/ledger-OLD/claims.json` with the actual project-relative old ledger path. This creates a fresh full owner-review packet while preserving the exact script; no prior review is carried.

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
   Text Lock/export, record the actual current owner consent, inspect the plan,
   and use its exact `consent_sha256`. The agent uses the documented per-run ASR
   cap without asking the owner, never above the provider's free-tier daily limit.
   The existing exact-plan approval includes that ceiling; its interaction with
   the standing decision is tracked in the `PROJECT.md` Backlog. Do not bypass
   the existing gate. At most two TTS requests are permitted;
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

5. **Directing and export.** Phase 1 supplies an exact sentence-matched
   `visual_intent` for each shot; Studio alone sources, clears and verifies
   assets. Never ask for or prepare an image or asset list. Use the current v3.1
   exporter and verifier described by the handoff specification and follow
   `docs/RULES.md` for consent and asset responsibilities.

Send a verified ZIP and its checksum to Studio, never a private key. Gaps and owner-reviewed timing remain explicit; export does not approve factual claims, artwork, render or publication. After restoration/rebuild, obtain fresh consent; never carry a
grant forward.

New advisor? Start at docs/ADVISOR_START.md.
