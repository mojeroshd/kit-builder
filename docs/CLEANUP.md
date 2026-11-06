> Historical record: this cleanup report preserves past observations and evidence.

# Evidence-based Phase 1 repository cleanup

Date: 2026-11-04 UTC. Starting main: `7857068ec7d08edec7947d5bec14df45e82e5750` (the accepted baseline code is from `cfe9208`).
Scope: remove unused episode/Studio data, centralize fixtures, keep accepted bytes,
and distribute the current handoff as a GitHub Release. No provider calls,
new episode, artwork, rendering or video publication is authorized by this audit.

## Measurement and decision method

Before edits, the documented pinned setup command and `python3 -B TOOLCHAIN/run.py test`
passed **13 suites / 540 tests**, zero failures/errors/skips, plus the offline
EP2 rebuild. Acceptance was traced under Linux `strace -f -yy` with successful
`open/openat`, `read/pread64/readv`, and working-directory calls. The complete
unique-path ledger is [`audit/acceptance-before-reads.tsv`](audit/acceptance-before-reads.tsv):
**8,622 paths**, including **5,062 with observed positive reads**.
It includes repository, dependency, OS and disposable-project files, not just
repository matches. Readable opens conservatively include mmap/sendfile sources
and directories; opening/copying a whole tree alone does not prove fixture use.
`read_bytes` counts observed positive reads, not unique file size. No file was
removed merely because it was not imported: Phase 1 code/docs/contracts and test
sources are retained; unused data and standalone Studio visual assets are the
removal targets. Required saved-project files were identified by actual reads
in the source project and in its known relocated/rebuild copies (not arbitrary
synthetic-test suffix matches), then verified by acceptance after reduction.

The old blanket `copytree` opened unused files. Those incidental opens are not
semantic fixture consumption. In particular, required timing, words and listening
JSON under `04_REMOTION_EPISODE/` stay as immutable Phase 1 evidence; unconsumed
host TS/JS source and runtime files do not. All moved files were checked against
their pre-cleanup SHA-256. No history was rewritten. Removed bytes remain at
`cfe9208` in Git history and the owner's archives. Restoring a file is possible
with `git show cfe9208:PATH` (redirect to a destination of your choice).

