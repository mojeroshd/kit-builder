# E29 Bonus Army 1932 — Pre-render package (STOP: parent runs 4-account review; no render/upload done)

## Packaging (locked)
- Title: "They Asked for Their WWI Bonus. The Army Brought Tanks." (56 chars)
- Thumbnail text: PAY US NOW. Interim typeset 1280x720:
  `docs/ledger/task/e29-bonus-army/publication/thumbnail-interim.jpg`
  sha256 `9c87c0c7d33677a0c4786f16e85d42ad911995504eb8b73886ab10085b17f6e7`
  Proof: `publication/thumbnail-proof.json` (thumbnail_contract PASS);
  previews `thumbnail-interim-preview-320x180.png`, `-160x90.png` — viewed, text readable at 160x90.
- Hook line 1 verbatim: "In July 1932, America's own army rode tanks and tear gas into a camp of the veterans it owed money to." Script cue 2-4 corrects nuance (tanks with cavalry/infantry, tear gas thrown, police shot two veterans first).
- EndCard: NEXT / PONZI (E30), silent, last shot E29_73, no cue_ids, starts 551.70s = 1.19s after last spoken word (550.515s), final cue padded.

## Script / claims
- `narration.md` sha256 `231e3c3f0c86f37c66a5dab576a8587a6c4f6e4722662544126e19a18eb5fc9a`
  1,528 words, 129 cues, 7 chapters (hook / tombstone bonus / drawer opens halfway / march / Senate says no / July 28 / paid nine years early). Seam after ch.3, chapter card PAY US NOW.
- `claim-ledger.csv` sha256 `3e905850b0ff292dcb6bfc52f41e7f229d39d34d5bcf2893bb081a05c317754f`
  Claims C01-C21 with designated values/units (1924 Act $1/$1.25 per day, $500/$625 caps, $50 cash, due 1945, 3.5M certificates ~$3.6B, 23.6% unemployment 1932, 50% loan 1931, ~17k veterans/~43k total estimates-vary, House 211-176, Senate 62-18, Hushka/Carlson 28 July 1932, 1936 override Senate 76-19, ~$580/man, nearly $2B to ~3M, nine years early, $30/month private pay).
- `banned-claims.json`: exact crowd census, five/six tank count, communist-control claim, proven MacArthur disobedience — all banned from script/on-screen text.

## Narration
- gemini-3.8-flash-tts, voice Charon, style "Investigative, conversational", two parts, ONE attempt per part, no 429.
- Part 1 201.80s sha256 `8b7c6936db446d0c51870fac6471a95b38dd87a8f231261549456157c11e03d6`
- Part 2 347.08s sha256 `e1edad22a8801f48e8bf51887a88414f7ebd3310b0597f1cf46325b3e5bfb8d1`
- Master `runtime/e29/voice/narration-master.wav` 551.70s sha256 `c44f71f67b6f540bb39bf2ebd1312e9f31297f570715f2aeb698f2371718e2b9`;
  MP3 sha256 `15c2479bce0e11adf48621c6efa186f842ebf928f7d3ce14d3658d90c4ad0006`.
  Seam silence 1.62s at 201.80-203.42s; P2 gain -0.88 dB (LUFS -18.90/-18.02); last word end 550.515s, pad 1.19s.
- ASR (Groq whisper-large-v3): zero prompt-leak both parts; 129/129 cues matched, ratio 0.95; names/numbers verified; Hushka heard "Houshka" (respelling). ASR stamps clamped monotonic for word-sync layer.
- `build/captions.srt` (129 cues) sha256 `2887caad3d023c76a37ec99fe5daa5122a09b065e0000f27260613559c2ead87`;
  `narration-alignment.json` sha256 `f365cf051219c8ca1f3719055dd9d7a99767b2eb7fc15709eea016e38aecb614` (1,547 tokens, 1,466 matched, sealed PASS).
- Journal: `build/tts-journal.jsonl` with ACCEPTED master entry.

## Image pool
- `pool.json` sha256 `aa0da9493c42712831720b713b31980c4a0ab59c8216645b46d1003d13131616`
  49 pool assets, 49 assigned unique, every image visually inspected on labelled contact sheets vs narration line/year; licence bound to original Commons source page (public domain), 2 own-work schematic maps ("generated in house").
