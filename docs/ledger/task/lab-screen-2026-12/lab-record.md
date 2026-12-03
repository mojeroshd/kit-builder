# Lab screening record — The Rescue, by the Numbers (lab-screen-2026-12)

**Status: SCREENING IN PROGRESS (build steps 0–6 of the design).**
Output vocabulary per the شورا forwards: per-template verdicts will be
SCREENED-CLEAN or SCREENED-WITH-FINDINGS — never "ready". No admission,
promotion or library change is granted by this lab; no library code is
changed by the lab build.

## Binding (forward-1 amendment 7)

- Kit commit: **a7026ee** (branch `lab/screen-2026-12`, off kit main).
- Library: Frozen Format **v2.11** (FROZEN 2026-11-29), TOOLCHAIN/FROZEN_FORMAT_V1.
- Gate tools (sha256, first 16): validate_shotlist.py bd1781ea18696d31 ·
  still_preflight.py b2b8fa7933548c94.
- Screening results are bound to this commit and these gate versions;
  they are void when either changes.
- This packet lives only on the lab branch, off main's ledger
  (forward-1 amendment 8); it will be tag-pinned at close like
  packet-lab-v29.

## Design

`runtime/lab-plan-2026-12-03/design.md` (locked 2026-12-03), binding
forwards forward-1.md / forward-2.md in the same directory. The pool
was assembled from the sealed E11/E12/E13 pools with pool entries
carried verbatim (runtime/lab-screen/scenes/pool-src.json). **No
`synthetic` marker anywhere** — not in the pool, not in the shotlist,
not in any record (forward-2 A3).

## Gates N/A or omitted — the design's explicit list (design §4, verbatim)

## 4. Gates that will go N/A or be omitted — explicit list

Nothing below is waived silently; the executing agent copies this list into the
lab record and marks each item with the same wording.

1. **Topic stage (T1–T4) — OMITTED.** No new topic exists; every figure reuses
   sealed E11–E13 research. No topic stage is recorded for the lab.
2. **Comparison stage (M1–M3) — OMITTED.** The lab is never published; there is
   no competitor set and no publication package to compare against.
3. **Verbatim-quote checks (X5) and the quotes plan (X7) — N/A by construction.**
   The narration contains no verbatim quotation (S3 paraphrases Cleveland with
   attribution). The quotes plan is an empty file, filed deliberately — not a
   missing file. (Absence is never a pass: the empty plan + this line are the
   evidence.)
4. **Claim binding — SUBSTITUTED, not skipped.** A real episode binds on-screen
   figures to its own Gate-1 claim ledger. The lab has no Gate-1 ledger; §2 of
   this design is the binding record, and the executing agent files it in the
   packet as the lab's claim table. Three figures are DERIVED there and marked
   as such (LAB_02 target, LAB_09 total, the 27-seat groupings).
5. **Voice-stage repair machinery — RUNS, expected trivial.** One single take
   under the standing single-take rule; a proven defect means whole-take
   regeneration, never a splice. The repair log records zero repairs if the
   first take seals.
6. **final_package stage (P1–P7), including the Gemini machine-QC pass (P5) —
   OMITTED.** No upload, no captions for YouTube, no thumbnails, no scheduling.
   The style-change playbook's private viewing upload is likewise **omitted**
   (the film is viewed locally from the joined file) — recorded here as an
   omission per forward-2, not relabelled as a pass.
7. **Stability counter — NOT COUNTED.** A lab episode never increments the
   consecutive-clean-episodes counter, whatever its verdicts (forward-1 A3).
8. **Face gate — NOT N/A (listed to prevent a false N/A).** LAB_01 (PhotoFull
   over `photo-morgan`) and LAB_07 (chart over `photo-wilson`) carry photographic
   faces; face boxes are taken from the source packets' recorded measurements
   for those assets, and the preflight face checks must show real PASS/FAIL
   verdicts with counts — a runner-derived N/A on either shot is a lab defect,
   not an exemption.
9. **The E13+ BarChart ban — N/A.** No BarChart is in the shotlist; the ban is
   neither exercised nor relaxed.
10. **Seal key on the render box — handled as in E11–E13.** The box run record
    is unsigned on the box; the record is completed locally. The lab record is
    an internal screening record, not an episode seal, and must not be cited as
    one.

Everything else runs at full strength: the frozen validator, still_preflight on
a clean tree, face checks, the fidelity comparison (narration tokens vs the
locked text), word-sync audit, check_render and final_gates on the joined film,
flash and loudness gates inside check_render, and a cold review (§5, steps 7
and 10).

---

## Build log

(appended as steps complete)
- 2026-12-03 steps 0–1: packet assembled on branch lab/screen-2026-12
  @ 036021a (pushed at first commit). Pool: 9 assets copied from the
  sealed E11/E12/E13 runtime pools, sha256-verified, pool entries
  carried verbatim (runtime/lab-screen/scenes/pool-src.json).
- 2026-12-03 step 2 (voice): ONE single take via the canonical
  dispatcher — P1-main.wav, 186.68 s, 533 words at 171 wpm, sha256
  5c54e7c3…; repairs 0 (see voice.md).
- 2026-12-03 step 3 (ASR + alignment): Groq whisper-large-v3,
  478 atoms, strict match 81.05% (deviations all adjudicated ASR
  artefacts — number folding dominant; voice.md). Alignment sealed,
  verify PASS. Cues: 37, tiling [0, 186.68]; item-9 cross-check PASS.
- 2026-12-03 step 4 (shotlist): VALIDATOR PASS — 10 shots, 37 cues
  covered exactly once, 9 unique assets, all text within limits, all
  holds satisfy D6; text fidelity 0 statements / 0 quotes (by
  construction). word_sync_audit on the corrected stream: PASS
  (0 words-mode shots — the lab carries no word-timed elements; the
  audit's verdict is vacuous by construction and is reported as such).