Raw before/after traces, full test reports, setup logs and machine-readable ledgers
are included in `CLEANUP_AUDIT.tar.gz` on the
[release](https://github.com/mojeroshd/kit-builder/releases/tag/ep2-handoff-v2).
The shipped parser `TOOLCHAIN/tests/trace_file_reads.py TRACE OUTPUT.jsonl`
reproduces the unique-path read/open summary. System and temporary paths are
recorded as observed; they are not portable fixture dependencies.

## Every original top-level item

| Item | Original tracked bytes | Classification and disposition |
| --- | ---: | --- |
| `.gitignore` | 1170 | Phase 1 code/docs/configuration: retained; current instructions/references updated where needed. |
| `APPROVALS.md` | 2341 | Phase 1 code/docs/configuration: retained; current instructions/references updated where needed. |
| `CHANNEL_CONCEPT_EN.txt` | 2761 | Phase 1 code/docs/configuration: retained; current instructions/references updated where needed. |
| `CURRENT_STATE.md` | 5021 | Phase 1 code/docs/configuration: retained; current instructions/references updated where needed. |
| `DISTRIBUTION.json` | 354 | Phase 1 code/docs/configuration: retained; current instructions/references updated where needed. |
| `EPISODE_2` | 105630318 | Test fixture: retain only consumed evidence in `tests/fixtures/ep2/`; remove unused episode/Studio/intake data and duplicate WAVs. |
| `HANDOFF_RUN-20261102-standard-oil-ig-farben-e2_3abfc04f14a0902a.zip` | 19477088 | Test fixture: move unchanged to `tests/fixtures/handoffs/EP2_HANDOFF_PRE_K25.zip`; still read by directing regression tests. |
| `HANDOFF_SPEC.md` | 18154 | Phase 1 code/docs/configuration: retained; current instructions/references updated where needed. |
| `KB_PLAYBOOK.md` | 2947 | Phase 1 code/docs/configuration: retained; current instructions/references updated where needed. |
| `LESSONS.md` | 2831 | Phase 1 code/docs/configuration: retained; current instructions/references updated where needed. |
| `PROJECT.md` | 3887 | Phase 1 code/docs/configuration: retained; current instructions/references updated where needed. |
| `README.md` | 10512 | Phase 1 code/docs/configuration: retained; current instructions/references updated where needed. |
| `START.md` | 28 | Phase 1 code/docs/configuration: retained; current instructions/references updated where needed. |
| `START_HERE.md` | 28 | Phase 1 code/docs/configuration: retained; current instructions/references updated where needed. |
| `START_HERE_FA.md` | 49 | Phase 1 code/docs/configuration: retained; current instructions/references updated where needed. |
| `STATUS.md` | 142 | Phase 1 code/docs/configuration: retained; current instructions/references updated where needed. |
| `TOOLCHAIN` | 12392147 | Phase 1 code/docs/contracts and test sources retained (including quarantined compatibility code); move 3 consumed review fixtures and remove unconsumed fixture data plus 14 unused Studio image/font assets. |
| `docs` | 20907935 | Phase 1 documentation / historical audit evidence retained; move historical K25 archive into fixture history and consume it in the strengthened rebuild comparison. |
| `kreuger_checkpoint` | 50827951 | Test fixture: move consumed evidence to `tests/fixtures/kreuger/`; remove duplicate host WAV (materialized only in tests). |

`.git/` is repository metadata, not a tracked payload or fixture; it retains old
objects by design. New `tests/` contains the centralized fixtures and their
purpose README, not new Studio runtime code. Ignored `test-deps/`, caches and
build outputs are setup/generated state and are excluded from size comparisons.

## Every original file over 1,000,000 bytes

| Original path | Bytes | Classification / action |
| --- | ---: | --- |
| `kreuger_checkpoint/PROJECT/04_REMOTION_EPISODE/public/audio/narration.wav` | 25196516 | Unused → removed: duplicate WAV; materialized from canonical master only in disposable tests. |
| `kreuger_checkpoint/PROJECT/audio/owner/narration_master.wav` | 25196516 | Test fixture → `tests/fixtures/kreuger/audio/owner/narration_master.wav` (byte-identical). |
| `docs/history/EP2_HANDOFF_K25.zip` | 19632930 | Test fixture → `tests/fixtures/handoffs/EP2_HANDOFF_K25.zip` (byte-identical). |
| `HANDOFF_RUN-20261102-standard-oil-ig-farben-e2_3abfc04f14a0902a.zip` | 19477088 | Test fixture → `tests/fixtures/handoffs/EP2_HANDOFF_PRE_K25.zip` (byte-identical). |
| `EPISODE_2/04_REMOTION_EPISODE/public/audio/narration.wav` | 19012196 | Unused → removed: duplicate WAV; materialized from canonical master only in disposable tests. |
| `EPISODE_2/OWNER_AUDIO/narration_master.wav` | 19012196 | Unused → removed: not read by acceptance (incidental copy opens are not semantic use). |
| `EPISODE_2/OWNER_AUDIO_81/narration_master.wav` | 19012196 | Unused → removed: not read by acceptance (incidental copy opens are not semantic use). |
| `EPISODE_2/audio/owner/narration_master.wav` | 19012196 | Test fixture → `tests/fixtures/ep2/audio/owner/narration_master.wav` (byte-identical). |
| `EPISODE_2/OWNER_AUDIO/narration_asr.wav` | 12670764 | Unused → removed: not read by acceptance (incidental copy opens are not semantic use). |
| `EPISODE_2/OWNER_AUDIO_81/narration_asr.wav` | 12670764 | Unused → removed: not read by acceptance (incidental copy opens are not semantic use). |
| `TOOLCHAIN/tests/fixtures/round2/authorized-source-deltas.json` | 1316618 | Unused → removed: not read by acceptance (incidental copy opens are not semantic use). |

The cleaned payload has four files over 1,000,000 bytes: two canonical WAVs and
two pinned historical handoff ZIPs, all acceptance fixtures. Historical archives
are immutable byte-level regression evidence; their embedded audio is not a
second editable standalone master. All standalone master WAV duplicates are gone.
No new data file over 1 MB was added.

## Fixture relocations (every retained original path)

Each destination's uncompressed bytes and SHA-256 equal the original. `projects.json`
maps required host WAV aliases to the sole canonical master; only disposable
copies acquire those aliases. No symlinks or evidence/path rebindings are used.

| Original path | Bytes | Destination |
| --- | ---: | --- |
| `EPISODE_2/.ledger/reviews/d4cc01a285af5e7c57c976fd267a7b836505478ad58cdf44695ee84271b79c18.json` | 1559 | `tests/fixtures/ep2/.ledger/reviews/d4cc01a285af5e7c57c976fd267a7b836505478ad58cdf44695ee84271b79c18.json` |
| `EPISODE_2/04_REMOTION_EPISODE/out/owner-listening/LISTENING_CHECKPOINTS.json` | 7427 | `tests/fixtures/ep2/04_REMOTION_EPISODE/out/owner-listening/LISTENING_CHECKPOINTS.json` |
| `EPISODE_2/04_REMOTION_EPISODE/out/owner-listening/RECORD.json` | 5396 | `tests/fixtures/ep2/04_REMOTION_EPISODE/out/owner-listening/RECORD.json` |
| `EPISODE_2/04_REMOTION_EPISODE/out/owner-listening/timing_report.imported.json` | 7803 | `tests/fixtures/ep2/04_REMOTION_EPISODE/out/owner-listening/timing_report.imported.json` |
| `EPISODE_2/04_REMOTION_EPISODE/src/data/timing.json` | 21654 | `tests/fixtures/ep2/04_REMOTION_EPISODE/src/data/timing.json` |
| `EPISODE_2/04_REMOTION_EPISODE/src/data/words.json` | 143628 | `tests/fixtures/ep2/04_REMOTION_EPISODE/src/data/words.json` |
| `EPISODE_2/AUDIO_HANDOFF/NARRATION_EXPORT.json` | 12843 | `tests/fixtures/ep2/AUDIO_HANDOFF/NARRATION_EXPORT.json` |
| `EPISODE_2/AUDIO_HANDOFF/NARRATION_SCRIPT.txt` | 6952 | `tests/fixtures/ep2/AUDIO_HANDOFF/NARRATION_SCRIPT.txt` |
| `EPISODE_2/AUDIO_HANDOFF/NARRATION_SHOTS.json` | 11472 | `tests/fixtures/ep2/AUDIO_HANDOFF/NARRATION_SHOTS.json` |
| `EPISODE_2/AUDIO_HANDOFF/spans.json` | 11877 | `tests/fixtures/ep2/AUDIO_HANDOFF/spans.json` |
| `EPISODE_2/DIRECTING_INPUTS.json` | 129277 | `tests/fixtures/ep2/DIRECTING_INPUTS.json` |
| `EPISODE_2/DRAFT_SCRIPT_v2.md` | 9451 | `tests/fixtures/ep2/DRAFT_SCRIPT_v2.md` |
| `EPISODE_2/FRONT/PORTABLE_BINDINGS.json` | 341 | `tests/fixtures/ep2/FRONT/PORTABLE_BINDINGS.json` |
| `EPISODE_2/FRONT/draft-EP2_R2a/OWNER_REVIEW_PACKET.json` | 1523 | `tests/fixtures/ep2/FRONT/draft-EP2_R2a/OWNER_REVIEW_PACKET.json` |
| `EPISODE_2/FRONT/draft-EP2_R2a/RETENTION_REPORT.json` | 4461 | `tests/fixtures/ep2/FRONT/draft-EP2_R2a/RETENTION_REPORT.json` |
| `EPISODE_2/FRONT/draft-EP2_R2a/script.audit.json` | 777 | `tests/fixtures/ep2/FRONT/draft-EP2_R2a/script.audit.json` |
| `EPISODE_2/FRONT/draft-EP2_R2a/script.duration-plan.json` | 2630 | `tests/fixtures/ep2/FRONT/draft-EP2_R2a/script.duration-plan.json` |
| `EPISODE_2/FRONT/draft-EP2_R2a/script.md` | 7288 | `tests/fixtures/ep2/FRONT/draft-EP2_R2a/script.md` |
| `EPISODE_2/FRONT/draft-EP2_R2a/script.text-lock.json` | 437 | `tests/fixtures/ep2/FRONT/draft-EP2_R2a/script.text-lock.json` |
| `EPISODE_2/FRONT/draft-EP2_R2a/spec.json` | 35434 | `tests/fixtures/ep2/FRONT/draft-EP2_R2a/spec.json` |
| `EPISODE_2/FRONT/handoff-ledger-72fcb523e38fd62a78c0e6a8fd29326a6ac1f75a580b4898b26743f1d65d1bb0/claims.csv` | 44669 | `tests/fixtures/ep2/FRONT/handoff-ledger-72fcb523e38fd62a78c0e6a8fd29326a6ac1f75a580b4898b26743f1d65d1bb0/claims.csv` |
| `EPISODE_2/FRONT/ledger-9d3e695a9c41a4f5/claims.csv` | 12303 | `tests/fixtures/ep2/FRONT/ledger-9d3e695a9c41a4f5/claims.csv` |
| `EPISODE_2/FRONT/ledger-9d3e695a9c41a4f5/claims.json` | 15060 | `tests/fixtures/ep2/FRONT/ledger-9d3e695a9c41a4f5/claims.json` |
| `EPISODE_2/FRONT/research-e8e38ced661516b58c79/EpisodePack.zip` | 77959 | `tests/fixtures/ep2/FRONT/research-e8e38ced661516b58c79/EpisodePack.zip` |
| `EPISODE_2/FRONT/reviews/7f83183b92488e9d3e1d709bb7f5c40fb031ec455220662dcba230002aa6f493/review.json` | 2338 | `tests/fixtures/ep2/FRONT/reviews/7f83183b92488e9d3e1d709bb7f5c40fb031ec455220662dcba230002aa6f493/review.json` |
| `EPISODE_2/K25_OWNER_REQUEST.txt` | 2764 | `tests/fixtures/ep2/K25_OWNER_REQUEST.txt` |
| `EPISODE_2/PLATE_CATALOG.txt` | 3498 | `tests/fixtures/ep2/PLATE_CATALOG.txt` |
| `EPISODE_2/PROJECT.json` | 2525 | `tests/fixtures/ep2/PROJECT.json` |
| `EPISODE_2/STATE.json` | 2822 | `tests/fixtures/ep2/STATE.json` |
| `EPISODE_2/audio/AUDIO_INTAKE_RECEIPT.json` | 1351 | `tests/fixtures/ep2/audio/AUDIO_INTAKE_RECEIPT.json` |
| `EPISODE_2/audio/owner/narration_master.wav` | 19012196 | `tests/fixtures/ep2/audio/owner/narration_master.wav` |
| `EPISODE_2/audio/owner/timing.json` | 21587 | `tests/fixtures/ep2/audio/owner/timing.json` |
| `EPISODE_2/research/owner/editorial_exception.json` | 541 | `tests/fixtures/ep2/research/owner/editorial_exception.json` |
| `HANDOFF_RUN-20261102-standard-oil-ig-farben-e2_3abfc04f14a0902a.zip` | 19477088 | `tests/fixtures/handoffs/EP2_HANDOFF_PRE_K25.zip` |
| `TOOLCHAIN/tests/fixtures/ctc_review_axes/annotations.json` | 830 | `tests/fixtures/ctc_review_axes/annotations.json` |
| `TOOLCHAIN/tests/fixtures/ctc_review_axes/retained_notes.json` | 3477 | `tests/fixtures/ctc_review_axes/retained_notes.json` |
| `TOOLCHAIN/tests/fixtures/ctc_review_axes/saved_report.json` | 33083 | `tests/fixtures/ctc_review_axes/saved_report.json` |
| `docs/history/EP2_HANDOFF_K25.zip` | 19632930 | `tests/fixtures/handoffs/EP2_HANDOFF_K25.zip` |
| `kreuger_checkpoint/PROJECT/01_SCRIPT.duration-plan.json` | 5672 | `tests/fixtures/kreuger/01_SCRIPT.duration-plan.json` |
| `kreuger_checkpoint/PROJECT/01_SCRIPT.md` | 11592 | `tests/fixtures/kreuger/01_SCRIPT.md` |
| `kreuger_checkpoint/PROJECT/01_SCRIPT.text-lock.json` | 460 | `tests/fixtures/kreuger/01_SCRIPT.text-lock.json` |
| `kreuger_checkpoint/PROJECT/04_REMOTION_EPISODE/out/owner-listening/LISTENING_CHECKPOINTS.json` | 10438 | `tests/fixtures/kreuger/04_REMOTION_EPISODE/out/owner-listening/LISTENING_CHECKPOINTS.json` |
| `kreuger_checkpoint/PROJECT/04_REMOTION_EPISODE/out/owner-listening/RECORD.json` | 4561 | `tests/fixtures/kreuger/04_REMOTION_EPISODE/out/owner-listening/RECORD.json` |
| `kreuger_checkpoint/PROJECT/04_REMOTION_EPISODE/out/owner-listening/timing_report.imported.json` | 23934 | `tests/fixtures/kreuger/04_REMOTION_EPISODE/out/owner-listening/timing_report.imported.json` |
| `kreuger_checkpoint/PROJECT/04_REMOTION_EPISODE/src/data/timing.json` | 13653 | `tests/fixtures/kreuger/04_REMOTION_EPISODE/src/data/timing.json` |
| `kreuger_checkpoint/PROJECT/04_REMOTION_EPISODE/src/data/words.json` | 164580 | `tests/fixtures/kreuger/04_REMOTION_EPISODE/src/data/words.json` |
| `kreuger_checkpoint/PROJECT/AUDIO_HANDOFF/NARRATION_EXPORT.json` | 11800 | `tests/fixtures/kreuger/AUDIO_HANDOFF/NARRATION_EXPORT.json` |
| `kreuger_checkpoint/PROJECT/AUDIO_HANDOFF/NARRATION_SCRIPT.txt` | 8915 | `tests/fixtures/kreuger/AUDIO_HANDOFF/NARRATION_SCRIPT.txt` |
| `kreuger_checkpoint/PROJECT/AUDIO_HANDOFF/spans.json` | 9720 | `tests/fixtures/kreuger/AUDIO_HANDOFF/spans.json` |
| `kreuger_checkpoint/PROJECT/Episode_Claim_Ledger_KREUGER_R3.csv` | 146277 | `tests/fixtures/kreuger/Episode_Claim_Ledger_KREUGER_R3.csv` |
| `kreuger_checkpoint/PROJECT/PROJECT.json` | 1787 | `tests/fixtures/kreuger/PROJECT.json` |
| `kreuger_checkpoint/PROJECT/STATE.json` | 2194 | `tests/fixtures/kreuger/STATE.json` |
| `kreuger_checkpoint/PROJECT/audio/AUDIO_INTAKE_RECEIPT.json` | 1288 | `tests/fixtures/kreuger/audio/AUDIO_INTAKE_RECEIPT.json` |
| `kreuger_checkpoint/PROJECT/audio/owner/narration_master.wav` | 25196516 | `tests/fixtures/kreuger/audio/owner/narration_master.wav` |
| `kreuger_checkpoint/PROJECT/audio/owner/timing.json` | 13621 | `tests/fixtures/kreuger/audio/owner/timing.json` |
| `kreuger_checkpoint/PROJECT/reviews/CHECKPOINT_B_OWNER_HUMAN_R3.json` | 4427 | `tests/fixtures/kreuger/reviews/CHECKPOINT_B_OWNER_HUMAN_R3.json` |

## Removed paths (every deleted file, not relocated files)

**222 files; 116,909,771 bytes removed.** Empty directories disappear with their contents.

| Removed path | Bytes | Evidence / reason |
| --- | ---: | --- |
| `EPISODE_2/.ledger/research-stage/brief-06f22de325988f4c0fca44888c69949d37a2f0ad7443274643e67b9f43980d18.md` | 1978 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/.ledger/research-stage/brief-8451b2d064781f514e36a916353186c188ea65e6cadd06de5b13c01ce582feda.md` | 315 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/.ledger/research-stage/brief-d300fac2a040a7c847d5e15ab7e905521a8ce8e34487990d22094b466b180559.md` | 1507 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/.ledger/research-stage/brief-d548d1a223664cb8435dfb355b3e8cf1c74ba4ddf5b66fb53c243a0ebb8a56e1.md` | 2450 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/04_REMOTION_EPISODE/public/audio/narration.wav` | 19012196 | duplicate WAV; materialized from canonical master only in disposable tests |
| `EPISODE_2/04_REMOTION_EPISODE/src/data/meta.json` | 161 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/04_REMOTION_EPISODE/src/data/timing.estimated.json` | 21654 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/AUDIO_HANDOFF/TTS_REQUEST_PLAN.json` | 7091 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/AUDIO_HANDOFF/VOICE_DIRECTION.txt` | 51 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/AUDIO_HANDOFF/WEB_APP/spans.json` | 11877 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/AUDIO_HANDOFF/speech_metadata.json` | 156 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/DIRECTING_VALIDATION_K25.json` | 433 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/DRAFT_SCRIPT.md` | 9267 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/Episode_Research_Brief_STANDARD_OIL_E2.md` | 2586 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/FRONT/draft-EP2_R1/MECHANICAL_DIFF.json` | 68 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/FRONT/draft-EP2_R1/OWNER_REVIEW_PACKET.json` | 1523 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/FRONT/draft-EP2_R1/README.md` | 229 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/FRONT/draft-EP2_R1/RETENTION_REPORT.json` | 3923 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/FRONT/draft-EP2_R1/script.duration-plan.json` | 3912 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/FRONT/draft-EP2_R1/script.md` | 7685 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/FRONT/draft-EP2_R1/spec.json` | 32285 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/FRONT/draft-EP2_R2/MECHANICAL_DIFF.json` | 68 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/FRONT/draft-EP2_R2/OWNER_REVIEW_PACKET.json` | 1523 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/FRONT/draft-EP2_R2/README.md` | 229 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/FRONT/draft-EP2_R2/RETENTION_REPORT.json` | 4460 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/FRONT/draft-EP2_R2/script.duration-plan.json` | 2630 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/FRONT/draft-EP2_R2/script.md` | 7315 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/FRONT/draft-EP2_R2/spec.json` | 35461 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/FRONT/draft-EP2_R2a/MECHANICAL_DIFF.json` | 68 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/FRONT/draft-EP2_R2a/README.md` | 229 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/FRONT/ledger-1745d04c6edf5489/claims.csv` | 9271 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/FRONT/ledger-1745d04c6edf5489/claims.json` | 11232 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/FRONT/ledger-69b7b5c6e108794e/claims.csv` | 9000 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/FRONT/ledger-69b7b5c6e108794e/claims.json` | 10963 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/FRONT/listening-59cacc5305127c9500b697ac41cf46e7ff28a67d6bb83ce4c8cc5d1ca15fb944/timing_report.json` | 7803 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/FRONT/previous-4-shot-audio/04_REMOTION_EPISODE/src/data/timing.json` | 8276 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/FRONT/previous-4-shot-audio/04_REMOTION_EPISODE/src/data/words.json` | 142960 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/FRONT/previous-4-shot-audio/AUDIO_HANDOFF/NARRATION_EXPORT.json` | 8175 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/FRONT/previous-4-shot-audio/AUDIO_HANDOFF/NARRATION_SHOTS.json` | 7189 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/FRONT/previous-4-shot-audio/AUDIO_HANDOFF/spans.json` | 7209 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/FRONT/previous-4-shot-audio/STATE.json` | 1337 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/FRONT/previous-4-shot-audio/audio/ALIGNMENT_REPORT.json` | 29611 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/FRONT/previous-4-shot-audio/audio/AUDIO_INTAKE_RECEIPT.json` | 1289 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/FRONT/previous-4-shot-audio/audio/AUDIO_INTAKE_REPORT.json` | 1406 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/FRONT/previous-4-shot-audio/audio/LISTENING_CHECKPOINTS.json` | 11886 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/FRONT/previous-4-shot-audio/audio/owner/groq_raw.json` | 16450 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/FRONT/previous-4-shot-audio/audio/owner/timing.json` | 8209 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/FRONT/previous-4-shot-audio/audio/owner/timing_report.json` | 17075 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/FRONT/previous-4-shot-audio/audio/owner/words.json` | 142960 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/FRONT/previous-4-shot-audio/transition.json` | 733 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/FRONT/research-19d96499b6da7a33ab21/EpisodePack.zip` | 76543 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/FRONT/research-19d96499b6da7a33ab21/INSPECTION.json` | 2513 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/FRONT/research-e8e38ced661516b58c79/INSPECTION.json` | 2513 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/FRONT_LATEST_CHECKPOINT.json` | 842 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/FRONT_STAGE_HANDOFF.md` | 564 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/OWNER_AUDIO/check.srt` | 13321 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/OWNER_AUDIO/groq_raw.json` | 16450 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/OWNER_AUDIO/narration_asr.wav` | 12670764 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/OWNER_AUDIO/narration_master.wav` | 19012196 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/OWNER_AUDIO/timing.json` | 8209 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/OWNER_AUDIO/timing_report.json` | 17075 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/OWNER_AUDIO/words.json` | 142960 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/OWNER_AUDIO_81/check.srt` | 13321 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/OWNER_AUDIO_81/groq_raw.json` | 16469 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/OWNER_AUDIO_81/narration_asr.wav` | 12670764 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/OWNER_AUDIO_81/narration_master.wav` | 19012196 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/OWNER_AUDIO_81/timing.json` | 21587 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/OWNER_AUDIO_81/timing_report.json` | 12590 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/OWNER_AUDIO_81/words.json` | 143628 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/OWNER_AUDIO_STEPS.md` | 3069 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/RESEARCH_BRIEF.md` | 3479 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/RESEARCH_DB_ARCHIVE.json` | 359 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/UNMATCHED_WORDS_K25.txt` | 1082 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/audio/ALIGNMENT_REPORT.json` | 38687 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/audio/AUDIO_INTAKE_REPORT.json` | 1406 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/audio/LISTENING_CHECKPOINTS.json` | 7487 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/audio/owner/groq_raw.json` | 16469 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/audio/owner/timing_report.json` | 12590 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/audio/owner/words.json` | 143628 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/evidence/transcripts/Xe5aQKKGSMs.en.srt` | 44362 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/evidence/transcripts/r9UOttanCmA.en.srt` | 43061 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/evidence/transcripts/r9UOttanCmA.en.vtt` | 197698 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/evidence/youtube/comparison.json` | 2542 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/evidence/youtube/ku2_selected_metadata.json` | 2739 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/research/CLAIMS_SPEC.json` | 11232 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/research/CLAIMS_SPEC_V2.json` | 15060 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/research/DRAFT_RUN_RESULT.json` | 267 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/research/DRAFT_SOURCE.txt` | 8605 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/research/DRAFT_SOURCE_V2.txt` | 8607 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/research/DRAFT_SPEC.json` | 32285 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/research/DRAFT_SPEC_V2.json` | 35434 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/research/EPISODE_PACK_CHECK.json` | 2513 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/research/Episode_Pack_standard-oil-ig-farben_E2.zip` | 76543 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/research/Episode_Pack_standard-oil-ig-farben_E2_v2.zip` | 77959 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/research/OWNER_TOPIC_AND_COMPETITORS.md` | 1234 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/research/PACK_CONTRACT_BLOCKER.json` | 584 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/research/PACK_STATUS.md` | 1606 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/research/VISUAL_INTENT.json` | 2117 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/research/VISUAL_INTENT_V2.json` | 2422 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/research/make_draft.py` | 4534 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/research/make_pack_inputs_v2.py` | 11222 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/research/native_owner_gate.mjs` | 4072 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/research/native_owner_import/OFFLINE_IMPORT_RECEIPT.json` | 1149 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/research/native_owner_import/manifest.json` | 1164 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/research/native_owner_import/transcript_gate.json` | 841 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/research/native_owner_import/videos/Xe5aQKKGSMs/metadata.json` | 181 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/research/native_owner_import/videos/Xe5aQKKGSMs/transcript.json` | 364541 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/research/native_owner_import/videos/Xe5aQKKGSMs/transcript_manifest.json` | 1030 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/research/native_owner_import/videos/r9UOttanCmA/metadata.json` | 208 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/research/native_owner_import/videos/r9UOttanCmA/transcript.json` | 726913 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/research/native_owner_import/videos/r9UOttanCmA/transcript_manifest.json` | 1030 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/research/owner/OWNER_MESSAGE_EP2_R2a.txt` | 8 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/research/owner/actual-owner-answer-EP2_R2a.json` | 1523 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/research/owner/brief_approval.json` | 335 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/research/pack_inputs/Episode_Claim_Ledger_standard-oil-ig-farben_E2.csv` | 11069 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/research/pack_inputs/Episode_Decision_Log_standard-oil-ig-farben_E2.md` | 4410 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/research/pack_inputs/Episode_Research_Brief_standard-oil-ig-farben_E2.md` | 9672 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/research/pack_inputs/Episode_Research_standard-oil-ig-farben_E2.md` | 4090 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/research/pack_inputs/Episode_Validation_standard-oil-ig-farben_E2.md` | 478 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/research/pack_inputs/HANDOFF_README.md` | 293 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/research/pack_inputs/evidence/topic_check/manifest.json` | 1151 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/research/pack_inputs/evidence/topic_check/topic_check.csv` | 540 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/research/pack_inputs/evidence/transcripts/Xe5aQKKGSMs.en.srt` | 44362 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/research/pack_inputs/evidence/transcripts/r9UOttanCmA.en.vtt` | 197698 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/research/pack_inputs/evidence/youtube/comparison.json` | 2542 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/research/pack_inputs/evidence/youtube/ku2_selected_metadata.json` | 2739 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/research/pack_inputs/native/TRANSCRIPT_PROVENANCE.json` | 709 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/research/pack_inputs/native/transcript_gate.json` | 841 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/research/pack_inputs_v2/Episode_Claim_Ledger_standard-oil-ig-farben_E2.csv` | 14745 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/research/pack_inputs_v2/Episode_Decision_Log_standard-oil-ig-farben_E2.md` | 4410 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/research/pack_inputs_v2/Episode_Research_Brief_standard-oil-ig-farben_E2.md` | 10345 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/research/pack_inputs_v2/Episode_Research_standard-oil-ig-farben_E2.md` | 5520 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/research/pack_inputs_v2/Episode_Validation_standard-oil-ig-farben_E2.md` | 478 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/research/pack_inputs_v2/HANDOFF_README.md` | 293 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/research/pack_inputs_v2/evidence/topic_check/manifest.json` | 1151 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/research/pack_inputs_v2/evidence/topic_check/topic_check.csv` | 540 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/research/pack_inputs_v2/evidence/transcripts/Xe5aQKKGSMs.en.srt` | 44362 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/research/pack_inputs_v2/evidence/transcripts/r9UOttanCmA.en.vtt` | 197698 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/research/pack_inputs_v2/evidence/youtube/comparison.json` | 2542 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/research/pack_inputs_v2/evidence/youtube/ku2_selected_metadata.json` | 2739 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/research/pack_inputs_v2/native/TRANSCRIPT_PROVENANCE.json` | 709 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/research/pack_inputs_v2/native/transcript_gate.json` | 841 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/research/quota/README.md` | 193 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/research/run_topic_check_once.py` | 3593 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/research/selection.json` | 1044 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/research/sources/SOURCE_QUOTES.json` | 5902 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/research/sources/SOURCE_QUOTES_V2.json` | 7901 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/research/topic_check_native/RUN_STATUS.json` | 161 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/research/topic_check_native/manifest.json` | 1151 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/research/topic_check_native/topic_check.csv` | 540 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/research/topic_check_native/topic_check_videos.csv` | 11085 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/research/topic_check_native/topics.csv` | 192 | not read by acceptance (incidental copy opens are not semantic use) |
| `EPISODE_2/runlog.jsonl` | 15000 | not read by acceptance (incidental copy opens are not semantic use) |
| `TOOLCHAIN/SYSTEM/assets/shared/BRAND/Banner.jpg` | 294519 | unused Studio visual asset; no acceptance read |
| `TOOLCHAIN/SYSTEM/assets/shared/BRAND/Banner.previous.jpg` | 659578 | unused Studio visual asset; no acceptance read |
| `TOOLCHAIN/SYSTEM/assets/shared/BRAND/Logo.jpg` | 772521 | unused Studio visual asset; no acceptance read |
| `TOOLCHAIN/SYSTEM/assets/shared/BRAND/STYLEBOARD.png` | 357452 | unused Studio visual asset; no acceptance read |
| `TOOLCHAIN/SYSTEM/assets/shared/skills/premium-dark-3d/reference/frames/01_ColdOpen.jpg` | 73771 | unused Studio visual asset; no acceptance read |
| `TOOLCHAIN/SYSTEM/assets/shared/skills/premium-dark-3d/reference/frames/02_Flow.jpg` | 136674 | unused Studio visual asset; no acceptance read |
| `TOOLCHAIN/SYSTEM/assets/shared/skills/premium-dark-3d/reference/frames/03_Share.jpg` | 76801 | unused Studio visual asset; no acceptance read |
| `TOOLCHAIN/SYSTEM/assets/shared/skills/premium-dark-3d/reference/frames/04_MapShot.jpg` | 77035 | unused Studio visual asset; no acceptance read |
| `TOOLCHAIN/SYSTEM/assets/shared/skills/premium-dark-3d/reference/frames/05_Ledger.jpg` | 107840 | unused Studio visual asset; no acceptance read |
| `TOOLCHAIN/SYSTEM/assets/shared/skills/premium-dark-3d/reference/frames/06_Impact.jpg` | 172047 | unused Studio visual asset; no acceptance read |
| `TOOLCHAIN/SYSTEM/assets/shared/skills/premium-dark-3d/reference/frames/07_Vault.jpg` | 129288 | unused Studio visual asset; no acceptance read |
| `TOOLCHAIN/SYSTEM/assets/shared/skills/premium-dark-3d/reference/frames/contact_sheet_with_transitions.jpg` | 293876 | unused Studio visual asset; no acceptance read |
| `TOOLCHAIN/SYSTEM/assets/shared/skills/typography-kit/public/fonts/Manrope-Variable.ttf` | 164700 | unused Studio visual asset; no acceptance read |
| `TOOLCHAIN/SYSTEM/assets/shared/skills/typography-kit/public/fonts/SpaceGrotesk-Variable.ttf` | 136676 | unused Studio visual asset; no acceptance read |
| `TOOLCHAIN/tests/fixtures/audioflow_candidate/retained_7_28.json` | 412870 | not read by acceptance (incidental copy opens are not semantic use) |
| `TOOLCHAIN/tests/fixtures/audioflow_candidate/retained_7_28.transcript.txt` | 151 | not read by acceptance (incidental copy opens are not semantic use) |
| `TOOLCHAIN/tests/fixtures/maintenance-protected-hashes.json` | 13998 | not read by acceptance (incidental copy opens are not semantic use) |
| `TOOLCHAIN/tests/fixtures/owner_audio_v30_2/MANIFEST.json` | 720 | not read by acceptance (incidental copy opens are not semantic use) |
| `TOOLCHAIN/tests/fixtures/owner_audio_v30_2/groq_raw.json` | 28545 | not read by acceptance (incidental copy opens are not semantic use) |
| `TOOLCHAIN/tests/fixtures/owner_audio_v30_2/timing.json` | 3932 | not read by acceptance (incidental copy opens are not semantic use) |
| `TOOLCHAIN/tests/fixtures/owner_audio_v30_2/timing_report.json` | 10396 | not read by acceptance (incidental copy opens are not semantic use) |
| `TOOLCHAIN/tests/fixtures/owner_audio_v30_2/words.json` | 26180 | not read by acceptance (incidental copy opens are not semantic use) |
| `TOOLCHAIN/tests/fixtures/pinfix/approved-pinfix.json` | 3537 | not read by acceptance (incidental copy opens are not semantic use) |
| `TOOLCHAIN/tests/fixtures/pinfix/native-guard-hashes.json` | 1047 | not read by acceptance (incidental copy opens are not semantic use) |
| `TOOLCHAIN/tests/fixtures/rc1-channel-continuation/CHANNEL_BRIEF.json` | 597 | not read by acceptance (incidental copy opens are not semantic use) |
| `TOOLCHAIN/tests/fixtures/rc1-channel-continuation/PROJECT.json` | 561 | not read by acceptance (incidental copy opens are not semantic use) |
| `TOOLCHAIN/tests/fixtures/rc1-channel-continuation/PROVENANCE.json` | 693 | not read by acceptance (incidental copy opens are not semantic use) |
| `TOOLCHAIN/tests/fixtures/rc2-channel-profile/CHANNEL_BRIEF.json` | 597 | not read by acceptance (incidental copy opens are not semantic use) |
| `TOOLCHAIN/tests/fixtures/rc2-channel-profile/CHANNEL_PROFILE.json` | 655 | not read by acceptance (incidental copy opens are not semantic use) |
| `TOOLCHAIN/tests/fixtures/rc2-channel-profile/PROJECT.json` | 733 | not read by acceptance (incidental copy opens are not semantic use) |
| `TOOLCHAIN/tests/fixtures/rc2-channel-profile/PROVENANCE.json` | 745 | not read by acceptance (incidental copy opens are not semantic use) |
| `TOOLCHAIN/tests/fixtures/restorefix/predecessor-checkpoint.py.txt` | 12508 | not read by acceptance (incidental copy opens are not semantic use) |
| `TOOLCHAIN/tests/fixtures/restorefix/protected-v3021.json` | 1733 | not read by acceptance (incidental copy opens are not semantic use) |
| `TOOLCHAIN/tests/fixtures/round2/authorized-source-deltas.json` | 1316618 | not read by acceptance (incidental copy opens are not semantic use) |
| `TOOLCHAIN/tests/fixtures/scene_templates/amount_reveal.json` | 173 | not read by acceptance (incidental copy opens are not semantic use) |
| `TOOLCHAIN/tests/fixtures/scene_templates/document_quote.json` | 197 | not read by acceptance (incidental copy opens are not semantic use) |
| `TOOLCHAIN/tests/fixtures/scene_templates/ledger_compare.json` | 393 | not read by acceptance (incidental copy opens are not semantic use) |
| `TOOLCHAIN/tests/fixtures/scene_templates/map_route.json` | 459 | not read by acceptance (incidental copy opens are not semantic use) |
| `TOOLCHAIN/tests/fixtures/scene_templates/money_flow.json` | 216 | not read by acceptance (incidental copy opens are not semantic use) |
| `TOOLCHAIN/tests/fixtures/scene_templates/real13-facts.json` | 1495 | not read by acceptance (incidental copy opens are not semantic use) |
| `TOOLCHAIN/tests/fixtures/scene_templates/real13-short-shot-exception.json` | 937 | not read by acceptance (incidental copy opens are not semantic use) |
| `TOOLCHAIN/tests/fixtures/scene_templates/real13-spec.json` | 4445 | not read by acceptance (incidental copy opens are not semantic use) |
| `TOOLCHAIN/tests/fixtures/scene_templates/timeline_date.json` | 209 | not read by acceptance (incidental copy opens are not semantic use) |
| `TOOLCHAIN/tests/fixtures/scene_windows/approved-extension.json` | 4814 | not read by acceptance (incidental copy opens are not semantic use) |
| `TOOLCHAIN/tests/fixtures/scene_windows/protected-runtime-hashes.json` | 1165 | not read by acceptance (incidental copy opens are not semantic use) |
| `TOOLCHAIN/tests/fixtures/staging-hotfix/executable-delta.json` | 80445 | not read by acceptance (incidental copy opens are not semantic use) |
| `TOOLCHAIN/tests/fixtures/style_source/A.md` | 21218 | not read by acceptance (incidental copy opens are not semantic use) |
| `TOOLCHAIN/tests/fixtures/style_source/B.json` | 2369 | not read by acceptance (incidental copy opens are not semantic use) |
| `TOOLCHAIN/tests/fixtures/v26/parent-contract.json` | 14856 | not read by acceptance (incidental copy opens are not semantic use) |
| `TOOLCHAIN/tests/fixtures/v26/workflow_checks_parent.py.txt` | 10226 | not read by acceptance (incidental copy opens are not semantic use) |
| `TOOLCHAIN/tests/fixtures/v27/Visual.motion.tsx.parent.txt` | 1163 | not read by acceptance (incidental copy opens are not semantic use) |
| `TOOLCHAIN/tests/fixtures/v27/adapter-insertions.json` | 13293 | not read by acceptance (incidental copy opens are not semantic use) |
| `TOOLCHAIN/tests/fixtures/v27/authorized-insertions.json` | 3641 | not read by acceptance (incidental copy opens are not semantic use) |
| `TOOLCHAIN/tests/fixtures/v27/channel_contract.py.parent.txt` | 23797 | not read by acceptance (incidental copy opens are not semantic use) |
| `TOOLCHAIN/tests/fixtures/v27/project_workflow.py.parent.txt` | 70666 | not read by acceptance (incidental copy opens are not semantic use) |
| `TOOLCHAIN/tests/fixtures/v27/svg-structure-scan.cjs.parent.txt` | 17090 | not read by acceptance (incidental copy opens are not semantic use) |
| `TOOLCHAIN/tests/fixtures/v27/visual_direction.py.parent.txt` | 3353 | not read by acceptance (incidental copy opens are not semantic use) |
| `TOOLCHAIN/tests/fixtures/v28/OWNER_PREFERENCES.json.parent.txt` | 4541 | not read by acceptance (incidental copy opens are not semantic use) |
| `TOOLCHAIN/tests/fixtures/v28/distribution.py.parent.txt` | 7163 | not read by acceptance (incidental copy opens are not semantic use) |
| `TOOLCHAIN/tests/fixtures/v28/manager.py.parent.txt` | 38638 | not read by acceptance (incidental copy opens are not semantic use) |
| `TOOLCHAIN/tests/fixtures/v28/parent-hashes.json` | 523 | not read by acceptance (incidental copy opens are not semantic use) |
| `TOOLCHAIN/tests/fixtures/v28/reference-insertions.json` | 2253 | not read by acceptance (incidental copy opens are not semantic use) |
| `TOOLCHAIN/tests/fixtures/v28/retired-study-source.tsx.txt` | 13611 | not read by acceptance (incidental copy opens are not semantic use) |
| `TOOLCHAIN/tests/fixtures/v28/selection.json` | 2141 | not read by acceptance (incidental copy opens are not semantic use) |
| `TOOLCHAIN/tests/fixtures/v28/unified_workflow.py.parent.txt` | 4989 | not read by acceptance (incidental copy opens are not semantic use) |
| `TOOLCHAIN/tests/fixtures/v29/visual-reference-delta.json` | 572 | not read by acceptance (incidental copy opens are not semantic use) |
| `TOOLCHAIN/tests/fixtures/v30/authorized-source-deltas.json` | 34522 | not read by acceptance (incidental copy opens are not semantic use) |
| `TOOLCHAIN/tests/fixtures/v30_2/authorized-source-deltas.json` | 29613 | not read by acceptance (incidental copy opens are not semantic use) |
| `kreuger_checkpoint/PROJECT/04_REMOTION_EPISODE/public/audio/narration.wav` | 25196516 | duplicate WAV; materialized from canonical master only in disposable tests |

## Validation and package proof

- The official accepted test-name/count registry and 13-suite selection are unchanged.
  The 20 previously quarantined legacy suites remain uncertified; unconsumed
  historical fixture deltas and Studio binaries are now retrieved from Git history.
  This task does not claim the legacy build works.
- Additional `TOOLCHAIN/tests/test_cleanup_fixtures.py`: **6 tests passed**, including
  one stored WAV per project, disposable aliases, unchanged baseline, rejection of
  script changes, extra manifest fields and wrong independent fingerprints.
- Every one of the nine exporter fingerprint inputs is byte-identical to starting
  main. No logic, schema, control flow, timing, data or hard-coded verifier exception
  changed. Only acceptance/fixture plumbing and independent regression checks changed.
- The release ZIP remains **19,633,404 bytes** / SHA-256
  `05b3d4266481a1e1ee9cdd79476f34033e067dd630caf672c441ea238d4e40a4`.
  All 36 names, sizes, hashes and actual entry bytes were compared to original
  K25 (SHA-256 `6d5eaecc9a5d4065d222d8ad2f6347e45f8da66e48a583b8c242620db22bf2f2`).
  **34 entries are byte-identical**; only `README.md` and `manifest.json` differ
  exactly as documented in `BASELINES.md`. The manifest differs only in README
  bytes/hash and `input_fingerprint`; producer hash is unchanged. Independent
  fingerprint: `ff0545fa4be9d99b489d573793f495a58f2bdc200123af7e69e14c4affd0f40c` (match).
  Complete entry/manifest proof: Release asset `K25_COMPARISON.json`.
- Fresh-clone setup + acceptance result and final tracked-byte totals are recorded
  in the validation addendum below. Tracked-byte totals exclude `.git/`, installed
  dependencies and ignored generated state; cloning full Git history does not
  reclaim the removed historical objects. No force push/history rewrite was done.

### Fresh-clone validation addendum

A temporary Git snapshot of the staged candidate was cloned with
`git clone --no-local --single-branch --branch cleanup-verification`; nothing
from the original worktree, dependencies, or generated build trees was copied.
The documented `pip install --target test-deps ...` setup succeeded. Then:

- Official acceptance: **PASS — 13 suites, 540 tests, 0 failures/errors/skips**;
  the current handoff verifies and matches the unchanged pinned size/SHA-256.
- Historical comparison: **PASS — 36 entries checked, 34 byte-identical**;
  only the exact documented README/manifest changes; independent fingerprint matches.
- Additional cleanup regressions: **6/6 PASS**.
- Release rebuilt again from that fresh clone; its ZIP and comparison bytes match
  the working-tree rebuild exactly. No paid/API calls were made by validation.
- Post-cleanup acceptance reads are in
  [`audit/acceptance-after-reads.tsv`](audit/acceptance-after-reads.tsv), with
  summary [`audit/acceptance-after.json`](audit/acceptance-after.json).
  This records **8,550 paths**, including **5,071 positive-read paths**.

Size accounting: tracked files only, decimal bytes (MB = 1,000,000 bytes).
Before: **000209285664 bytes**. After: **000093534372 bytes**. Reduction: **000115751292 bytes**.

Concurrent documentation update: before publication, remote main advanced to
`dd395f61daef5557d402af96788862b1e02f2d99`, changing only
`docs/ADVISOR_HANDOFF.md`. That newer document was preserved verbatim; no
Phase 1 source, fixtures or baseline changed. The cleanup commit builds on it.
The final combined tree is fresh-clone verified again before publication.
