# E14 Gate 5 — full render record (2026-12-04/05, render subagent, relaunch)

Episode 14 — The Panic of 1893. Route: Boxes.dev box (project
boxes-render-proj3, box boxes-render-proj3-fork-ce64d1bb26b7), run
dir /home/boxes/e14run. The Actions render route stays deferred
(its go-live parity condition is unmet); the box is the route.

This record covers the RELAUNCH. The first Gate 5 attempt stopped
correctly at its smoke; its full record is preserved beside this
one (gate5-events.md, run-record-smoke.json) and is not rewritten.

## Audio master

mix.wav sha256 ddfb13198874351f334762d68edb45190b9b2d710e72e3a931ebdd7d89e1f18b
(62,548,878 B, 651.55 s), built and pushed in the first attempt.
Measured on the finished film by final_gates: integrated loudness
−14.73 LUFS (target −14.5, inside the ±0.5 band used at E13),
true peak −1.49 dBTP. The bed-to-narration REL (−13.83 ±1.0
standing target) was set at the mix build in the first attempt;
no separate audio-report artifact survives in the runtime tree,
so the REL figure is NOT independently re-measured in this
record — stated plainly rather than assumed.

## Inputs

inputs.zip sha256 a844f9f065db6799802f90e3ef9ef69e8bd0f767c1fc5c5a408d009f08e64508:
pilot project + plan.json (SegA 6,517 + SegB 6,545 + SegC 6,484 =
19,546 frames at 30 fps) + gates (shotlist / manifest /
preflight-record, hash-equal to seal amendment #2's bindings:
preflight record standing sha 8c9e26f527122737b322e5f520366097cc4c45106434e7d809e63f51a999182a).
All pushes sha256-verified on the box.

## Verification tooling — lib-2.15 checker (recorded bundling)

The first attempt's smoke failed check_render §J on E14_04
(J:E14_04:text_completeness: rendered ink 762px vs an 886px
box-derived expectation). Frame-verified FALSE POSITIVE with a
proven mechanism: §J derived the expected span from the manifest
bbox, which NumberCard2 sizes to the count's widest enumerated
string; the final value "$41,340,181" inks 770px in the pinned
font — 86.9% of that box, under §J's 0.88 floor. Root fix landed
on main as lib-2.15 (commit ebe8525): §J's expected span is now
the displayed string's own measured ink. Proof on the box against
the real SegA (probe-outcomes.json): Run A (real manifest) PASS
all sections; Run B (tampered value "$41,340,181,000") FAIL §J
only. For this relaunch the box toolchain was rebuilt as
toolchain-215.tgz (sha256 87fe967b8ae6088a51fdd9a185cedd1015f7e13c2452e1d32479b365eb287105):
the episode toolchain with ONLY tools/check_render.py replaced
by the lib-2.15 file (sha256 6c51f17b249e4a72f1c2b224515c2b86337e80756be8b9789dc189712558a001,
verified on the box after extraction). The episode's render pin
(lib-2.12, with the lib-2.14 NumberCard2 addendum for four cards)
and the packet are untouched — the checker is verification
tooling only.

§E note: the first attempt expected an §E photo-motion
exception for E14_01. MOOT — E14_01's template is
KineticStatement; §E judges only PhotoFull/PhotoCard, and §E
passed with zero fails in both smokes and the full run. No
adjudication was filed; none was needed.

## Re-smoke (2026-12-05T03:08:35Z → 04:45:26Z, same driver)

render_chunks rc=0. check_render: overall PASS — all sections
A–K PASS, zero failures, zero incomplete, zero adjudicated.
SegA.mp4 sha256 b8efc209917c… — byte-identical to the first
smoke's SegA (the render is deterministic). final_gates rc=1
with exactly the expected smoke artefacts (no audio stream ×2,
av_parity against a silent segment, loudnorm unmeasured,
sync_offset unmeasurable, moov/elst on a segment file) plus the
ruled flash item below. Smoke criterion met; the full render
launched.

## Flash cluster — coordinator ruling (recorded, not waived silently)

final_gates flags 4 flashes in 0.300 s at the E14_08→E14_09 cut
(edges 52.967 / 53.067 / 53.167 / 53.267 s) in the smoke, and
the identical cluster — same edges — on the finished film.
Frame-diff evidence (gate5-events.md §3c): a smooth slow Ken
Burns zoom (1.04→1.2 over 2.9 s) over fine banknote engraving
plus the statement plate fading in; ~32% of the frame changes
>25.5 luma across ALL row bands (19–60%), in both directions
(14% up, 18% down) — not a strobe. Same class as E13's Gate-5
ruling. Ruling: record and proceed. The owner has closed this
topic; it is not re-surfaced to him.

