# Phase 1 acceptance fixtures

These are immutable historical test inputs, **not active projects or reusable
owner consent**. `TOOLCHAIN/tests/fixture_support.py` copies a project to a
new temporary directory before use. Do not run paid tools or modify these files.

| Fixture | Purpose / acceptance consumer |
| --- | --- |
| `ep2/` | Minimal 81-shot saved Phase 1 project: locked script, claims, research pack, owner review, listening evidence, timing/words, directing inputs and narration; milestone, visual-intent, directing suites and the offline byte-identical rebuild. |
| `kreuger/` | Minimal legacy 24-shot project; v1 handoff failure-atomicity/determinism tests and legacy quantities review. |
| `ctc_review_axes/annotations.json` | Human review-axis annotations for existing-audio tests. |
| `ctc_review_axes/retained_notes.json` | Retained audio-review observations used by those tests. |
| `ctc_review_axes/saved_report.json` | Saved CTC alignment report used by those tests; no model download. |
| `handoffs/EP2_HANDOFF_PRE_K25.zip` | Pinned earlier v2 regression archive; proves locked assets unchanged and checks the pre-existing verifier compatibility path. Formerly the root `HANDOFF_RUN-20261102…zip`. |
| `handoffs/EP2_HANDOFF_K25.zip` | Original owner-supplied historical K25 archive; acceptance compares all 36 entries to the current rebuild under `docs/BASELINES.md`. It need not pass the current production verifier. |
| `projects.json` | Project-directory and duplicate-path materialization map, not a new episode schema. |

Each project stores **one** master WAV under `audio/owner/`. Historical verifiers
also read `04_REMOTION_EPISODE/public/audio/narration.wav`; the helper creates
that byte-identical alias as a regular file **only in the disposable copy**.
Timing/words/listening JSON under the old host directory remain because the
sealed evidence and acceptance read them. No Remotion source, runtime or render
is needed here. Unused intake WAV/ASR copies and unrelated old checkpoints were
removed, not silently rebound. Archives intentionally retain their original
contents and hashes; their bundled audio is historical evidence, not another
editable master.

See `docs/CLEANUP.md` for each removed path/size and the measured file-read ledger.
The 20 already-quarantined legacy suites remain uncertified; their unconsumed
fixtures are available in Git history at `cfe9208` rather than in main.