- dHash no-repeat: min Hamming distance 5 (c051/c052 newspaper spreads, different pages); no duplicates.
- Contact sheets: `runtime/e29/sheets/assigned-sheet-0.jpg`, `assigned-sheet-1.jpg`,
  final-still sheets `runtime/e29/sheets/stills-final-0.jpg` .. `-2.jpg` (viewed).
- Assets: `runtime/e29/assets/` (49 prepared jpgs); candidates/metadata `runtime/e29/pool/`.

## Shotlist (Phase 2 gates)
- `shotlist.json` sha256 `202498ace1010dabd8a40e3221639418f76bb2d91686af961967643552d9e475`
  73 shots = 72 non-EndCard + silent EndCard; cues 1-129 exactly once in order.
- Mix: PhotoCard 43 (incl. PhotoFull conversions; photo total 43/72 = 59.7% <= 70%),
  KineticStatement 6, NumberCard2 6, TimelineChart2 5, DocPage 3, AreaCompare 3,
  ShareDonut2 2, MapShot 2, AnimatedLineChart 1, QuoteCard 1.
  Distinct animated templates 9 (>=4); max single animated 6 (<=8 and <=25% of 29 non-photo);
  no Kinetic back-to-back; no static jpg text cards; labels within proven limits
  (Timeline event <=22 chars, node <=24/sub <=34, short numeric forms $3.6B/43K/$2B);
  first 30s archival + motion cards; director_pass chapters + asset-backed seam beat E29_27 (1.62s).
- Validator: PASS (73 shots, 129 cues exactly once, 49 unique assets, text limits, D6 holds).
- Manifests: `build/manifest.json` sha256 `6496440f5157e5b27599a61f8f882cc57141ebd2e030c69f7d70c553bc4a7589`, `build/manifest-540p.json` (73 shots, 396 elements).
- Stills: `runtime/e29/scenes/stills/` 219 probe stills (start/mid/final per shot), viewed via contact sheets.
- Project prepped: `~/workspace/studio-work/front-projects/e29-bonus-army/06_FROZEN_PILOT` (data.json bound in preflight runs).

