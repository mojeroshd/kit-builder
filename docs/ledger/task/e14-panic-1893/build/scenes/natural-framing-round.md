# E14 Gate 4 — NATURAL-FRAMING ROUND (owner correction, 2026-12-04)

## The owner's ruling

The fix round cured the neck-zoom by moving the cover window onto
the face: the face sat centred and huge, a centre-zoom "landed on
the eyes", the body disappeared and the zoom ran to the image
centre instead of to the person. The owner rejected that cure
(«دور زده کار اصلی» — it dodged the real work) and restated the
rule:

> The shot starts from the photo's NATURAL composition (head +
> torso/body visible, as much as the asset itself holds); the
> camera zooms/pans TOWARD THE EYES — the eye position wherever
> it sits in the frame (off-centre is expected); the end framing
> is head-and-shoulders with the eyes on the eye band, the face
> NOT filling the frame. Never achieve the eye target by
> cropping/centring the face. Where an asset is inherently a
> tight bust portrait, keep its natural framing and record that
> beside the shot.

## Method

- All eight dominant-face shots re-derived in `spec.py` (the
  CAMERA table beside FOCAL): start scale 1.00 (the widest cover
  framing the asset admits), a gentle push, tx keeping each
  shot's established drift direction; focals re-anchored on the
  natural composition, never on the face centre.
- Proof chain per shot: the frozen `run_face_layer` oracle on
  the RE-RENDERED stills (stills deleted before every re-render;
  the renderer skips existing files), then the full clean-tree
  `still_preflight`.
- The same week the root-fix zoom-framing gate landed on main
  (`zoom_framing_check`, still_preflight layer `zoom_framing` —
  not retro-applied to E14's record, DECISIONS 2026-12-04). The
  parent handed its numbers down as this round's measured
  targets, and every shot below was ALSO measured with the
  gate's own assessor: (a) EYE TARGET — settled end-state frame
  centre within 0.25 face heights of the eye height; (b1) END
  FACE HEIGHT ≤ 0.75 of frame height; (b2) the start window
  reaches beyond the face box on a side where the asset holds
  ≥ 0.10 face heights more; (b3) the recorded face box < 0.60
  of the asset height. Residuals against those prongs are
  recorded per shot, not hidden.

## Per-shot proof (final authoring values)

| shot | focal | camera (scale, tx) | (a) dy | (b1) end face | (b3) share | (b2) start shows | frozen face layer |
|---|---|---|---|---|---|---|---|
| E14_01 Cleveland | (0.42, 0.185) | 1.00→1.14, −10→−8 | −0.073 ✓ | 1.052 ✗ residual | 0.357 ✓ | top | PASS |
| E14_12 Sherman | (0.53, 0.07) | 1.00→1.14, −1.2→1.2 | +0.836 ✗ floor | 0.369 ✓ | 0.174 ✓ | top+bottom | PASS |
| E14_18 Cleveland-2 | (0.48, 0.095) | 1.00→1.14, −1.2→1.2 | +0.574 ✗ floor | 0.374 ✓ | 0.245 ✓ | top+bottom | PASS |
| E14_21 Carlisle | (0.47, 0.3872) | 1.00→1.10, −1.2→1.2 | +0.243 ✓ | 0.572 ✓ | 0.227 ✓ | top+bottom | PASS |
| E14_27 Gold eagle | (0.44, 0.206) | 1.00→1.14, −1.2→1.2 | +0.243 ✓ | 0.415 ✓ | 0.157 ✓ | top+bottom | PASS |
| E14_61 Morgan | (0.3515, 0.32) | 1.00→1.12, −8→−10 | −0.046 ✓ | 1.154 ✗ residual | 0.808 ✗ residual | top | PASS |
| E14_68 Morgan-2 | (0.45, 0.086) | 1.00→1.14, 1.2→−1.2 | +0.375 ✗ floor | 0.533 ✓ | 0.205 ✓ | top+bottom | PASS |
| E14_71 Bryan | (0.41, 0.1684) | 1.00→1.30, 1.2→−1.2 | +0.674 ✗ floor | 0.338 ✓ | 0.116 ✓ | top+bottom | PASS |

Start/end framings frame-verified on the re-rendered stills:
Sherman, Cleveland-2, Carlisle, the gold eagle, Morgan-2 and
Bryan all start on head-and-torso (or the coin's full natural
composition) and travel to head-and-shoulders ends with the
face at 0.30–0.57 of frame height. The residuals:

- **(a) floor-bound residuals (E14_12/18/68/71).** Prong (a) is
  moved ONLY by the focal height (verified in the gate grid:
  dy is invariant to scaleTo). Each of these focals already
  sits at the frozen validator's focal-proximity floor (the
  recorded face box expanded by 0.25 of its size — the E8_11
  class): Sherman's floor is fy 0.0494 and even fy 0.0494
  measures dy +0.782; Cleveland-2's floor 0.0947 → +0.573;
  Morgan-2's floor 0.0627 → +0.311 (and 0.0627 itself fails
  the frozen layer on area coverage, measured in the solver
  round); Bryan's focal IS its floor (0.1684) → +0.674. No
  legal authoring value passes (a) on these four; the gate's
  own DECISIONS entry records exactly this class for E14
  ("floor-bound post-fix residuals… sealed history"). Their
  eyes end in the upper third of the frame (screen y
  0.21–0.30), on the eye band's side of the composition.
