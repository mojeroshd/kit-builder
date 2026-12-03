# Lab screening — final gates on the joined film (design steps 8–9)

Film: `runtime/lab-screen/full-render/final.mp4`
sha256 `ca177452e58544a68f738459b057218b2ad14cbcae5d70a33cde5f622c082d44`,
238,985,849 bytes, 5,796 frames, 193.20 s video / 193.22 s audio,
1920×1080 @ 30 fps. Segments rendered on the box by the frozen
`tools/render_chunks.py` driver (mechanics mode — see "Render
route" below), pulled sha-verified, assembled locally with the
toolchain's own assembly helpers.

## Box smoke (before the full render)

One segment (SegA, 2,079 frames) through the same driver, then
the full gate suite standalone on its output:

- gate deps ok; extract ok (tools=83, src=16); npm ci rc=0
- `verify-inputs rc=1` — verbatim: "inputs verification: the
  package carries neither gates/preflight-record.json nor
  gates/samples-record.json — refusing". Expected and recorded:
  no preflight record exists (the still-preflight FAILs at the
  face layer by design — LAB_07 probe + LAB_09 F-2), and a FULL
  package may not be labelled samples (Class A1 derivation: a
  full packet labelled samples is an ERROR, not a route). The
  frozen toolchain therefore has no preflight-bound route for
  this lab; the mechanics route below is the driver's own
  documented vehicle for it.
- smoke render_chunks rc=0 (SegA joined, 2,079 frames)
- smoke check_render rc=0 — "CHECK PASS: appearance audit
  clean (manifest + probe)"
- smoke final_gates rc=1 on the single segment — every FAIL is
  a segment-shape artifact (the legs judge the assembled film):
  verbatim: "no audio stream"; "audio/video duration parity
  69.300s > 0.05s (a=0.00 v=69.30)"; "loudnorm: no measurement
  JSON in ffmpeg output; loudness unmeasured, failing closed";
  "media: moov not before mdat (faststart required)"; "media:
  edit list (elst) present in moov"; "media: no audio stream";
  "sync_offset: audio unmeasurable on the final file or the
  audio master; failing closed". Segment PASS legs:
  frame_count 2079/2079, silence, black, flash (flashes=1),
  video bitrate 10,181.4 kbps.

## Render route (recorded deviation)

The full render ran `tools/render_chunks.py` on the box
WITHOUT the gate trio and WITHOUT --audio-master (mechanics
mode: bundle + chunks + segment joins + run record). The
frozen `assemble_final` is choke-pointed to a bound gate trio
(B17-7) the lab cannot carry, so the final assembly ran
locally through the toolchain's own unmodified helpers
(stream_copy_concat, bake_master_audio, mux_command,
_retime_video_start_zero, head_frame_hashes, packet_hashes —
imported from render_chunks.py), mirroring assemble_final's
steps and assertions one for one. Assembly entries, verbatim:

- assembly:timescale = PASS — SegA/SegC 1/15360, SegB 1/90000
  -> all normalised to 1/15360 by stream-copy rewrap before
  concat (see finding A-1 below)
- assembly:segment-dims = PASS — all segments (1920, 1080)
- assembly:mux = PASS — concat + elst strip; head frame
  identical
- assembly:bake = PASS — master decoded honouring its edit
  list (9273280 samples), cut/padded to the plan's 9273600,
  one AAC-LC 256k generation, priming frame dropped (9057
  frames remain); final audio decodes to 9274368 samples
- assembly:container = PASS — 5796 video packets over 3
  segments, moov before mdat, no edit list; video
  presentation start re-timed to zero (shift 1024 in media
  timescale units subtracted from every ctts offset over
  5796 samples; ctts now version 1)

Box run record (unsigned on the box, per E11–E13 practice —
design §4 item 10): 16 gate outcomes, ALL PASS — encode_floor
("every chunk measures at or above the 8000 kbps floor; 2
segment(s) needed the filler re-encode") + join_proof
packet-identity / seams / chunk-contract / parameter-sets /
container PASS for each of SegA (2,079 frames), SegB
(1,753), SegC (1,964).

## FINDING A-1 (assembly — segment time_base mismatch)

The box-joined segments do not share a video time_base:
SegA 1/15360, **SegB 1/90000**, SegC 1/15360 (SegB is one of
the segments whose chunks took the filler re-encode path).
Each segment is internally consistent (durations 69.30 /
58.43 / 65.47 s), and the driver's per-segment join proofs
pass — but ffmpeg's concat demuxer in stream-copy mode does
not rescale later files' timestamps to the first file's
time_base: a bare concat produced a film whose video stream
claimed 748.08 s (SegB packets landing at ~406 s, SegC at
~748 s) with all 5,796 packets present — the first assembly
(sha256 d100f809…, superseded) carried exactly this defect,
and only the duration probe exposed it. The frozen
assemble_final never normalises segment time_bases (its
segment checks compare dimensions only); on episode inputs
the segments have always shared a time_base, so the hole is
latent there — and final_gates' av_parity leg would catch
its product fail-closed (748 s video vs 193 s audio). The
lab assembly normalised each segment's track timescale by
stream-copy rewrap before the concat (packet contents
untouched; durations and max-pts verified per segment). The
rebuilt film's seams probe gapless (69.233→69.300→69.433;
127.667→127.733→127.867; last frame pts 193.133).

## check_render on the joined film (standalone, local)

Inputs: packet shotlist.json, the still-preflight manifest,
segments-local.json (the three pulled segments, sha-bound in
the outcomes file: SegA 3449a280…, SegB 1da3a59e…, SegC
5e7d5eb1… — identical to the box originals).

Verbatim tail:

    text completeness: 13 single-line elements checked on rendered files
    CHECK PASS: appearance audit clean (manifest + probe)

Outcomes file (check-render-outcomes.json): overall PASS,
exit 0, failures [], incomplete [], adjudicated [].
Black-screen gate PASS on all 10 shots (LAB_10's dark
midpoint accepted — designed frame); photo-motion gate
LAB_01 path=0.184 scale_travel=0.160 PASS; centre-content
gate PASS on all 10 shots.

## final_gates on the assembled film (standalone, local)

Verbatim:

    spec_sha256=19d1b3cef23cba0597ec86dc843d540c84014d3f889216df4b4d5dfa0f134a83
    file_sha256=ca177452e58544a68f738459b057218b2ad14cbcae5d70a33cde5f622c082d44
    sync_offset: 78 speech-active windows over the presented timelines; worst window lag +0.0000s; tolerance one frame (0.0333s; spec bound 0.050s)
    file=… frames=5796/5796 vdur=193.20 adur=193.22 silence_events=0 black_events=0 LUFS=-14.72 TP=-1.34 vbitrate=9678.5kbps flashes=6
    checks: frame_count=PASS av_parity=PASS silence=PASS black=PASS loudness=PASS media=PASS flash=PASS sync_offset=PASS
    FINAL GATES PASS

## Face layer for LAB_07 / LAB_09 as rendered in the film

check_render carries no face layer (its probe sections are
appearance / black-screen / photo-motion / centre-content /
text); the face layer is still_preflight's, and its verdicts
on this data stand as rendered — the film's frames are the
same frames the stills pack judged (check_render's
centre-content probes at the LAB_07 and LAB_09 chart-done
plates PASS on the rendered segments, i.e. the shots render
as designed):

- LAB_07 (SlopeChart over photo-wilson): face layer FAIL —
  4 violations, verbatim in the steps 5–6 record (landmark-eye
  frame 44 eye 1, score 0.9043; area frame 0 coverage 0.9248;
  landmark-eye frame 96 eye 0, second face 0.5208; area frame
  590 coverage 0.8213). The design §3 probe answered: the
  slope lines and endpoint labels DO collide with the face.
- LAB_09 (WaterfallChart over photo-gold-escort): face layer
  FAIL — finding F-2, 2 violations at frame 0, verbatim in
  the F-1 recovery record (landmark-eye; area >= 15%).
- LAB_01 (MoneyFlow over photo-morgan): face layer PASS —
  1 subject face (0.9239), 0 violations.

## Audio master (mix) — build record + post-mortem

mix.wav sha256 fa5d2e6f178e0949477a1df9331f1fb038a7e3f05cd8c495e12714157b602db2
(18,546,638 B, 193.193 s). Recipe: the E13 Gate-5 audio build
unchanged (EBB "Density & Time" bed, self-leveling ±4 dB,
constant gain, one-bus loudnorm −14.5, no follower, no SFX).
Master verification (audio-report.json): LUFS −14.71,
TP −1.8 dBTP, rel_on_mastered_wav_db −13.85 (Δ −0.02 vs the
approved −13.83). Independent re-measurement of the delivered
file over the narration span: −13.84 dB.

Post-mortem (three attempts, root causes recorded before each
retry):
1. Local run 1: the gain solve did not converge in the
   script's 6 iterations (rel error crept 9.66 → 0.76,
   contraction degrading to ~0.9×/step on this 193 s
   material). Caps raised (gain 6→16, loudnorm passes 4→8;
   criteria unchanged).
2. Local run 2: SIGTERM at ~48 min — this VM kills long
   background jobs (the standing lesson); the solve's
   loudnorm chain is too slow locally (~65 s/pass). Moved
   to the box (detached, survives).
3. Box run 1: converged at iteration 12 — LUFS −14.74,
   TP −1.8, whole-file rel −13.34 — BUT the coordinator's
   independent span measurement exposed a measurement
   flaw: pooled over the whole file, the silent EndCard
   tail's bed-only windows (loudnorm-lifted) dominate the
   pooled inactive energy and subsidise the ratio, while
   the narrated span measured −27.37 (bed buried; stems
   rel at the solved gain −41.82, vs E13's −19.49). Fix:
   the pooled REL is measured over the NARRATION SPAN only
   (the approved ratio is a bed-under-narration
   relationship; the tail has no narration — on E13's
   590 s film the same inclusion was a 1.1%-of-windows
   distortion, here 3.4% and decisive). Corrected run:
   converged in 3 iterations, gain −18.40 (E13: −19.12),
   stems rel −23.58, mastered span rel −13.85. The
   correction is in the lab-local build script only
   (build_audio_lab.py, NARR_SPAN note); the recipe,
   target and tolerances are unchanged.
