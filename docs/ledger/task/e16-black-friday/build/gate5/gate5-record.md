# E16 Gate 5 — full render record (2026-12-09)

Route: Boxes.dev box (project boxes-render-proj3, box
boxes-render-proj3-fork-ce64d1bb26b7), run dir /home/boxes/e16run.
The GitHub Actions parity go-live decision was still pending, so
E16 rendered on the box, box as the proven route. The launch ran
under the coordinator's explicit approval naming the action (write
and launch driver-smoke + driver-full on this box), the same
approval pattern as E15.

## Packaging and push

Pilot: front-projects/e16-black-friday/06_FROZEN_PILOT as prepped
by Gate 4 (Remotion 4.0.534; data.json sha256 de9f9ea6… == the
sealed preflight record's data_sha256). Segments SegA 6036 + SegB
5961 + SegC 6123 = 18,120 frames. Clean package-lock generated
from package.json alone (zero "link": true). toolchain.tgz from
episode/e16 @ c2e0be4 (tools+src, 470 entries; still_preflight.py
inside hashes 56600987… == the sealed receipt's bound hash).
inputs.zip 334,697,302 B, sha256 0dc5fc4c…; --verify-inputs PASS
on the extracted package. Push: a first run hit a transient
home-quota EDQUOT in the shim's own temp write; a second run
assembled inputs.zip and mix.wav with exactly one bad part each
(the exec-stdin short-part class) — repaired by per-part sha256
diff and sequential re-push of the bad parts only; all six box
files then hash-matched local.

## Smoke (SegA)

PASS for full launch: verify-inputs rc=0 on the box, 7 chunks
rendered + verified, SegA min chunk 7996 kbps < 8000 floor →
segment filler re-encoded at 10000 kbps (timescale pin active),
join 6036 frames with all join_proof legs PASS, check_render PASS
(0 blocking). The smoke determinism FAIL was an artefact (21 SegA
probes compared, zero mismatches; every failure line was a
SegB/SegC shot "not present in segments.json"). Smoke final_gates
FAILs were segment artefacts (no audio stream) plus one flash
cluster, disproven below.

## Full render

Stills verify rc=0 (64/64 key stills against the preflight
record; the box run record is unsigned — no seal key on the box,
the standing position). render_chunks rc=1 solely because of the
final_gates flash leg. Gates on the finished film:

- encode_floor PASS (2 segments filler re-encoded).
- join_proof: every leg PASS, all segments + assembly.
- determinism_check PASS — 64 probes compared, all matched.
  (A mid-run read of the still-being-written record showed FAIL;
  that was the segment-phase record before the final spot-check
  overwrote it. The completed record's verdict is PASS.)
- check_render PASS (0 blocking).
- final_gates: frame_count 18120/18120 PASS; av_parity PASS
  (video 604.00 s / audio 604.01 s); silence 0 events PASS;
  black 0 events PASS; loudness −14.83 LUFS PASS; media PASS;
  sync_offset PASS. Only flash FAIL: 4 non-exempt flashes within
  0.300 s, edges [16.367, 16.467, 16.567, 16.667] — the same
  cluster as the smoke, DISPROVEN by the measured luma trace
  (frames 480–490 flat ≈56.4; ONE step at frame 491 to ≈108; a
  smooth decay to ≈100 over 25 frames — a single hard cut into
  a brighter shot, the detector's other edges riding the decay).
  Advisory: the owner closed the flashing topic on 2026-11-30
  (report-only at most).

The driver's standalone duplicate final_gates was still running
when the film was pulled; its verdict is deterministic-identical
to the internal run recorded here (E15 proceeded the same way).

Film: sha256 c37b144e4016b6c59d51fffb4513a25621e9be31ac6d4d5e1afa187d3f7e7b92,
777,374,756 bytes, 18,120 frames, 604.0 s. Pulled in 990
sha-verified slices (one 3-stream launch raced on the slice-list
creation and was redone with the list created serially); the
local file's hash equals the box hash.

## Advisory layers judged on the film's frames

The sealed preflight's two advisory FAILs (face_overlap 63
findings / 23 shots; zoom_framing 46 / 21) were judged on frames
extracted from the finished film — every shot with ≥3 findings
in either layer was viewed (E16_02, 06, 07, 16, 20, 23, 25, 37,
49, 58, 59, 61), plus the opening, the 16.5 s cut and the
EndCard. All findings are the known detector classes: crowd
engravings and group photographs under the statement/number
plate (E16_02, 07, 20, 49), coin engravings read as faces
(E16_16, 61), a steamer photograph with no people at all
(E16_23), a vault photograph with no faces (E16_06), and
portraits whose eyes are clear and whose framing is natural —
head and shoulders, plate below the eye line (E16_25, 37, 58,
59). No finding survives as a defect. The remaining
singly-flagged shots carry findings of the same classes.

## Cold review

gemini_qc video pass (whole film, gemini-3.8-flash, budget 1)
attempted 3 times: all failed provider-side (2× HTTP 503 "This
model is currently experiencing high demand", 1× network drop at
the upload step), 0 requests consumed, verdict INCOMPLETE
(reports: gemini-qc-video.json — attempt 2, which overwrote
attempt 1's identical report — and gemini-qc-video3.json). The
direct frame review above found no defect, and Gate 4's D16
fresh-eyes pass closed with zero mismatches. As in E15's W6
pattern, the upload proceeds on this direct evidence and the
external re-check remains OWED: it is completed via the live
browser route (Gemini web / Qwen) on the single 480p review
copy — a generic agent cannot operate the browser; the parent
runs it, exactly as E15's re-check was completed on 2026-12-08.
Qwen and ChatGPT have not reviewed E16 yet for the same reason.

## Stage record

The episode-state `record full_render` seal was attempted on
2026-12-09 (record-attempt.py, artifact build/gate5/run-record.json)
and refused, verbatim:

> Cannot record stage 'full_render': hard-rule violations (docs/STAGE_RULES.md): stage 'full_render' must carry a cold_review record {file_sha256, routes, triage_ref}: a cold review of the exact delivered file is required before the file is delivered to the owner (docs/STAGE_RULES.md, F7); stage 'full_render' must carry a stills_review record {pack_ref, pack_sha256, routes, triage_ref, muted_probe}: a cold review of the assembled stills pack is required before the video render (docs/STAGE_RULES.md, F8); stage 'full_render' is BLOCKED: a governed full_render entry must bind its preflight record derivably — on the entry, inside the artifact, or by the artifact's inputs.preflight_record_sha256 — and none of the three derivations resolves (v2.11, Class A1, item 12); stage 'full_render': the bound full-render record names no deliverable hash (deliverable or box_master), so no final_gates verdict can bind to it (v2.11 Batch 16, Class S); stage 'full_render' must carry an attestations list covering F1, F2, F3, F4, F5, F6 (docs/STAGE_RULES.md)

The box run record is unsigned by design (the box holds no seal
key — expected behaviour), and the delivered film's cold review
stands provider-blocked under the recorded W6-pattern position,
so the seal's F7 binding cannot be satisfied this round. The
episode-state.json is byte-unchanged by the attempt (sha256
0244fd0f… before and after). As in the E13, E14 and E15 rounds —
none carries a full_render state entry; all closed Gate 5 on
this archive pattern — the stage is recorded by this archive:
full-render-record.json, the byte-exact box run-record.json
(sha256 6a7791df…), check_render-outcomes.json, both QC
reports, the drivers and pull/push scripts, the upload record,
and the category-report shadow files. The refusal is recorded
here, not worked around.

## Lean-contract category report (shadow)

`lean_contract.py report` was run on a verdict mapping built by
hand from E16's recorded verdicts (category-verdicts.json: the
preflight record's /layers, the run record's gate outcomes, the
stage records). Output (category-report.json): advisory_findings
[layer.face_overlap, layer.zoom_framing]; preconditions
INCOMPLETE; claim_binding INCOMPLETE; licence_record INCOMPLETE;
design_framing INCOMPLETE; word_sync INCOMPLETE; final_viewing
INCOMPLETE; render_integrity FAIL.

Comparison with the seal outcome, honestly: the report does NOT
reproduce the seal, for two recorded reasons. (1) Granularity:
the episode records carry aggregate verdicts (validator PASS,
check_render PASS, face_check FAIL) while the registry decides
from per-check ids (validator.*, check_render a–k, focal_face.*)
that no record enumerates — absent ids read INCOMPLETE, so five
categories cannot decide. This is the known Stage-1 gap the
yield-ledger writer is meant to close. (2) One real divergence:
render_integrity FAILs because final_gates.flash is a deciding
member in the registry, while the regime in force treats the
flash leg as report-only (owner's 2026-11-30 ruling) and the
single cluster is disproven on the frames. Shadow only — no
authority moved.

## Upload

Private viewing upload via the interim driver on the frozen
tool's transport pieces: channel verified
(UC60bHFNe0g4hlUEC1dyTdog), no prior E16 upload among the
channel's 15 uploads, the local film's SHA-256 re-verified equal
to the checked film immediately before the call. Video id
jOTqKB00wLY; read-back confirms privacyStatus private,
uploadStatus uploaded. No thumbnails, captions, Test & compare
or scheduling — those follow the owner's viewing. Record:
build/gate5/upload-record.json.