- **E14_01 (b1) 1.052.** The asset is a tall portrait whose
  recorded head alone is 0.357 of its height; the 16:9 cover
  slice is 0.387 of it, so the head is 0.92 of frame height at
  scale 1.00 before any push, and check_render's motion floor
  (scale travel ≥ 0.10) puts the end at ≥ 1.02. No wider
  source exists (the pool file IS the LOC original, 2192×3190)
  and the library holds no non-cover photo treatment (PhotoCard
  is also a full-frame cover carrier — its manifest photo
  element is bbox 1920×1080 with a camera). The push was
  reduced 1.20 → 1.14, the least the composite cross-check
  admits (below). Start = widest framing; the asset holds no
  torso inside any cover slice — recorded asset limit.
- **E14_61 (b1) 1.154 / (b3) 0.808** — see the pool proof
  below; the proven cure crop stands because both wider pools
  are impossible under the frozen face gate.

## E14_01 — the cross-check's detector instability

At push 1.12 the face layer's composite cross-check fired
`unregistered-face` in 2 probe stills: YuNet on the wider
composited stills returns a brow-to-jaw sub-box of Cleveland's
head (547×623, centre 200 px off the chain-derived union
centre, top edge 172 px below the derived top), which matches
no derived face by the centre-distance (≤ 24 + 0.25·w) or
truncation shapes. The F-1b false_face adjudication cannot
excuse it — re-detection over the event's raw preimage FINDS
the face (it is Cleveland himself); that path is for texture
features only. At 1.14 the still detector returns the fuller
head box and the event centre-matches: PASS on the
re-rendered stills. (At the sealed 1.20 it also passed; 1.14
is the least push that passes, taken per the less-zoom
instruction.)

## E14_61 — the three pools, with proof

1. **Cure crop 822×590 (px (200, 166, 1022, 756)) — STANDS.**
   Frozen face layer PASS (this round, on re-rendered stills);
   zoom gate (a) −0.046 ✓, (b2) top ✓; residuals (b1) 1.154,
   (b3) 0.808.