## Full render (2026-12-05, driver-full.sh)

Launched detached on the box with the guardian hook
e14-render-watch armed (5-minute poll; dead-state dry-run
verified) and the keep-alive cron e14-box-keepalive (removed
itself at driver.done). Per the whole-system audit's steering
note, the driver passed the stills directory explicitly
(--stills-dir /home/boxes/e14run/stills): the 76 key stills were
pushed as keystills.tgz and EVERY one verified on the box
against the sealed preflight record's key_still_sha256 (zero
mismatches) before launch — the E11/E12 failure mode (the
spot-check silently not running) was designed out, not trusted
away.

Chunks: SegA's 8 carried from the smoke on chunk evidence;
SegB + SegC rendered fresh (24 chunks total, all verified).
Joins: SegA 6,517 / SegB 6,545 / SegC 6,484 frames; join_proof
17 PASS + encode_floor PASS. The encode floor re-encoded the
joined SegC with HRD filler (minimum chunk average 1,353 kbps →
9,675 kbps) — see the assembly defect below. render_chunks
rc=1 on gates (analysed below); driver ended
2026-12-05T07:54:51Z.

## Assembly defect — found, diagnosed, repaired (post-mortem)

The assembled final.mp4 was NOT deliverable: final_gates
measured video duration 435.41 s against audio 651.54 s,
fps 44.885 ≠ 30, and frame 13059 sitting 144,406 ms off the
constant frame grid. Root cause, proven by ffprobe on the
segments: SegA and SegB carry track timescale 1/90000; SegC —
the segment the encode floor re-encoded — came back at
1/15360. render_chunks' stream-copy concat re-interpreted
SegC's timestamps in the wrong unit, compressing the third
act's timeline. Every encoded frame was present and correct;
only SegC's container timescale differed. (The broken file,
decoded naively, yields only 13,063 of 19,546 frames — SegC is
dropped by timestamp decode.)

Repair (repair_assemble.py, archived here): SegC.mp4 remuxed by
stream copy with -video_track_timescale 90000 (decoded frames
verified identical to the original at sampled indices), then
re-assembled through render_chunks' OWN assemble_final() — its
audio bake, its mux, its ctts surgery, its assembly proofs —
with the same §H gate trio bound. Assembly entries:
assembly:bake PASS, assembly:container PASS (19,546 video
packets, moov before mdat, no edit list, presentation start
re-timed to zero). Proof the repair changed no picture:
framemd5 over both files — the repaired film decodes to all
19,546 frames; the broken file's decoded sequence is a
subsequence of it (first 13,062 hashes identical).

Repaired film: 775,953,761 B, sha256
6a98d2a06b881be22f3227fcce2cf92f57edb1a994d547f05ecb2740c6bd55a0,
651.541 s, 19,546 frames, 1920×1080, 30 fps. Pulled slice by
slice (786,000-byte slices, per-slice sha256; one slice, s0518,
landed empty on the first pass, was re-pulled and verified) and
the local copy's whole-file sha256 equals the box's.

## Gate verdicts on the deliverable

check_render (inside the box run; the deliverable's picture is
framemd5-identical to the file it measured): sections A–F, H, I,
J PASS — §J passes on the full film under lib-2.15 — and two
FAILs, both frame-verified below:

- G:E14_73:docpage_content_floor — "landed page near-blank
  (ink fraction 0.009 < 0.02) at frame 5575". FALSE POSITIVE.
  The probed frame (frames/e14-73-film-5575.jpg) shows the Gold
  Standard Act statute page (31 Stat. 45) dense with text, top
  to bottom — the same page as the sealed still. Same class as
  E13_22's §G dispute (0.018 measured on a dense page).
- K:E14_49:mech_progression — the ShareDonut2 group's
  intermediate-probe leg (diff vs pre 1.609 < 2.0 at the probed
  intermediate frame), while the group's pre→post progression
  PASSED (MAD 23.9 ≥ 6.0) and post→settled PASSED (0.2 ≤ 2.0).
  Frame-verified (frames/e14-49-donut-key.jpg): the donut is
  complete and correct — "THE COMPTROLLER'S COUNT", 158 banks
  suspended, RESUMED 86 / RECEIVERS 65 / EXAMINERS 7 (sums to
  158), credit "REPORT OF THE COMPTROLLER OF THE CURRENCY ·
  1893". A probe-timing artefact on one leg, not a state dump.

