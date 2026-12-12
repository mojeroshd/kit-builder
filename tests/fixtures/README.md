# Phase 1 acceptance fixtures

These are immutable historical test inputs, **not active projects or reusable
owner consent**. `TOOLCHAIN/tests/fixture_support.py` copies a project to a
new temporary directory before use. Do not run paid tools or modify these files.

| Fixture | Purpose / acceptance consumer |
| --- | --- |
| `kreuger/` | Minimal legacy 24-shot project; v1 handoff failure-atomicity/determinism tests and legacy quantities review. |
| `ctc_review_axes/annotations.json` | Human review-axis annotations for existing-audio tests. |
| `ctc_review_axes/retained_notes.json` | Retained audio-review observations used by those tests. |
| `ctc_review_axes/saved_report.json` | Saved CTC alignment report used by those tests; no model download. |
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

EP2 fixtures were deleted in simplify round 3 (2026-12-12); they remain in Git history at tag `archive/pre-simplify3-2026-12-12`.
The 20 already-quarantined legacy suites remain uncertified; their unconsumed
fixtures are available in Git history at `cfe9208` rather than in main.
