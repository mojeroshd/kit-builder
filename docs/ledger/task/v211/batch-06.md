# v2.11 Batch 6 — B: the face-gate rebuild (raw-backing enumeration + derived geometry)

Scope: BUILD-BRIEF-v3 §1 row 6 (Class B, items 1, 2, 5, 6, 7,
8, 9) + Batch 6 section (§2) + ERRATA-1 item E-3 + the OQ-12
RULING (values are INPUTS, fixed by شورا from the evidence
pack before this build; never back-fitted) + coordinator
addenda 1–4 (tightest derived box; marginal REVIEW band;
rule-fired logging, profile eye-band fallback, glance band;
slack-measurement reporting duty).

## 1. Inventory survey (recorded BEFORE any code change, 2026-11-26)

### 1.1 What exists

- `TOOLCHAIN/FROZEN_FORMAT_V1/tools/face_overlap.py`
  (TOOL_ID `face_overlap/2.10`, 257 lines): YuNet detection
  on the COMPOSITE key still (`check_frame`), subject =
  score ≥ 0.5 AND box ≥ 5% of frame width, violation =
  union coverage ≥ 15% of the DETECTED box at the single
  probe frame. This is the basis the evidence pack measured
  as broken: the eye-band at 8.27% passes (§3 of the pack),
  the area metric dilutes (20% planted reads 13.6–18.2%),
  marginal faces fail silent, and on E9_32 the composite
  detector returns a truncated box (height −25…−38%,
  score 0.52–0.61 vs 0.90 on the raw backing).
  Reusable as-is: the model loading + fail-closed contract
  (`FaceCheckUnavailable`), `union_coverage` (exact union
  by coordinate compression), `adjudication_for` (the
  depiction matcher episode_state's seal consumes),
  `detect_faces` (extended here, not replaced).
- `still_preflight.py` face layer (lines ~684–792): runs
  `check_frame` over the key still of every shot whose
  manifest carries a `kind == "photo"` element, occluders =
  plate / plate-carrying text+credit element bboxes at the
  probe frame only. Writes `face_check` + binds
  `face_adjudications_sha256`. Probe = the shot's LAST
  frame (the held end state).
- `episode_state.py` seal (Batch 2, Class A1):
  `_face_content_errors` derives the face verdict from
  face_check CONTENT (recorded violations FAIL whatever the
  layer claims) and `_face_receipt_errors` verifies
  DEPICTION adjudications stand (named decider, scope,
  expiry, hash-bound rows file). What it does NOT verify —
  this batch's seal work: item-9 adjudications (false-face /
  phantom-face rows carrying re-detection proof), manual
  face additions, and INCOMPLETE shot states on a new-basis
  record (the 2.10 record shape has no such states).
- Batch 5 registration (`src/layout.mjs` `registrationFor`):
  every manifest shot carries `registration` records
  `{id, shot_id, kind, role, space, bbox, frames, plate?}`;
  roles: photo/doc/backdrop → `face-carrier`;
  plate/band/matte/map/credit → `occluder`; text → its own
  role with `plate` copied through; band records are
  `space: 'doc-camera'` with `via` = the doc element id.
  Default-on, no flag. Shipped packets' frozen manifests
  predate registration; the census rebuilds them with the
  current `build_manifest.mjs` (Batch 5 precedent).
