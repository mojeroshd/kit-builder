# E14 Gate 4 — owner fix round (2026-12-04)

The owner watched the sealed scene sample (sha256 7a3ae641…) and
reported two defects. Both were measured before any fix; his eyes
and ears are ground truth. This file is the triage addendum for
the amended scene_sample record: every finding carries a verdict
(ACCEPTED = proven defect, fixed; REJECTED = measured not-a-defect
or not curable in the authoring space, with the evidence).

## Finding 1 — no music in the sample — ACCEPTED, fixed

The sealed samples file was built narration-only, so the owner
could not judge the music. FIX: the samples are rebuilt on the
same D12 windows (0–20 / 315.112–335.178 / 631.545–651.545) with
the FULL MIX — the episode's own recipe (the E13 Gate 5 audio
build): the real EBB track "Density & Time" at episode time +
0.80 s, bed self-leveling from the bed alone over the whole
episode (15 s windows, ±4 dB clamp), ONE constant gain solved in
a closed loop on the full-episode mix, one-bus measured loudnorm.

Measured on the mastered episode mix (the binding statistics):
solved gain −20.91 dB in 3 iterations; REL **−13.64 dB** (target
−13.83 ± 0.5); integrated loudness **−14.72 LUFS** (target −14.5
± 0.5); true peak **−1.80 dBTP** (≤ −1.0). The windows are sliced
from that mastered episode mix, so the sample carries the exact
Gate 5 audio.

Measured on the delivered samples file itself (fidelity check —
an excerpt's pooled REL/LUFS are properties of the excerpt's
window population, not of the mix; the three windows measure
−28.25 / −15.50 / −5.29 individually on the master slices):
decoded REL −8.18 dB vs −8.19 dB on the master slices (Δ 0.01);
per-window RMS master vs decoded: −14.55/−14.56, −15.44/−15.47,
−16.50/−16.52 dB (Δ ≤ 0.03); true peak **−1.21 dBTP**; excerpt
integrated loudness −15.46 LUFS (window-determined; the episode
master is −14.72). Full numbers: samples/audio-verification.json.

Two build defects found and fixed on the way (recorded in the
friction log): (a) the gain solve was first attempted on the
concatenated 60 s windows — the recipe's measured loudnorm
under-delivers ~0.5 dB per pass on short material and the solve
oscillates without converging; the solve belongs on the episode
stems, which is also the more faithful sample. (b) Per-part AAC
encodes cold-start per window: the middle window opens on a hot
narration transient and its encode overshot to +0.46 dBTP from a
−1.80 dBTP master; the audio is now encoded once, continuously,
over the whole samples file.

STANDING RULE from this finding: samples carry the full mix from
now on — a narration-only sample hides the music from the owner's
ear and is not a faithful sample.

## Finding 2 — face zoom centred on the neck, not the eyes — ACCEPTED, fixed at the source (7 of 8 shots)

Measurement (the face gate's own machinery: face_overlap
.photo_chain at each shot's final probe frame; eye point from
YuNet landmarks, else the eye-band centre; ΔY = the zoom
end-centre's face-fraction Y minus the eye fraction Y, in face
heights; a shot is engaged when its subject face is dominant,
mapped height ≥ ~0.25 of frame height). Of 90 measured face
instances, 8 dominant-face shots were proven OFF — the zoom point
sat at face fraction 0.88–1.49 (chin/neck, or below the box) with
the eyes at screen y 0.009–0.135, at the frame's top edge. The
owner's screenshot (E14_01: ΔY +0.434, eyes at screen y 0.019)
was exact. The remaining face shots were measured NOT engaged
(banknote engraved portraits — focal y is a physical no-op there,
vertical overflow 0, eyes mid-frame 0.285–0.597; crowd/scene
shots with no dominant face) and are unchanged.

FIX: re-aim props.focal in spec.py (the authoring input the
renderer consumes), rebuild, re-render the affected stills
(deleted first — render_stills skips existing files), full
clean-tree still_preflight re-run: **PASS on every layer**
(face-overlap PASS: 75 backed shots, 68 protected faces; receipt
git commit 75d18c5, dirty false; record sha256 49fea197…).

Per-shot result (final probe frame; ΔY in face heights; the
frozen face gate — no plate may cover an eye — and the authoring
bounds bind several shots above the exact solve):

| shot | focal y | ΔY before → after | eyes at screen y before → after | note |
|---|---|---|---|---|
| E14_01 Cleveland | 0.48 → 0.185 | +0.434 → −0.073 | 0.019 → 0.581 | band solve 0.2275 pulled down until a member sub-detection's landmark clears plate-2 |
| E14_21 Carlisle | 0.41 → 0.2892 | +0.299 → 0.000 | ~0.30 → 0.500 | exact solve |
| E14_12 Sherman | 0.18 → 0.086 | +1.127 → +0.879 | 0.063 → 0.160 | geometry floor (focal point must stay in frame at scale 1.2: y ≥ 0.0833) |
| E14_18 Cleveland-2 | 0.28 → 0.095 | +0.765 → +0.574 | edge → 0.274 | validator proximity floor |
| E14_68 Morgan-2 | 0.22 → 0.086 | +0.741 → +0.375 | edge → 0.318 | geometry floor |
| E14_71 Bryan | 0.26 → 0.1685 | +1.111 → +0.674 | edge → 0.317 | validator proximity floor |
| E14_27 gold eagle | 0.40 → 0.28, statement zone centre → lower | +0.946 → +0.511 | 0.087 → 0.277 | the centre plate crossed the head's eye line at every legal focal; the plate moved, not only the face |
| E14_61 Morgan | 0.42 (sealed, restored) | +0.520 → +0.520 | 0.009 → 0.009 | NOT cured — see below |

