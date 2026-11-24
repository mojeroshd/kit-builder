# Evidence-label correction — E8 text_lock record (disclosed 2026-11-24)

An external adversarial audit of the kit (round 5, finding #14,
verified by the coordinator's triage the same day) found a labelling
error in this episode's sealed `episode-state.json`:

- The sealed `text_lock` entry binds its evidence file under the
  label **`story_craft_sheet`** to **`self-check.md`**.
- `self-check.md` is the builder's self-check. It is **not** the
  story-craft sheet.
- The actual X1 evidence — the permanent eight-item story-craft
  sheet, each item PASS / PASS WITH FIXES with quoted evidence from
  the script, plus the section map — is **§3 of `review.md`**, which
  the same sealed entry binds under the label `independent_review`.

**The substance exists and was reviewed.** The eight-item sheet was
written, the independent review ran, its two blocking findings were
fixed before the lock, and the text_lock seal's hashes over both
files are correct — `review.md` and `self-check.md` are each bound
by their true SHA-256 in the sealed record. What is wrong is only
the **label**: the file named as the story-craft sheet is the
self-check, and the file that actually carries the sheet is named
as the review.

The sealed record is hash-bound and is **not** edited. This note is
the correction of record: any future reader or verifier resolving
the `story_craft_sheet` label for E8's text_lock should read §3 of
`review.md` (bound in the same entry as `independent_review`), and
`self-check.md` for what it is — the builder's self-check.

Root cause: at seal time the evidence map was assembled by label
from the packet's file list without a content check that the file
under the `story_craft_sheet` label contains the eight-item sheet.
The gate's evidence check verifies existence and hash only, so the
mislabel sealed clean. Recorded for the gate-fix شورا (evidence-label
content validation is on the consolidated audit fix list).