Determinism spot-check — RAN, and its verdict is FAIL as
measured (det-recheck.log, a standalone re-run with identical
arguments reproducing the in-run verdict): 76 probes compared,
27 within the 0.5% threshold, 49 over. This is reported as
measured — never as a pass. Triage by frame examination of the
worst cases (E14_24 57.3%, E14_39 34.3%, E14_51 29.9%,
E14_73 13.7%, E14_10 12.7%, E14_02 0.66%): in every case the
content is IDENTICAL — same asset, same text, same credits,
same composition. The differences are (a) continuous-zoom
phase at the probed instant (E14_73 measures a constant
~11.3% at every offset from last−6 to last−48, dropping to
2.8% at last−1 — a fixed geometric offset between the stills
render and the film encode, on the same page) and (b) raster /
scaling differences between the stills process and the film
encode on fine-detail sources (banknote engraving, dense
statute text), which the delta-8 pixel metric counts heavily.
Two probes that fail at the bound frame pass at the key frame
(E14_10: 12.7% → 0.164%; E14_51: 29.9% → 0.937%). No wrong
content was found in any probe. The check did what the audit
asked — it ran and reported; the FAIL stands in this record
with its triage evidence, and the owner's own viewing is the
deciding gate, as at E13.

final_gates on the REPAIRED film (final-gates-repaired.log,
run standalone with the driver's own arguments): frame_count
PASS (19,546/19,546), av_parity PASS (vdur 651.53 / adur
651.54), silence PASS, black PASS, loudness PASS (−14.73 LUFS,
TP −1.49), media PASS (video bitrate 9,310.9 kbps), sync_offset
PASS (worst window lag +0.0273 s, inside tolerance); flash
FAIL — the single ruled cluster above, nothing else.

## Machine QC (gemini_qc, the episode's last budgeted request)

Video pass on the finished film (gemini-qc-video-final.json):
verdict REVIEW, 1 request used. Summary: "well-produced with
clean typography, accurate data overlays, and properly framed
portraits", with two minor duplicate_visual findings, both
checked against the film:

- "An American Main Street · c.1893" (09:28) claimed identical
  to 00:38–00:49 — the shots are E14_07 (asset
  photo-main-street, wide street view) and E14_67 (asset
  photo-main-street-bank, a tight crop of the bank building
  from the same source photograph). Same source photograph,
  two deliberately different crops, two pool assets; both were
  in the Gate-4-reviewed stills pack. Not an identical reuse;
  recorded here for the owner's informed viewing.
- "J. P. Morgan portrait" (09:43) claimed identical to
  08:34–08:40 — REJECTED on frame evidence: E14_61
  (photo-morgan) and E14_68 (photo-morgan-2) are two different
  sittings — a younger Morgan in tight left crop vs the older
  head-and-shoulders portrait. No asset_id repeats anywhere in
  the shotlist (verified mechanically).

## Record status

The box holds no seal key, so the run record is UNSIGNED
(warning in the run log) and episode-state.json receives NO
machine full_render entry — the E11/E12/E13 standing position.
Publication proceeds on this record plus the YouTube API
read-backs, exactly as E13's did. No F7/F8 machine bindings are
claimed: the gemini_qc API pass above is not the gemini-web
route those bindings require.

## Chapters (confirmed against the finished film)

Metadata chapters verified shot-by-shot against the sealed
shotlist: 0:00 Exhibit (E14_01), 0:35 Question (E14_06 @35.16),
1:10 Rules (E14_13 @70.5), 2:07 Machine (E14_22 @127.17),
4:32 Warning (E14_39 @272.32), 5:31 Break (E14_45 @330.85),
7:15 Ledger (E14_56 @435.41), 9:54 Echo (E14_69 @593.74).
Narration ends 645.05 s; EndCard (E14_76) closes at 651.55 s.

## Carried record items for the owner's informed approval

From Gate 4 (fix-round-record.md, A4/A5), unchanged by Gate 5:
(i) the narration's "endless chain" framing — the phrase is
verbatim from Cleveland's DECEMBER 1894 annual message, not
the August 1893 message the surrounding narration treats; a
real imprecision inside the sealed single take, unfixable
without a new take; (ii) the B1 line's two readings
(quote-to-refute), recorded with no change. The published
description attributes the phrase to the December 1894 message
correctly.