In every cured shot the eyes leave the frame edge for the
upper-middle and no plate covers an eye (gate-verified); the
residual ΔY is the measured distance the binding floor leaves
between the zoom point and the eye band — recorded, not hidden.

### E14_61 — the one shot not cured (REJECTED as not curable in the authoring space, with proof)

The band solve for photo-morgan is focal y 0.1752. An exhaustive
search over the authoring space (focal y 0.05–0.45 in 0.01 steps
× 6 camera shapes, judged by the frozen run_face_layer itself,
plus zone analysis) proves no legal value satisfies BOTH the
face gate and the eye rule: Morgan's face renders ~730–1020 px
wide with his right eye at the right-zone plates' left edge
(x ≈ 849), and the plate band (y 349–645 dilated) is taller than
the eye-to-nose distance at render scale (~170–250 px), so the
eyes and the nose member's eye-band strip can never both clear
the band on the same side. The only gate-passing focals
(y ≥ 0.41) reproduce the owner's defect (eyes at screen y
0.009–0.029). Zone alternatives fail measurably (centre/left
cover more of the face; lower fails the 15% area rule at any
eye-band focal, 30–34%). The sealed focal 0.42 is therefore
restored unchanged and the shot ships as designed. The cure
exists only outside this round's remedy: a wider re-crop of the
LOC original (LCCN 92517707) at the pool layer, face
left-of-centre — a programme decision, recorded in the friction
log.

## The gate gap (programme item, not built mid-episode)

This defect reached the owner because the preflight face check
measures plate-vs-face overlap but NOT the zoom centre against
the eye band: a shot can pass every gate with its zoom resting
on the neck. A zoom-centre-vs-eye-band check (photo_chain at the
probe frames, ΔY tolerance per the channel-taste rule) belongs
in still_preflight. Recorded in the friction log as a programme
item for the next library version, via lab screening.

## Amended deliverable

e14-samples.mp4 rebuilt from the corrected renders with the full
mix: sha256 01f10f43f911de7b2ce7e44eaaa41ee459f3fc38de8f5bdc1aa8b30606eab677, 14,325,682 bytes, 1802 frames,
60.067 s, 960×540, 30 fps, same D12 windows. Review encode
(CRF 28) regenerated and the GitHub release asset
(tag e14-samples-20261204) updated.

## E14_61 — CURED at the pool layer (2026-12-04, later the same day)

The recorded cure candidate was applied: a wider re-crop of the
LOC original (LCCN 92517707) at the pool layer, face
left-of-centre. The crop is carried in process_assets.py's CROP
table (fractions 0.1957, 0.1081, 1.0000, 0.4922 of the
1022×1536 raw = px (200, 166)–(1022, 756), an 822×590 asset);
the canonical filename is unchanged (assets/photo-morgan.jpg)
and the original stands under assets-original/. Pool audits
re-run for the asset: face re-measured with the gate's own
enumerator (one face, score 0.920; pool box x0 0.1131, y0
0.1803, x1 0.5902, y1 1.08 — the detector's box reaches past
the crop's bottom edge), identity text re-scoped to the pooled
frame in gen_pool_src.py (head and shoulders only; the cravat,
pince-nez, watch chain and 'No.1' fall outside this crop).

Why it works where the authoring space could not: the old
crop's plate conflict was a marginal sub-detection (score
0.4998) whose eye disk grazed the first plate's dilated corner,
and every gate-passing focal pushed the eyes to the frame edge.
At the new crop an oracle search over crops × focals × camera
shapes (900 run_face_layer calls) found the passing region
wide; with the camera UNCHANGED (DRIFT_LEFT 1.04→1.20,
tx −10→−8) the gate passes over focal y 0.1125–0.55+, and the
exact eye-line solve is focal (0.3515, 0.4908): ΔY +0.000
(before +0.520), eyes at screen y 0.500 (before 0.009), face
gate PASS with zero violations at the solved focal. The full
clean-tree still_preflight re-run (receipt git 9ccb5dd, dirty
false; record sha256 ac595b961b1d…) passes EVERY layer —
validator, layout at both scales, geometry, word-sync,
assembly, window-gates, asset-mix (text-page flat backing
36.0%), stills pack, face-overlap (75 backed shots, 68
protected faces) — and E14_61's bound face record reads PASS,
zero violations, max coverage 0.0593 (limit 0.15).
measure_zoom_eyes independently solves the same eye-centre
focal (0.4908) and returns verdict ON for the shot. Frame-verified on the re-rendered
final still: both eyes mid-frame, left of the statement plates,
no plate covering an eye. The per-shot table above stands as
the record of the earlier round; this section supersedes its
E14_61 row. E14_61 (episode 513.955–521.318) lies in NONE of
the three sample windows (0–20 / 315.112–335.178 /
631.545–651.545), so the cure changes no sample frame.

Amended deliverable (cure): the samples were rebuilt from the
final renders with the corrected builder and its delivered-file
verification passed; the file is BYTE-IDENTICAL to the fix
round's (sha256 01f10f43f911de7b2ce7e44eaaa41ee459f3fc38de8f5bdc1aa8b30606eab677,
14,325,682 bytes, 1802 frames, 60.067 s), so the CRF-28 review
encode and the GitHub release asset (tag e14-samples-20261204)
stand unchanged. The stills pack was regenerated from the final
stills: pack_sha256 c331759e5e1c2b71e6760859959f4490acedb57987c25e5a691c752bc087a15f
(26 sheets, runtime/e14/stills-pack/), bound in the new
preflight record; it awaits a fresh gemini-web stills route.
