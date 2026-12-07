# E15 Gate 5 — full render record (2026-12-07, fix round 2)

Route: Boxes.dev box (project boxes-render-proj3, box
boxes-render-proj3-fork-ce64d1bb26b7), run dir /home/boxes/e15run.
The Actions parity go-live proof is unfinished, so E15 finished on
the box; from E16 renders go to GitHub Actions first (owner ruling
2026-12-06).

## Why this round exists

The first full film (sha256 4899b591…) passed every blocking gate,
but the final cold review (gemini_qc video pass 1 of 5) found one
major defect: the same crowd photograph appeared at ~00:10 (E15_02,
credited 306-NT-443H-1) and again at ~00:39 (E15_06, credited NAID
195559) — two archive copies of ONE photograph, wrongly recorded at
Gate 4 as two distinct photographs. Upload was blocked. Sourcing a
replacement period crowd photo was exhausted on every open route;
the owner approved option (A) on 2026-12-06: amendment A52 re-backs
E15_06 with the unused in-pool public-domain photo-fdr-first-chat
(Roosevelt at the microphone bank, first fireside chat, March 1933),
recording the class change, and corrects the pool identity record
in the same round (306-NT-443H-1 and NAID 195559 are the same
photograph; photo-bank-run stays in the pool, marked unused).

## The fix round

- Packet: design amendment A52; E15_06 re-backed in pool, shotlist
  and spec; credit re-authored to the tight form "Roosevelt,
  March 1933 · FDR Library" (the pool's long credit would break the
  credit-hold rule on the 4.92 s shot); focal (0.5159, 0.60).
- Stills: E15_06's old stills deleted, re-rendered, and viewed —
  Roosevelt's face is never covered (the lower-zone plate's top edge
  passes below the chin; microphone bank in frame). The A45/A46
  failure mode does not recur.
- Preflight re-run on the clean tree against the surgical render
  data (record file sha256 0fe0a8f6…): all blocking layers PASS;
  scene_sample re-recorded; episode/e15 pushed @ 28e4f9f.
- Render data: the Gate 5 data with ONLY E15_06's shot object
  replaced (sha256 1116416f…), machine-verified to differ at
  E15_06 alone. Every other shot renders byte-identically to the
  checked film. (The pre-existing packet-vs-render credit divergence
  behind this is recorded in A52 as a between-episodes item.)
- Box: inputs.zip (3c2501c2…) and keystills.tgz (4f95901f…, one
  silently-missing part repaired) pushed hash-verified. First launch
  failed because the fresh inputs extract wiped the box-side
  node_modules; npm ci re-run, relaunched. SegA chunks 0–1
  re-rendered and verified; all other chunks carried forward on
  evidence; joins SegA 6006 / SegB 5811 / SegC 5984, every
  join_proof PASS; assembly with the fixed toolchain (timescale pin).

## Gates on the finished film

check_render PASS (0 blocking). final_gates blocking checks all
PASS: frame_count 17801/17801, av_parity (593.37 / 593.39 s),
silence 0, black 0, loudness −14.74 LUFS, media, sync worst lag
+0.0000 s. Two advisory FAILs, both identical to the previous film
and both triaged: the determinism probes E15_83/84/88/89 (no
E15_06 probe — the new shot reproduces its new key still) and the
flash cluster at the E15_06→07 hard cut, disproven by the measured
luma trace (one step at the cut, flat after — no strobe).

Film: sha256 be372ef68471a9d76dbc65c4e5dee4744608cd70379cfc4086a05c873d8713de,
738,088,407 bytes, 17,801 frames, 593.37 s. Pulled in 940
sha-verified slices; local hash equals the box hash.

## Cold review

Pass 1 (on the previous film) found the duplication; A52 fixed it.
The re-check on this film was attempted 5 times and failed
provider-side every time (HTTP 503 high demand; 0 requests
consumed) — recorded as a W6-pattern waiver in
gemini-qc-video-a52.json + the step log: the changed region was
verified by direct frame viewing, and the rest of the film is
byte-identical to the film pass 1 reviewed. The re-check remains
owed when the model recovers.

## Stage record

The episode-state `record full_render` seal was attempted on
2026-12-07 and refused, verbatim: the entry must carry cold_review
(F7) and stills_review (F8) records and an F1–F6 attestations list;
the bound run record carries no record_hmac signature; the
normalised F9 determinism outcome is not in the seal's expected
shape. The box run record is unsigned by design (the box holds no
seal key — expected behaviour), and the delivered film's cold
re-check stands under the recorded provider-outage waiver, so the
seal's F7 binding cannot be satisfied this round. As in the E13
and E14 rounds — neither carries a full_render state entry; both
closed Gate 5 on this archive pattern — the stage is recorded by
this archive: full-render-record.json, the byte-exact box
run-record.json, check_render-outcomes.json, both QC reports, the
drivers, and the upload record. The refusal is recorded here, not
worked around.

## Upload

Private viewing upload via the interim driver on the frozen tool's
transport pieces: channel verified, no prior E15 upload present,
uploaded SHA-256 equals the checked film. Video id 8rJ3FRsYJVE,
private. No scheduling, thumbnails, captions or Test & compare —
those wait for the owner's viewing. Record:
build/gate5/upload-record.json.

## Cold-review re-check retry (2026-12-07) — still owed

The owed gemini_qc re-check was retried on the delivered film
(pull-a52/final.mp4, SHA-256 be372ef6…, the bytes uploaded as
8rJ3FRsYJVE) with the identical invocation as pass 1: whole-file
video pass, gemini-3.8-flash, budget 1. Three attempts were made
(the round's cap); all three failed provider-side with HTTP 503
("This model is currently experiencing high demand") at the
generate step, 0 requests consumed each time. Verdict INCOMPLETE;
report: build/gate5/gemini-qc-video-final2.json. Episode budget
unchanged: 1 of 5 requests consumed (pass 1 only). The re-check
remains owed when the model recovers; the duplication fix
continues to rest on the recorded direct frame evidence (crowd
photograph once at ~10 s under its own credit; Roosevelt at
~40.6/42.8 s with his face clear of the plate).