- Transform chains (renderer-exact, from templates.tsx +
  camera.mjs, cross-checked by the evidence pack §4):
  - PhotoBg: cover-fit `cs = max(W/iw, H/ih)`, object-
    position = focal (default 0.5/0.5); CSS
    `translate(tx%, 0) scale(s)` about the frame centre;
    s/tx interpolate scaleFrom→scaleTo / txFrom→txTo by
    the baked spring over the shot's duration
    (springProgress(u) = (1−(1+6u)e^(−6u)) / RAW_END —
    analytic, mirrored in Python).
  - DocPage: the recorded crop (page fractions) exactly
    fills the doc view (doc element bbox); without a crop
    the full page fills it. Camera: `P_screen = C(t) +
    z(t)·(P − O)`, O = doc bbox centre; with `cam`,
    z/C lerp from→to by the spring over [0, land_s]; with
    legacy `zoom` only, z: 1→zoom.z and C: O→(zoom.cx,
    zoom.cy); with neither, z = 1+0.05·p about O over the
    shot duration. The band rides inside the doc div, so a
    band's base-frame bbox maps through the same camera.
  - E-3 arithmetic settled by the pack: a 30 px face in a
    480×360 backing displayed full-frame derives to
    30 × (1920/480) = 120 px (6.25%); at camera 1.20 max,
    144 px (7.5%). Neither ~270 px (draft) nor ~90 px
    (red-team reply #5) survives the derivation.
- Corpus packets: E8 `runtime/e8/frozen`, E9
  `runtime/e9/frozen` (shotlist + manifest + pool-src-files
  + stills), E10 packet in `kit-wt-e10topic` + masters in
  `runtime/e10`, lab `runtime/lab-v29/frozen`.
- Face interpreter: `runtime/python313/bin/python3.13` +
  `PYTHONPATH=runtime/kitdeps313` (cv2 5.0.0) — verified
  live at batch start.

### 1.2 Homes

- Gate core → `face_overlap.py` REWRITTEN (TOOL_ID →
  `face_overlap/2.11`). One module, consumed by
  still_preflight (the layer) and episode_state (the seal's
  matcher + fixed re-detection parameter set) — no second
  copy of any rule (M2 discipline).
- Preflight layer → `still_preflight.py` face layer
  rewritten around a callable `run_face_layer(...)` the CLI
  invokes; fixtures call the same function (no CLI-only
  path).
- Seal → `episode_state.py`: `_face_content_errors` gains
  the new-basis branch; the 2.10-basis path is untouched.
- Fixtures → `scripts/test_v211_batch6.py` (py3.13 +
  kitdeps313, like every face suite) +
  `fix3_face_negative_tests.py` rebuilt onto the new basis
  (same three episode shapes; §3 CE-1).

## 2. Baseline (recorded BEFORE any code change; HEAD 084dc2b)

- test_v211_batch1 OK (skipped=1); batch2 OK; batch3 OK;
  batch4 ALL PASS; batch5 OK (skipped=1);
  test_episode_state OK.
- fix3_face_negative_tests (old basis): ALL PASS —
  E9_32 FAIL / E9_01 PASS / E9_41 adjudicated PASS /
  missing model fails closed.
- Standing environment red: v27 edge_grid harness case
  (54/55 under 3.13) — pre-existing, not chased.

## 3. Pre-registered changed expectations (CE list)

- CE-1: `fix3_face_negative_tests.py` is the item's OWN
  fixture suite on the old basis; it is rebuilt onto the
  new API with the same three shapes and the same three
  verdicts (E9_32 FAIL, E9_01 PASS, E9_41 depiction-
  adjudicated PASS). Its raw backings (public-domain
  federal works, 28–47 KB) are vendored into
  `fixtures_fix3/` so the suite stays self-contained.
- CE-2: the preflight face layer's unavailable-detector
  exit moves 1 → 3 (cannot-run = INCOMPLETE under the M1
  status model, Batch 1's vocabulary); violations stay
  exit 1. The fix3 suite's fail-closed case asserts
  non-pass, not a specific code.
- CE-3: `check_frame` (the composite-basis entry) is
  DELETED, not kept as a legacy path (prevention-by-design:
  legacy free-value paths are removed, not merely unused).
  Its two in-repo consumers (still_preflight layer,
  fix3 suite) are rebuilt in this batch; episode_state
  consumes only `adjudication_for` + constants, which
  survive.

## 4. Design

### 4.1 Ratified values → named constants (never back-fitted)

| constant | value | source |
|---|---|---|
| `FACE_FLOOR_FRAC` | 0.02 of frame width, derived, max over shot | ruling §1 (8/8) |
| `GLANCE_FLOOR_FRAC` | 0.015 | addendum 3 (ML.ai convergence) |
| `COVERAGE_LIMIT` | 0.15 of the derived true box | ruling §4 (7/8) |
| `SCORE_THRESHOLD` | 0.5 on the raw backing | ruling §2 |
| `REVIEW_BAND` | raw scores [0.3, 0.5): recorded, never faces | ruling §2 |
| `MARGINAL_REVIEW_MAX` | raw scores [0.5, 0.7): faces WITH a REVIEW flag | addendum 2 |
| `EYE_DISK_RADIUS_FRAC` | 0.10 of derived face width | ruling §3 |
| `TRANSFORM_ERROR_BOUND_PX` | 24 px at 1920 frame width, scaled linearly | pack §4 (clean-shot centre error 3–24 px) |
| `EYE_BAND_FRac` | (0.34, 0.37) of box height | pack §3 landmark geometry; addendum 3 fallback |
| `NATIVE_DETECT_MIN_PX` | 11 px | pack §2 supplement (natives detected to ≈11 px) |
| `REDETECTION_PARAMS_ID` | `gate-fixed/1` — {yunet-2023mar, score 0.5, nms 0.3, top_k 5000, input raw-backing-native} | brief row 6 (item 9) |

### 4.2 Enumeration (raw backing only; frame-side is never the enumerator)

Per carrier asset, YuNet runs at score_threshold 0.3 (so
the review band is observable) over multiple passes, unioned
and deduped by IoU ≥ 0.3 (highest score wins, with its
landmarks):
1. native resolution, full image;
2. on-screen-scale pass: the asset resampled by the shot's
   maximum total magnification (cover/doc scale × max
   camera scale), tiled at frame size with overlap,
   detections mapped back to raw coordinates — every face
   is also evaluated at its effective on-screen scale
   (kills the 6–12% profile dead band and the
   tiny-raw-face-zoomed-large case);
3. 2× upscale pass when the asset is < 960 px wide (small
   natives evaluated larger).
Classification per detection: ≥ 0.5 → face (0.5–0.7 carries
the marginal REVIEW flag); [0.3, 0.5) → review-band record
(not a face, never silent). Zero faces across all passes is
an explicit logged state (`NO_FACES`), not an absence of
output. A carrier with no resolvable raw file → the shot is
INCOMPLETE (`no_raw_backing`), never a pass. A shot whose
floor-equivalent native width (2% of frame ÷ max total
magnification) falls below `NATIVE_DETECT_MIN_PX` AND whose
passes resolve no faces is INCOMPLETE
(`resolution_limited`): the gate cannot certify "no face"
there (ruling: fail closed when a face cannot be resolved
at on-screen scale).

Manual additions (adjudication rows, kind `manual_face`:
shot + box in RAW asset pixels + `by` + note) join the
enumeration as faces with `source: "manual"` and are
recorded as such; detector silence is never proof no faces
exist. Landmarks for a manual face are absent → the
eye-band fallback path (§4.4) applies; a manual face whose
band cannot be evaluated is INCOMPLETE, not passed.

### 4.3 Derivation (E-3: derived, never asserted)

Each enumerated face (raw box + 5 YuNet landmarks) maps to
the frame through the carrier's transform chain as a
general 2D affine map (corners + landmarks mapped; the
derived box is the TIGHTEST axis-aligned box around the
mapped corners — addendum 1: no composite-detector slack
enters the denominator; the only slack left is the raw
detector's own box, measured in §8 for addendum 4).
Chains: photo (cover × focal × spring camera), doc (crop →
view × spring cam/zoom), map (cover × spring camera, like
photo, no focal), backdrop (cover, static). Per frame along
the camera path; the floor test uses the MAXIMUM derived
width over the shot.

### 4.4 Verdicts (per face, per frame; the worst frame decides)

A face is PROTECTED iff max derived width ≥ 2% of frame
width. For a protected face, at every frame:
- LANDMARK rule: either eye disk (centre = mapped landmark,
  radius = 10% of that frame's derived width) intersected
  by any occluder DILATED by the shot's transform-error
  bound → violation, rule `landmark-eye`.
- Landmark validity fails closed: an eye landmark that is
  missing or geometrically implausible (outside the box, or
  eye height outside [0.15, 0.55] of box height — the pack
  puts frontal eyes at 0.34–0.37 and profile eyes at
  0.43–0.45, both inside) falls back to the EYE BAND: an
  occluder intersecting the strip at 0.34–0.37 of the
  derived box height counts as covering the eye (addendum
  3). Only when neither landmark nor band can be evaluated
  (no landmarks AND a degenerate box) is the face
  INCOMPLETE.
- AREA rule: union of all occluders active at that frame
  (each counted from its first frame above zero opacity —
  manifest frame ranges are exactly that; frosted counts)
  covering ≥ 15% of the VISIBLE portion of the derived box
  (frame-cropped faces: denominator = visible portion; the
  frame crop itself is not occlusion; the floor still uses
  the full derived width) → violation, rule `area`.
Every violation record names the rule that fired, the
frame, and the measured value (addendum 3.1). Faces at
1.5–2% derived width are GLANCE records (logged, not
protected, never silent). Non-protected faces carry no
verdict.

Occluders come from the shot's Batch 5 registration graph
(role `occluder`, plus any record with `plate: true`);
band records in doc-camera space map through their `via`
doc element's camera. A second photographic layer over a
carrier (another face-carrier element drawn later) also
occludes. A malformed occluder row (not 4 finite numbers)
raises the named `FaceDataError` — a validation error,
never a traceback (brief row 6).

Composite cross-check (addendum-sol #6, brief row 6): the
preflight layer also detects on the shot's probe stills; a
composite detection ≥ 2% of frame width matching NO derived
face at that frame (centre beyond the transform bound +
25% of its width) is an unmatched event. As built, a single
still's unmatched event was itself a violation, rule
`unregistered-face`. F-1 FIX (coordinator-adjudicated,
applied after the census — §7.2): an unmatched event fires
`unregistered-face` only when the same event, matched
across stills by the §7.1 clustering/truncation shapes,
appears in ≥ 2 distinct probe stills (up to 3 per shot:
first, key/last, mid when present); an event seen in
exactly one of ≥ 2 stills becomes a recorded cross-check
REVIEW record in the face_check output (visible, not
silent, not a violation); a shot with exactly ONE probe
still keeps the old behaviour (fires on 1) with the
violation marked `uncorroborated-single-still`. Frame-side
detection is a cross-check only, never the enumerator
(ruling §2).

Adjudications (the episode face record, hash-bound as
before): `depiction` rows stand as in Batch 2 (photographic
faces have no excuse path). NEW kind `false_face` (item 9):
excuses ONE enumerated detection as a false face (poster,
statue, pattern) ONLY with gate-FIXED re-detection proof —
the row carries `redetection: {params_id:
"gate-fixed/1", outcome: "not_found"}` from a re-run of
the gate's own detector at the fixed parameters on the raw
backing — plus a viewed-crop receipt (`viewed_crop_sha256`
naming a crop image in the packet by hash) and the standing
receipt fields (`by`, `expires`). Author-chosen parameters
never stand. NEW kind `manual_face` as in §4.2.

F-1b (coordinator-adjudicated after the census — §8):
`false_face` gains a SECOND binding shape, for cross-check
events. A row names the shot + the still-event box in
FRAME space (`event: [x, y, w, h]`, no `face` key) and
stands only when ALL of these hold: (1) the named event
matches a member of a corroborated (or single-still-
exception) unmatched cluster under the §7.1 identity
shapes, the event MAPS ONTO a registered carrier (its
frame box overlaps the carrier's recorded footprint while
the carrier is active at the event's frame), and
gate-FIXED re-detection over the event's raw PREIMAGE
region on that carrier — the inverse transform of the
event box through the carrier's chain, re-detected with
the gate's own detector at the fixed parameters
(`redetection_outcome_region`) — finds no face; an event
mapping onto NO carrier has no preimage and its row can
never stand, and a face found in ANY mapped preimage is
decisive against the row (a real enumeration miss);
(2) the row carries a viewed-crop receipt
(`viewed_crop_sha256`) naming a crop OF THE STILL at the
event, in the packet by hash; (3) the standing receipt
fields (`by`, `expires`) verify exactly as item-9 rows
do. The gate re-derives the re-detection itself (it never
trusts the row's recorded outcome; the seal binds the
record's copy to the row's, as for item 9). A stood row
converts the event's violation into an adjudicated entry
on the shot record (`kind: false_face`,
`shape: cross_check`, with the event box, the cluster's
representative box, the carrier and preimage recorded) —
visible forever, never a silent drop. Events with no row,
or a row failing any condition, remain violations. The
seal verifies these entries through the SAME
`_face_item9_errors` path on the event binding
(`box_key='event'` — one adjudication discipline, M2):
bound-row trace by shot + IoU on the event box, params_id
equality, recorded-outcome equality, crop hash found in
the packet, receipt standing.

### 4.5 Seal (episode_state)

For a new-basis record (`face_check.tool ==
"face_overlap/2.11"`), `_face_content_errors` additionally:
- any shot state INCOMPLETE in the record → seal FAIL
  (a cannot-run face state never seals as PASS);
- `false_face` adjudications verify via the gate's own
  constants: params_id must equal `REDETECTION_PARAMS_ID`,
  the outcome must be recorded, the viewed crop must be
  found in the packet by hash, and `by`/`expires` must
  stand exactly as depiction receipts do;
- `manual_face` entries in the record must trace to rows
  in the bound adjudications file (shot + raw box).
Old-basis records keep the Batch 2 path byte-for-byte.

## 5. Fixture plan (`scripts/test_v211_batch6.py`)

Red run first, unconditional, against 084dc2b. B-numbers
are the ledger's names; every refusal branch carries a
must-build AND must-refuse pair.

- B-01 eye-band plate on the composited E9_32 shape FAILS
  via raw-backing detection (rule `landmark-eye`); the
  same shot without the band PASSES (pair).
- B-02 frosted band over both eyes at 8.27% of the derived
  box FAILS (landmark) although its area is < 15%.
- B-03 face covered only around 3 s, probes (start/mid/
  final + key still) clean → FAILS (per-frame evaluation).
- B-04 sub-second occlusion: covered 0.4 s at 2.4 s,
  between integer-second probes → FAILS.
- B-05 occluder kinds: matte element, map element, and a
  DocPage band (doc-camera space) each cover a face →
  FAIL; a plate-free twin PASSES.
- B-06 E-3 derivation: 480×360 backing, 30 px native face,
  full-frame display, camera 1.04→1.20 — the derived width
  is computed from the chain and recorded (120 px at
  scale 1.0; 144 px max), the floor judged on the maximum;
  a twin whose maximum derived width is 1.8% is NOT
  protected and lands in the glance log (pair).
- B-07 DocPage band over a printed portrait inside a
  document scan FAILS (carrier = the scan; band via
  doc-camera).
- B-08 a face present on the key still but on NO
  registered asset → FAIL (rule `unregistered-face`); the
  registered twin PASSES.
- B-09 seal pair: an item-9 `false_face` adjudication
  WITHOUT gate-fixed re-detection proof / viewed-crop
  receipt is REFUSED at seal; WITH both it is ACCEPTED;
  with author-chosen parameters it is REJECTED.
- B-10 a 3-number occluder row yields the named
  `FaceDataError`, no traceback.
- B-11 profile dead band: the Connally profile as raw
  backing at a planted size where the single-scale pass
  misses it — multi-scale enumeration FINDS it; its
  unreliable eye landmark routes to the eye-band fallback
  and a band over the eye band FAILS.
- B-12 review bands: a raw detection at 0.3–0.5 is a
  recorded review record (not a face, not silent); a face
  at 0.5–0.7 is accepted WITH the marginal REVIEW flag.
- B-13 carrier present, raw file missing → INCOMPLETE,
  never a pass; carrier with a face-free asset → explicit
  `NO_FACES` state and the layer passes with it visible.
- B-14 union of occluders: two plates at ~10% each →
  combined ≥ 15% → FAIL (rule `area`); one alone PASSES.
- B-15 frame-cropped face: denominator = visible portion —
  a plate covering 20% of the visible part but < 15% of
  the full box FAILS; the floor still reads the full
  derived width.
- B-16 transform-chain agreement: E9_01's derived centre/
  width land within the pack's measured agreement
  (centre ≤ 24 px, width within +3…+12%) against the real
  rendered stills — the chain reproduces the pack, it does
  not assert it.
- B-17 manual addition: a `manual_face` row adds a face
  the detector missed; a plate over it FAILS; the same
  shot without the row records the detector's silence as
  data, and the seal refuses a record whose manual entry
  traces to no bound row.
- B-18 census (exit measurement, §7): E8/E9/E10/lab under
  the new gate vs the old gate at 15% and at 20%.


## 6. Implementation (as built)

- `face_overlap.py` rewritten (TOOL_ID `face_overlap/2.11`).
  Enumeration passes as built: native full-image; 0.5× and
  0.25× downscale passes; on-screen-scale tiles when the
  shot's max magnification > 1.05; 2× upscale for assets
  < 960 px wide. The downscale passes were added on probe
  evidence (§1 probes): the Connally profile planted at 8%
  of a 2400×1800 canvas (upscaled k≈1.7, the dead-band
  regime) is MISSED at native and at on-screen tiles but
  FOUND at 0.5× (0.552) and 0.25× (0.651) — YuNet's
  effective window, not the asset, sets the dead band.
  Eye-path reliability: landmarks are used when the
  inter-eye distance ≥ 0.25 of box width (frontal measured
  0.448–0.465; the profile's clustered eyes measure 0.136)
  and the eye height is plausible; otherwise the eye-band
  fallback (addendum 3) decides; neither → INCOMPLETE.
- `still_preflight.py`: `run_face_layer(...)` builds the
  per-shot specs (carriers from manifest elements, asset
  from the shotlist shot / element file / backdrop file;
  occluders = registration records ∪ element-derived,
  deduped by id, carriers never occluding themselves) and
  the face_check section (basis, per-shot states, review
  and glance aggregates, derived status). CLI: FAIL →
  exit 1; INCOMPLETE → exit 3 (`cr.EXIT_INCOMPLETE`, CE-2);
  `FaceDataError` → named print + exit 1. `check_frame`
  deleted (CE-3); grep confirms no other consumer.
- `episode_state.py`: `_face_content_errors` branches on
  `face_check.tool == "face_overlap/2.11"` — recorded
  INCOMPLETE shot states refuse; depiction entries keep
  the Batch 2 receipt path; `false_face` entries verify
  via `_face_item9_errors` (bound-row trace by shot + IoU,
  params_id == `REDETECTION_PARAMS_ID`, recorded outcome
  equal to the record's copy, viewed-crop hash found in
  the packet, standing via the shared
  `_receipt_standing_errors`); manual entries trace via
  `_face_manual_errors` (shot + raw box within 1.0 px per
  component). Old-basis path byte-for-byte unchanged.

## 7. Red / green evidence

- RED (against pre-fix 084dc2b, unconditional):
  `fixtures-red-batch6.txt` — 23 tests, 22 red (17 errors:
  the new API does not exist yet; 5 failures: behavioural),
  1 green = B-09's must-build half, whose pre-fix green is
  VACUOUS (the old seal ignores false_face entries
  entirely; its three refusal siblings were red). Stated
  plainly: that one green proves nothing about the old
  code and is not counted as old-code coverage.
- GREEN: `fixtures-green-batch6.txt` — 25/25 in
  `scripts/test_v211_batch6.py` (B-01…B-17b + B-08c +
  B-12b) and `fix3_face_negative_tests.py` ALL PASS on the
  new basis (E9_32 FAIL / E9_01 PASS / E9_41 unadjudicated
  FAIL → depiction-adjudicated PASS / missing model fails
  closed). Regression (`regression-batch6.txt`): batch1
  OK (skipped=1), batch2 OK, batch3 OK, batch4 ALL PASS,
  batch5 OK (skipped=1), test_episode_state OK,
  test_trust_model 31/31.
- B-08c was authored DURING the batch from census evidence
  (below) and has its own recorded red→green: against the
  first-build cross-check matching it FAILED with two
  `unregistered-face` violations on E9_32's real 1080p key
  still (both detections unmatched); after the matching
  refinement it passes, and B-08 (the must-refuse twin)
  still fires. Note the fixture subtlety: the vendored
  960×540 still does NOT reproduce the condition (one
  detection, matched) — the fixture uses a 1080p JPEG
  recompression of the real still (302 KB, vendored as
  `fixtures_fix3/E9_32__final_1080.jpg`), which reproduces
  both detections (0.596 / 0.519, boxes within a few px of
  the PNG's).

### 7.1 Census-driven construction change (cross-check matching)

The census (§8) showed the first-build cross-check
matching (centre distance ≤ bound + 25% of width) firing
`unregistered-face` on faces that ARE registered: on
E9_32's key still the composite detector returns the face
twice, both boxes height-truncated (the pack's measured
pathology), and neither centre fell inside the tolerance.
Matching as refined (evidence pack §4): still detections
are clustered first (overlap ≥ 40% of the smaller box =
one event, represented by its highest-score box — the two
E9_32 boxes overlap 44.6% of the smaller and survived the
detector's own NMS at IoU 0.258), and an event matches a
derived face by centre distance OR by the truncation
shape (top edge within the transform bound, horizontal
overlap ≥ 50% of the event width, bottom inside the
derived box dilated by the bound). After the refinement,
E9_32's cross-check records are clean (its refusal stands
on the area rule alone).

### 7.2 F-1 fix (coordinator-adjudicated, applied after the census)

The coordinator adjudicated F-1 (§8) as a CORROBORATION
rule and it is implemented exactly as specified: an
unmatched still detection fires `unregistered-face` only
when the same event — matched across stills by the §7.1
clustering/truncation shapes — appears in ≥ 2 distinct
probe stills of the shot (probes: up to 3 of the shot's
stills — first, key/last, mid when present). A
single-still unmatched detection becomes a recorded REVIEW
record in the face_check output (visible, not silent, not
a violation). Exception: a shot with exactly ONE probe
still keeps the old behaviour (fires on 1) and the record
is marked `uncorroborated-single-still`. Rationale
(coordinator's, for the record): a real unregistered face
persists across the shot's frames; a still-side
adjudication row would be circular (the same detector
verifying itself), so corroboration across independent
frames is the root fix.

Construction: `check_shot`'s spec key `key_still` is
retired for `probe_stills` [(path, frame)] (fix3's spec
builder updated with it — no legacy path kept, CE-3
discipline). The §7.1 shapes are factored into shared
helpers (`_still_events`, `_event_matched`,
`_events_same`, `_cluster_unmatched`): per-still events
and the derived-face match are byte-for-byte the §7.1
predicates; unmatched events then cluster ACROSS stills
(union-find over different-still pairs, using the same
overlap/centre/truncation shapes), and a cluster's
distinct-still count decides violation vs review record.
`run_face_layer` normalizes each shot's probes (a bare
(path, frame) pair = a one-probe list; cap 3), aggregates
`cross_check_review` into the face_check section, and the
CLI builds the probes from the shot's ordered stills
(first at +0.4 s — the extractor's start-probe convention
— mid at half the shot when a third distinct still
exists, key at the probe record's frame). The seal needed
no change: it derives from violations and shot states, so
review records are inert to it and corroborated
violations still refuse it.

Fixtures (receipts `fixtures-red-batch6-f1.txt` /
`fixtures-green-batch6-f1.txt` /
`regression-batch6-f1.txt`): B-08's plant was adjusted to
TWO stills (the face pasted into mid + final probes, 8 px
apart) with its own recorded red→green — against 3335976
the adjusted B-08 FAILS (no corroborated refusal exists
to find) and the two new fixtures ERROR (the corroboration
API does not exist yet): red = 1 failure + 2 errors,
unconditional. New B-08d (must-build pair): the phantom in
exactly 1 of 2 stills does NOT refuse and IS recorded —
one `cross_check_review` record on the shot and in the
aggregate, zero violations. New B-08s (exception): a
one-probe shot's unmatched face still refuses, marked
`uncorroborated_single_still`. GREEN after the fix:
27/27 in `scripts/test_v211_batch6.py` (B-01…B-17b,
B-08/B-08c/B-08d/B-08s, B-12b), `fix3_face_negative_tests`
ALL PASS on the new spec key, `test_episode_state` 153
OK; regression — batch1 OK (skipped=1), batch2 OK,
batch3 OK, batch4 ALL PASS, batch5 OK (skipped=1),
test_trust_model 31/31. The census re-run under the fixed
gate is reported in §8 (receipt: `census-batch6.json`,
`post_f1_rerun`).

## 8. Census (B-18) — new gate vs old gate at 15% and at 20%

Receipt: `census-batch6.json`. Method, stated plainly: the
full preflight CLI cannot run on the frozen packets —
their shotlists predate the current validator and EVERY
gate (HEAD's included) refuses them identically at the
validator layer ('list' object has no attribute 'get' in
validate_shotlist) — so the census drives each gate's FACE
LAYER with identical inputs: the old layer replicated
line-for-line from HEAD's still_preflight face block
(check_frame on the key still, probe = last frame,
COVERAGE_LIMIT patched 0.15 / 0.20), the new layer =
`run_face_layer` over the packets' raw assets. NO
adjudication rows on either side (the delta measures raw
refusal behaviour; a shot whose shipped pass depended on
an adjudication row refuses under all gates equally).
Manifests rebuilt with the current build_manifest.mjs,
except E8: its shotlist does not rebuild under the current
library (Batch 5's recorded caveat — the rebuild fails on
a text-fit error under BOTH trees), so E8's runs consume
its frozen shipped manifest (no registration graph; the
new layer's element-derived occluder path covers it).

| packet | old 15% refused | old 20% refused | NEW refused | NEW incomplete |
|---|---|---|---|---|
| E8 (66 shots) | E8_11, E8_24, E8_48 | E8_11, E8_24 | E8_11, E8_21, E8_24, E8_29, E8_48 | 7 shots |
| E9 (54) | E9_32, E9_41 | E9_32, E9_41 | E9_07, E9_17, E9_19, E9_32, E9_41, E9_49 | 11 shots |
| E10 (61) | — | — | E10_03, E10_06, E10_10, E10_24 | E10_02, E10_27, E10_36 |
| LAB | — | — | S2, S5, S13 | — |

Refusal delta (new − old15): E8 +{21, 29}; E9 +{07, 17,
19, 49}; E10 +{03, 06, 10, 24}; LAB +{S2, S5, S13}. NO old
refusal is lost: every shot the old gate refused at 15% is
refused by the new gate (E8_48 included — it is the
15–20% band case: old20 passes it, the new gate refuses
it on the area rule at the ratified 15%).

Per-shot triage of the delta (detail probes in the census
working notes; verdicts labelled as assessments, not
proofs — the pre-merge replay labels each real-defect vs
expected-delta against Batch 2's ledger):

- E9_32 (area, 37.3% measured) and E9_41 (area +
  landmark-eye; unadjudicated basis) — the known shipped
  defects; the class working as intended. E9 ships as-is
  under the owner's ruling; nothing here re-opens it.
- E10_24 (area 42.9% + landmark-eye) — the Times Square
  crowd face under a plate; this is item 9's own shot: its
  shipped pass rested on the phantom adjudication the new
  seal refuses. The class working exactly as intended.
- E9_07 (area + landmark-eye on faces of 2.4–5.7% derived
  width in a group photo; the composite detector sees NO
  face on the key still at all), E9_17 (one protected
  crowd face at 2.35%, area + eye at frame 0), E9_49
  (Connally profile, eye-band fallback, frame 0),
  E10_06 / LAB S2 (same bar photo: two marginal faces,
  eye disk covered at 13.7% area — under the area limit,
  caught by the eye rule alone), E10_10 / LAB S13 (same
  Morgan portrait: eye-band; E10's shot also area 16.25%),
  E8_21, E8_29 (area + landmark-eye) — the old gate's
  structural blind spots (sub-5% faces, composite
  truncation, area-only scoring). Assessed real positives
  of the new basis.
- Cross-check false positives (assessed): E9_19 (still
  detection 0.52, 443×578 on a Treasury building photo —
  architecture), E10_03 (still detection 0.65 at the
  vault photo's circular door; the asset's one real face
  is elsewhere and small), LAB S5 (trading-pit crowd: a
  still face matching no derived face; its 3 enumerated
  faces carry zero coverage). NAMED FINDING F-1: the
  cross-check as specified (brief row 6, addendum-sol #6)
  has no corroboration requirement and no adjudication
  path for a still-side detector artifact; on the shipped
  corpus it false-fires on 3 shots. The batch does NOT
  invent a corroboration rule (the brief and ruling are
  silent); the coordinator adjudicates — options include
  requiring the unmatched face in ≥2 probe stills, or a
  still-side `false_face` row verified by re-detection on
  the still. Until then a production shot in this state
  fails the build and a human must change the shot or the
  registration — never silently pass it.
- F-1 OUTCOME — FIXED (coordinator-adjudicated; built and
  receipted in §7.2; census re-run receipt
  `census-batch6.json` → `post_f1_rerun`). The coordinator
  adopted the ≥2-probe-stills corroboration option above.
  Re-run deltas vs the recorded NEW column, per packet —
  E8: NO verdict change (E8_24's unmatched event
  corroborates in 2 stills and remains a violation; its
  refusal also stands on area + landmark-eye). E9:
  refused −{E9_19}, incomplete +{E9_19} (below). E10: NO
  verdict change — E10_03 STAYS (residual, next bullet).
  LAB: refused −{S5}. No other census verdict changed in
  any packet.
  - E9_19 LEAVES the refusal set: its architecture
    phantom appears in ONE probe still (final, frame 311,
    score 0.523) and is now a single `cross_check_review`
    record. The shot lands INCOMPLETE on a PRE-EXISTING
    `resolution_limited` reason (floor_native_px 10.2 on
    the wide Treasury backing) that the FAIL state had
    masked — the fix unmasks it; it creates no new
    incompleteness.
  - LAB S5 LEAVES the refusal set: its crowd artifact
    appears in ONE probe still (frame 250, score 0.584),
    now a single review record; the shot passes. (Two
    further LAB shots, S6/S16, gained review records —
    records, not verdicts.)
  - E9_41 (explicit, as required): its refusal is
    UNCHANGED (area + landmark-eye), and its cross-check
    lands BOTH ways, per event. ONE unmatched event
    corroborates in 2 stills and REMAINS an
    `unregistered-face` violation (frame 118, stills=2,
    corroborated) — the record §8 originally logged as
    "verdict-neutral noise" is in fact a persistent
    unmatched face, and the corroboration rule keeps it
    firing. TWO further unmatched events appear in one
    still each and are demoted to review records.
  - RESIDUAL (open, coordinator's call — NOT cured by
    this fix): E10_03 stays refused. Its vault-door
    phantom fires in ALL THREE probe stills (scores
    0.60 / 0.70 / 0.70) and its box tracks the shot's
    camera move (x 1182 → 1297 → 1348), so the events
    corroborate (stills=3) under the specified matching.
    The mechanism cannot distinguish it from a real
    persistent face, because the artifact is a persistent
    feature OF the registered backing, not a transient
    still-side phantom — the class the corroboration rule
    was aimed at. The raw enumeration (the gate's trusted
    path) finds no face on that asset at any scale, so the
    batch's assessment stands (door circle, not a person);
    but curing it needs a rule the coordinator has not
    adjudicated (e.g. a raw-location negative test for
    events that sit on a registered carrier), and this fix
    does not invent one.
  - F-1b OUTCOME — the residual is CLOSED
    (coordinator-adjudicated F-1b, built and receipted
    here; construction in §4.4). The coordinator adopted
    exactly the shape the residual named — a raw-location
    negative test for events that sit on a registered
    carrier — as the second `false_face` binding: the
    item-9 discipline extended to cross-check events (no
    new detector logic; the gate's fixed detector over
    the event's raw preimage region, the gate's transform
    chains inverted, the seal's one verification path on
    the event binding). Fixtures (receipts
    `fixtures-red-batch6-f1b.txt` /
    `fixtures-green-batch6-f1b.txt` /
    `regression-batch6-f1b.txt`): B-19 must-build (the
    E10_03 shape in miniature — corroborated event on a
    faceless registered carrier + a valid row → the shot
    passes WITH the adjudicated entry recorded); B-19a
    must-refuse (row without the re-detection proof, and
    with author-chosen parameters → the violation stands);
    B-19b must-refuse (event mapping onto no registered
    carrier → no preimage, the row can never stand);
    B-19c must-refuse (the event's preimage DOES contain
    a face — a probe-verified dedupe-shadow plant: face B
    pasted on the raw canvas, face A pasted over it,
    enumeration surfaces only A, B's event matches
    nothing, preimage re-detection finds B at 0.917 → the
    row fails); B-19s seal trio (a valid cross-check
    entry stands at seal; no proof and author-chosen
    parameters are refused at seal). RED against 18df887,
    unconditional: the two must-build halves fail (the
    gate row is inert; the seal traces only by `face`);
    the must-refuse halves pass pre-fix because rows are
    inert — the status-quo vacuity, stated as plainly as
    B-09's was in §7. GREEN after the fix: batch-6 suite
    34/34; regression all green (batch1/2/3/5 OK, batch4
    ALL PASS, test_episode_state OK, test_trust_model
    31/31, fix3 ALL PASS). One fixture-side correction
    during the build: B-19's first green run failed an
    exact-equality assertion on the entry's event box —
    the gate records boxes at 2 dp (its standing
    `_raw_out` convention) and the seal traces by IoU;
    the assertion now compares within that rounding, no
    gate behaviour changed. Census re-run (§8 method,
    receipt `census-batch6.json` → `post_f1b_rerun`;
    driver runtime/tmp-census-f1b/census_f1b.py): part 1,
    no rows — ALL FOUR packets' verdicts are IDENTICAL to
    the F-1 re-run (refused / incomplete / rules /
    cross-check review / review+glance counts); the F-1b
    code changes no verdict on its own. Part 2 — E10_03
    shown ADJUDICABLE: the full E10 packet re-run in the
    census harness with a synthetic valid row (event =
    the recorded violation box [1297.0, −24.4, 435.4,
    404.5] at frame 156; viewed crop cut from the mid
    probe still at the event, sha256 64e0555f…; the
    frozen packet NOT edited) passes the shot as
    adjudicated — state NO_FACES with one adjudicated
    entry (carrier 0; preimage [514.8, 61.88, 154.99 ×
    144.01] on photo-vault.jpg; re-detection gate-fixed/1
    not_found; stills=3, corroborated) — E10's refusal
    set with the row is {E10_06, E10_10, E10_24} and
    every other E10 verdict is unchanged. A production
    E10_03 row remains a production act (a human views
    the crop and signs); F-1b builds the path, the census
    proves it — nothing here adjudicates the shipped
    episode retroactively.
- INCOMPLETE triage: E9 11 shots = 5 × `no_raw_backing`,
  ALL quote backdrops (`quote-bg-*.jpg`, generated
  graphics that live only inside render bundles, never in
  the preflight asset set) + 6–7 × `resolution_limited`
  (wide building/landscape backings — white-house,
  state-dept, mint-philadelphia, smithsonian-winter,
  treasury-se-1, vault — floor-equivalent native width
  8.9–10.7 px vs the 11 px detectability floor). E10's 3
  incompletes are all quote backdrops; E8's 7 are the same
  two classes. NAMED FINDING F-2 (workflow): quote
  backdrops must enter the preflight asset set (or be
  adjudicated as generated graphics) — as packets are
  constituted today, quote shots cannot certify.
  COORDINATOR DISPOSITION F-2 (2026-11-26, recorded
  verbatim in substance): no code. The gate is right and
  the packets are incomplete; generated quote backdrops
  enter the preflight asset set as generated carriers with
  a generator receipt in the EPISODE pipeline (a named
  follow-up for E11); the pre-merge replay labels those
  INCOMPLETEs expected-delta.
  `resolution_limited` is the ruling's fail-closed working
  as written; its production cost is a human look at those
  carriers (buildings — a person certifies no faces, or
  adds manual_face rows), measured here at ~11% of E9's
  shots. E9_41 also carries residual `unregistered-face`
  records alongside its area/landmark refusal — under the
  F-1 re-run (§8, F-1 outcome) one of its unmatched events
  corroborates in 2 stills and remains a violation, and
  two more are demoted to review records; the refusal is
  unchanged.
- Review/glance volume (records, not verdicts): E9 104
  marginal REVIEW faces + 12 glance; E8 95 + 2; the
  marginal band is doing heavy surfacing on crowd and
  newsprint assets — by design (addendum 2), and the
  coordinator should expect human review queues of this
  size per episode.

## 9. Addendum-4 measurement — is the detector slack stripped?

Question (addendum 4): the derived box runs +3…+12% wider
than the composite detector box; does the
tightest-derived-box construction remove that slack from
the area denominator, or does residual dilution remain
under the ratified 15%?

Measurements (probe, this batch):
1. Exactness of the gate's own arithmetic: occluders
   planted at exactly 15% / 20% / 30% of the DERIVED box
   read back 0.1500 / 0.2000 / 0.3000 — the union /
   visible-denominator computation adds zero dilution.
2. The occlusion-side dilution is REMOVED by construction:
   the denominator derives from the UNoccluded raw
   backing, so an occluder can no longer shrink the box it
   is measured against. E9_32's real plates: 13.6–18.2%
   on the old composite basis (pack §3) → 37.3% measured
   coverage on the derived basis.
3. The remaining slack is the RAW detector's own box
   convention, inherited unchanged: on the clean E9_01
   shot the derived box vs an independent composite
   detection measures width ×0.959, height ×1.068 (area
   ×1.024); the pack's cross-check range (derived width
   +3…+12% vs composite) bounds the worst case at roughly
   ×1.25 area if both dimensions ran to the top of the
   range.

NAMED FINDING F-3 (for the coordinator; the 15% value is
NOT changed by this batch): the construction strips the
occlusion-side dilution entirely and introduces none of
its own, but the detector's box-convention slack is NOT
stripped — it cannot be, without replacing the box
convention itself (e.g. landmark-tight boxes, not
adopted by the ruling). Residual dilution is bounded at
≈ ×1.02 measured (clean shot) to ≈ ×1.25 worst-case area:
a true 15% coverage can read as low as ≈ 12–14.6%. The
dissenting voice's condition (13% IF the slack cannot be
stripped) is therefore PARTIALLY met on its facts — the
slack is reduced to the detector's own convention but not
eliminated — and the decision belongs to the coordinator
with this evidence, per addendum 4.

COORDINATOR DISPOSITION F-3 (2026-11-26, recorded
verbatim in substance): no code, 15% stands. The council
fixed the value from an evidence pack measured under this
same detector box convention; typical slack is ×1.024
area (a true 15% reads ≈14.6%) and ×1.25 is an unobserved
bound — changing the number on a bound would be
back-fitting. F-3 stands as a known bounded residual.

## 10. Two-stage self-review

Spec compliance (against brief row 6 + ruling + addenda):
raw-backing multi-scale enumeration ✓ (0.5 accept; 0.3–0.5
review band recorded; 0.5–0.7 REVIEW flag; manual rows
recorded; NO_FACES explicit; document-scan faces are
carriers like any other ✓ B-07; no backing → INCOMPLETE
✓ B-13); derived geometry from the transform chain ✓
(E-3; B-06/B-16 reproduce the pack's numbers, not assert
them); per-frame worst-frame ✓ (B-03/B-04); floor 2% on
max derived width ✓; eye-disk rule with dilated occluders
✓ (B-01/B-02); eye-band fallback ✓ (B-11); area 15% union
on the tightest derived box, visible-portion denominator
✓ (B-14/B-15); rule-fired logging ✓; glance band ✓
(B-06b); seal verifies false_face + manual + INCOMPLETE
✓ (B-09/B-17b) — the v2.10 defect (seal never referencing
the adjudications) is closed for the new basis; probe
stills are fixtures/cross-check only, never the mechanism
✓. Census run and reported ✓ (§8). Addendum-4 duty
discharged with measurements ✓ (§9). No value was
back-fitted: every constant traces to the ruling or the
pack (§4.1 table).

Quality: one module owns every rule (M2); the old-basis
seal path is untouched; `check_frame` deleted rather than
deprecated (CE-3); the two construction refinements made
during the batch (downscale enumeration passes, §6;
cross-check clustering/truncation matching, §7.1) are both
probe-evidence-driven, fixture-covered (B-11, B-08c), and
recorded here rather than silently absorbed. Known limits
carried forward, all named above: F-1 FIXED by the
coordinator's corroboration rule (§7.2, §8), and its one
residual — E10_03's vault-door phantom, a persistent
backing feature that still corroborates — CLOSED by the
coordinator's F-1b adjudication (the cross-check
false_face shape, §4.4, §8: the shot is adjudicable on a
valid row; no production row has been authored for the
shipped episode); F-2
(quote backdrops outside the preflight asset set —
coordinator disposition recorded in §8: no code, episode-
pipeline follow-up for E11); F-3 (detector box-convention
slack, bounded — coordinator disposition recorded in §9:
no code, 15% stands, known bounded residual), the
mouth/nose known gap (ruling §3, logged, untouched), and
the resolution_limited review cost (~11% of E9's shots).

## 11. Coordinator review — ACCEPTED (2026-11-26)

Two-stage review, per AGENTS.md. Stage 1 (spec compliance):
brief row 6 + ERRATA E-3 + OQ12-RULING + addenda 1–4, item
by item against §10's mapping — complete, nothing extra
beyond the two recorded construction refinements (downscale
enumeration passes; cross-check clustering/truncation
matching), both probe-evidenced and fixture-covered.
Stage 2 (quality): one module owns every rule; the old
composite entry `check_frame` is deleted, not deprecated;
the old-basis seal path is byte-untouched; every refinement
landed with a fixture, not as narrative.

Coordinator's own runs at final HEAD 7d5ccc6:
test_v211_batch6 34/34 OK; fix3_face_negative_tests ALL
PASS; test_episode_state OK. (Earlier in the review cycle,
at 3335976: 25/25 + fix3 + batch5 OK.)

Findings dispositioned inside the batch, before acceptance:
- F-1 FIXED by corroboration (≥2 probe stills; single-still
  events become review records; the one-still exception
  fires marked). Census after: E9_19 and LAB S5 leave the
  refusal set; E9_41's refusal unchanged (one of its events
  corroborates and remains a violation); no other verdict
  moved.
- F-1b CLOSES the E10_03 residual by adjudication design,
  not by a new detector rule: a cross-check event can be
  excused only by a `false_face` row standing on gate-fixed
  re-detection over the event's raw preimage + a viewed-crop
  receipt + standing `by`/`expires`, verified at the seal
  with item-9 rigour. Nothing was adjudicated retroactively
  for the shipped E10 — the path is built and proven; using
  it on a shipped episode remains a production act.
- F-2 no code (gate right, packets incomplete; quote
  backdrops enter the asset set in the episode pipeline —
  E11 follow-up; replay labels expected-delta).
- F-3 no code; 15% stands as a known bounded residual
  (measured typical slack ×1.024 area; the ×1.25 bound is
  unobserved — changing a ratified value on a bound would
  be back-fitting).

Census headline, for the record: the new gate refuses
E9_32 (37.3% true coverage) and E10_24 (42.9% + eye) —
shipped defects the old gate passed, E10_24's pass having
rested on the item-9 phantom adjudication the new seal
refuses — and loses NO refusal the old gate made at 15%.
Shipped episodes are not re-opened by census verdicts.

ACCEPTED. Batch 7 (H + 31, with C in parallel) is next;
its exit re-runs Batch 5's E-2 registration coverage test,
and Batch 8's exit re-runs this batch's DocPage-band
fixture (B-07) after I replaces the band representation.

## Addendum (coordinator, 2026-11-26, at Batch 8 acceptance)

PM-B8-4 closed: this batch wired the face layer's call
into still_preflight main() but never loaded the
--face-adjudications record (face_rows /
face_adjudications_sha undefined in main()); every CLI
run died at the face layer and the frozen preflight /
asset_mix / window_gates suites were red from this
batch until the coordinator fix a6a556f (Batch 8
acceptance). The layer itself (run_face_layer) was and
is correct — the fixtures drive it directly, which is
why the gap survived this batch's green runs. Full
record: batch-08.md §8.