2. **Uncropped LOC portrait 1022×1536 — (b3) satisfied,
   frozen-impossible.** Gate numbers are the best of the three
   ((a) +0.031, (b1) 0.865, (b2) both sides, (b3) 0.294), but
   the frozen face gate cannot be satisfied in S61's zone:
   cover scale is width-bound (1.879), so the derived face is
   822–897 px wide; with tx floored at −10 the right eye ends
   at screen x 813–819 while the statement plates' dilated
   bands form a continuous wall from x 824.6, y 349–645 (the
   three plates' dilated bands overlap vertically), and the
   eye disk radius is 63–71 px. Clearing the wall needs the
   eye ≥ 71 px from it — horizontally impossible (6 px of
   clearance at best), vertically impossible inside the legal
   focal band (below the wall needs fy ≤ 0.089 < the pool
   proximity floor 0.1157; above it needs fy ≥ 0.322, which
   fails frame 0 against plate-0 and prong (a)). Zone=left is
   the same pincer mirrored. A 30-candidate oracle grid
   (fy 0.13–0.19 × scale × tx) failed landmark-eye at frame 0
   on every candidate (the main eye's disk grazes plate-0's
   dilated corner).
3. **Full-height crop 822×1536 (px (200, 0, 1022, 1536)) —
   (b3) satisfied at 0.359, frozen-impossible.** Including the
   torso re-includes its pattern phantoms: at the chain's
   magnification the enumeration merges EIGHT members,
   including a cravat-loop "face" (raw (395.9, 527, 287×302),
   landmark eyes on the cravat pattern) whose eye disk meets
   the credit plate from frame 5, a loose head box whose
   eye-band strip crosses plate-0's left edge, and a chin
   sub-face whose eye meets the plates at higher focals —
   three rotating blockers, no winner in 40+ oracle
   candidates. The contradiction is arithmetic: (b3) needs
   crop height ≥ 918 px (union 551 / 0.60); excluding the
   phantom field needs the crop to end by ~800 px (the sealed
   centre crop failed the same way in the fix round).

The two gates conflict on this source. The frozen preflight
is the binding gate for E14 (the task requires its PASS on
every layer); the zoom gate is not retro-applied to E14
(DECISIONS). The cure crop — the widest pool the frozen gate
admits for S61 — stands, with its two residuals recorded
above and in `spec.py`, `process_assets.py` and the pool
identity text.

## E14_27 — focal re-anchored for prong (a)

The gold eagle's focal Y moved 0.2327 → 0.206 (the pool
proximity floor is 0.2027): gate dy +0.340 → +0.243, PASS on
every prong, and the frozen face layer PASSes on the
re-rendered stills (frame-verified: the Liberty head's eye
stays clear of the lower-zone statement plate).

## Artifacts of this round

- Clean-tree `still_preflight` PASS on every layer (validator,
  layout ×2, geometry, face adjudications bound, word-sync,
  assembly, window-gates, asset-mix, stills pack, face-overlap:
  75 backed shots, 68 protected faces, violations []).
  Record sha256
  `3013200e4298e7cab8b10bd69ae2a42ab44b50958f8ca83c122c14ba1eb27e41`;
  shotlist sha `00188478092d…`.
- Samples rebuilt on the same D12 windows (0–20 /
  315.112–335.178 / 631.545–651.545) with the full mix; the
  stale per-window sample videos were DELETED first (the
  builder reuses them silently). New file sha256
  `a760c350bdcb32ad7cb3200d73ae0a05c00bb9f0aa79fe2c626ea6bd2aad50bb`,
  14,278,222 bytes (was 3b8ca4bc…, 14,329,539). Frame proof:
  the beginning window's E14_01 mid frame detects the face at
  (91, 223, 804×951) in 1920-space against the sealed build's
  (81, 203, 838×986) — the wider, gentler framing is in the
  delivered file; the end window still carries the corrected
  EndCard (THE BANK HOLIDAY). The other seven shots sit
  outside the D12 windows; their proof is the re-rendered
  stills + this preflight. Audio: TP −1.21 dBTP, the builder's
  own verification PASS (the mastered mix is unchanged —
  solved gain −20.91 dB, REL −13.64 dB, as sealed).
- CRF-28 review encode replaced on release
  `e14-samples-20261204` and byte-verified by download:
  4,240,787 bytes, sha256
  `e6b0641359af505bc11d5c619f84f032a17496340c0b9f4038ff5d1d37174f04`.
- Stills pack regenerated: 26 sheets, 76 shots, pack_sha256
  `bab7461f5733f6ff438199224f003a5f1be782296fbab6aa07da83badaf59c16`.
- `scene-sample-record.json` bindings updated (deliverable,
  preflight record, pack) and cold_review / stills_review
  marked PENDING RE-REVIEW. The seal amendment is NOT recorded
  here — fresh cold reviews and the fresh-eyes factual pass
  run on these artifacts first, then the parent seals.
