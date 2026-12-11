# E18 render-join gate fixes — run 48647188602 (2026-12-10)

Run 48647188602 (episode/e18 @ a0c9feaa): 21 chunks rendered OK,
join failed gates. Five findings, five root causes. The film
artifact and the e18-inputs prerelease were deleted under the
owner's public-render-files order the same night; no final.mp4
is held locally and no public render inputs are recreated
without a parent route decision (private repo / box / other).

## 1. Determinism E18_17 (37.0%) + E18_71 (33.9%) edge disagreement

Not font/asset drift. Content identical: block means
0.80/0.00% and 0.82/0.00%, thumbnail 1.36/0.00% and
1.40/0.00%, shift (0,0), visually the same frames. The grade
bakes film grain into photo assets (limits.json grade, photo
grain_sigma 5.0); the preflight still preserves the grain
pixel-for-pixel, the H.264 encode (plus the SegA/SegC HRD
re-encode at the join) smooths it away. On soft content
(E18_17 Gilbert Stuart portrait, E18_71 Federal Hall
engraving) grain pixels were most of the edge union, so
identical content measured 33–37% edge disagreement at
single-pixel scale (cap 20%). After one separable [1,2,1]/4
blur pass (sigma ~0.7 px) the same pairs measure 1.0% /
2.5%. Fix (09bdb305 + b00df6e2): determinism_check judges
edge structure after that blur on both images; PLANT-NUMBER
and PLANT-CROP still fail, new GRAIN fixture reproduces the
class. determinism_negative_tests: PASS (14/14).

## 2. E18_04 plate-lead 4.60 s

Two layers. (a) Design: label_at_final put the label reveal
at 4.82 s (count landing) while value+plate land at frame
2/6. Removed in spec.py (09bdb305; syntax repaired
b00df6e2-era rebuild): label now reveals at count start
(0.2 s), reading "200,000,000 IN CIRCULATION · THE REAL
DEBT" while the count descends from $200,000,000 — the
label names the starting figure, coherent on screen.
Manifest: value-plate/value-label-plate from frame 2,
value/value-label from frame 6. (b) Gate drift:
check_render's plate-lead pairing lacked window_gates'
own-plate exclusion (v2.7 RT-07) — value-plate claimed
value-label by id prefix although value-label-plate backed
it on time; preflight (window_gates) passed the same
manifest the join failed. Exclusion ported to check_render
with gate fixtures (late label with own plate passes,
without own plate still fires). gate_negative_tests: PASS.

## 3. E18_27 photo probe std 7.3 < 8.0

Real: the Teniers money-changer painting is a dark scan
(original mean 32.8, std 8.4); baked + NumberCard dim 0.8
gave frame mean 31.8, std 7.3 — figures barely readable,
right half near-void. Asset brightened at source
(scenes/assets) and re-baked: asset mean 59.8, std 12.5;
expected probe std ~10 (verified on the new stills).
Licence unchanged: public domain, Wikimedia Commons
(Yale University Art Gallery scan), pool source_url
unchanged. photo-madison (E18_03) darkened in the same
round for flash; portrait unharmed on inspection, kept —
no further flash iteration (see 5).

## 4. True peak −0.89 dBTP > −1.0

Mix wav measured TP −1.19; two AAC encodes (packager
256k, bake) added +0.30 dB. build_mix_e18 loudnorm TP
ceiling −1.2 → −1.6 (09bdb305). Rebuilt mix: LUFS −14.67,
TP −1.59 wav, REL −13.47 (target −13.83 ± 1.0), AAC
round-trip TP −1.43 (256k) / −1.41 (second encode) —
margin 0.41 dB under the −1.0 ceiling.

## 5. Flash — ADVISORY / WAIVED per owner ruling 2026-11-30