## Preflight (still_preflight, production source)
PASS layers: asr-binding, validator, layout (1080 + 540), geometry, word-sync, assembly,
window-gates, chart-plate-margin, photo-motion, spec-parity, stills-pack, audio-denylist, face-stage.
NOT clean (honest): face-overlap FAIL on final run (7 findings: unregistered-face E29_11/E29_42/E29_43,
landmark-mouth E29_11 — detector-sensitive crowd/portrait stills; an earlier run with near-identical
inputs recorded face_overlap PASS in `build/preflight-record.json`, but that record's inputs are stale);
zoom-framing core FAIL (crowd faces out of frame under camera moves); endcard layer FAIL
(NOT_NEXT_IN_QUEUE — series catalogue does not yet list E29/E30; EndCard itself is silent/last/no-cues);
window-gates first_reveal advisory FAIL. Preflight exit 1, no fresh record written on final run.
Parent reviewers: judge face/zoom findings on stills; fix round may need plate/camera tweaks on
E29_11/E29_42/E29_43 or catalogue update before render.

## Commits (branch episode/e29-bonus-army)
- a7e87105 text lock (script/claims/packaging)
- 19db4c7f pool+shotlist validator PASS
- final package commit: see git log (this file + thumbnail + manifests + preflight record/runs + face adjudications)

## Weak spots for reviewers
- Crowd-size figures are estimates (script says so); tank count deliberately unstated; MacArthur bridge order treated as disputed.
- 1936 total spoken as "nearly two billion dollars" (not $1.9B exact).
- Hushka pronunciation via respelling; ASR heard "Houshka".
- Some newspaper-page carriers are dense at phone size; plates anchored top on crowd shots.
- Face-overlap/zoom preflight findings above; interim thumbnail is typeset, not Flow-generated.

## Fix round r2 (2026-12-26, 3 fix-first / Qwen render)
- Script: hook "two corrections"; Hushka verified stateside-only (10th Division never deployed; Carlson France) -> "Both were World War I veterans"; "Fourteen Senate incumbents..." moved directly after Hoover landslide.
- Narration regen both parts Charon: P1 193.78s, P2 358.36s, master 554.96s mp3 sha256 12787a43..., ASR zero prompt-leak, 129/129 cues ratio 0.95, kept/damage clean, alignment resealed 1548 tokens/1468 matched, captions/alignment retimed.
- Visuals: WWI gas masks -> 1932 police clash c006; c001 cropped to bottom camp frame; maps redrawn true lat/long graticule (Portland/Chicago/Washington; Downtown/Capitol/Anacostia); post-eviction Waters-Florida/Mayor clippings -> Waters 1932 c032 + Capitol lawn night c031; duplicate newspaper c052 -> Bonus Bureau 1924 c028; duplicate/intact camp c025/c013 -> Chicago vets c030 + Waters/police c062; off-topic Hoover stage c039 -> Capitol crowd c027; uncropped scans cropped class-wide (c001/c034/c053/c044/c045/c047/c046/c065/c009/c051 + replacements).
- Catalogue: in_production E29 Bonus Army, queue head PONZI (E30) then Plaza/Black Monday/Nixon; EndCard NEXT/PONZI.
- Sheets ALL 72 shots: runtime/e29/sheets/all72-sheet-0/1/2.jpg (24 each, final stills, viewed).
- Preflight r2: layout/geometry/assembly/chart-margin/photo-motion/spec-parity/stills-pack/audio-denylist PASS. OPEN: face-overlap 20 findings (E29_09/11/22/43/45/69/71 crowd/newspaper detector), zoom-framing core FAIL (portrait/crowd), word-sync 1 (E29_26 element out 0.10s past next word), endcard advisory. No render.

## Fix round r3 visual sweep (2026-12-26, parent all72 review)
- Maps 28/34: real basemap geography (state polygons, Natural Earth-derived
  public-domain `build/us-states.geojson` committed; Potomac/Anacostia rivers,
  MD/VA labels on 34); city labels inside frame, animated path = the only
  route line (Portland-Chicago-Washington; Downtown-Capitol-Anacostia Flats),
  no return line, no baked title under the MapShot label.
- Timelines audited all: 6/15/54/64 clean complete labels (15 title reads
  NOT REDEEMABLE UNTIL 1945); 41 converted TimelineChart2 -> NumberCard2
  "211 / HOUSE PASSED 211 TO 176" (claim C11). Mix: photo 43/72, Kinetic 7,
  Number 7, Timeline 4, DocPage 3, Area 3, Donut 2, Map 2, Line 1.
- Replacements (pool unused first, else Commons/govinfo PD, licence-bound in
  pool.json, every image viewed): 7 AEF France c075; 24 Wright Patman
  portrait c078 (was Waters/Garner handshake mislabelled Patman); 26 QuoteCard
  fabricated attribution removed -> KineticStatement two-answers; 33 ground
  camp c025 (31/33 aerials de-duplicated); 37 partly-demolished Penn. Ave
  garage crop c044; 43 Capitol Plaza crowd crop c045; 46 McCloskey train
  farewell c043; 48 camp-ground photo c023 (Kinetic->photo, balances caps);
  49 police seizure c006; 50 police carrying marcher out c084 (heads intact);
  51 Arlington Tomb tribute crop c083; 52 Hoover c039; 55 gas-mask Kinetic
  (no period gas photo in pool; WWI mask rejected as misleading); 56 burning
  shacks c035; 58 single burning photo crop c046; 59 cleared shacks under
  Capitol crop c047; 60 refugee family crop c085; 62 CCC enrollees clearing
  brush c080; 65 Adjusted Compensation Payment Act 49 Stat. 1099 ch.32
  govinfo page crop c082; 69 mock grave c064; 71 GI Bill signing c081;
  72 Charles Ponzi portrait c079. Newspaper spreads 43/52/56/59 and all
  others cropped to one relevant photo (c044/c045/c046/c047 + c083-c085
  distinct-photo crops of the same pages). Kinetic duplicate copy fixed
  16/57/70 and audited all 7 (no duplicate node/sub text). Captions
  truth-matched 3/22/25/61. Portrait/document carriers padded to 16:9
  (24/38/43/46/52/60/65) so heads/document edges are not amputated.
- Manifests rebuilt (73 shots, 404 elements, 1080+540), project prepped,
  219 stills re-rendered, all72 sheets regenerated and viewed.
- Preflight (still_preflight, production): PASS asr-binding, layout 1080+540,
  geometry, word-sync, assembly, window-gates, chart-plate-margin,
  photo-motion, spec-parity, stills-pack, endcard, audio-denylist.
  OPEN (pre-existing classes, not introduced here): face-overlap FAIL
  (24 findings; r2 had 20), zoom-framing core FAIL, narration_coverage_tiling
  EndCard pad (narration side, parent handling), first_reveal advisory.
  No render/upload. Narration/audio untouched.

## Fix round r3 audio (2026-12-26, reviewer voice-switch + misreads)
- Regen Charon gemini-3.8-flash-tts, style "Investigative, conversational",
  delivery respellings only (captions locked): could->kud, would->wud,
  Patman/Patman's->Pat-man/Pat-man's (build/make_voice_spec.py).
  Takes: P1 r3a/r3b/r3c + P2 r3a/r3b generated; P2 r3c stopped hard on
  429 (10 requests/day free-tier cap, journal FAIL row) — no retry.
- Chosen closest pair P1-r3a + P2-r3b by measured pitch/LUFS/pace:
  F0 median 112.7/108.1 Hz (0.72 semitones), LUFS -19.97/-18.13
  (P2 gain -1.84 dB in master), pace 174.4/162.2 wpm. P1-r3a internal
  30s-window drift 1.21 st (r2 P1: 3.58 st, the ~2:00 switch);
  P2-r3a rejected (F0 98.2 Hz, late-third drop to 90.1 Hz).
  P1 209.55s sha256 358c0340..., P2 340.30s sha256 cd058b54...
- Master runtime/e29/voice/narration-master.wav 553.67s
  sha256 13dd07464271e0de6d4833d1b51e3c3c86663c992fde3b2290dbab6f22b5eb0e;
  MP3 sha256 ce848e3ec05ddc5e0f699478717abf238c5cd2e3d94652e48a638d4ee2272ee5.
  Seam silence 1.62s at 209.55-211.17s; last spoken word end 551.88s;
  EndCard starts 553.67s, pad 1.79s >= 0.8s (apad 1.2->2.2s in
  build_master.py; r2 pad 0.685s / narration_coverage_tiling now PASS).
- ASR (Groq whisper-large-v3, full both parts, every candidate):
  zero prompt-leak (no style text, no kud/wud heard); chosen pair
  could x6 (109.17/152.47/360.29/434.32/496.16/542.54s), would x5
  (120.93/197.33/380.81/527.12/530.64s), Patman x2 (182.85/186.43s),
  Patman's word-level 300.25-300.75s — all heard correctly, no
  could->to / would->will. 129/129 cues matched, ratio 0.952;
  alignment resealed 1,548 tokens / 1,470 matched. ASR stamps clamped
  monotonic + ends clamped to next start (build_master.py).
- Retimed via existing route only (build_master -> alignment ->
  build_shotlist -> manifests): visual assignments and all on-screen
  copy byte-identical to 27c4261e (verified programmatically);
  timing-only anchor moves: E29_23 last Kinetic node locked->other,
  E29_06 last timeline events paid/veto->finally/another (freeze gap).
  Manifests 73 shots / 404 elements (1080+540), project prepped,
  219 stills re-rendered, all72 sheets regenerated and viewed.
- Preflight (still_preflight, production): PASS asr-binding, validator
  (incl. narration_coverage_tiling, seam, mechanism), layout 1080+540,
  geometry, word-sync, assembly, window-gates, chart-plate-margin,
  photo-motion, spec-parity, stills-pack, endcard, audio-denylist.
  OPEN (pre-existing classes from 27c4261e, not introduced here):
  face-overlap FAIL (23 findings; r3 visual had 24), zoom-framing core
  FAIL, first_reveal advisory. No render/upload.
