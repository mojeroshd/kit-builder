# E12 Gate 5 — Council decision and owner ruling (full_render released under a frozen-gate limitation)

Date: 2026-12-01. Episode: E12, Jekyll Island 1910 — the secret meeting
that drafted the Federal Reserve plan.
Authority: شورا decision of 2026-12-01 (full-render disposition round;
synthesis in `runtime/e12/full-render/shora-full-synthesis.md`), adopted
under the owner's standing delegated approval of 2026-11-23, PLUS the
owner's own viewing approval of 2026-12-01 (below), which is his
episode-only ruling on the one item the council only recommends (the
bitrate release).

## Votes

- Xingchi (GPT-6.1 Sol, Codex route): ACCEPT — all 19 check_render FAILs
  are false verdicts of two proven checker defects; the bitrate
  shortfall is acceptable for E12 only (E11 is supporting precedent, not
  transferable authorization); the flash FAIL stays recorded as a
  disclosed finding under the owner's 2026-11-30 closure of the topic.
  Reply: `runtime/e12/full-render/shora-full-reply.md`.
- Sim (standing شورا voice, direct repo access): CONDITIONAL ACCEPT —
  conditions A (per-shot manifest + checker-source proof for the 7 new
  highlight names) and B (the 12 smoke names unchanged) both MET in
  `full-adjudication-addendum.md`; condition C (the owner's own
  episode-only ruling at viewing) met by the owner's approval below.
  Reply: `runtime/e12/full-render/shora-full-sim-reply.md`.
- Duck (Opus 5.5): ACCEPT with two conditions, both MET in
  `full-adjudication-addendum-2.md` — (1) 21 frames (early/mid/end) for
  the 7 smoke highlight names pulled from the film and viewed, every
  band present and correctly drawn; (2) the check_render outcomes JSON
  preserved and hashed (sha256
  aff29d07f77a118697d4863af5290cecc58175ee2198425b9110709a77598d23).
  Reply: `runtime/e12/full-render/shora-full-duck-reply.md`.

## The deliverable this ruling binds

- File: final.mp4 (the box-assembled film, transferred slice-by-slice
  and hash-verified locally)
- Bytes: 606,701,030
- SHA-256: aa1c600bef31919eaea4d40d6fb7aeb28ae4c8a59c912ae3b20619e3075a95d2
- Frames 17,929/17,929; duration 597.62 s; loudness −14.89 LUFS /
  true peak −1.61 (PASS); sync offset PASS (worst lag +0.0000 s);
  frame count PASS; A/V parity PASS; silence 0; black frames 0.

## The 21 FAIL outcomes released by this ruling

The run record (`run-record.json`, assembled locally from the box's
parts) is kept exactly as produced. No FAIL is edited, re-run away, or
swapped for NOT_APPLICABLE. The stage cannot machine-seal: the seal's
final_gates binding requires exactly one final_gates:final = PASS with
no blocking sibling (the same frozen-gate limitation as E11).
full_render therefore stands released by شورا + the owner's ruling,
and this document is its record.

1. check_render highlight ×14 (E12_20, 21, 22, 23, 24, 26, 27, 28, 29,
   30, 31, 38, 40, 60) = FAIL — the pixel oracle compares the banded
   frame against a "band-free" reference at band_to+1; every E12 band
   runs the FULL shot length by design, so the reference is the NEXT
   shot's first frame and the warmth delta collapses (measured deltas
   0.0–4.5 against the 6.0 floor; E12_27's 4.5 is the coded
   segment-boundary fallback). Frame-proven false for every named shot:
   the coordinator viewed early/mid/end frames from the film itself —
   every band present from the shot's start, drawing on over exactly
   the spoken passage, larger than the text with safe margin.
   Evidence: `full-adjudication.md`, `full-adjudication-addendum.md`,
   `full-adjudication-addendum-2.md`, frames in `frames-full/`.
2. check_render doc_zoom_centre ×5 (E12_14, 37, 45, 69, 73) = FAIL —
   pan-v moves whose end state is the page's top region by design; the
   manifest's recorded zoom centre equals the doc-box centre
   numerically for all five. Adjudicated at the smoke run and unchanged
   for the full render (same inputs, same manifest).
   Evidence: `smoke-adjudication.md`, `full-adjudication.md`.
3. final_gates media = FAIL — average video bitrate 7,901 kbps vs the
   8,000 kbps floor (1.2% under). Root cause is the same frozen library
   defect as E11: the encode pin ENCODE_VIDEO_BITRATE = "8M"
   (render_chunks.py) sets the VBR target EQUAL to the floor, and a
   document-heavy film undershoots a VBR target by design. The council
   recommends release for E12 only; the OWNER's own ruling below is the
   release. The v2.12 fix is specified: encode target ≥8.5M plus a test
   showing the average lands above the floor.
4. final_gates flash = FAIL — 4 non-exempt flashes within 0.267 s at
   ~6.8–7.067 s. This finding was stated to the owner in plain words in
   the viewing message BEFORE he watched (his own 2026-11-30 ruling
   closed the flashing-light topic as not important to him; the finding
   is disclosed, not reopened). The owner watched the film and reported
   he saw no flash («هیچ چشمکی دیده نشد», 2026-12-01). The FAIL stays
   recorded as a disclosed finding; it is not labelled false.

## Owner viewing and approval (condition C + the bitrate ruling)

- Upload: PRIVATE viewing draft, video PSUJTDuzYAc, 2026-12-01;
  upload record binds sha256 aa1c600b… (the exact adjudicated file;
  channel verified UC60bHFNe0g4hlUEC1dyTdog before upload).
- Owner approval, 2026-12-01 21:21 EST: «تاییده میتونه بره اسکجول»
  (approved — it can go to schedule), given AFTER the viewing message
  disclosed the bitrate shortfall, the flash finding, and the shots to
  watch. This approval is his episode-only ruling releasing the
  bitrate FAIL for E12. It sets no precedent for the library or other
  episodes (E11's ruling was likewise episode-only and was NOT cited
  as authorization here — the council treated it as supporting
  precedent only).
- Owner feedback recorded the same evening (standing rules for future
  episodes, NOT E12 changes): (1) highlight bands must read as one
  clean band — no thick overlapping per-line colour (recorded in the
  channel-taste checklist); (2) the chart template must be replaced
  for the next video — the frozen BarChart is banned from E13 and the
  chart redesign is a hard prerequisite for E13 production.

## Conditions

1. Publication proceeds from the private draft above only, and only
   for the exact file whose SHA-256 is named here (verified at upload;
   done).
2. This ruling is episode-only. It expires with E12's publication and
   sets no precedent.
3. Disclosure (stage rule F2): the box driver installed packages
   (npm ci) during SETUP, before the render invocation; the render
   itself fetched nothing. Recorded here because the stage entry that
   would carry the attestation cannot be machine-created.
4. v2.12 backlog (from the شورا round): a governed named-FAIL
   adjudication path (per-FAIL root cause + artefact + expiry tied to
   the fix; film-hash-bound; individual names only, never a class;
   unavailable for any check with passing negative controls in the
   current version); the highlight-oracle fix (in-shot pre-draw
   reference + explicit segment-boundary handling) with regression
   fixtures from these exact shots (positive control: a correct
   full-length band must PASS; negative controls: a missing band and
   a late band must still FAIL; an on-centre push-in must PASS);
   encode target ≥8.5M with a landing test.