Owner closed the flashing-light topic 2026-11-30
(report-only). The gate still blocked the join (4
non-exempt flashes, edges 11.667–11.967 s). No flash
content work. final_gates.ADVISORY_CHECKS = {flash}: the
measurement still runs and prints flash=ADVISORY-FAIL with
detail, but it cannot enter the fail list or block a join;
lean-contract registry final_gates.flash is now role
advisory, blocks_today False, disposition advisory
(b00df6e2). Every other final gate unchanged, fail-closed.
Note: the flash measurement itself took 3671 s of the
join; dropping the measurement entirely is a parent
decision, not taken here.

## Rebuild chain (2026-12-10, after fixes)

shotlist (semantic diff: only E18_04 label reveal) →
acoustic reassembly (60 statements, 43 reveals) → mix
(above) → prep (re-bake, data.json, library sync
b00df6e2) → manifest 1920+540p → stills 279 → samples →
D16 spot → preflight → scene_sample re-seal → package +
verify-inputs locally. Dispatch waits on the route
decision; no public prerelease recreated.

## Render outcome (2026-12-11)

Merged origin/main into episode/e18 (e7853b52; final_gates
flash advisory + main advisory shadow checks both kept,
blocking_fails excludes flash; registry 87/92). Preflight
rerun on merged catalogue, scene_sample re-sealed (e0c409ec).
Inputs packaged (sha256 25697292…), verify-inputs PASS,
prerelease e18-inputs, render run 48684498104 chunk_frames
900: SUCCESS. Join gates: determinism 93/93 PASS,
check_render PASS, final_gates PASS (18644 frames, 621.47 s,
LUFS -14.68, TP -1.36, flash=ADVISORY-FAIL edges
75.267-75.567 non-blocking; advisory shadow checks NOT_RUN,
inputs not supplied). Film sha256
735f9790efb0dd4210624bc63311ddd7376472a6f10d8ef23eb03f1ea5f77bce.
Inputs prerelease deleted by workflow cleanup.

DEFECT (mine): I deleted all run artifacts after pulling
final.mp4, including rendered-segments which carried
out/run-record.json — the unsigned record the local
verify-and-sign bridge needs to seal full_render. Privacy
delete-after-render applies after the bridge pull, not
before. Re-render dispatched (run 48704744687, inputs
sha256 21ef0fca…, final stills regenerated) to recover a
signable run record; artifacts deleted only after
run-record + film are pulled and verified.

## Re-render + upload (2026-12-11)

Run 48704744687 SUCCESS (same gates: determinism 93/93,
check_render PASS, final_gates PASS, flash ADVISORY-FAIL).
Film sha256 1115b0af866d420deea5fc452fe6caabac3d00d829189b20cb980c2ee0db2f0f,
776,069,751 bytes, 621.48 s. Run record pulled from
rendered-segments by HTTP range (small files only), then all
run artifacts deleted (0 remain); inputs prerelease deleted
by workflow cleanup. Run record verify-and-signed locally;
full_render sealed (build/full-render-record.json +
build/run-record.json, cold_review gemini-api, structured
triage build/cold-review-triage.json, zero accepted defects).
Review copy: one 480p encode, 17,374,247 bytes. Gemini API
QC: video clean (1 minor repeat claim rejected with shotlist
evidence), text fully supported, audio diff = ASR
normalization only. Qwen: no API route recorded, web upload
flagged for parent browser step.
Private viewing upload: video 5BRcqyYRYes
(https://www.youtube.com/watch?v=5BRcqyYRYes, private;
Studio https://studio.youtube.com/video/5BRcqyYRYes/edit),
title "What Was the Continental Dollar? $200M to $5M, the Tax
Nobody Voted For", channel verified Time And Ledger.
Captions NOT attached: caption binding requires the sealed
final_package record, which requires P4 thumbnails (Google
Flow, browser) — captions attach at set-visibility.
Schedule NOT set: release_check requires cold_pass PASS +
owner_view.approved bound to the film hash; owner has not
viewed yet. Slot held in plan: Thu 2026-12-17 16:00 ET
(2026-12-17T21:00:00Z) after owner approval + final_package
seal + release recompute. Verification cron not created
(nothing scheduled yet).
