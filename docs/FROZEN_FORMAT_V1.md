# FROZEN FORMAT v1 — the production method

Adopted 2026-11-21 (owner approval; see docs/DECISIONS.md). Built after
Episode 6 was rejected twice as patched bespoke code. The diagnosis
(lesson L366): every episode was a new program of ~100 hand-built shots,
checks ran on outputs with proxies after the fact, and fixes edited
shared code with no baseline — so defects recurred in new forms and
detector findings could be adjudicated away. The remedy is this frozen
format: episodes are DATA (a JSON shot list) rendered by a small library
of pre-tested templates, with fail-closed checks that cannot be
explained away. A new defect produces a new construction constraint or
a new automated test — never a new remembered rule.

Library: `TOOLCHAIN/FROZEN_FORMAT_V1/` (templates + layout engine +
tools). Host projects vendor `src/` via `tools/sync_library.py` and the
vendored `@remotion/layout-utils` (see Audio/verification notes below);
they never install the library as a package.

## The eight templates

All limits are HARD: the shared layout engine (`src/layout.mjs`) throws
on a violation and the render fails. The same engine computes the
render-log manifest, so the manifest and the render cannot disagree.
Text measurement is deterministic: per-character widths measured from
the channel TTFs with PIL (`tools/measure_fonts.py` →
`src/font-metrics.json`; charset covers Latin, Latin Extended, Greek,
Cyrillic and the channel's symbols), with a 1.05 width safety factor.
As a second path, every placed text is re-measured in the browser with
`@remotion/layout-utils` `fitText` / `fitTextOnNLines`; a measured
overflow throws (fit-or-fail). Font sizes in limits are px at 1080p.

Shared by construction: one text zone per template region (no text
overlaps), a plate behind any text over a photo, the source credit
always inside the safe area on its own plate, every text held ≥ its
reading time (D6: words ÷ 2.5/s, floor 1.2 s; a "word" is a token
containing a letter or digit), no free x/y positioning anywhere, and
text is never transformed — the camera moves background layers only.

Camera: PhotoFull drift and MapShot moves follow a baked
critically-damped spring (`src/camera.mjs`, ω ≈ 6, motion history baked
at 240 steps/s, frame-deterministic). The MapShot carries the series
motif: a gold coin travels the route and each documented point glows as
it passes.

| Template | Content | Hard limits (selection) |
|---|---|---|
| PhotoFull | archival photo, spring drift, ≤1 caption | caption ≤60 chars, 1 line, ≥28px; credit in safe strip |
| PhotoCard | photo + one card | title ≤56 chars / ≤2 lines ≥38px; subline ≤70 chars; card 44% width; side=right forbidden with a credit |
| DocPage | document image + OCR highlight band + optional caption | band = exact line boxes in [0,1] image coords; caption ≤80 chars; doc ≤94% W / ≤90% H (80% with caption) |
| MapShot | period map + animated path + one label | label ≤48 chars (optional); path points are documented locations only |
| NumberCard | hero number (counting allowed) + label, on matte | value ≤12 chars ≥84px; label ≤60 chars; no asset, no credit |
| QuoteCard | quotation on photo/matte | quote ≤180 chars ≥32px; attribution ≤48 chars |
| KineticStatement | one short statement, word-group reveals synced to narration | ≤9 words, ≤64 chars, ≥44px; groups concatenate exactly to the statement |
| EndCard | next-episode hook | exactly one, always last; fixed "NEXT" kicker; title ≤48 chars; subline ≤64 |

Complexity budgets (validator + render checker, adapted from
diagram-design's layout budget): ≤7 elements per shot, ≤3 text elements
(incl. credit), ≤2 focal text elements (credit and the EndCard kicker
excluded). Split, don't cram. Static-first contract: every shot must
have an instant where all its text is fully revealed together for
≥0.3 s — the frame is complete with motion removed.

## Episode = JSON shot list

`{shot_id, template, start, end, duration_s, narration{cue_id|cue_ids},
asset_id, asset{file}, credit, props{...}}`, windows in shot-local
seconds. Mapping an existing design onto the templates (pilot rules,
`runtime/e6/frozen-pilot/build_shotlist.py` is the reference
implementation):

- elements belong to their recorded shot (0.1 s reveal tolerance), else
  to the shot containing their reveal;
- a shot's primary text is held to the shot's end; a reveal may be
  compressed, or shifted earlier by ≤0.35 s (logged), to meet D6 inside
  its shot — beyond that the element is dropped and recorded;
- doc shots and shots with a kept OCR band → DocPage; mapflow →
  MapShot; any counter → NumberCard (largest wins); kinetics join into
  one KineticStatement; a kinetic that cannot meet D6 in its shot
  merges with the following shot (same beat only; never swallowing a
  doc/map/counter shot or the EndCard) — one frozen shot then covers
  several cues, tiled exactly;
- everything dropped in mapping is listed in the mapping report.

`tools/validate_shotlist.py` runs BEFORE any render and fails closed:
known templates; every asset in the pool manifest with verdict PASS
(the identity audit's read of the image itself) and its file on disk;
no asset repeated; every narration cue covered exactly once (split or
merged shots must tile cue spans exactly); timeline tiles with no gaps;
all text within template limits; D6 holds; band geometry; kinetic group
concatenation; complexity budgets; static-first; ≤1 EndCard, last.

`tools/design_precheck.py` runs the validator's OWN per-shot checks
earlier — at design time, on the draft cue→shot mapping, in small
batches (programme item (f)): the statement caps, the tail rests, the
card character caps, the focal/face audits, the asset binding and the
text fidelity of statements/quotes (a planned QuoteCard is validated
against its narration passage here). The episode builder calls
`check_design()` on each batch as it is assembled (or the CLI with
`--shots`) and stops on a FAIL, and runs the pre-check over the full
draft before the frozen shotlist is written — the defect is named
when it is written, not in one late pass (E13's first build: 25
violations in these five classes, found only after the whole design
was written). No caps or check logic live in the pre-check: it calls
the same `validate_shotlist.check_*` functions, so its verdicts are
the validator's own; the full validator remains the build backstop
for the whole-shotlist properties (coverage/tiling, EndCard position,
claim and banned scans, mechanism bindings).

## Audio by construction — narration + music only

No sound effects anywhere (owner's standing order, 2026-11-21; the
channel's two-note "gold motif" sting `motif.wav` is banned by name —
it is not in this library and must never be placed). One music bed
scored to the beat tension arc (E6: the in-house synthesized chord-pad
bed from the episode's music-arc plan, generated with ffmpeg lavfi —
source recorded in the episode record). Fixed mix recipe:

1. slice narration (sealed flat master) and bed over the segment window;
2. set the bed gain so the MEDIAN per-moment margin (400 ms windows,
   speech-active = narration RMS ≥ −50 dBFS) is 20 dB under speech;
3. verify the bed is clearly audible in narration gaps (report the
   pooled bed RMS over inactive windows);
4. loudness to −14 LUFS, true peak ≤ −1.5 dBTP, verified by
   measurement: loudnorm toward the target (the narration master's
   crest ≈17.7 dB exceeds a linear lift, and loudnorm's normalizer
   plateaus ~1.3 dB short — measured), finished with a measured gain
   trim through a peak limiter at −2.5 dBFS (the ceiling leaves room
   for AAC's intersample overshoot);
5. mux without `-shortest`, audio pre-cut to the exact video duration.

## Verification (fail-closed; nothing may be adjudicated away)

- **Appearance audit** — `tools/build_manifest.mjs` runs the layout
  engine over the shot list; `tools/check_render.py` compares manifest
  vs shot list exactly, checks text overlap / safe margins / font
  floors / plate-required roles / complexity caps, and (with
  `--segments`) probes one rendered frame per element per sampled shot:
  the element's box must show real content. A designed element that
  never reaches the screen fails the run.
- **Final-file gates** — `tools/final_gates.py`: decoded frame count ==
  plan; audio duration == video duration (±0.5 s); silencedetect — no
  run ≥5 s; blackdetect — ANY event ≥1.0 s FAILS; loudness within
  −15.5..−12.5 LUFS for the −14 target; true peak ≤ −0.9 dBTP.
- **Contact sheets** — `tools/contact_sheets.py`: frames at 10/50/90%
  of every sampled shot beside its spec, reviewed in full by the agent
  before delivery.
- **Golden renders** — `goldens/` holds one 1920×1080 still per template
  with fixed props (`golden-props.json`, frame 150) and a SHA-256
  registry (`goldens.json`). Any template change must regenerate them
  and report `tools/golden_diff.py` output.

## Iteration -02 (2026-11-21) — pilot review fixes

The owner + Gemini reviewed the E6 pilot samples (-01): verdict FIX.
Every finding was verified against the rendered file first (14/14
confirmed in substance; the verification table lives in the episode's
scene-sample record). Root fixes, all at template/validator level —
limits are now v1.1:

- **Credits move bottom-LEFT with a gold rule line** (owner style
  preference, overriding the pilot's bottom-right strip). One layout
  change in `creditElement`; captions and PhotoCards re-flow around it
  (PhotoCard now defaults to the right side when a credit is present,
  and card-left + credit is a layout error). Every other template's
  golden moved only by this relocation.
- **Real backings are construction now.** KineticStatement and
  NumberCard REQUIRE an asset, and the layout engine throws on a
  matte backing: every shot carries a real photo/document (the -01
  matte text shots read as black screens to the viewer). The validator
  additionally requires the backing's pool entry to be a non-generated
  asset with a recorded per-line fit (`narration_line`).
- **Word-by-word typography.** KineticStatement gains a words mode:
  `statement.words` [{text, at}] synced to ASR word timings, carrying
  full narration sentences (caps raised: 40 words / 220 chars, font
  floor 40 px). The joined words must equal the statement text exactly
  (validator + layout). Reading happens with the voice, so the D6
  post-reveal hold is replaced by a static-first tail: the completed
  statement must rest ≥0.3 s after the last word + its 0.25 s fade.
  Grouped reveals remain for designed fragments/emphasis lines.
- **Counter discipline.** NumberCard values sit on a plate over the
  photo. A count's window must be ≥1.2 s (`gates.count_min_window_s`),
  or the value uses **steps** — discrete values whose spacing is
  ≥0.6 s (`gates.counter_step_min_hold_s`), the last step equal to the
  value text. The -01 Oakland card's 0.3 s three-value flicker is now
  unrepresentable.
- **DocPage push-in.** A DocPage needs a highlight band or a `focus`
  rect; with focus, the template pushes in on the band/focus region
  over the shot (baked spring), so the relevant text is legible
  full-screen. An unmarked full page is a validator violation.
- **DocPage camera variety (post-E8 fix build, owner amendment
  2026-11-24).** Push-in-only on every document page is monotonous:
  `props.camera_move` declares one of `push-in` (the default —
  absent renders identically to before), `pull-out`, `pan-h`,
  `pan-v`, `pan-zoom`. The layout emits the legacy `zoom` AND a
  `cam {move, from, to, land_s}` record; every move runs the same
  land-and-hold window, is motivated by the highlight path (first
  spoken region readable in the from-framing, last lines held in
  the to-framing), and throws in layout when unrepresentable on
  the shot's geometry (pan travel below
  `gates.docpage_pan_min_travel_frac`, a pull-out whose full view
  fails the end floors, a pan-zoom whose zoom change is under
  0.25, …). No two adjacent DocPage shots may share a move type
  (validator-enforced). Scene-builder assignment guidance: a tall
  page → `pan-v`; a wide or multi-column page → `pan-h`; one key
  region → `push-in`; a dense full page → `pull-out`; a spoken
  path that travels AND closes in → `pan-zoom`. The contract text
  lives in `src/contracts.json` (DocPage `camera_move`).
- **Credit-fit rule (validator).** The on-screen credit text is
  content: a credit naming an unrelated modern institution (police,
  sheriff, fire department, FBI, prison, …) fails the shot list. The
  -01 samples showed "Palm Beach Police Department" over a wood
  texture — the asset was a police evidence photo whose texture was
  fine and whose credit was the defect.
- **First-reveal offset (validator).** A shot with no real-image
  element must show its first text within 0.5 s of its start
  (`gates.first_reveal_max_offset_s`). Shots with a real image are
  never empty by construction.
- **Black-screen gate (check_render).** Per sampled shot, the midpoint
  frame is measured whole-frame; a text-only shot (no photo/doc/map
  element) with mean luma <26 and stddev <14 FAILS
  (`gates.blackscreen_*`). Calibration on the -01 samples: the empty
  Oakland matte measured 21.0/4.8 (fails), real photos ≥93/≥53. This
  is the pixel backstop for the textured matte that blackdetect
  could not see at 01:15–01:18 of the -01 samples.
- **Music audibility (audio recipe supersedes step 2 of the v1
  recipe).** The -01 bed (median margin 20 dB, gap RMS ≈ −40 dBFS)
  was inaudible on the owner's speakers; his hearing is the ground
  truth. A constant bed level cannot be both present in the gaps and
  safely under speech — speech itself dips ~10 dB inside phrases
  (measured on the stems: at a −50 dBFS activity threshold the p5
  margin measures inter-word micro-gaps, ~3–5 dB; over genuinely
  active windows, narration RMS ≥ −38 dBFS, it is 10–16 dB). The bed
  therefore rides a **deterministic envelope follower** computed from
  the known narration: gap gain in the pauses (gap level = narration
  average −13.5 dB, inside the owner's 12–15 dB band), speech gain
  under speech (the lesser of the 15 dB median-margin gain and the
  p5 ≥8 dB guard gain, both over active windows), soft knee
  −38..−28 dBFS, ~150 ms smoothing. Measured on the -02 samples:
  gap level −13.7..−14.1 dB vs narration average in all three
  segments; post-gain speech margins median 16.8–18.6 dB, p5
  4.3–5.7 dB — the p5 windows are phrase onsets, where the follower
  is still travelling from gap gain; that is the accepted price of
  gap presence without pumping, and the owner's listening check on
  the samples is the deciding gate. Post-gain margins and the gap
  level (re-measured on the final file in its narration-inactive
  windows) are reported per episode.

Asset consequences in the E6 pilot: 24 assets replaced/added with
per-line identity reads (the wrong-era engraving, the police-credit
texture, the ancient-fragment "silver", the Cyrillic-seal vault, the
literal curtain, the generated mattes), including a genuine 1837 half
dollar for the silver line and a page of the 1837 banking act itself
for the state-House line. Two findings were closed with the mismatch
kept and the reason recorded (the single chest for the nine-boxes
line — no period multi-box image is obtainable; the single nail —
Gemini-minor), and both are escalated by name in the episode record.

## Iteration -03 (2026-11-21) — word-sync, counter, credits, music spectrum

The owner + Gemini reviewed the pilot samples -02: verdict FIX (old
problems 1–7 gone; the counter still present) plus three owner
findings (counter, credit rule position, early words) and a third
owner report that the music was STILL inaudible to him. Every finding
was verified against the -02 file first (the table lives in the
episode's scene-sample record): 8 confirmed, 2 partly, 1 not
supported as a defect. Root fixes, all at template/validator/layout
level — limits are now v1.2:

- **Word-sync is a data-integrity property, then an audit.** The
  "not." that appeared ~6.9 s before it was spoken (B6_C3) was not a
  scheduling error: the shot's data held one entry, `certificates" —`,
  for two rendered tokens. The renderer maps data words to tokens by
  index after splitting the statement on whitespace, so every later
  word shifted one slot and the LAST token found no entry and fell
  back to a silent `?? 0` — revealed at frame 0. The data times
  themselves were ASR-exact everywhere (all 92 shots audited). Fixes:
  one entry per rendered token enforced in layout + validator
  (fail-closed); the renderer throws on a missing entry; words render
  on the layout engine's own lines so browser wrapping can never
  diverge from the manifest; the layout's wrap can no longer leave a
  single-word line (rebalance + fit descent + throw). New fail-closed
  gate `tools/word_sync_audit.py`: every words-mode word's reveal vs
  its ASR onset (tolerances −0.05/+0.20 s from limits gates), plus a
  cross-shot staleness check (no element's `out` past the next shot's
  first spoken word + 0.05 s — the "WINDOW GLASS" complaint measured
  as a designed hold through the inter-sentence pause, NOT an
  overlap; the check now proves that distinction mechanically).
  Teeth: the audit FAILS on the -02 shot list (B6_C3 token integrity)
  and passes on -03 (104 words). All -03 word times were regenerated
  from ASR with the audit's own matcher.
- **Stepped counter values are removed; counts are anchored.**
  Discrete value swaps read as a broken counter at ANY hold (0.6 s
  holds in -02; the owner: "the counter doesn't work"). A multi-value
  NumberCard now counts CONTINUOUSLY through `value.anchors` —
  [{at, value}] set on the narration beats (Oakland: $0 at the
  segment start, $3,587 at "paid", $4,906 at "three", $5,000 at
  "times") with a smoothstep ease per leg, so each spoken figure is
  passed at the moment it is spoken and the final value rests for
  its reading time. `value.steps` throws in layout and validator.
- **Credit geometry (owner ruling).** The gold rule is a VERTICAL
  bar at the left edge of the credit text, inside the plate (in -02
  it sat as a horizontal line on top). The plate is near-opaque
  (0.92): at 0.72 it washed out over bright document pages.
- **The credit zone is reserved against DocPage push-ins.** In -02
  the template computed the zoom itself and scaled the B6_C2 page
  under the credit plate. The zoom end state is now computed in the
  layout engine (one code path) and recorded on the doc element as
  `zoom`; neither the page's base box nor its zoom end-state
  footprint may enter the credit rect inflated by 8·s, with 1 px of
  real clearance beyond touching (the manifest's 2-decimal rounding
  otherwise recomputes a touching footprint as a sub-pixel overlap —
  caught by the new mirror check in check_render.py on B2_C9/B8_C1
  during this very build). The layout searches zoom/pan candidates
  deterministically and throws if nothing clears.
- **Music: the defect was spectrum, then density — not level.** The
  -02 bed measured −24.2 dBFS in gaps on the final file, yet the
  owner heard nothing: 98.5% of the raw bed's energy sat below
  100 Hz (four detuned sines, roots 65–82 Hz), and after a
  small-speaker simulation (mono, double high-pass 250 Hz, presence
  EQ, low-pass 11 kHz) the gap bed measured −49.6 dB relative to the
  narration — physically absent on laptop/phone speakers. The
  follower and loudnorm were exonerated (they preserve the ratio;
  recovery was already ≤300 ms). The -03 bed (build_bed03.py) keeps
  the pad as glue only — high-passed at 90 Hz plus an octave-up
  harmonic layer and a sustained ×4/×6 presence floor — and adds the
  identifying content where small speakers live: a plucked arpeggio
  on the beat's chord tones (fundamentals 260–1000 Hz, harmonics to
  ~4 kHz), onsets ~0.85 s with overlapping 2.4 s rings. The first
  -03 mix still failed the new gate on gap PRESENCE (a sparse
  arpeggio leaves inter-note troughs that 0.7–0.95 s gaps fall
  inside); the shipped density + presence floor fixed that. Follower
  v2: gap target = narration average −9 dB; under speech the median
  margin rule (17 dB median / 10 dB p5 guard over active windows)
  with the motif taking an extra −4 dB under speech instead of
  heavier full-band ducking; 150 ms lookahead, ~30 ms duck, ~80 ms
  release. New fail-closed gate `tools/small_speaker_check.py`
  (criteria: band loss ≥ −6 dB; mono-sum loss ≥ −3 dB; L/R
  correlation > +0.3; ≥90% of gaps ≥0.7 s with bed ≥ −12 dB rel on
  the simulated stems; recovery ≤300 ms in ≥90% of gaps). Measured:
  -02 FAIL (band loss −36.0 dB, gap median −49.6 dB rel, 0% of gaps
  present) → -03 PASS (band loss −2.2 dB, gap median −9.2 dB rel,
  11/12 gaps present, recovery 100%). CAVEAT: these thresholds are
  reasoned starting points from a vetted external consultation, NOT
  validated standards; the final calibration is the owner's ear on
  the -03 samples. If -03 passes the gate but he still hears
  nothing, the next step is a calibration pack (one passage at
  several gap levels + one muted, shuffled) — not another recipe
  change.
- **Assets (identity rule, applied to the letter).** B1_C1: the 1831
  engraving whose own plate caption reads "UNITED STATES BANK,
  PHILADELPHIA" is out — replaced by a DocPage of the bank
  commissioners' own report (Felch & Prichette, 3 April 1838, on
  their 22 February 1838 examination of the Jackson County Bank;
  Michigan Historical Collections vol. 2, 1877, p. 320), push-in
  focus on the specie-examination paragraph ending "...the remaining
  portion consisted of lead and ten-penny nails." B1_C6: the "nail"
  photo is a rusty bolt head — out; the line now plays over p. 321
  of the same report (a different page; the genuine period
  nails/lead photograph remains unobtainable and is escalated by
  name in the episode record). B6_C4: the Citizens' Bank of
  Louisiana note is replaced by a genuine Michigan note — Bank of
  Washtenaw, Ann Arbor, $100, dated 7 Oct 1836, identity read from
  the note itself. During that search a Bank of Macomb County note
  was identity-read and rejected BEFORE use: it is payable at the
  Bank of Tonawanda, New York — the same trap in mirror image.
  B6_C5's 1834 $5 coin stays with the reason recorded (era-correct
  real specie; the narration speaks of borrowed coin generally; no
  better-fitting unused pool asset exists).

Samples -03: prerelease `test-e6-pilot-samples-20261121-03`
(SHA-256 cddcbf4d…). All gates pass, including the two new ones with
their -02 teeth. Goldens regenerated (diff vs v1.1: 0.26–1.65% on
the six credit/statement templates; EndCard and QuoteCard
identical).

## Iteration -04 (2026-11-21) — approved music recipe; DocPage zoom centre

The owner reviewed the -03 samples: TEXT and structure stood, but
(1) the music, though finally audible, was TOO LOUD and sounded
manipulated — the synthesized follower recipe is rejected; and
(2) the DocPage push-in drifts RIGHT (his screenshots: the page
slides right, black opens at the left, the credit is squeezed at
the frame edge) — in the pre-pilot videos the zoom went to the
document's centre. TWO changes only; everything else is -03's.
Limits are now v1.3.

- **Music: the recipe is now a real track at an owner-approved
  ratio.** On the owner's order, three 5-second tests were built
  from the cold open: the pre-pilot bed was identified as the real
  track "Density & Time" by EBB (E3 asset bank; E5's shipped mix
  proven to carry it ~continuously at episode time + ~0.8 s by
  cross-correlation). v1 laid it at E5's gap relationship — far too
  loud, narrator masked (the bed exceeded narration power in 26/36
  speech windows). v2 at exactly −6 dB — still far too loud. v3 at
  one-third of v2's bed amplitude — APPROVED by the owner. The
  approved relationship was extracted from the test stems
  (v1 = N + B and v2 = N + B/2 exactly, so N = 2·v2 − v1 and
  B = 2·(v1 − v2); reconstruction corr 0.999998): pooled bed RMS
  over narration-inactive 50 ms windows minus pooled narration RMS
  over active windows (active = narration ≥ −50 dBFS) =
  **−13.83 dB** (cross-check: v3's decoded gap RMS over the owner's
  2.15–2.75 s window −32.75 dBFS vs the reported −32.77).
  **MUSIC RULE AMENDED (recorded here and in limits.json):** the
  -03 gate's LEVEL thresholds (gap bed ≥ −12 dB rel etc.) are
  superseded by the owner's ear calibration — the music level rule
  is now "the v3-approved bed:narration ratio"
  (`gates.music_approved_gap_rel_db = −13.83`, tolerance ±1.5 dB in
  the gate, ±1 dB in the build's own verification), checked
  mechanically on the delivered mix. The gate is NOT deleted:
  `tools/small_speaker_check.py` keeps its spectral sanity criteria
  (band loss ≥ −6 dB, mono, correlation, recovery) and takes the
  binding ratio from the finished file via `--mix`. The recipe
  itself: EBB excerpts at episode time + 0.80 s, ONE constant gain,
  no synthesis, no follower.
- **Mastering is one bus, and the gain solve is a closed loop.**
  The brief masters the finished mix "scaling both components
  together so the approved ratio is preserved" — the inherited
  per-segment loudnorm cannot do that, measured on this material:
  per-segment dynamic loudnorm shifted the pooled ratio by
  +3.28 dB (delivered −10.55), per-segment linear loudnorm by
  +2.41 dB (delivered −11.42), because the bed's energy sits mostly
  in SegC while the narration is spread evenly, so any per-segment
  gain difference lands in the pooled ratio and dynamic riding
  lifts the gaps further. -04 loudnorms the CONCATENATED mix once
  (measured two-pass, iterated — the raw mix's true peak already
  sits at −1.03, so loudness comes only from limiting and one pass
  under-delivers: −19.12 → −15.41 → −14.79 LUFS over two passes)
  and iterates the bed gain against the mastered file's measured
  ratio (2 iterations: gain −12.51 → −15.30 dB). A plain volume
  trim cannot reach the norm either (it pushed TP to −0.78, and
  ffmpeg's alimiter did not catch the TP-setting peaks at any
  ceiling; loudnorm's true-peak stage with a −1.3 target lands
  TP ≈ −1.29). Delivered file: **−14.62 LUFS, TP −1.12 dBTP,
  ratio −13.32 dB (Δ +0.51 vs approved, inside ±1)**; bed present
  in every narration gap. Gate with teeth: -04 PASS (band loss
  −2.65 dB, mix ratio −13.32); -02 FAIL (band loss −36.63, mix
  ratio −10.30); -03 FAIL (mix ratio −5.28 — its DELIVERED file
  was far louder than its stems' −11.16 suggested, which matches
  the owner's "too loud" verdict on -03 exactly).
- **DocPage zoom: the centre by construction.** The layout engine
  now scales the push-in about the document VIEW's centre and
  records that centre as `zoom.cx/cy` — the zoom can never be
  re-aimed at a focus rect or shifted to clear the credit. The
  focus rect only SIZES the zoom (as deep as the lines need,
  stepped down until the centred footprint clears the credit
  zone; if the view itself cannot clear it, the view scales down
  — never shifts). Aiming data travels via the new `props.crop`:
  where the spoken lines are not at the page centre, the shot data
  crops the page to an excerpt whose centre IS those lines, and
  focus/band coordinates are read in the crop's view coordinates
  (the template renders the crop by scaling the full page inside
  the doc view). The four focus shots: B1_C1 crop = the report
  page's bottom band (the nails paragraph) → zoom 1.09 at
  (960, 496.8); B2_C9 crop = top half of the 1837 act page →
  z 1.00 at (960, 489.79); B6_C2 crop = top 72% → z 1.00 at
  (960, 489.79) (was z 1.97 at cx 1407.51); B8_C1 crop = top 55% →
  z 1.10 at (960, 496.8) (was cx 1397.71). A layout test in
  check_render.py asserts zoom centre == doc box centre for every
  DocPage shot (0.51 px tolerance) and mirrors the centred
  footprint against the credit zone. One bug was caught by the
  manifest diff during the build: the 0.02-step zoom search could
  step over z = 1.00 exactly (grid parity) and trigger a spurious
  view scale-down on B6_C2 — the search now always tests z = 1.00.
  Golden: the DocPage golden now carries a crop + focus (it had no
  zoom coverage before); regenerated — DocPage 55.533% pixels
  changed vs v1.2 (the excerpt view replaces the full page), the
  other seven goldens pixel-IDENTICAL (0.000%), which also proves
  no other template moved. Non-DocPage manifest diff vs -03: zero
  elements.

Samples -04: prerelease `test-e6-pilot-samples-20261121-04`
(SHA-256 400d9a44…). All gates pass: validator, word-sync audit
(104 words), appearance audit + black-screen gate + zoom-centre
test, final gates (2,405/2,405 frames, A/V 80.20/80.19 s, zero
silence ≥5 s, zero black ≥1 s, −14.62 LUFS, TP −1.12), amended
small-speaker gate (above). Diff contact sheets (sheets04) show
only B1_C1 and B6_C2 reframed; every other sampled shot is
unchanged.

## Library v1.4 (2026-11-21) — the Remocn port

The owner asked why the format was built from eight new templates
when the Studio repo already held **18 ready Remocn components**
(vendored at `Studio/lean-render/vendor/remocn/registry/remocn/`,
MIT, recorded in Studio `docs/LICENSES.md`) — built before E2 and
used in zero episodes, because every episode plan waived them for
the lean/stills route and no gate ever forced starting from
inventory. He approved the remedy: audit all 18, port the useful
ones into this library as hardened templates, drop the rest with
recorded reasons. (His challenge and the inventory failure are
recorded in MEMORY and in the DECISIONS entry of the same date.)

**The porting rule.** A port keeps the component's DATA GRAMMAR and
replaces everything else: channel palette (gold data ink, teal =
money in/growth, muted red = loss/risk), channel fonts, no logos,
no fictional demo data, no non-baked springs — and all geometry is
computed in `src/layout.mjs` (helpers in `src/chart.mjs`) so the
manifest and the render cannot disagree. Every chart template
shares one scaffold: a real photo backing (dimmed), one near-opaque
chart plate inside the safe area, an optional D6 title, and ONE
chart element carrying the computed geometry; chart-internal labels
are data ink on that element (the KineticStatement wordTimes
precedent), so the complexity budgets hold unchanged. Animation is
a draw-on over the recorded draw window following the baked spring
step response (`springProgress`); at progress 1 the frame is the
complete static chart (static-first). The chart templates are not
in the validator's REAL_BACKING_REQUIRED set — the per-line fit
binds templates whose photo IS the content; a chart's content is
its data, the photo is atmosphere (the PhotoCard position).

**Totals invariants (the Sankey grammar, enforced in layout +
validator).** MoneyFlow: sources sum == declared target.
WaterfallChart: start + steps == declared total (the bridge
closes). ShareDonut: segments sum == declared whole.
TimeBreakdown: each side's segments sum == that side's declared
total. A chart whose parts do not sum to its declared whole is a
false chart — unrepresentable, not a warning.

### The audit — all 18

| Remocn component | Verdict | Frozen template / reason |
|---|---|---|
| sankey-flow | PORT | **MoneyFlow** — the money-flow template the format was missing; many-to-one flow (sources → one holder) with the totals invariant added |
| animated-bar-chart | ADAPT | **BarChart** — bare `number[]` becomes sourced {label, value, valueText} bars (a documentary bar must carry its label and value); negative values rejected (signed bridges are WaterfallChart) |
| animated-line-chart | ADAPT | **LineChart** — adds period labels and mandatory first/peak/last value callouts (an unlabelled line is decoration, not evidence); a flat series is rejected |
| waterfall-chart | PORT | **WaterfallChart** — the money bridge (start, signed steps, total) with the bridge invariant added |
| slope-chart | PORT | **SlopeChart** — before/after across entities, one highlight; endpoint label collisions throw instead of overlapping |
| area-compare | PORT | **AreaCompare** — two magnitudes as area-true squares; ratio capped at 100 (beyond it the small magnitude vanishes — use BarChart) |
| share-donut | PORT | **ShareDonut** — composition of a whole with the sum-to-whole invariant added |
| time-breakdown | PORT | **TimeBreakdown** — composition before vs after as two stacked bars; per-side totals invariants added |
| unit-grid | PORT | **UnitGrid** — N-of-M waffle (perfect-square totals 16..100, highlighted ≤ total) |
| roadmap-timeline | ADAPT | **TimelineChart** — the PM semantics (leads, progress, drag, status) are stripped; what survives is dated event spans + milestones on a month axis, the chronology grammar history episodes need |
| quote-hero | DROP | Testimonial rotator (multiple quotes cycling, avatar/name/role/company). Decision on the port-vs-merge question: NEITHER — QuoteCard already covers the documentary quotation and takes nothing from it (its rotation grammar violates one-quote-per-shot; its one distinctive device, the in-quote highlight sweep, is the marker-highlight device, annotation-only). **QuoteCard is unchanged; its golden is pixel-identical.** |
| marker-highlight | DROP | A text-annotation device, not a shot grammar. Its only sanctioned role is secondary annotation (the rough-notation ruling); as a standalone shot it duplicates KineticStatement emphasis, and wiring it into DocPage would put it in competition with the mandated OCR-line highlight band |
| candle-rally | DROP | Not data-driven at all: the OHLC candles are hardcoded fictional constants under a live-market "breakout to ATH" slam grammar. Historical price action is LineChart's job, on sourced data |
| stock-scrub | DROP | A phone-mockup live-trading app (portrait device frame, intraday scrub, buy lines); its series grammar is covered by LineChart |
| ticker-tape | DROP | A perpetual marquee of fictional symbols: decoration with no sourced-data grammar, and no static-first instant exists — the frame is never complete |
| treemap-split | DROP | Duplicates ShareDonut's composition grammar with worse legibility (treemap areas cannot be read precisely at documentary sizes) |
| versus-split | DROP | Brand face-off grammar with the vendor's own logo hardwired as one side; its two-sided comparison job is covered by SlopeChart and AreaCompare |
| redline-measure | DROP | A UI-design QA overlay (it measures distances and corner radii on app mockups) — not story content in any form |

### Verification

- `tools/negative_tests.py` (new): a GOOD 10-template shot list
  passes the validator and the layout engine; for EACH new template
  a signature violation (totals mismatch, bridge not closing, count
  over cap, flat series, bad highlight, ratio over cap, highlighted
  > total, event outside axis) is rejected by BOTH the validator
  (exit 1, rule named) and the layout engine (manifest build fails —
  the render fails closed). All pass.
- Manifest layer on the 18 golden shots: 87 elements, appearance
  audit clean; every chart shot is 5–6 elements (photo, credit,
  plate, title/caption, chart) — inside the budgets.
- Goldens: one new golden per ported template (18 total), rendered
  from `goldens/golden-props.json` in a scratch copy of the pilot
  host project (the E6 project itself untouched). Self-check:
  `tools/golden_diff.py` over all 18 files — PASS, every file
  0.000% pixels changed (max delta 0); the eight v1.3 goldens,
  QuoteCard included, are pixel-identical under v1.4. Registry:
  `goldens/goldens.json` (kit_commit ee9ed4c). Three defects were
  caught by reading the golden frames and fixed at the rule level
  before the registry was written: MoneyFlow bands merged into one
  block (now teal lightness steps + a plate-coloured separator
  stroke, opacity 0.72); the legend chip size was derived in the
  renderer from an unrelated label's font size and overlapped the
  legend text (the chip size is now computed in the layout engine
  and carried in the payload, 14·s); TimelineChart bars were solid
  gold slabs that washed out their ivory labels (now a translucent
  gold wash with a gold outline — the label sits on near-plate
  darkness).

No episode material was touched: the E6 shot list, the -04 samples
and the pilot records are exactly as iteration -04 left them.

## Iteration -05 (2026-11-21) — visible zoom, counter hold, highlights, bed leveling, motion floor, zones

One combined iteration from the owner's -04 verdict and the Gemini
COLD review of -04 (coordinator-triaged; two Gemini items rejected
with reasons in the scene-sample record). Limits are now v1.5.

- **DocPage zoom is VISIBLE by construction.** The -04 centering fix
  overcorrected: credit protection stepped the zoom down to 1.00 on
  two shots and 1.09–1.10 on two more — centred but static. v1.5:
  the zoom target is `focus ?? band`; the end zoom is CLAMPED to
  `gates.docpage_min_end_zoom` 1.5 – `docpage_max_end_zoom` 2.0;
  the target's centre must sit at the presented view's centre
  within `docpage_target_center_tolerance` 0.06 of the view size
  or layout AND validator throw (aiming is data: `props.crop`);
  credit protection steps the zoom down only to the 1.5 floor,
  then scales the view down — it never shifts and never goes below
  the floor. A z≈1.0 DocPage is unrepresentable. All 10 DocPage
  shots in the E6 list now end at z 1.5–2.0 with centres exactly on
  the doc centres; the layout test asserts centre AND min-zoom on
  every DocPage shot. The DocPage golden is regenerated (15.606%
  pixels vs v1.4 at the golden frame); the other 17 goldens are
  pixel-identical.
- **NumberCard final-value hold.** The count's end (last anchor, or
  the count window's end) is computed in the layout engine; layout
  AND validator throw unless the final value then rests FULLY
  VISIBLE for its D6 reading time — both to the value's own fade
  (`value.out`) and to the shot end. B6_C6's anchors were re-timed
  to the ASR onsets of the spoken figures (3.48/3.74/3.90 s), the
  count lands at 3.90 s and $5,000 rests 1.38 s (was: fade at
  0.42 s after landing).
- **Highlights: root cause + fail-closed proof.** The owner saw NO
  highlight in -04 because the two sampled DocPage shots carried
  NO `band` prop at all — the -04 crop redesign dropped the data,
  not the renderer. Bands are restored from tesseract OCR line
  boxes over the pool images (body lines only, never furniture),
  and the six band-only DocPages got crops centred on their bands.
  check_render section D proves each band ON THE RENDERED FILE: at
  70% of the band window it reconstructs the band's screen rect
  (base rect scaled about the zoom centre by the baked spring's
  progress at that frame) and requires the mean warmth (R−B)
  inside to exceed the strips above/below by
  `gates.highlight_min_warmth_delta` 6.0. Measured on -05: B1_C1
  Δ +13.2, B6_C2 Δ +28.2. (The page's own running head on B6_C2
  reads "420 SENATE DOCUMENTS." — the pool identity said p.430;
  the image wins, pool corrected.)
- **Music: gentle bed self-leveling.** The approved -04 recipe
  stands (real EBB track, one constant gain, one loudnorm bus,
  closed-loop ratio solve); before the solve, the bed ALONE is
  evened: 50 ms window levels smoothed over 15 s, gain ride =
  median − smoothed, clamped to ±4 dB, per-sample interpolation.
  Nothing reads the narration — no follower, no ducking. The bed's
  2 s-window p90−p10 spread narrowed 27.21 → 19.21 dB (the ride
  hits the ±4 dB clamps at both ends: the track's own dynamics
  exceed the gentle cap, by design). Delivered file: REL −13.63 dB
  (Δ +0.20 vs the approved −13.83), −14.63 LUFS, TP −1.11 dBTP;
  the amended small-speaker gate passes on the delivered file.
- **Photo motion floor — calibrated, and the obvious metric
  rejected.** A pixel frame-diff audit of the -04 file (photo-
  region masked mean-abs-diff, text/plate/credit/card excluded)
  was measured and REJECTED as the gate: B6_C5 scored HIGH
  (35.4/25.8) yet reads frozen — frame-diff tracks texture energy,
  not composition travel. The gate is the manifest camera path:
  every photo element now records its camera (`props.camera`,
  default = the exact seed drift so untouched shots render
  pixel-identical); check_render requires path ≥
  `gates.photo_min_camera_path` 0.14 AND scale travel ≥
  `gates.photo_min_scale_travel` 0.10 on sampled PhotoFull/
  PhotoCard shots. The seed default (0.092) is below the floor —
  a sampled photo shot must now DECLARE a real move. Sampled
  shots: paths 0.160–0.290 (B6_C5: push-in toward the obverse
  coin, 1.05→1.26).
- **KineticStatement zones.** `statement.zone` ∈ center (default =
  the v1.4 geometry, golden pixel-identical) / left / right /
  lower; side zones cap the plate at 54% of the safe width and
  left-align the words; layout throws if a zone plate would cover
  the credit. Sampled statements now alternate center/lower/left/
  right so no two consecutive sampled shots share a treatment.
  B1_C6's left zone takes the "lead, and tenpenny nails" plate off
  the report's $ figure columns (page x ≈ 0.79–0.89; verified on
  the diff sheet — the column is fully visible).
- **PhotoCard `card.anchor: 'top'`.** Default 'bottom' = golden
  geometry. B6_C4's STOCK NOTES card now sits top-left over the
  note's denomination band; the obligation text, amount and
  signatures stay clear (proof strip). The side=left + credit
  throw is relaxed only for a top-anchored card; the bbox
  intersection check still applies.
- **B1_C7 backing replaced.** The plain brown plank texture
  (Gemini: "reads cheap") is replaced by a real period asset:
  Frank Gray, "Strong Box", c. 1940 — an Index of American Design
  watercolor of an early American pine strong box (National
  Gallery of Art, CC0), identity-read by viewing; the line it
  backs is the opening of the commissioners' boxes. The same
  audit corrected a standing pool error: the "silver skin"
  texture is ancient Chinese coin fragments on museum cloth (the
  -01 Gemini flag) — pool identity now REJECT.

Gates on the -05 file: validator PASS; word-sync PASS (104 words);
check_render PASS (appearance audit clean; black-screen gate: all
16 sampled shots real images; highlight proof Δ +13.2/+28.2; photo
motion gate all above floor); final gates PASS (2,405/2,405
frames, A/V parity 0.01 s, zero black ≥1 s, zero silence ≥5 s);
small-speaker PASS on the delivered file. Negative tests PASS,
including the two new -05 fixtures (off-centre DocPage target;
counter final-hold shortfall — both layers reject). Deliverable:
prerelease `test-e6-pilot-samples-20261121-05`, SHA-256
`e2a4bebcac6fd627cfdaa5df44c5a78b3f72754655c15df964cc2873bf6aa564`,
redownload-verified. NO full render, NO YouTube upload.

## Iteration -06 (2026-11-21) — land-and-hold, size floors, the credit trade-off, band draw-on

Owner verdicts on the -05 samples, two items, one round: (1) «اسناد از
سایز خیلی ریزی شروع به زوم میشن و قبل از اینکه فول اسکرین بشن و
بیننده فرصت کنه بخونه رد میشن میرن شات بعدی» — documents start zooming
from a very tiny size, and before they reach full-screen and the viewer
can read, the shot cuts to the next. Gemini's cold review of -05 read
the Senate page (0:52–54) the same way, and -05's own recorded residual
(a) was the same fact from the inside. (2) «هایلایت به صورت یکدفعه کادر
مستطیل ظاهر میشه در حالی که قبلا به صورت نوار روی متن کشیده میشد و
بهتر بود» — the highlight appears all at once as a complete rectangle;
in the pre-pilot videos it was DRAWN as a strip across the text, and
that was better.

### Step 0 — inventory (what this fix reuses, extends, drops)

REUSED: the -05 NumberCard final-value hold mechanism (layout-computed
event end + holdNeed + layout/validator throws) — mirrored for the
DocPage landing; the `doc.zoom` manifest record (extended with
`land_s`, the renderer keys on the record exactly as it already did
for z/cx/cy); the D6 constants (no new hold constants invented); the
check_render section D pixel proof (extended, retimed); the baked
spring and the MapShot path-table pattern (a spring over a sub-window)
for both the zoom retiming and the band draw; the credit's 0.92-opacity
plate as the protection that makes the trade-off change safe.
EXTENDED: the DocPage layout case; limits gates (v1.6); check_render
sections A and D plus a new section F; negative tests; the DocPage
golden. DROPPED, as an explicit rule replacement (reason below): the
-03/-04 prohibition on the push-in END STATE entering the credit rect,
in the layout loop and its check_render mirror.

### Step 1 — red repro before any fix (diagnosing-bugs discipline)

New tool `tools/docpage_readability.py` — one command over a shotlist +
manifest + cue timings + segments file; it tabulates every DocPage
shot's start size, landing time, post-landing hold vs required hold,
end size and band status, and exits 1 on any failure. On the DELIVERED
-05 artifacts it is RED on exactly the owner's symptom:

| shot | scope | dur | start W%/H% | z | land | hold | need | end W%/H% | band |
|---|---|---|---|---|---|---|---|---|---|
| B1_C1 | SAMPLED | 8.86 | 76.6/56.3 | 1.50 | 7.54 | 1.32 | 1.60 | 114.9/84.5 | INSTANT |
| B6_C2 | SAMPLED | 3.14 | 18.6/39.6 | 2.00 | 2.67 | 0.47 | 1.20 | 37.2/79.2 | INSTANT |
| B2_C9 | full | 3.32 | 27.0/39.6 | 2.00 | 2.82 | 0.49 | 1.20 | 54.1/79.2 | — |
| B8_C1 | full | 6.43 | 26.5/43.2 | 1.69 | 5.47 | 0.96 | 2.40 | 44.7/73.0 | — |
| B3_C3 | full | 7.94 | 76.6/56.3 | 1.50 | 6.76 | 1.18 | 1.20 | 114.9/84.5 | INSTANT |
| B5_C9 | full | 6.94 | 76.6/31.6 | 1.50 | 5.90 | 1.03 | 1.20 | 114.9/47.3 | INSTANT |
| B6_C8 | full | 10.76 | 76.6/53.1 | 1.50 | 9.16 | 1.60 | 2.40 | 114.9/79.7 | INSTANT |
| B6_C9 | full | 10.58 | 76.6/56.3 | 1.50 | 9.00 | 1.58 | 2.80 | 114.9/84.5 | INSTANT |
| B7_C2 | full | 6.72 | 76.6/56.3 | 1.50 | 5.72 | 1.00 | 1.20 | 114.9/84.5 | INSTANT |
| B10_C12 | full | 14.06 | 76.6/38.5 | 1.50 | 11.96 | 2.10 | 1.60 | 114.9/57.7 | INSTANT |

Hold basis (stated, not silent): the required hold is the D6 reading
time of the shot's OWN on-screen text — its caption, floored at 1.2 s —
the -05 NumberCard formula. The narration cue's reading time cannot be
the basis: a cue is spoken across the whole shot by construction
(B1_C1's cue is 8.40 s of reading inside an 8.86 s shot; B6_C2's cue
needs 3.60 s inside a 3.14 s shot), so a post-landing hold equal to it
is arithmetically impossible in any shot that also zooms; the band's
printed words (OCR-counted ≈109 words on B1_C1 → 43.6 s) are further
still. The tool prints the cue reading time as a reference column so
the relationship stays visible. Pixel spot-checks of the -05 file
confirm the table: B6_C2 opens as a small island of paper in black and
at 3.0 s of 3.14 s has reached only ~37% width with the band already a
complete rectangle.

Ranked hypotheses, each tied to a measurement: H1 — the push-in's
clock is the whole shot (the renderer ran `springTable(shot.duration_s)`;
landing at 98% of travel = 0.855 × duration on every shot, so the hold
is the leftover ~15%). H2 — credit protection shrinks the VIEW, not the
zoom: B6_C2's -05 end footprint bottom sits at 967.7 px against the
inflated credit top at 967.8 px — the layout loop scaled the view to
0.44 to satisfy the end-state rule exactly. H3 — the band is an opacity
fade of a complete rect (8-frame `elOpacity` fade; no draw data exists
in the manifest). H4 (rejected) — the crops are too small: at full
viewScale B6_C2's excerpt fills 90% of frame height; the viewScale,
not the crop, was binding.

### The v1.6 contract (limits.json gates)

- LAND AND HOLD: layout computes `land_s = min(docpage_max_zoom_window_s
  2.5, duration − holdNeed)` and records it as `zoom.land_s`; layout
  throws when the remaining window is under `docpage_min_zoom_window_s`
  0.8 — the zoom shortens to fit the hold, never the reverse (the
  validator mirrors the arithmetic). The renderer runs the spring over
  [0, land_s]; after land_s the final state simply rests.
- SIZE FLOORS: start ≥ `docpage_min_start_width_frac` 0.55 of frame
  width OR `docpage_min_start_height_frac` 0.70 of height; end ≥ 0.85
  on either dimension (a portrait page qualifies by height). Layout
  throws on violation; check_render section A mirrors from the
  manifest.
- THE CREDIT TRADE-OFF: the base box still may not enter the inflated
  credit rect, and credit protection may shrink the view only to
  `docpage_min_view_scale` 0.85 (below that the shot is unrepresentable
  and the DATA must change). The end state may pass beneath the
  credit's plate (rgba(10,11,13,0.92), rendered above the page);
  check_render section F proves legibility on the end-state pixels
  (credit-box mean luma ≤ `credit_endstate_max_mean_luma` 70, glyph
  stddev ≥ `credit_endstate_min_std` 5). The -02 washout this rule
  family originally fought predated the 0.92 plate.
- BAND DRAW-ON: `bandWindow.reveal` IS the draw window; layout records
  `draw {from, to}` on the band element and throws when the span is
  under `docpage_band_min_draw_s` 0.6 or the draw ends after the band
  leaves (validator mirrors). The renderer clips the band by the baked
  spring's progress over the window (`inset` clip, left-to-right),
  riding inside the doc div so the draw tracks the zoom. check_render
  section D is two-sided: EARLY in the draw, the not-yet-drawn right
  end of the band rect must still be COLD (warmth Δ < 6.0); AFTER the
  draw, the full rect must be WARM (Δ ≥ 6.0) — with the band-rect
  reconstruction retimed to the landing clock.

Data: `patch_pilot06.py` widens the eight band shots' draw windows by
one rule (from = the spoken lines' start; to = min(bandOut − holdNeed,
cueEnd − 0.3), floored at from + 0.8). NO other data changes — the new
layout places all ten DocPage shots inside the floors with the existing
crops (B6_C2's viewScale recovers 0.44 → 0.857).

### Verification on the -06 file (all on the delivered artifacts)

- docpage_readability GREEN: B1_C1 start 94.0%W, land 2.50 s, hold
  6.36 s ≥ 1.60; B6_C2 start 36.2%W/77.2%H, land 1.94 s, hold 1.20 s =
  need, end 72.5%W/154.4%H; every other DocPage shot likewise inside
  the floors with holds ≥ need. The same tool on -05 stays RED (above),
  and the -06 check_render run against the -05 artifacts FAILS with 23
  findings (missing land_s / draw windows, end states too small) — the
  repro property holds at both layers.
- check_render PASS: highlight proof late Δ +18.4 (B1_C1) / +26.7
  (B6_C2) ≥ 6.0; early undrawn-zone Δ +1.2 / +0.45 < 6.0 (the band is
  measurably absent where it has not drawn yet); credit end-state
  proof mean 38.6/std 34.3 (B1_C1), mean 36.8/std 38.1 (B6_C2);
  B6_C2's black-screen midpoint mean rose 65.6 → 152.8 (the page fills
  the frame). Frame inspection confirms both: at ~55% draw the strip
  stops mid-line on both sampled shots; at the B6_C2 end state the page
  passes beneath the credit plate and the credit reads cleanly.
- validate_shotlist PASS (92 shots, 100 cues exactly once, D6 holds
  incl. land-and-hold mirrors); word_sync_audit PASS (104 words);
  final_gates PASS (2,405/2,405 frames, A/V parity, zero black ≥1 s,
  zero silence ≥5 s, −14.63 LUFS, TP −1.11); small_speaker_check PASS
  (mix REL −13.63 dB vs approved −13.83 ± 1.5 — audio chain untouched,
  deterministic rebuild of the -05 recipe); negative_tests PASS (new
  -06 fixtures — too-short shot, too-fast draw — rejected by BOTH
  layers; the -05 GOOD fixture's band window widened to a legal draw
  span as part of the fixture update).
- Goldens: ONLY G-DocPage changed (56.482% of pixels — at frame 150
  the old golden was mid-flight with the band mid-fade; the new one is
  landed with the band fully drawn and the page beneath the credit
  plate); the other 17 are pixel-identical (0.000%). Registry updated.
- Deliverable: prerelease `test-e6-pilot-samples-20261121-06`
  (mojeroshd/Studio), SHA-256
  `4420df0ff87f566cc2d8587f6d5810a06cef7f3e41702e31bb6397a5633f1def`,
  redownload-verified. NO full render, NO upload.

## Iteration -07 (2026-11-22) — frosted plates, measured zones, three period assets

Owner decisions of 2026-11-22 on the convergent Gemini + ChatGPT cold
reviews of -06 (two independent reviewers, the same two findings):
(1) three modern-reading assets clash with the film's period world —
the stacked-coins photo behind the Oakland counter (flagged in three
consecutive cold reviews), the Frank Gray strong-box watercolor
(a clean modern illustration), the broken-glass stock photo;
(2) the black text plates are heavy and cover the documents. The
owner FULLY AGREED with both, APPROVED the coordinator's plate
proposal (shown to him as a before/after picture demo: the plate hugs
the text lines, is semi-transparent with the background BLURRED
beneath it, and sits over the emptiest region of the picture), and
REAFFIRMED word-by-word reveal exactly as it is — reveal mechanics,
timing and word-sync are untouched in this iteration. A middle-path
typography demo (fixed plate, phrase chunks) was built at his request
and NOT adopted; the question is closed.

### Step 0 — inventory (what this fix reuses, extends, drops)

REUSED: the -05 statement-zone system (zones stay data; the choice
rule is extended, the system is not replaced); the shared `PlateEl`
component — the frost lands at the manifest->PlateEl seam, one deep
module changed, no new components (codebase-design); every existing
plate/credit pixel check in check_render (unchanged floors); the
pool's identity-audit machinery (reads recorded in pool.json, the
validator's denylist and video-wide no-repeat rule); the RUNBOOK L348
Wikimedia sourcing recipe for the new assets.
SURVEY FINDING that shaped Item 2: of the pool's 114 assets, the only
unused PASS assets are generated parchment mattes (unusable as
statement/number backings — mattes throw), an early-20th-century
vault door (wrong era; an -01 reject class), a dark counter backdrop,
the rejected red curtain, and the -02-rejected Louisiana $5 note. NO
unused period coin or box photograph existed — every period coin in
the pool is already used by another shot and no-repeat is video-wide.
All three Item-2 replacements were therefore newly sourced.
DROPPED (sourcing rejects, recorded): the Darien-chest open-strongbox
photograph (CC BY-SA 2.0) — a modern museum panel is legible ON the
image ("Kingdom of the Scots / Kings / Medieval / Queens\u2026"),
contradicting the film's world; the HABS Wells Fargo porch photograph
(the strong box is paired with a cradle, closed and small); generic
Commons strongbox results (modern safes).

### Item 1 — the plate treatment (library v1.7)

- **Hug.** Plate padding tightened at the 1080 scale: statement
  28/20 -> 18/12, caption 24/13 -> 16/9, PhotoCard card 20 -> 14,
  NumberCard value 34/22 -> 24/14. A plate is now its text plus a
  fixed margin (e.g. B1_C9's caption plate at 960x540 measures
  274.71x28.58 over text 258.71x19.58; B1_C5's one-line statement
  plate 445.52x50.66).
- **Frost.** `PLATE_BG_FROSTED = rgba(12,13,16,0.80)`; layout marks
  the statement / caption / card / value plate elements
  `frosted: true`; `PlateEl` renders them with a backdrop blur scaled
  to the render height (blur(12px) at 1080, saturate(0.85),
  brightness(0.94)) — the document or coin ghosts through instead of
  a solid black slab. The CREDIT plate is deliberately not frosted:
  its form is frozen and check_render section F depends on its 0.92
  opacity. Chart plates, the MapShot label plate and the QuoteCard
  plate are deliberately unchanged in this iteration (sampled scope;
  recorded as a follow-up alignment, not silently widened).
- **Measured zones.** New `tools/zone_scan.mjs` lays each statement
  shot out once per zone through the one layout engine; the pilot's
  `zone_density07.py` renders the backing as displayed at the camera
  END state and measures edge density inside each legal zone's plate
  rect — the emptiest zone wins, ties within 2% keep the current
  zone. Results (density, lower = emptier): B1_C4 lower->left
  (17.68 vs 19.50), B1_C5 centre->left (38.15 vs 43.41 — the plate
  leaves Liberty's face), B1_C6 left->right (14.71 vs 25.32, on the
  new backing), B1_C7 right kept (13.79, outright emptiest),
  B1_C10 left->lower (4.84 vs 6.13), B1_C12 centre->left (45.00 vs
  47.88), B6_C1 lower kept (59.49, outright emptiest), B6_C3
  right->left (32.61 vs 33.59 — all zones dense on a handwritten
  note).
- **Readability did not regress.** Every existing plate/credit pixel
  check stayed green on the frosted plates with NO per-shot tint
  strengthening needed: the appearance probe is clean, and the
  highlight proofs (below) match -06's magnitudes.

### Item 2 — the three assets (identity audit on every one)

- **B6_C6** `bd-b6c6-oakland-count` (modern Canadian quarters) ->
  `bd-b6c6-gobrecht-dollar`: the REVERSE of the 1836 Gobrecht dollar,
  cropped from the Smithsonian National Numismatic Collection's own
  strip (public domain). Read on the crop itself: eagle in flight,
  UNITED STATES OF AMERICA, ONE DOLLAR, 26 stars (the strip's
  obverse reads 1836, C. GOBRECHT F.). The Oakland counter now counts
  $0 -> $5,000 over a genuine 1836 US dollar.
- **B1_C7** `ps-b1c7-strong-box` (the watercolor) ->
  `ps-b1c7-habs-strongbox-open`: HABS photograph NJ,3-MOUHO,10-4
  (1937, public domain) — an iron bank strong box standing OPEN, its
  pierced inner lid raised, a bound ledger leaning against it; the
  caption printed ON the photograph reads "Strong Box in which the
  Securities of the Bank were formerly kept."
- **B1_C9** `ps-b1c9-window-glass` (modern stock) -> a DOCUMENT-LED
  treatment: the shot becomes a DocPage on the commissioners'
  report's own p.321 (new pool id `doc-b1c9-felch-p321`; Michigan
  Historical Collections vol. 2) — the page that itself reports "the
  substratum was window-glass broken in small pieces". The lines were
  located by OCR on the page image (page fractions x 0.029-0.886,
  y 0.104-0.155); crop y 0.055-0.205; band = focus centred in the
  crop (centre 0.500/0.496 against the 0.06 tolerance); caption
  "THE LAST \u2014 WINDOW GLASS"; band draws 0.30-3.44s across the
  spoken sentence; readability: start 94.0%W, z 1.5, land 2.50s,
  hold 2.54s >= 1.60s need.
- **Forced consequence, recorded:** p.321 was B1_C6's statement
  backing and a page may not repeat, so B1_C6 moved to the companion
  HABS photograph of the SAME strong box, CLOSED (NJ,3-MOUHO,10-3).
  The sampled sequence now runs: skin of silver -> the closed box ->
  the boxes opened -> the report page itself. No escalation was
  needed for any of the three items.

### Frozen in this iteration

Audio chain (the -06 solved stems muxed onto the new renders with the
-06 commands verbatim; REL -13.63 dB on the delivered file,
-14.63 LUFS, TP -1.11); DocPage zoom/land-and-hold and the drawn
band (-06); the counter and its hold (-05); word-by-word reveal and
word-sync (104 words, PASS, unchanged); credits' position and form.

### Gates on the delivered -07 file (all PASS)

validator (92 shots, 100 cues exactly once, 91 unique assets, D6
holds incl. land-and-hold and draw mirrors); word_sync_audit (104
words); check_render (361 elements; highlight proofs on THREE sampled
DocPages — B1_C1 late +17.43 / early undrawn +1.13, B6_C2 +26.82 /
+0.44, B1_C9 +9.46 / -2.10, bounds >= 6.0 / < 6.0; black-screen gate
all 16 sampled shots; photo motion; credit end-state);
docpage_readability (all 11 DocPage shots incl. the new B1_C9);
final_gates (2405/2405 frames, 80.20s, 0 silence / 0 black events);
small_speaker_check (REL -13.63 dB); negative_tests. Goldens: 5
regenerated for Item 1 (G-KineticStatement 3.886%, G-PhotoCard
4.303%, G-NumberCard 3.951%, G-DocPage 1.639%, G-PhotoFull 1.448%),
13 pixel-identical; registry updated, self-check PASS. Contact sheets
for all 16 sampled shots + before/after diff sheets for every changed
shot in `sheets07/`, viewed by the coordinator. Deliverable:
prerelease `test-e6-pilot-samples-20261121-07`, SHA-256
`b2afadb31a07d3048f005af45b4f43f7d103854a8dac5076ee7a80efc78100e8`,
redownload-verified. No full render, no upload, no merge.


## Grade test (2026-11-22) — the image-layer grade, three ways, owner's pick pending

The owner asked why the film has no old-film / black-and-white look,
then refined the question himself: any period grade applies ONLY to
the image layer (photos, documents, maps) — the charts and the
channel's own gold-on-black typography stay crisp. One combined
comparison file: Segment A of the -07 samples (B1_C1–B1_C4, 627
frames, 20.90 s) rendered three times, audio stream-copied identical
from `audio07/SegA.mp4`, a small gold-on-dark corner badge "1"/"2"/"3"
per variant, concatenated with the -07 recipe. The library is
UNCHANGED (still v1.7); the variants were built in three disposable
copies of the pilot project.

- **V1 CONTROL** — the -07 look exactly (untouched copy; its frozen
  check_render numbers reproduce -07's: B1_C1 highlight late +17.34
  vs +17.43 delivered, credit end-state std identical).
- **V2 FULL BLACK-AND-WHITE** (the owner's original proposal, as
  proposed) — at the template seam: `GRADE_FILTER` swapped to
  `grayscale(1) contrast(1.06) brightness(0.97)` in the copy's
  theme.ts only. The literal `brightness(0.97)` is load-bearing:
  PhotoBg dimming string-matches it out of GRADE_FILTER.
- **V3 WARM UNIFIED** (the Duck-vetted recipe, `new_16.md`) — CSS
  cannot express point remaps, split-tone endpoints or grain, so the
  four Segment-A assets were PRE-BAKED (saturation retention around
  luminance first — document 0.85, coin 0.40, photographs 0.25 — then
  per-channel endpoints black (14,11,8) / white (235,228,216), the
  endpoints themselves being the brown-black/cream split-tone, then
  monochrome Gaussian grain, σ document 1.5 / coin 4.0 / photos 5.0)
  and the copy's theme filter neutralized to `contrast(1.02)
  brightness(0.97)` so the standing sepia grade does not
  double-process the bake. Measured at asset level: black points
  lifted +6.9…+10.9, white points capped −17.9…−22.0; saturation
  document 0.2526→0.2704 (the warm endpoints tint a near-neutral page;
  the document is the lightest-touch class by design), coin
  0.2597→0.1979, photographs 0.2746→0.1722 and 0.4439→0.2373.
  Disclosed deviation: the pilot's segment-level Grade wrapper
  (vignette + fine grain over the whole frame) is part of the -07
  baseline and is identical in all three variants, so V3's vignette
  is the wrapper's and its medium grain rides on top of the wrapper's
  fine grain; changing the wrapper would have graded/differed the
  graphics and confounded the comparison.

**Proof (lesson L374 holds the method).** (a) Graphics untouched:
lossless Remotion stills at frame 620 — statement-glyph interiors
pixel-IDENTICAL between variants (0 differing pixels of 1,398, both
pairs); the DocPage matte at frame 2 differs by mean ≤0.35 / max ≤4
(the re-encode floor; same-content control V1-vs-delivered-07: 0.053 /
3). Credit-plate and frosted-plate surfaces differ only by their
designed alpha leak of the image beneath (pre-encode means 1.37/0.81
and 2.35/1.57). Encoded-frame glyph diffs (~4.5 mean) are h264 block
noise, proven by the stills — never adjudicate graphics identity from
encoded frames. (b) Frame saturation: photographs/kinetic V1
0.289–0.397 → V2 ≈0.0001 → V3 0.208–0.240 (clearly between); document
region (sampled at frame 15, before the band's 0.64 s reveal —
otherwise the gold band contaminates the sample) V1 0.2577, V2
0.0000, V3 0.2681. (c) B1_C1 highlight on V3: late +18.06 (floor 6.0;
control +17.34), early undrawn +1.52 (< 6.0) — no regression. (d)
627 frames / 20.90 s per variant; combined 1,881 frames / 62.70 s;
audio MD5 identical across variants (stream copy).

Deliverable: prerelease `test-e6-grade-test-20261122-01`,
`e6-grade-test.mp4`, SHA-256
`79bee5a6d0e81d8d692bbb130bb8b9ded2af72ae8e803925fa2525e28f245f8f`,
redownload-verified. TEST FILE ONLY — no full render, no upload, no
merge. The winning grade is adopted only on the owner's pick, as a
template/asset-treatment rule in its own iteration.


## Iteration -08 (2026-11-22) — grade 3 adopted (library v1.8), 1878 header, segment-head fade, counter label

Four items: the -07 cold-review triage the owner agreed to (the
1878 reprint header on the glass page; the segment-join dark dip;
the closing counter's unclear figures) and the grade decision of
2026-11-22 — the owner, torn between the grade test's V2 (full B&W)
and V3 (warm unified), asked the other AIs; Duck, ChatGPT and Gemini
ALL picked V3, the coordinator concurred, and the owner confirmed.

### Item 1 — the grade, adopted at the test's own seam (library v1.8)

The grade test's V3 design becomes the library's image-layer grade:
the bake moves from the test's one-off script into
`tools/bake_grade.py`, driven by the `grade` block of
`src/limits.json` (the single source of truth), and `GRADE_FILTER`
is neutralized to the test's exact form (`contrast(1.02)
brightness(0.97)` — the `brightness(0.97)` literal stays
load-bearing for PhotoBg dimming). The bake applies at asset-prep
time to the image layer only; graphics, charts and typography never
pass through it. Calibration conditions from the three verdicts are
folded into the recipe: shared endpoints black (20,16,12) —
luminance ≈6.6% (Duck: lift 6–8%, never ≥12%; ChatGPT: the test
bake's deepest shadows went muddy, lift slightly) — and white
(242,236,226), luminance ≈92.9% (Duck: cream ceiling 92–94%);
documents and maps are the lightest classes (retention 0.90/0.85,
near-neutral endpoints (16,15,14)/(238,236,232) — Duck: documents
least-treated), coins keep metal warmth (0.40), photographs the
strongest treatment (0.25); grain σ per class as the test. Measured
effect of the document fix: the Felch page's saturation now FALLS
under the bake (0.2526→0.2223; the test's warm endpoints had RAISED
it to 0.2704, the tint the test disclosed). Proofs (L374 method,
lossless stills): statement-glyph interiors at SegA frame 580 — 0
differing pixels of 1,003 between the -07 (V1) still and the -08
still; the two goldens with no image backing (EndCard, QuoteCard)
are pixel-identical to v1.7's. Highlight on the graded B1_C1 page:
late +18.14 (the grade test's own V3 proof was +18.06) — no
regression. Goldens: 16 regenerated, each a designed change (the
adopted grade on that template's image backing; the chart goldens'
diffs are their photo backings only — chart graphics are ungraded
by construction), 2 pixel-identical; registry updated, self-check
PASS.

### Item 2 — B1_C9: the 1878 running head is out of the frame

Red repro (OCR on the page image): the running head "ANNUAL
MEETING OF 1878." sits at page y 0.058–0.073 with its rule at
~0.088; the -07 crop started at y0 0.055, so the head was inside
both the start view and the zoom path. The original 1838 printing
was not fetchable in usable form in this run; the brief's fallback
was taken. Data fix: crop y 0.095–0.198 (below head and rule), and
the band/focus narrowed to the ONE spoken line — the locked
narration's words ("window glass, broken into small pieces") live
only on the page's third line (y 0.1378–0.1552); the -07 three-line
band over-covered, against the highlight rule — centred in the
crop per the -05 centre rule. The credit now names the page
honestly: "Pioneer Society of Michigan · 1878 reprint of the 1838
report · Public domain", and the pool record carries the full
identity read. Two honest failures on the way are recorded in
`patch_pilot08.py`: an uncentred crop and the 4-word counter label
threw in the validator; a centred 3-line strip passed the
validator but the draw-on proof's surround strips fell off the
thin page onto the black matte (frame 298 of that render proves
the band itself drew on correctly) — the 1-line band restores
paper surround (early proof +0.23) and is the rule-correct scope.
Frame proof: the B1_C9 start frame shows no head and no "1878"
(OCR search clean). Readability: start 94.0%W, z 1.50, land
2.50 s, hold 2.54 s ≥ 1.60 s need.

### Item 3 — the segment-head fade no longer dips mid-caption

Red repro on the -07 file: frame 627 — the SegA→SegB join at
20.90 s — is PURE BLACK (mean luma 0.0), ramping over 10 frames
while B1_C5's first words are already revealing; the same at the
SegC join (48.17 s). Cause: the pilot Grade wrapper's
fade-from-black fired at every segment head. (The "~23.5 s" in the
review notes was an earlier conflation with the B1_C5→B1_C6 cut;
the measured defect is at the joins.) Fix: the fade is the film's
opening, not an internal transition — segment data now flags
`fadeIn` only on the first segment and the wrapper honours it.
Proof on the -08 file: join frame 627 luma 66.0 (a clean cut from
54.8), SegC join frame 94.5 — no black frame, no ramp.

### Item 4 — the counter says what the number is

B6_C6's label "PAID IN — AGAIN" → "IN THREE PAYMENTS": the locked
narration is "Five thousand borrowed dollars were paid in three
separate times" — one $5,000 total, paid in three times; the
count-up is the three pay-ins accumulating to it. The first choice
("PAID IN THREE TIMES", 4 words) failed the final-value hold in
the validator (1.6 s D6 need vs 1.38 s after the last anchor; the
narration-tied anchors do not move); the 3-word label meets the
floor with the same meaning.

### Frozen in this iteration

Audio chain (the -06 solved stems muxed verbatim; delivered REL
−13.63 dB, −14.63 LUFS, TP −1.11 — inside the −13.83 ± 1.5
ratchet); word-by-word reveal and word-sync (104 words PASS);
frosted plates and measured zones (-07); DocPage land-and-hold
(-06).

### Gates on the delivered -08 file (all PASS)

validator (92 shots, 100 cues exactly once, 91 unique assets, D6
holds incl. land-and-hold and draw mirrors); word_sync_audit (104
words); check_render (361 elements; highlight proofs B1_C1
+18.14/+0.24, B1_C9 +18.13/+0.23, B6_C2 +23.51/−0.09);
docpage_readability (all 11 DocPage shots); final_gates (2405/2405
frames, 80.20 s, 0 silence / 0 black events, −14.63 LUFS, TP
−1.11); small_speaker_check (mix REL −13.63 dB); negative_tests;
golden_diff self-check. Contact sheets for all 16 sampled shots +
before/after diff sheets in `sheets08/`. Deliverable: prerelease
`test-e6-pilot-samples-20261121-08`, SHA-256
`1915647eb34d578171483ef91aa9dc42317d12589ca0f20a4c303bb98d8c6b90`,
redownload-verified. Cold reviews (Gemini web + ChatGPT web) are
run by the coordinator via the browser route and appended to the
scene-sample record; the last Gemini API budget unit stays in
reserve for the full render. No upload, no merge.


## Full render (2026-11-22) — E6 completed on library v1.9

The owner's completion order («اپیزود ۶ رو تکمیل کنیم بعد پروندش رو
ببندیم») extended the -08 run: all 92 frozen shots at 1920×1080,
16,552 frames, the sealed flat master (551.72 s, SHA 7824585b…),
audio = the approved recipe across the whole episode (one EBB
excerpt at the E5 offset, bed self-leveling, one constant solved
gain, one-bus loudnorm, closed-loop REL solve). Delivered file:
REL −14.21 dB (Δ −0.38 vs the −13.83 baseline, inside the 1.5 dB
ratchet), −14.67 LUFS, TP −1.14.

**Two gate catches at full-episode scope (library v1.9).** The
samples never exercised them; the full shot list did.
(1) *The default backdrop camera failed the library's own motion
floor.* check_render's photo-motion gate (path ≥ 0.14, travel
≥ 0.10) failed on 35 PhotoFull/PhotoCard shots — every one a
DEFAULT-camera shot (the -05 seed drift 1.05↔1.12, travel 0.07);
every sampled shot had carried a props.camera override, hiding
the contradiction through -08. Fix in `layout.mjs cameraFor`:
default raised to 1.04↔1.20, tx ∓1.2 (travel 0.16, path 0.184).
All 16 image-backed goldens regenerated as designed changes
(EndCard/QuoteCard pixel-identical control); the -08 samples are
unaffected (no default-camera shot is sampled).
(2) *Band-less DocPages need a declaration, not an assumption.*
B2_C9 (statute title page) and B8_C1 (commissioners' report page)
are document-as-evidence shots: the narration names the document
but quotes no line, so a band would highlight unspoken lines.
check_render's highlight proof assumed every DocPage carries a
band. The data now declares `props.band_none` with the reason;
the validator requires the declaration on any band-less DocPage
and the checker honours it — an UNDECLARED absence still fails,
so a silently dropped band (the -04 defect) stays impossible.

**Counter three-cycle note (from the -07 reviews):** the Oakland
count keeps the -08 treatment — label "IN THREE PAYMENTS", one
continuous count to $5,000. Three discrete payment events would
need either stepped holds (the owner's counter ruling: stepped
reads as broken) or per-payment amounts the record does not give
(only the $5,000 total and "three separate times" are documented;
the anchor values are interpolation points, not installments).
Inventing installment amounts would break the claims discipline.

**Render engineering (recorded for the next full render):** the
pool holds scans up to 268 MP; Chromium tab memory OOM-killed the
first chunked render, and the bake itself needed strip-wise
processing (v1.8 tool fix). Baked render copies are capped at
4096 px wide in prep (still >2× oversampling at 1080p, >1:1 at a
2× zoom) and chunks render at --concurrency=2. check_render's
pixel probe runs against per-shot clips cut from the chunks (the
naive whole-file probe is O(n²) seeks, and its PNG temp dir must
sit on workspace storage via TMPDIR — the 512 MB /tmp tmpfs fills
and ffmpeg writes fail).

**Gates on the delivered file (ALL PASS):** validator (92 shots,
100 cues exactly once, band_none declarations in force);
final_gates 16552/16552 frames, 0 silence / 0 black events,
−14.67 LUFS, TP −1.14; check_render PASS (361 elements probed,
highlight proofs on the 9 banded DocPages, 2 declared band_none
skips, photo-motion floor met on all 39 photo shots);
docpage_readability PASS (all 11 DocPage shots); word_sync PASS
(104 words, 10 words-mode shots); small_speaker PASS (mix REL
−14.21 dB); negative_tests PASS; golden_diff self-check PASS.
Contact sheets for all 92 shots + a before/after diff sheet
against the -08 samples in `sheets-full/`. captions.srt: 100
events from the locked text + master timings.

**Cold review:** the Gemini API video pass was attempted twice on
the final file and failed provider-side both times (HTTP 503,
then a dropped connection; the tool's ledger shows
used_requests 0 — the last budget unit is UNspent, E6 stays at
3/4). The web cold reviews (Gemini web + ChatGPT web) run through
the coordinator's browser route on this exact file (SHA below);
the episode-state full_render record is sealed with its
`cold_review` field (D13/F7 gate) once those verdicts and their
triage exist.

**Deliverables:** prerelease `test-e6-full-candidate-20261122-01`
(`e6-full.mp4` SHA-256
`2d18936c1405a83488243960a9ddf3f2f1bcd0f35c3a64e776df8b311e27ec4a`,
redownload-verified; captions.srt SHA-256
`141d6480221a05ee7efccee878956feafa730d67376208938f096decf385c02a`).
Per the owner's 2026-11-22 delivery rule, the viewing copy is a
PRIVATE YouTube upload: video `HiRxLd_L3ZE` (Time And Ledger,
channels.list verified before upload), ★ title set, package
description set, NO publishAt, NO thumbnail, NO captions —
read-back verified private with publishAt absent. Scheduling,
thumbnail and captions happen only after the owner's acceptance
of the private video. No merge to main in this run.


## Format v2.0 (2026-11-22) — the owner's E6 flaw list, fixed in the library

E6 shipped as-is on the owner's decision; his six flaws (plus two
credit labels) are fixed here, in the shared library, so the next
episode cannot produce them. Method per flaw: deterministic repro
on the shipped data/file first, fix in template/layout/validator,
a gate that fails closed, negative tests, proof on re-rendered E6
sample segments (SegA/SegB/SegC, the -08 segment set, rendered
with the corrected proof corpus — the shipped episode's own files
untouched). Library version 1.9 → 2.0 (`src/limits.json`).

**Inventory (what already existed).** The -07 plate work had
already made caption/statement/value/label plates hug their text
by construction (measured pads 16/9, 18/12, 24/14, 20/11 px); the
DocPage band_none declaration existed (v1.9) but only for DocPage;
the credit denylist existed (credit-fit, -02) but credits were
unbound free text; check_render section D reconstructed the band
rect with a formula that agreed with the renderer only while the
landing was the page centre; the MapShot route was drawn in
templates.tsx as a screen-space sibling of the PhotoBg map, and
layout recorded neither the map's camera nor the path's points.

**F1 — the highlight band leaves the frame.** Repro (manifest
arithmetic on the shipped manifest-full, renderer-exact): visible
band fraction at the landed state — B1_C1 77.8%, B1_C9 75.7%,
B3_C3 94.3%, B5_C9 81.4%, B6_C8 96.3%, B6_C9 98.4%, B7_C2 91.0%,
B10_C12 81.0%; only B6_C2 (narrow band, z=2.0) is whole. Root
cause: layout set the fill zoom from the target, then CLAMPED it
to [1.5, 2.0] about the page centre — the min-zoom clamp
overrides the fit, and a band spanning ~86% of the frame width
covers ~128% of it at z=1.5. Fix (layout, banded shots): the
landing follows the band — (1) the view may shrink below the
credit-only floor (bounded by the -06 start-size floors) until
the whole band fits inside the safe margins at the target zoom;
(2) zoom.cx/cy record where the doc centre LANDS (the renderer's
exact semantics) so the band's centre lands on the frame centre,
clamped so page coverage never regresses; (3) below
gates.docpage_band_fit_min_zoom (1.15) the shot is
unrepresentable and layout throws. The -05 centre rule now binds
only band-less (focus) shots, in layout and in the validator
mirror. Gates: check_render section A reconstructs the band end
rect with the renderer's formula and requires it inside the safe
margins; section D's band_rect_at uses the same corrected
formula (C(p) interpolation); docpage_readability reports band
end margins per shot. Proof: on the full E6 corpus the fixed
layout lands all 9 banded DocPages at z=1.50 (B6_C2 2.00) with
100% of every band inside the safe frame (start widths 66–85%,
inside the floors); the new section A fails the shipped manifest
on all 8 clipped shots.

**F2 — plates not sized to the text.** Repro (plate-vs-text
measurement over all 92 shipped shots): every plate family hugged
except the PhotoCard card plate — a fixed 845 px (0.44W) slab:
right padding up to 514 px, plate/text area ratio up to 3.68×
(B8_C2; also B2_C3 3.42, B5_C3 3.35, B9_C2 3.26, B10_C5 3.23,
B6_C4 3.19). The QuoteCard plate was likewise fixed-width (no
QuoteCard in E6). Fix: PhotoCard fits its text against the cap
width, then the card shrinks to the widest fitted line + padding;
QuoteCard's block shrinks to its widest fitted line and the plate
follows. Gate: check_render section A plate-hug — every
hug-class plate's per-side padding must sit inside
[gates.plate_pad_min_px_at_1080, gates.plate_pad_max_px_at_1080]
= [8, 32] px (the credit is checked through its recorded rule
geometry). The chart scaffold's plate is excluded by id: it is a
full-safe-area DATA panel (chart + axis + caption are the
content), not a text plate. Proof: the shipped manifest fails
the new gate on 17 card plates; the fixed corpus passes;
G-PhotoCard/G-QuoteCard regenerated.

**F3 — "an empty page" at the "$4 million" line.** The cue is
B4_C5 [157.79–163.93 s, "…carrying nearly four million dollars
of nominal capital"] and the shot is a **NumberCard, not a
DocPage** (the brief's premise corrected): frames show the
two-coin backing photo alone until the value plate arrives at
shot-local ~3.1 s; the frame's centre at that moment is the dark
gap between the two coin faces. Diagnosis in three parts:
(a) no blank page exists in the episode — all 11 DocPages
measure ink fractions 0.10–0.28 at the land frame; (b) B4_C5's
payload delay (3.10 s) is NOT an outlier — E6's first-foreground
offsets run to 10.17 s by design (cards land with their spoken
line); (c) no pixel statistic separates B4_C5's centre (mean
73.7, std 41.6; zero void cells on a 4×3 grid test) from
legitimate shots — the emptiness is composition (subject split
to the frame edges, void centre), an asset-fit/zone judgment,
not an empty frame. Deliverables: the brief's DocPage gate —
check_render section G, a land-frame ink-density floor
(gates.docpage_min_ink_frac = 0.02; real pages 0.10–0.28, a
blank leaf < 0.01) that fails closed on near-blank pages; and
section H, a centre-content backstop for every sampled shot
(+0.5 s and midpoint; the section-C thresholds) that catches a
genuinely empty frame on any template — it fires zero times on
E6's 92 shots (emptiest centre: the EndCard matte, mean 31.9).
Named gap: the B4_C5 composition void itself is not machine-
caught; it belongs to asset-fit review and the cold review.

**F4 — documents with no highlight.** Audit of all 92 shots
(pool identity reads + content classes): 11 DocPages (9 banded;
B2_C9, B8_C1 with declared band_none) and **15 document-content
shots in other templates with no band and no declaration** —
PhotoFull: B3_C7 (a literal statute body-text page), B5_C5,
B10_C10; PhotoCard: B3_C6, B3_C9 (a Felch text page used as a
"portrait" card), B4_C4, B6_C4, B10_C3; NumberCard backings:
B2_C1, B4_C2, B9_C3; KineticStatement backings: B1_C10, B5_C7,
B6_C3, B7_C5. Policy (validator): the pool records
`content_class` at identity-audit time; a document-class asset
in ANY template must be a banded DocPage or declare
props.band_none with the reason. Not documents (identity reads:
no legible text / objects, not pages): bd-b2c7-queue-paper,
ps-b10c8-ledgers-argue, bd-b3c8-four-votes, cx-b8c1-report-stack,
the strongbox photographs. Note on B3_C7: its declaration in the
proof corpus records the artifact judgment; a future episode
whose narration QUOTES a page shown full-frame belongs in
DocPage with a band — the declaration is an attestation, and
this is the one audit case where it is weakest.

**F5 — the MapShot route slides and is hard to see.** Root
cause, by construction: templates.tsx rendered the map through
PhotoBg (which found no 'photo' element on a MapShot and fell
back to the LEGACY SEED DRIFT — the map's camera was not even
recorded) while the route SVG was a sibling in raw screen
coordinates. Deterministic repro from the renderer's own
formulas and the real path points: the map slides **76–85 px**
(1080p) beneath the fixed route across each path shot (B2_C4,
B4_C3, B5_C2). Fix: one transformed wrapper (MapLayer) driven by
a shared useBackdropCamera hook carries BOTH the map image and
the route SVG; layout records the camera on the map element and
the points + space:'map' on the path element. Visibility: the
route now wears a dark casing (10 px, rgba(13,11,8,0.88)) under
a 4 px gold core (was: 2.6 px core in a translucent gold halo);
waypoints are ringed in the same casing. Gates: section A
requires the glue record (old manifests fail); section I
measures the travelling coin's gold centroid against the
camera-predicted position (drift ≤
gates.map_registration_max_drift_px_at_1080 = 24) and samples
the drawn route for its warm signature (≥
gates.map_line_min_on_line_frac = 0.75 of samples). Proof:
[SEGMENT RESULTS]

**F6 — credit labels.** Premise corrected: E6 contains NO chart
templates; the five "generated in-house" credits sit on
KineticStatement shots (B2_C7, B3_C1, B5_C8, B7_C3, B10_C8)
whose generated backings carry pool license "generated
in-house", copied into shot.credit by the shotlist builder. The
"Virgin Islands" credit is B10_C1 (also KineticStatement): a raw
Wikimedia category string; its pool entry records no credit at
all. Root cause of the class: shot.credit was unbound free
text. The audit found more of the class in the shipped strings:
B2_C6 truncated ("· Public d"), B4_C4 truncated mid-sentence,
B5_C1 a scraped page fragment, B8_C2 a sentence fragment,
B10_C6 a duplicated name, B10_C9 a literal "&amp;" entity.
Fix: (a) the validator binds shot.credit EXACTLY to the pool
entry's credit (the pool entry must record one); (b) credit-
shaped defects fail by shape ("generated in-house", a
"Category:" prefix, an HTML entity); (c) chart templates
require props.source (the data source), the credit renders from
it in layout's creditElement, and a chart shot's free-text
credit is rejected. Data corrections live in the proof corpus
(pool becomes the credit source; the five generated backings and
the question slate are credited "Time And Ledger"; truncations
completed; the entity and duplication fixed) — listed in the
build report; the shipped episode's files are untouched.

**F7 — voice method amendment (records only).** DECISIONS entry
(2026-11-22): up to 5 pieces at real breath points, whole-piece
regeneration for defects, splices retired; [K06] main-take cap
now 5, repairs counted separately. STAGE_RULES V1 and V6 text
updated to match in this build — flagged here and in the build
report, per the owner's own proposal (his F5 approval for the
text change). Still outstanding: scripts/episode_state.py's
machine enforcement of the cap and docs/RULES.md [K06]'s "two
planned requests" wording.

**Goldens.** Regenerated only for designed changes (diff vs the
v1.9 registry, channel delta > 8): G-DocPage 31.939% (banded
landing), G-MapShot 45.503% (glued + cased route, recorded
camera), G-PhotoCard 12.232% (hug), G-QuoteCard 1.135% (block
hug; attribution re-anchors), the ten chart goldens 0.253–0.507%
(credit renders the data source). NOT regenerated: G-PhotoFull,
G-KineticStatement, G-NumberCard, G-EndCard — layouts unchanged;
their renders in this run differ only by bake-set grain
(bake_grade draws grain from one run-wide seeded stream, so a
file's grain depends on which files bake with it; G-EndCard,
no image backing, is the 0.000% control). Observation for a
future build: per-file grain seeding would make goldens
bake-set-independent.

**Proof renders & gates.** The three -08 sample segments
(SegA/SegB/SegC, 16 shots) re-rendered at 960×540 with the fixed
library and the corrected proof corpus: validator PASS on the
corpus (the shipped data fails it on the credit classes above);
build_manifest clean at 1080 and 540; check_render with segments
CHECK PASS — 61 elements probed, highlight proof on all three
sampled DocPages (warmth 14.4 / 20.4 / 23.2 ≥ 6), credit
end-state legible where the page passes beneath it, DocPage ink
floor 0.091–0.102 (≥ 0.02), centre-content backstop silent;
docpage_readability PASS with all band end margins positive;
negative_tests PASS (all pre-v2.0 cases plus the v2.0 set:
chart source both layers, chart free-text credit, credit drift,
missing pool credit, the three credit shapes, document-class
declaration both ways, the wide-band landing positive case, and
doctored-manifest fixtures for the plate-hug and map-glue
gates). One latent defect found by the new gates en route: a
chart's longer data-source credit overlapped the chart caption
on the AreaCompare/UnitGrid goldens — the chart scaffold now
caps the caption width to clear the credit (the captionPlate
construction), and those goldens were re-rendered after the
fix. Audio-side gates (final_gates, word_sync, small_speaker)
do not apply to this build: no audio code or data changed, and
the proof segments carry no audio track, as in -08.


## Render speed (2026-11-22) — chunked rendering, per-file grain, Actions route

Owner's order for this phase: speed first — render bug fixes,
then GitHub Actions chunked rendering as the PRIMARY render
route, with this machine and the owner's نوشن environment as
overflow when the Actions quota runs out (DECISIONS 2026-11-22).
The audit's render findings (16/17: a 515 s episode logged
RENDER_SECONDS=6637 across three serial passes at concurrency 1,
staging computed twice) were recorded against the lean route;
the frozen route carried the same disease class in milder form —
serial per-segment CLI invocations, each re-bundling the project;
a full re-bake on every proof run; and no timing record anywhere
in the render pipeline (the audit build timed only the QC
gates). This build closes those four.

**Per-file grain seeding + bake cache (tools/bake_grade.py).**
The grain stream is now seeded per file —
`sha256("<recipe seed>:<file name>")` — so a file's baked pixels
depend only on the file, its class and the recipe, never on the
bake set (scheme tag `per-file-v1`; the recipe seed itself is
unchanged). Proof on the E6 pool: with the old code the same
file baked to `06154701…` alone and `5624186d…` inside a set of
three; with the new code it bakes to `952db062…` both ways. A
content-addressed cache (`bake-manifest.json` in the output
directory: source SHA-256 + class + recipe hash per file) skips
unchanged files on re-runs — measured on the proof prep: a cold
bake of the 21 proof assets took 26.2 s, the identical re-prep
0.34 s. `--force` rebakes; the stats file keeps rows for skipped
files, so downstream consumers see the full set either way.

**Chunked render driver (tools/render_chunks.py).** One entry
point for every frozen render: bundle ONCE (`remotion bundle`),
split each segment composition into frame-range chunks, render
chunks through a process pool whose shape derives from the
machine's cores (jobs = max(1, cores//2), per-render
`--concurrency` = cores//jobs — 2×2 on a 4-core box, the
E6-proven setting), join per segment by ffmpeg stream-copy.
Every chunk's decoded frame count is verified against the
requested range before it may join, and every joined segment's
count against the plan — both fail closed. (The verification
exists because the driver's first run passed `--frame-range`,
which Remotion 4.0.534's render CLI silently ignores — the flag
is `--frames` — and every "chunk" came back as a full segment;
identical chunk file sizes exposed it, the join count would
have caught it, and now the chunk check catches it at the
source.) Modes `--plan` / `--chunk SEG:A-B` / `--carry-only`
are the Actions job shapes below. (Corrected 2026-12-07:
this passage still named `--join-only`, the mode deleted
in B17-7a and replaced by `--carry-only` in the v2.12
item-3 phase-1 fix; the dated live-proof narrative further
below keeps its original wording as history.) Every run writes its phase
timings into the run record (`--record`, the same `phases`
shape bake_grade writes): bake, bundle, render per chunk,
render-wall, join per segment, gates per gate — the render
pipeline's missing central timing log.

**Inputs packager (tools/package_render_inputs.py).** Builds
the self-contained zip a remote worker renders from: project
sources, ONLY the baked images data.json names (a host project's
accumulated public/ directory is never shipped whole), a pinned
package.json + package-lock.json when supplied, gate inputs,
and a plan.json (segment frame counts; optional final_gates
target). The pinned manifest must name every package the frozen
source imports directly — including ones Studio's tree only
hoists transitively (`@remotion/layout-utils` is the proven
case: bundle fails without it as a direct dependency).

**Proof (E6 pilot sample segments, 2,405 frames at 960×540,
this VM).** Old route — three serial whole-segment CLI renders
at `--concurrency=2`, each invocation bundling itself: ≈58 s +
65 s + 73 s ≈ 195 s. New route: bake 0.34 s (cached) + bundle
4.9 s once + render wall 192.0 s (7 chunks of ≤450 frames) +
joins 0.7 s; check_render on the joined segments CHECK PASS
(193.1 s — the gate now costs as much as the render on this
machine; recorded, not attacked here). On this VM the raw
render wall is a wash — it is metered at 1.5 shared CPU and
both routes saturate the same share; the local wins are the
single bundle, the bake cache, the one staging, and the timing
record. The structural win is the chunk shape itself: the same
7 chunks on 7 separate runners run concurrently instead of
sharing one metered share. Identity: the joined output vs the
v2.0 proof renders differs only by the designed grain
reseeding (sampled frames mean |Δ| 1.7–2.2, p99 ≤ 9); chunk
encodes of identical ranges are framemd5-identical across the
bundle route, the entry-point route, solo and parallel runs
(627/627 frames on SegA, three independent renders); a joined
segment vs a whole-segment encode of the same inputs differs
only by encoder quantization on textured frames (worst
measured frame mean |Δ| 2.48, p99 11 — below the bake's own
grain amplitude).

**Goldens.** All 18 re-rendered against the per-file bake and
the registry regenerated — the pixel movement is the designed
grain canonicalization and nothing else (golden_diff vs the
v2.0 registry: full-photo goldens 5.7–7.9% of pixels at mean
delta 3.4–3.9; DocPage 0.034%, NumberCard 0.331%; charts
≤0.008% at mean ≤0.7; G-EndCard — no image backing — and
G-QuoteCard pixel-identical, the controls). 16 of 18 registry
hashes changed. The v2.0 observation is closed: goldens are
now bake-set-independent, so a future golden diff that moves
is a template change, never a bake-set accident.

**GitHub Actions (the primary route).** The workflow lives at
`TOOLCHAIN/FROZEN_FORMAT_V1/workflows/render.yml` — versioned
there, NOT under `.github/workflows/`, because the repo's
stored fine-grained PAT has no Workflows permission: on
2026-11-22 GitHub rejected a push adding any workflow file
server-side ("refusing to allow a Personal Access Token to
create or update workflow … without `workflow` scope"), and
the account's SSH key is not registered for git either. The
file's header carries the one-time install (grant the token
the Workflows permission and push it to
`.github/workflows/render.yml`, or paste it there in the web
UI). Design: `workflow_dispatch` (inputs tag, chunk frames,
segment filter) → a plan job computes the chunk matrix from
the package's data.json → one matrix job per chunk renders via
the driver's `--chunk` mode on its own runner (concurrency
from the runner's cores; chunk size defaults to 900 frames,
bounding each job far under the 6-hour cap) → a join job joins
with `--carry-only`, verifies frame counts, runs check_render /
final_gates when the package declares them, uploads the
finished segments + merged run record as artifacts, and puts
the per-phase timings table in the run summary. Inputs ride a
prerelease of THIS repo (built by the packager), so every
download uses the job's built-in GITHUB_TOKEN — the render
needs no other credential and no API keys; QC stays a gate,
upload stays local. The Studio-prerelease alternative was
rejected: a kit-repo workflow cannot read Studio releases with
the built-in token, and embedding a PAT in the workflow is not
acceptable. Proof status: the prerelease route is live
(`render-inputs-e6-samples-20261122` on this repo; a fresh
download verified byte-identical), and the workflow's exact
steps were simulated locally end-to-end from that download —
npm ci from the generated lockfile (8 s), two chunk jobs, the
join job with check_render exit 0 — producing a SegA
framemd5-identical to the local driver run (627/627 frames).
The Actions dispatch itself is the one step still outstanding:
it cannot run until the workflow file is installed, per the
blocker above.

**Install update (2026-11-22, later the same day).** The owner
granted the token the Workflows permission, and the install
push succeeded on the first attempt — the permission test
passed (branch push accepted, pre-push hook green; no
workflow-scope rejection). The workflow is now installed at
`.github/workflows/render.yml` on main, byte-identical to the
versioned copy (install commit `458b455`, merge `0103cbf`).
The proof dispatch then hit a SECOND, distinct permission:
the fine-grained token lacks the **Actions** repository
permission, so both `gh workflow run` and the raw dispatches
endpoint answer HTTP 403 "Resource not accessible by personal
access token" — the token can now install workflow files but
cannot call the Actions API. The proof run (inputs tag
`render-inputs-e6-samples-20261122`, chunk_frames 450) awaits
either that one additional toggle on the same token (Actions:
Read and write) or a manual "Run workflow" click in the
GitHub web UI. Until one of those happens there is no Actions
run, no run URL, and no Actions wall clock to report — the
local simulation above remains the verification of record.

**Live proof (2026-11-22, later still).** The owner granted
the Actions permission; the permission test passed
(`gh workflow list` answers) and the proof dispatch ran.
Three dispatches tell the whole story. Run `45035248333`
failed in all 7 chunk jobs: the renders themselves
completed, then the driver's post-render frame-count probe
crashed — `FileNotFoundError: 'ffprobe'`; the ubuntu-latest
image ships no ffmpeg, and the local simulation never saw
it because this VM has ffmpeg installed. Fix (merge
`2716241`): the render and join jobs apt-install ffmpeg
right after checkout. Run `45035632051`: all 7 chunks
passed; the join job then failed immediately —
`--join-only` exits at startup without the Remotion CLI and
the join job never ran npm ci (the simulation's join shared
one filesystem with its chunk jobs, so it never saw that
either). Fix (merge `2eb48c5`): the join job mirrors the
render jobs (setup-node + npm ci). Run `45036101034`
SUCCEEDED end-to-end
(https://github.com/mojeroshd/kit-builder/actions/runs/45036101034):
plan 15 s; the 7 chunk jobs in parallel, 59–92 s each
(setup + ffmpeg install + npm ci + bundle 10–13 s + one
chunk render 9–29 s + upload); join 2 m 53 s including its
npm ci, the stream-copy joins (0.1 s each; frame counts
verified 627/818/960) and check_render — the only gate
this samples package declares, as its plan.json carries no
final_gates block — exit 0, CHECK PASS, 121.2 s. Total run
wall 4 m 48 s. The same work locally: render wall 192.0 s
through the local pool (the Actions render stage — first
chunk start to last chunk end — took 93 s of wall for the
same 7 chunks), joins 0.7 s, check_render 193.1 s;
≈198 s to finished segments and ≈391 s with the gate,
against the run's 288 s end-to-end with the gate and every
job paying full runner setup. Per-chunk render phases on
the runners (9–29 s) also beat the local per-chunk times
(18–68 s) two-to-threefold. Output identity: frame counts
identical (627/818/960), but framemd5 is NOT identical to
the local driver run — the runner's ffmpeg/x264 build
quantizes differently from this VM's ffmpeg 8.1.2, so
decoded frames differ at noise level on textured frames
(462 of SegA's 627 frame hashes differ; sampled frames
across all three segments measure mean |Δ| 0.00–1.94,
p99 ≤ 11, ≤0.11% of pixels >16, several frames
pixel-identical) — inside the envelope this section
already records for encoder-quantization differences.
Framemd5 identity remains the bar within one encoder
environment (locally it held 627/627 across three
independent renders and the workflow simulation); across
environments the bar is frame counts + gates + the
pixel-noise envelope, and all three hold. The Actions
route is proven live.

**نوشن timing (tools/time_one_chunk.sh).** A one-command script
the owner runs in that environment against the same inputs
package: it renders the first chunk of the first segment with
the same driver and prints the machine facts + phase timings,
so the overflow split rests on one measured number per machine.
Prepared, not run — that environment is the owner's.


## STAGE_RULES triage appendix

Each of the 44 rules of docs/STAGE_RULES.md, classified for this
method: **C** = construction (the format/process makes violation
impossible), **A** = automated test (a fail-closed check), **W** =
human watch (one of the seven watch items below). STAGE_RULES itself is
unchanged (its F5: new checks need the owner's approval; the frozen
checks live here until he adopts them there).

Watch list (the only human checks):
W1 Watch the samples end-to-end (story, sync, muted sense, cold open,
full-rubric moving review). W2 Read every new document image's printed
text against its scene (identity). W3 Listen: music audible in gaps,
nothing draws attention under narration, voice joins natural. W4 Read
the package text (titles, description, captions, credits). W5 Judge the
one title/thumbnail pair as a viewer (three only for Test & Compare at >=3,000 expected impressions, RULES K24). W6 Hero moments land; the
end-card hook is clear. W7 Spot-check the topic and three numbers
against the claim ledger.

| Rule | Class | Where it lives |
|---|---|---|
| T1 | W7 | topic judgment is a human call |
| T2 | A | claim-ledger completeness in the packet record |
| T3 | C | origin labels are record fields, not prose |
| T4 | W7 | entity fidelity spot-check |
| M1 | A | comparison record fields + gate preflight |
| M2 | W7 | comparison content is judgment |
| M3 | A | episode-state ordering (comparison before text_lock) |
| X1 | A | review sheet presence/shape in the record |
| X2 | A | watch items resolved or waived before the lock seals |
| X3 | A (+W7) | claim mapping + verbatim checks; spot-check by ear/eye |
| X4 | C | duration plan binds to the script; no stretch/pad route exists |
| X5 | A | mechanical verbatim-substring check |
| V1 | A | episode-state machine check (main takes ≤2; repairs logged) |
| V2 | C | one flat style string in the voice plan; no per-section route |
| V3 | C | route fixed in the tooling (Charon + groq_whisper) |
| V4 | A | plan-before-synthesis journal binding |
| V5 | W3 | listen-through at joins (ASR diff is the automated half) |
| V6 | A | repairs require proof + repair log in the gate |
| V7 | A | alignment exclusions recorded by the ASR tooling |
| D1 | W6 | hero craft is judged, not measured |
| D2 | C | the motif IS the MapShot coin + ledger-style NumberCard |
| D3 | C | MapShot is the only flow treatment; no boxes template exists |
| D4 | A (+W2) | validator: pool verdict PASS + no-repeat; licence in manifest |
| D5 | C | credits render from record fields, in the safe zone, or not at all |
| D6 | C | layout enforces the hold; validator + manifest verify it |
| D7 | C (+A) | band geometry comes from OCR line boxes; plates by construction; OCR battery verifies |
| D8 | W1 | muted-viewing sense is judged on the samples watch |
| D9 | C | EndCard template, exactly one, last (validator) |
| D10 | C (+W3) | beat-plan bed + fixed mix recipe; margins measured per-moment |
| D11 | W1 (+C) | cold open judged on the watch; no static frames — every template animates |
| D12 | A (+W1) | the frozen gate suite at sample time (validator/manifest/probe/final gates/sheets) |
| F1 | A | episode-state ordering (full render requires scene_sample) |
| F2 | C | guarded render entry; host project renders local assets only |
| F3 | A | chunk hashes + decoded-frame-count equality (final gates) |
| F4 | C | deterministic renders; golden diffs guard template drift |
| F5 | C | this doc is the closed check list; additions need owner approval |
| F6 | W1 (+A) | moving-video review on the watch; machine QC automated |
| P1 | A | uploader privacy guard (private + publishAt, ≤1/day) |
| P2 | A | channels.list verification before upload |
| P3 | A | captions read-back verification |
| P4 | W5 (+A) | pairs judged by eye; file constraints checked mechanically |
| P5 | A | Gemini QC budget enforced in code; 429 = hard stop |
| P6 | A | versioned private releases; never replace |
| P7 | C | English language defaults built into the uploader |

## Timing independence (audit 2026-11-22, item T)

A note on what the timing checks do and do not prove. The frozen
route derives every shot's timing from the narration's ASR word
timings — an independent measurement of the delivered audio —
never from the graphics layer's own declarations. The word-sync
audit therefore compares two independent sources (ASR onsets vs
rendered reveals). The circularity to avoid: a check that reads
the shot list's declared timings and compares them against the
same declarations rendered — such a check can only prove the
renderer obeyed the data, not that the data matches the voice.
Where a future check can only see declared timings, it must say
so in its output rather than claim sync.

## Library v2.1 — the root-fix build (2026-11-23)

The post-E1 build that kills the defect classes E1 exposed at
their shared root (lesson L382's spec; the owner's F5 approval of
all six items, 2026-11-23; shora #3's pre-render funnel). Library
version 2.0 → 2.1 (`src/limits.json`). What changed, by layer:

**Stage A — deterministic data gates (fail-closed, pre-render).**
`tools/validate_shotlist.py` gains three audits.
(1) *Rendered-string audit*: every string the templates can print
is walked (the walk is the field allow-list; timing/geometry keys
are skipped) and scanned against a production-annotation
deny-list — locked-text notes, TODO/FIXME/TBD markers, lorem
ipsum, placeholders, HTML entities, internal shot ids, bracketed
production notes, raw `Category:` strings. This is the class of
E1's on-screen "· locked text" leak.
(2) *Asset-binding audit*: for the photo-bearing templates
(PhotoFull, PhotoCard, DocPage, MapShot, NumberCard,
KineticStatement, QuoteCard; charts exempt per the v1.4
atmosphere position), the shot's asset must be the asset the pool
audited for the shot's narration line — by cue id parsed from the
pool record's line, else by content-word overlap with the covered
cues' text — or the shot declares `props.asset_override` with the
reason. This is the E1 FDR class: the identity audit alone bound
the photo to a line; nothing checked the shotlist spent it there.
(3) *Focal / face geometry*: `props.focal` {x, y} ∈ [0, 1] is
range-checked in the validator and the layout engine; when the
pool record carries a `face` box, the cover-crop + camera
geometry must keep the face's centre in frame at both ends of
the move (analytic, at the 16:9 frame aspect). This is the E1
Fisher class.
`tools/check_render.py` section A gains the *plate-lead gate*: a
plate may not be visible more than `gates.plate_max_lead_s`
(0.3 s) before the text it backs lands (statement onsets read
from the manifest's word/group times, else the shotlist's
statement timings). The visible start is a data fact, so it is
gated on the manifest — the earliest stage that can express it.

**Template root fixes.** KineticStatement groups mode: the layout
engine derives the plate window from the first group's onset
(`win = {rs: groups[0].at, re: lastAt + 0.25, out}`); the episode
builders' hardcoded reveal window and the layout's `win.rs −
0.15` fall-through are gone, and `statement.reveal` is inert in
groups mode. The D6 hold is aligned across modes: groups mode
carries the words-mode discipline (no generic hold; the
static-first tail rule instead), so an exact-onset groups window
validates — the misalignment is what forced E1's B1_C5 residual.
The manifest now records `groupTimes` on statement elements.
fitGuard: templates.tsx never measures or caches a text
measurement before `document.fonts.ready` resolves (a
delayRender gate in FrozenShot; the module-level fitCache can no
longer be poisoned process-wide by a fallback-font width — the
defect that killed two E1 chunks on short strings like "6%").
PhotoBg takes `object-position` from `props.focal`, so a portrait
keeps its face in frame by data, not by crop luck. QuoteCard: a
bare quote renders over a banked backdrop — `assets/quote-
backdrops/` carries the owner's three lower-ray images;
`quoteBackdropFor(shot)` picks one deterministically by shot-id
seed; `tools/sync_library.py` copies the bank into host projects'
`public/img/` and records its hashes in SYNC.json.

**Stage B — rule-chosen probe timestamps.** check_render's pixel
probe no longer samples every element at its midpoint: plates
and texts probe at element start + `gates.probe_start_offset_s`
(0.35 s — an empty plate is empty exactly at its start), a
statement probes at its completion, a chart at its complete
state, band/path keep the midpoint (sections D/I own their
proofs). Section B tracks per-shot probe outcomes for section C.

**Recalibration (E1's adjudicated findings as the calibration
set).** Section C (black-screen): a dark midpoint no longer fails
a text-only shot when every element of the shot passed its
section B probe in the same run — the designed content provably
reached the screen (E1's two bare QuoteCards measured 21.5/11.1
and 21.7/12.2 at midpoint with the quote fully legible). Section
H (centre-content): chart-template shots are probed once, at the
chart's complete state, over the chart-plate region, against
chart floors (`gates.centre_content_chart_mean_max` 8.0 /
`_std_max` 6.0 — the emptiest legitimate E1 chart plate at
completion measures 19.6/12.0; an empty frame measures ~0/0).
The +0.5 s centre probe landed in the charts' designed
pre-reveal state and the fixed centre box in the empty plot area
under a drawn line — seven false findings on E1, all
frame-adjudicated as designed states. Non-chart shots keep the
v2.0 probes and thresholds.

**Stage C — labelled contact sheets.** `tools/contact_sheets.py
--cues` prints each shot's covered narration line under its
frames. The labelled sheet is the blocking pre-render review
artifact — the designed catch for the binding sub-shape no data
gate can express (a pool audit that itself bound the wrong
subject to a line reads correctly in every record and wrong only
against the spoken sentence printed beside the frame).

**Prep / render integrity.** Every segment declares `w`/`h` in
data.json: `tools/render_chunks.py` fails closed at load when a
segment lacks them and verifies every chunk's and each joined
segment's dimensions (ffprobe) alongside the frame counts;
`tools/package_render_inputs.py` carries w/h into plan.json,
fails on an undeclared segment, and refuses a package whose
`src/index.tsx` carries the silent `?? 960` / `?? 540` fallback.
(Episode-side, in the E1 runtime: prep_project.py writes w/h, the
host index.tsx throws on a missing size, and make_pool.py is
again the pool's single source — the three hand-added pool
entries are generator inputs and one never-spent candidate was
removed; the regenerated pool-src.json is content-identical to
the pool of record.)

**Remotion 4.0.534 → 4.0.546.** The vendored
`@remotion/layout-utils` is the 4.0.546 package; the pins in
TOOLCHAIN/RULES (delivery.md, production.md, audio-workflow.md)
name 4.0.546. Verified output-neutral: the golden harness first
reproduced the v2.0 registry 18/18 pixel-identical on the old
stack, the new library then moved only G-QuoteCard (42.870%, the
designed backdrop), and the bump itself moved nothing (18/18
pixel-identical before and after). G-QuoteCard is the only
regenerated golden.

**Proof.** Negative tests: tools/negative_tests.py (groups
derivation + tail, string audit, binding audit, focal range,
face geometry, backdrop), tools/gate_negative_tests.py
(plate-lead manifest, black-screen and chart synthetics),
tools/render_pipeline_negative_tests.py (missing w/h, silent
default, wrong-size render) — all pass; the kit suites pass
(112 + 12). On E1's own data: the binding audit catches the
proven defect shapes and also names six shipped shots whose
atmosphere backings diverge from their pool records' lines with
no recorded override (some editorially fine — under the new gate
they would need the override recorded, which is the audit's
purpose: divergences visible and recorded, never silent);
section A
fires the plate-lead gate on the shipped manifest's three
remaining leads (B1_C5's disclosed 0.87 s residual and the two
adjudicated sub-second overlaps) and is clean on a manifest
rebuilt by the new layout from the same shotlist. The pixel
proof on E1's bytes (recalibrated sections B/C/H, runs recorded
in runtime/tmp/rootfix-proof/): on the pre-fix file the seven
calibration shots produce no B/C/H findings (the eleven rejected
findings stay silent) while B7_C6 — probed against its
reconstructed pre-fix manifest — fires at both layers
(plate-lead in section A; section B statement-plate std 4.7 and
statement std 3.9 against the 5.0 floor, the adjudication's own
measured values); on the delivered file B7_C6 and both bare
QuoteCards are clean. Named gaps,
accepted with precedent in v2.0's F3 note: the binding audit
cannot catch a pool audit that itself bound a wrong-subject
photo to its line (Stage C is the catch), face geometry applies
only where the pool records a face box, and structured
depicts/date pool fields do not exist yet in episode pools.

## Early-detection layer (2026-11-23) — checks, not templates

Owner-approved build (DECISIONS, 2026-11-23) extending the
funnel one stage earlier. No template behavior changed; the
goldens are untouched. Four methods:

- **Manifest math checks** in `tools/check_render.py` section A:
  plate-vs-foreign-text overlap (a plate may cover only text it
  backs, ≥90% containment = its own), orphan plates fail instead
  of being skipped, and plates geometry cannot pair are paired
  by element id for the same 0.3 s plate-lead gate. Negative
  tests in `tools/gate_negative_tests.py` are built from the E7
  type-case geometry (court DocPage credit/caption; NumberCard
  plate/count frames 10 vs 190; corrected timings pass).
  Shipped-data proof: E1 manifest — exactly the three known
  residuals, identical to the unmodified checker; corrected E7
  manifest — CHECK PASS.
- **Unexpected-text scan** (`tools/unexpected_text_scan.py`):
  multi-pass tesseract OCR of probe stills for non-document
  shots (whole frame 2×, 3×2 tile grid, 4× top/bottom edge
  strips each read under PSM 11 and PSM 6; grayscale +
  autocontrast first — the series grade defeats raw OCR, and
  tesseract options must precede the input file). Flags words
  absent from the shot's declared texts and the pool asset's
  audit fields; a triage report, exit 0 with flags, exit 1
  when nothing was inspected. On the E7 pre-fix stills it
  flags the "HOUSEKEEPING." running head (conf 75, edge-strip
  PSM 6 pass; PSM 11 garbles the same line to HOUCSEAEEPIANG
  at conf 30) among true column-edge words of the backing
  page. Cost ~2–4 min/still on this VM.
  Negative tests: `tools/text_scan_negative_tests.py`.
- **Stills pack + muted-viewer probe**
  (`tools/build_stills_pack.py`): contact sheets of ALL shots'
  probe stills (a shot without a still fails the build) and
  questions.json — per NumberCard/MapShot/chart key frame, the
  sound-off question plus the expected reading extracted from
  the manifest. pack.json hash-chains sheets + questions.
  Tests: `tools/stills_pack_negative_tests.py`; on the real
  E7 data the builder fails closed naming the 53 shots that
  have no probe stills yet.
- **Stage record**: STAGE_RULES D14/F8 ([machine],
  owner-approved) + episode_state.py `stills_review` — see
  docs/DECISIONS.md, 2026-11-23. The stills cold prompt is a
  new fixed artifact in skills/cold-review/SKILL.md.

## Library v2.2 — the stability build (2026-11-24)

The شورا #4 build (docs/DECISIONS.md, 2026-11-24): the library
stops accepting untested data. Library version 2.1 → 2.2
(`src/limits.json`). E7 finished on the pinned v2.1 library;
v2.2 is the release E8 pins as qualification episode 1 of the
stable definition (three consecutive episodes with zero
template escapes, zero mid-episode library changes, ≥98%
first-pass chunk success). What changed, by layer:

**Contracts** (`src/contracts.json`, generated
`src/contracts.mjs`): every one of the 18 templates declares
its tested envelope — required shot fields, required props,
asset required/aspect range, and whether a recorded
`props.focal` is required. The validator rejects
out-of-envelope data in seconds, naming the template, the
field and the envelope. Text/count/font envelopes stay in
`limits.json` (one source, referenced, not duplicated).
Focal is required where the photo is the SUBJECT (PhotoFull,
PhotoCard, NumberCard, KineticStatement, QuoteCard with its
own asset, MapShot); chart assets are dimmed backdrops under
the chart panel and carry a per-template `focal_note` saying
so. DocPage highlights bind to the page's own text spans (or
declare `props.band_none`). Tests:
`tools/contracts_negative_tests.py`.

**Hardening (a)–(d)** (the DECISIONS 2026-11-24 list):
(a) the browser layer force-loads every fitted face before
measuring — `document.fonts.ready` never proved a face was
loaded, and E7_32's "153" was fit-measured against a fallback
serif; `fitGuard` now refuses to measure a ≤4-unique-char
string unless the face is proven loaded for that exact text.
(b) The render-inputs packager ships the banked QuoteCard
backdrops (`quote-bg-*.jpg`) — data.json never names them and
E7's QuoteCard chunk 404'd. (c) The pipeline negative test
accepts either fail-closed branch of the driver (freshness or
probe). (d) The stills pack reads both cue dialects (the E7
pack printed empty SAYS lines and "0.0s-0.0s" spans), takes
ShareDonut expectations from the shot's own props, and orders
probes chronologically with the held-final probe last.

**Geometry before pixels** (`tools/geometry_check.mjs`): the
layout record is asserted without rendering — every resolved
bbox inside the frame, single-line text fitting its measured
width, the cover crop CONTAINING the focal at both camera
ends, and a banded DocPage's band landing inside the safe
frame. The focal assertion closes an escape the validator
alone passes (a declared focal the camera pushes out of
frame). Tests: `tools/geometry_negative_tests.py`.

**The generated edge grid** (`tools/edge_grid.mjs`,
`tools/run_edge_grid.py`): 64 boundary cases generated FROM
the contracts and limits off the golden bases — text at
max_chars in widest glyphs and in realistic prose, counts at
min/max, the E7_32 "153" short-string case, count-ups whose
intermediate strings span every width, asset aspects at the
envelope edges with focals at the frame edge, DocPage aspect
and band edges. The release command runs validator + layout +
geometry per case (`--self-test` proves red→green) and, with
`--host`, renders one still per passing case (57 stills at
the v2.2 build, all non-blank; "153" verified in Playfair
900). Grid findings recorded in the generator: single-line
fields are WIDTH-bound — their widest-glyph cases carry
`expect: "reject-clean"` (a fail-closed layout rejection is
the correct behaviour; a silent overflow would be the defect)
beside realistic-prose cases at the same max_chars that pass.
Tests: `tools/edge_grid_negative_tests.py`.

**Still-preflight before the full render**
(`tools/still_preflight.py`): validator → layout → geometry
→ stills pack, bound into a hash-chained
`preflight-record.json` (shotlist/pool/cues/manifest/pack
hashes + each shot's key still and its last-frame probe).
`package_render_inputs.py` (with `--shotlist`) and
`render_chunks.py` full mode REFUSE data no matching record
binds; the packager ships the record as
`gates/preflight-record.json`. Motion-risky low-res clips
(شورا item 3's second half) are deliberately NOT built: the
brief's mechanism for this item is the record + refusal, and
the stills pack's per-shot probes remain the motion-risk
surface the cold review reads.

**Determinism spot-check at the join**
(`tools/determinism_check.py`): each preflight probe is
matched against the joined render by a NORMALISED
comparison (lib-2.17, programme item (g)): a temporal
search window around the probe's nominal key frame
(clamped to the shot's own frames) absorbs probe-frame
phase — a moving camera or a kinetic reveal sampled at a
neighbouring frame — and at the best-matching frame the
structure must agree (block-mean / thumbnail / edge caps
and a translation cap, all values in the deliverable
spec's `determinism` group). The stills resolve
relocatably (beside the record when the recorded path does
not exist on this machine) and each is verified against
the record's bound sha256 before use. A mismatch is an
infrastructure bug — font load, library sync, asset
drift — never a creative difference (the E7 SegD
fallback-font class). The retired single raw threshold
(>0.5% of pixels changed = fail) failed 49 of E14's 76
identical-content probes and is gone. For preflight
records created on/after 2026-12-06 the check BLOCKS the
join (render_chunks) and the stage record (episode-state
rule F9); earlier records keep the R4-C advisory
accounting. Tests: `tools/determinism_negative_tests.py`
(edit list + crossfade, phase, relocatability, missing
stills, planted number/crop/hash changes),
`tools/render_pipeline_negative_tests.py` (join accounting,
pre-era and governed).

## Library v2.3 — the E8 escape fix round (2026-11-24)

E8's first cold reviews (D13 video + D14 stills on the
samples, 2026-11-24) caught three template defects that every
pre-render layer had passed; the coordinator frame-verified
all three on the delivered stills. Each was the same class —
layout and the renderer keeping separate copies of one
rendering fact — in a different costume. Library version
2.2 → 2.3 (`src/limits.json`, `src/contracts.json`). E8 was
qualification episode 1 of the stable definition; the escape
revokes it — the count restarts from the next episode under
v2.3 (docs/DECISIONS.md, 2026-11-24). All three fixes landed
behind red-first repros in `tools/v23_negative_tests.py`
(7 expectations fail on v2.2, all pass on v2.3).

**L1 — letter-spaced fitted text clips (EndCard kicker).**
Layout priced the kicker's letterSpacing as 6·s into its box;
the renderer applied a hardcoded 6 px. At 1080 the two agree;
at the 960×540 sample scale the rendered "NEXT" ran wider
than its box and `overflow: hidden` cut the T to a tick
(E8_66). The E7_47 credit had the same bug and was fixed by
recording the spacing on the element — the kicker site was
missed then. Fix: layout records `letterSpacing: 6·s` on the
kicker element and the renderer reads it back, the credit
shape exactly. Audit of every other spaced fitted element
(credit 0.6·s recorded ✓; caption, MapShot label, NumberCard
label, QuoteCard attribution): each renderer's spacing
derives from the FITTED font size while layout priced the
NOMINAL size, so renderer ≤ layout — the safe direction; the
kicker was the only inverted site.

**L2 — NumberCard count formatting loses declared
precision.** The renderer formatted counts with
`Math.round` + `toLocaleString`, and layout's anchored-path
check carried a second copy of the same rounding: a card
declaring "$64.5M" HELD "$65M" (E8_09), and an anchored
decimal card could not be laid out at all (layout's own check
threw "last anchor formats to $65M"). Fix: ONE formatter in
`src/layout.mjs` (`countDecimals` / `formatCountValue` /
`formatDeclaredCount`), decimals derived from the declared
text, imported by the renderer for both the free-count and
anchored paths and used by layout's anchored check; layout
additionally fails closed when a free count's held string
would differ from `props.value.text`, or when a counting
text carries no number. The invariant — for every counting
card, the formatted final string equals the declared text —
is exercised by the golden props, the edge grid (new
`decimal-count` and `decimal-anchored` cases) and the v2.3
suite.

**L3 — LineChart point labels collide with markers.** The
v2.2 placement set a callout exactly 10·s above its point;
the travelling dot parks on the final point as an r=10 ring
(the renderer draws absolute px), so the final point's
clearance was exactly zero and "95" sat inside the ring
(E8_35). Fix: edge-aware placement in `buildLineChart` —
candidates above, below, then beside (outward), each valid
only fully inside the plot and clearing the point's disc
(ring r=10 on the last point, marker r=5.5 elsewhere) by
4 px; no valid candidate fails closed. Regular points keep
their v2.2 positions (needed gap 9.5 < the old 10); the last
point's callout gains the missing 4 px. New edge-grid case:
`extreme-ends` (first point the series max, last point the
series min). Grid: 64 → 67 cases, tier 1 67/67.

**Goldens.** Re-rendered under v2.3: 17/18 pixel-identical
— including G-EndCard (the recorded spacing equals the old
constant at the 1080 golden scale) and G-NumberCard (integer
text formats identically through the shared formatter).
G-LineChart regenerated: 0.082% of pixels changed (its three
callouts moved by the placement fix); registry hash updated,
`kit_commit` records the rendering commit. Suites: all nine
pre-existing negative suites PASS, the v2.3 suite PASS, edge
grid tier 1 67/67 + self-test PASS, pre-push set 123 tests
OK. STAGE_RULES.md and episode_state.py untouched.

## Library v2.4 — the post-E8 fix build (2026-11-24)

The consolidated audit fix list (audit rounds 4–7), decided by
شورا and landed whole (docs/DECISIONS.md, post-E8 build entry).
Library version 2.3 → 2.4 (`src/limits.json`,
`src/contracts.json`). The library-facing changes:

- **Per-element plates.** NumberCard and QuoteCard emit one
  plate per element (`:value-plate` / `:value-label-plate`,
  `:quote-plate` / `:attribution-plate`), each hugging its
  element and timed to that element's onset with a 0.15 s
  lead — a plate follows its content in time (the E8_09
  defect: one union plate waiting 3.77 s for its number).
- **One formatter + worst-case fit.** The number formatter
  lives once in `src/format.mjs`, imported by the renderer
  and by measurement; chart value↔valueText is bound in
  layout; a count's fit enumerates every drawn frame and
  fits the widest string against the element's PLATE box.
- **DocPage camera variety** (owner amendment 2026-11-24):
  `props.camera_move` ∈ push-in (default; its rules and its
  rendered path are unchanged) / pull-out / pan-h / pan-v /
  pan-zoom, each motivated by the highlight path, reusing
  land-and-hold; pans refuse travel under
  `docpage_pan_min_travel_frac` (0.12). The validator fails
  two adjacent DocPage shots declaring the same move.
- **Asset mix** is computed at preflight (`tools/asset_mix.py`)
  and gated at the scene stage (rule D15: text-page flat
  backing ≤ 40% of runtime, register waiver aside).

Goldens: all 18 re-rendered in the 06_FROZEN_PILOT host
(front-projects/e6-wildcat) — the venue that reproduces the
registry (the v2.3 library re-renders the v2.3 registry
pixel-identically there; the runtime remocn-golden-host copy
does NOT reproduce it and must not be used for regeneration).
Under v2.4 exactly one golden moves: G-NumberCard 0.816%
(the plate split). Four new goldens, one per camera move:
G-DocPage-pull-out, G-DocPage-pan-h, G-DocPage-pan-v,
G-DocPage-pan-zoom (22 registry files; goldens.json
kit_commit records the v2.4 bump commit).

## Library v2.5 — the E9 escape fix build (2026-11-24)

Two defects escaped v2.4 into Episode 9's scene build and
blocked its scene_sample seal; شورا (2026-11-24,
runtime/repo-review/shora-20261124-v25-fix.md) decided one
consolidated fix build, separate commits per defect. Library
version 2.4 → 2.5 (`src/limits.json`). E9 ships UNCOUNTED on
v2.5; the stability count restarts at E10 (see the v2.5
stability record). The library-facing changes:

- **Word-sync auditor pairing (BLOCK-1).** The auditor
  false-failed 94 pairings across E9's words-mode shots with
  zero true violations. One expansion is now shared by both
  sides: display digit tokens pair with their spoken forms
  ("1944", "$42.22"); glued multi-word ASR atoms are split on
  whitespace with the span divided evenly (the episode build's
  own split rule) before pairing; spelling variants pair ONLY
  through the episode's voice-stage adjudication record
  (`--adjudications`, hash-bound into the preflight record) —
  an unrecorded variant still fails. The CLI now accepts the
  list-shaped ASR files E7/E8/E9 actually carry (v2.4 crashed
  on them). Proof: E9's original shotlist audits PASS with the
  record (444 words, 0 violations) and fails with exactly the
  4 variant violations without it; back-tests on E1/E6/E7/E8
  records are unchanged (known-bad E6 -02 still caught,
  byte-identical). Negative suite:
  tools/word_sync_negative_tests.py (14).
- **Text measurement root fix (BLOCK-2).** Layout measured
  the normal EB Garamond face with the ITALIC cut's metrics
  and no slack; the browser's wider normal face wrapped each
  affected label's last word onto a clipped second line
  (E9_16 "the Fed's gold count", E9_46 "London gold"). The
  EXACT production font files (@fontsource 5.3.0 woff2 subsets
  the hosts import) are vendored under `assets/fonts/` and
  pinned by SHA-256 in `src/fonts.json`;
  tools/measure_fonts.py measures those files (hash-verified
  before measuring, subset conflicts refuse) — with the new
  metrics the two labels measure at exactly their browser
  widths (300.5 / 190.8 px). The 1.05 width_safety_factor is
  now a true margin over correct metrics. fitGuard checks
  every element against its OWN glyphs (the probe is the
  element's text), never caches a failed measurement, and its
  throw deadband is 0.5 px. Single-line TextEl renders
  white-space: nowrap — a one-line label can overflow
  visibly, never wrap-clip silently. Calibration honesty:
  fitText's deadband absorbs a ~1% overflow at label sizes
  (the v2.4 deficit was 1.1%), so fitGuard is the gross-error
  backstop; the small-overflow class is prevented by the
  correct metrics, made harmless by nowrap, and detected by
  section J below.
- **check_render section J — single-line text completeness.**
  For every sampled single-line text element (statements
  excluded), a frame inside the element's final hold is
  cropped to its box and the rendered ink span is compared
  with the width the text's ink should occupy — the measured
  width minus the end glyphs' side bearings from the same
  vendored fonts (measure_fonts now also bakes glyph ink
  bounds; a wide-bearing string like Playfair "11" is judged
  by its ink, not its advance). FAIL below
  gates.text_completeness_min_span_frac (0.88), check id
  J:<shot>:text_completeness. On E9's original v2.4 renders
  it fails on exactly E9_16 and E9_46 and nothing else.
  Suites: tools/text_fit_negative_tests.py (5),
  tools/text_completeness_negative_tests.py (3).

Goldens: all 22 re-rendered in the 06_FROZEN_PILOT host
(front-projects/e6-wildcat) — the venue first re-proved:
the v2.4 library reproduces the v2.4 registry BYTE-identical
(22/22) there. Under v2.5, twenty goldens move, every one a
designed change (garamond400 text re-measured with the true
font; boxes and plates follow): G-AreaCompare 1.100%,
G-MoneyFlow 0.856%, G-WaterfallChart 0.565%, G-NumberCard
0.155%, G-TimeBreakdown 0.138%, G-ShareDonut 0.087%,
G-SlopeChart 0.069%, G-UnitGrid 0.025%, G-DocPage 0.015%,
G-DocPage-pan-zoom 0.015%, G-DocPage-pan-v 0.014%,
G-KineticStatement 0.014%, G-PhotoFull 0.015%,
G-DocPage-pan-h 0.012%, G-BarChart 0.004%, G-LineChart
0.004%, G-TimelineChart 0.004%, G-MapShot 0.003%,
G-PhotoCard 0.003%, and G-DocPage-pull-out byte-moved at
0.000% of pixels (max delta 3 — caption AA edges). The two
controls are BYTE-IDENTICAL: G-EndCard and G-QuoteCard,
whose faces (Playfair, EB Garamond italic/700) were already
measured from their true files — the signature that the
change touches only what the defect touched.

## Library v2.6 — the red-team fix build (2026-11-24)

Six findings from the external red-team program (read-only
agents attacking the gates with synthetic edge-case data;
program record runtime/red-team/PROGRAM.md), every one
independently confirmed against v2.5 by code trace before the
build (verification log
runtime/red-team/verify-20261124/verification-log.md). One
commit per finding; every red-team fixture is now a regression
test in the repo suites. Library version 2.5 → 2.6
(`src/limits.json`). NO template, src, asset or golden change:
the diff is tools/ and scripts/ only, so all 22 goldens stand.
E9 ships UNCOUNTED on v2.6; the stability count restarts at
E10 (see the v2.6 stability record).

- **A1 — word_sync_audit number spelling.** `num_words()`
  returned the raw digit string for n ≥ 10000, so a correctly
  timed "$12,500" display false-failed and desynced the
  pairing cursor. Numbers now spell by uniform scale recursion
  (thousand/million/billion) in every display form the frozen
  format produces. The "$12,500" fixture passes; a wrong
  number ("$13,500") still fails.
- **A2 — apostrophe is token identity.** `norm()` deleted
  apostrophes, so "We'll" ≡ "Well" and "it's" ≡ "its" paired.
  Apostrophes (curly folded to straight) are now significant;
  the adjudicated-variant path is unchanged. Both collision
  directions fail in the suite.
- **A3 — window_gates text_hold binds by identity.** Elements
  matched windows by text string (first match), so a
  duplicate-text prop bound to a LONGER window and passed.
  Binding is now by identity (the layout's textWindow call
  sites record which element each window belongs to); when
  identity cannot be established the STRICTEST (shortest-hold)
  matching window judges — never the first. The two-"Panic"
  fixture fails; a legit duplicate with both holds sufficient
  passes.
- **A4 — check_render plate-lead checks the union.**
  `lead_checked` skipped a plate's id-paired kids once any kid
  was geometrically contained, so a late element outside the
  bbox passed check_render while window_gates failed the same
  files. The lead gate now checks every kid in contained ∪
  id-paired, with window_gates' pairing rule; the two tools
  cannot disagree. The 6.5 s fixture fails in both tools;
  E8_09's sealed manifest still fails on E8_09 alone; E9's
  manifest passes.
- **B1 — caption reading-speed floor.** `validate_srt()`
  checked words and overlap only; a whole episode in one
  100 ms cue passed. Each cue must now satisfy duration ≥
  max(1.2 s, words ÷ CAPTION_MAX_WORDS_PER_SECOND), with the
  repo's 333 ms tolerance convention (shortfall inside it is a
  note, not a failure). CALIBRATION, recorded honestly: the
  floor's rate is 6.0 words/s, NOT D6's 2.5 — D6 governs
  on-screen text the viewer reads while it holds; captions are
  paced by the narration itself (~2.7 wps), and the delivered
  corpus (303 cues, E7+E8+E9) runs median 2.73 wps, max 5.36.
  A 2.5 floor would fail 58/85 E8 cues and 69/108 E9 cues —
  the brief's own "real episode passes" regression. 6.0 is
  ≈2.2× the fastest delivered cue: it catches pathological
  packing (the one-cue fixture) and nothing real. All three
  delivered SRTs pass the fixed gate.
- **B2 — adjudication pre-registration is git-PROVEN.** A
  register fabricated after a FAIL (free-text recorded_on,
  the FAIL's own hash) turned the run ADJUDICATED —
  pass-equivalent at the full-render join. An entry now
  applies only when git history proves it: the register is
  tracked and clean as run; the entry's introducing commit
  agrees with recorded_on under the seal convention; and that
  commit does not postdate the artifact (manifest: the commit
  introducing its current content, the entry may share it;
  segment: the hash's first citation in the packet's records
  outside the register). The red team's fabrication sequence
  fails closed uncommitted AND committed. E9 verdict:
  ADJ-E9-D11 and ADJ-E9-D40 VALIDATE (register + scene record
  committed together, 2026-11-24). Known residual: a
  fabricator who re-commits the artifact itself together with
  a fabricated register in one commit is indistinguishable
  from the legitimate ride-along — and breaks the
  episode-state hash chain independently (see DECISIONS).

### v2.6 scope additions — harvests 2–4 (same build, 2026-11-24)

Three further red-team reports landed while the build was
open; all findings were confirmed by execution before fixing
(verification logs runtime/red-team/verify2/3/4-20261124/)
and landed as separate commits on the same branch. No
template or golden change in any of them (the F1 metrics
re-bake ADDS glyphs only — every existing value identical).

- **F1/F4 — section J fails closed on unmeasurable glyphs.**
  §J silently skipped any element whose first/last glyph was
  missing from the face's ink table (™ • † ‡ ′ ″ ‰ − were
  absent from all five faces), so a clipped line ending in ™
  passed uncounted. The tables now bake the punctuation the
  production fonts carry (14 additions per Garamond face, 12
  per Playfair), and an element is judged only when EVERY
  glyph of its text has metrics in its face; anything else
  is an UNJUDGEABLE failure line. Glyphs the fonts genuinely
  lack (‡ ‰) and Greek in the Playfair faces (zero Greek
  metrics; Garamond carries them) fail closed by design —
  the same rule layout's measureText already enforced.
- **F2 — asset_mix verifies identity.** `_resolve` trusted
  asset_id over the shot's actual file: a text-page file
  wearing a photograph's id classified OBJECTS_PLACES and
  text_flat_pct fell 50.0 → 0.0 (D15 defeated by
  relabelling). A pool-entry/shot file mismatch is now a
  hard data failure naming the shot. E9's packet still
  computes 39.233% (46/46 agree); E8's sealed mix unchanged.
- **F3 — golden_diff local gate.** The verdict was
  whole-frame % only; a removed 600×9 highlight bar (0.260%)
  passed. Candidate local signals were measured against the
  real v2.4→v2.5 re-registration pairs first: tile %,
  window density and blur footprint all rank the DESIGNED
  pairs worse than the bar and cannot separate them. The
  separating signal is structural — the largest CONNECTED
  COMPONENT of changed pixels and its solidity: the bar is
  one solid 5,400 px component (solidity 1.00); designed
  shifts form hollow edge components (worst 3,833 px at
  0.62, none above 0.85). The gate fails at ≥ 4,500 px AND
  ≥ 0.90 solidity; zero of the 22 real pairs trip it.
- **C4 — waiver scoping never depends on the environment.**
  `_waiver_errors` skipped ALL record/stage scoping whenever
  EPISODE_STATE_EXCEPTIONS_REGISTER was set (even to the
  real register) or no record path was passed: W1 validated
  for e9 at any stage. Scoping now depends only on the row,
  the record path and the stage; the override selects which
  register file is read, never whether scoping runs; a
  claim checked without a record path fails closed. The
  fixture registers name their fixture records by their
  true relative paths (the fix is on the fixture side, as
  it should be). The companion C3 item (silent
  _git_seal_errors skips) was NOT changed: its contract
  returns blocking errors only and the skips are documented
  design for exported/uncommitted packets; see DECISIONS.
- **G1/G2 — the validator sees what the builder sees.**
  The validator PASSed empty/missing required text on six
  shapes the builder then rejected; check_window now
  carries textWindow's presence rule under the same labels,
  the attribution is checked, and the EndCard + PhotoCard
  sublines are bound to their hold checks (an EndCard
  subline needing 4.40 s on a 2.80 s hold passed before).
  In layout, QuoteCard's length read no longer precedes
  textWindow, so a missing quote text is the NAMED
  violation, not a JS TypeError.
- **G3/G4 — formatter binding + counter sanity in the
  validator.** src/format.mjs's value↔valueText binding is
  ported to Python and applied by structural walk (a chart
  declaring 2.7 and drawing "$2.8M" passed before); a
  counting value whose text carries no number is rejected
  with the builder's message. Validator output on E8's and
  E9's full shotlists is byte-identical to v2.5's.
- **G5 — one word definition.** window_gates counted
  whitespace tokens (a standalone "—" was a "word"); it now
  uses the documented token-with-a-letter-or-digit rule,
  identical to the validator and layout. E9_50's recorded
  text_hold violation was this bug's artifact; the
  corrected gate passes E9's packet outright.
- **G6 — no raw tracebacks.** The validator names missing
  timing fields in a structural pre-check, guards its text
  reads by type, and wraps the run so any unexpected
  data-shape error is one structured "malformed input"
  violation, exit 1.
- **G7 — the E8_47 retro-break, root-caused and kept
  closed.** The sealed E8 shotlist fails the v2.5+ builder
  at E8_47's chart caption. Archaeology: the
  credit-avoidance caption zone and the fit check are
  byte-identical at the v2.2 bump (E8's build era); the
  ONLY change is the v2.5 metrics correction — E8_47's
  62-char credit re-measures +31.64 px wider, shrinking the
  caption zone 276.38 → 213.1 (the error's maxWidth to the
  pixel), and the caption at its 24 px floor measures
  217.17. The sealed caption width (249.17) is reproduced
  exactly by the v2.2-era metrics. The zone is correct, the
  check is right, fail-closed stays, NO legacy tolerance
  was added; sealed E8 stands as published. The fuzz suite
  pins the builder's verdict so it cannot loosen silently.

## Library v2.7 — the fidelity + trust build (2026-11-25)

Built from the v2.7 brief (Groups A–H) on base 53d1fa5:
the E1/E7/E9 word-order class killed at the root, the
harvest-5 (24) and harvest-6 (11+2) findings closed, the
owner-caught band-fit class gated, two chart items, the
Gemini QC slicing + normalization upgrade, and the شورا
trust model. Library version 2.6 → 2.7 (`src/limits.json`).
Goldens: NO existing golden moved — G-LineChart and
G-SlopeChart re-rendered in the pilot host under v2.7 are
pixel-identical to the registry; one NEW golden registered
(G-DualLineChart). E9 ships UNCOUNTED on v2.6/v2.7; the
stability count starts at E10 under v2.7 (see the v2.7
stability record).

- **Group A — text fidelity.** Statement words are now
  assembled from the LOCKED narration (narration_assembly.py);
  ASR supplies timings only, and a scrambled ASR stream is
  unrepresentable (assembly raises). A2 stamp sanity ships
  in reduced, evidence-bound scope: the brief's geometry
  rules proved unimplementable on real Groq output (ends
  are padded/inverted routinely; the defect pair is
  geometrically identical to a noise pair) — the check
  fails end<start and start regressions > 0.10 s, and the
  subtle class is carried by A1 + A3. A3: a fail-closed
  fidelity gate in the validator aligns every statement
  and quote against the locked cue texts in the shot's
  span (case-sensitive for quoted/title matter; designed
  re-punctuation is adjudicated data, never a silent
  exception). A4: proof_narration.py at text_lock (US
  spelling map + dictionary unknowns + doubled words);
  on E9's locked text it flags exactly the one recorded
  instance. A5: timing-correction records are verified
  against the raw atoms before applying.
- **Groups B/C — harvests 5+6.** All 24 + 11 items plus
  the 2 family extensions: the shared D6 word definition
  across validator/window_gates/layout; groups-mode
  word-sync coverage; full-consumption and overlap-window
  pairing; canonical numeric variants; credits D6-checked
  (RT-06); the publication SRT checked against the spoken
  span of its own words (C-F3) with the 6.0 wps floor made
  tolerance-proof (C-F6); BOM, overlap-boundary and
  chapter-time fixes. Every fixture is a regression test;
  tools/v27_negative_tests.py pins the corpus verdicts.
- **Group D — charts + band fit.** D1: SlopeChart endpoint
  labels stagger on collision (lines keep true endpoints;
  no-collision output byte-identical). D2: DualLineChart,
  the dual-series template (golden registered; end names
  placed around callouts, never blocking them). D4
  (owner-caught): the band-fit gate — a banded shot's band
  must fit the asset's measured text block (pool-recorded
  `text_block`, tools/measure_text_block.py) within a
  0.02 margin on every side, and stills preflight emits
  band-edge crops for visual verification. On E9's sealed
  data it fails exactly E9_11 (four sides) — the defect
  the scene-stage adjudication had waved through.
- **Group E — .gitattributes** scoped to real text formats
  under docs/ledger; binary assets hash-identical (proven:
  every jpg/zst under docs/ledger hashes to its HEAD blob).
- **Group F — DECISION: ADOPT** the cue-less final EndCard
  exemption (see DECISIONS.md, 2026-11-25). Without it a
  silent EndCard is unrepresentable; mutations (cue-less
  mid-timeline shot, cue-less EndCard not last) still fail.
- **Group G — Gemini QC.** File slicing (start/end offsets)
  for changed-window re-reviews, one request per window
  against the budget; transcript-diff normalization new_2
  (contractions, guarded No., typed-number readings
  resolved jointly, negation/number tripwires) — the E7
  false-finding shapes now diff clean, the must-catch
  shapes still fire.
- **Group H — the trust model** (شورا decision,
  DECISIONS.md 2026-11-25): frozen required-gate manifest
  in episode_state; preflight receipts binding executed
  code + config + git state (still_preflight 2.7); seal-time
  re-derivation of the window gates for receipt-bearing
  records; input binding by hash and self-hash verification
  for all governed records (C-RT04 — the harvest-6 forged
  records now fail; E9's sealed record still validates);
  loud overrides that can excuse BLOCKED evidence gaps but
  never flip a FAIL; a human-readable seal diff on governed
  scene_sample entries. Suite: scripts/test_trust_model.py
  (12 cases incl. the production-path tamper case).

## Library v2.8 — the harvest-7 fix round (2026-11-25)

Post-audit fix round on v2.7 (base b6a5d54, branch
task/v27-fix1): the four coordinator-verified harvest-7
findings — the owner's-pack audit §1 and the ML.ai audit
N1–N4 (verify logs in runtime/red-team/harvest7-owner-audit/
and runtime/red-team/harvest7-mlai/). No limit changed, no
template changed, goldens unmoved (byte-compared). Library
version 2.7 → 2.8 (`src/limits.json`). E9 still ships
UNCOUNTED; the stability count starts at E10, now under
v2.8 (see the v2.8 stability record). Each fix landed
fixture-first; lessons L409–L412.

- **§1 — the validator must not swallow its own findings.**
  band/focus/crop (shot props) and text_block/face (pool
  entries) were indexed directly at their bounds checks, so
  one missing or non-numeric key raised into main()'s
  catch-all, which printed ONE generic violation and
  discarded everything already collected. Geometry is now
  shape-checked at the point of use
  (`_geometry_shape_problem`): a bad shape is a NAMED
  malformed-geometry violation for that shot and the run
  continues; the catch-all shares the run's accumulator and
  ADDS its note — accumulated violations are always
  reported. Fixture: tools/harvest7_negative_tests.py over
  the coordinator's repro (redteam_fixtures/harvest7/
  repro1) — 12 cases failed pre-fix, all pass post-fix;
  the single-shot output is unchanged (exactly 5
  violations).
- **N1 residual — era discrimination for the binding
  level.** The pre-receipt (binding-level) path in
  episode_state._d6_trust_errors is deliberate for
  genuinely legacy records, but it was keyed on the
  ABSENCE of a receipt — so a current record with its
  receipt stripped and its self-hash re-sealed downgraded
  silently. Acceptance now discriminates on the record's
  own writer version stamp (`_is_receipt_era`: >= 2.7 is
  the receipt era; the receipt-era writer always emits a
  receipt): a receipt-era record without a receipt is
  BLOCKED (still excusable by a loud override, H6), never
  downgraded. Legacy records (E1–E9, writer < 2.7) keep
  the binding-level path. Decision recorded in
  DECISIONS.md (2026-11-25, v2.7 fix round 1). The writer
  stamp versions the record FORMAT and stays "2.7" in
  v2.8 — the format did not change. Fixture:
  test_trust_model case 9 (strip-receipt).
- **N2 — packet lookup by hash is layout-free.**
  _find_packet_file_by_hash globbed flat *.json only;
  bound inputs in a packet subdirectory (or under a
  non-.json name) were reported missing. The search now
  recurses the packet tree over any extension; trust
  stays hash-only — a same-named wrong-bytes file is
  still rejected. Fixture: test_trust_model case 10.
- **N3 + N4 — Gemini QC parse-time bounds.**
  parse_windows accepted '0-1e12' (a trillion-second
  window), '0-0.0000001' and an infinite end. It now
  rejects non-finite bounds, spans under 2 s, and ends
  beyond an 86400 s ceiling. Neither call site
  (build_plan, run_qc) knows the media duration — the
  tool never probes the file — so the ceiling is a
  parse-time stand-in, marked with a C44 shortcut
  comment naming the upgrade trigger (a duration
  probe). _shift_timestamp treats a bare number as
  seconds and shifts it ('59' + 30 -> '1:29'); mm:ss
  behaviour unchanged. Fixtures: test_gemini_qc
  WindowTests (the ML.ai probe strings verbatim).
- **Canonical copies, stated once:** the core logic for
  episode_state and gemini_qc lives in
  TOOLCHAIN/SYSTEM/scripts/python/; scripts/episode_state.py
  is the CLI wrapper importing it and scripts/gemini_qc.py
  is a shim importing its main. All four fixes landed in
  the canonical copies; there is no second implementation
  to keep in sync.
- **Back-tests (tool → records).** validate_shotlist
  (fixed) → E9 final sealed data (frozen shotlist
  d997c73b, pool 1f39bdf4, cues b164741e, the build's
  fidelity-adjudications record): output BYTE-IDENTICAL
  to the v2.7 validator on the same inputs — the plain
  run reports the two D4 no-text_block notes (E9_11,
  E9_40) the post-D4 validator reports; with measured
  text blocks injected into a pool copy, E9_11 fails
  band fit on all four sides at 0.057/0.056/0.047/0.110
  (the build's D4 numbers) under both versions.
  episode_state D6 → E9's sealed scene_sample entry:
  clean ([]) under base and fixed code — the legacy
  binding-level path intact for E9's real pre-receipt
  record. Full battery: all 23 tools negative suites
  PASS (incl. the new harvest7 suite), consolidated
  v27_negative_tests 55/55, episode_state 138 OK,
  publication 44 OK, gemini_qc 24 OK, trust model 18/18.

## Library v2.9 — fix round 2: the harvest-7 audits #2–#5 consolidated scope (2026-11-25)

Second post-audit fix round on v2.8 (base e8d1e99, branch
task/v29-fix2): all 22 items of the consolidated scope
(runtime/red-team/fix-round-2-scope.md) — every confirmed
finding from harvest-7 audits #2, #3, #4 and #5, each
independently reproduced by the coordinator before the
round opened. No limit VALUE changed (only the version
string), no template changed; all 23 golden layouts
byte-identical pre/post (the DualLineChart stagger fix
included). E9 still ships UNCOUNTED; the v2.8 stability
count closed at zero and the count starts at E10 under
v2.9 (see the v2.9 stability record). Each fix landed
fixture-first; lessons L413–L418.

- **Band fit judges one coordinate space (B-F3, Critical).**
  With props.crop set, layout reads band coordinates in
  the crop view's coordinates (its own iteration -04
  note); the validator compared them against the
  full-image text_block directly, so the CORRECT band
  failed and a wrong band passed and rendered as a strip
  over the text. check_band_fit now converts the band to
  full-image space via props.crop. The auditors' f3a
  (correct crop-space band) passes and f3b (full-image
  band on a cropped page) fails. Margins are capped at
  half a line pitch when the block records one (B-F1: a
  0.02-of-page margin is 40 px — wider than a line), the
  block must cover real ink in the bound asset and its
  recorded source hash must match it (B-F2), and
  docAspect is type-checked and compared to the real
  page (B-F5). measure_text_block: despeckle, scan-frame
  removal, widow-line re-inclusion, line pitch + source
  provenance in the output, region-edge ink reported
  (B-F4/B-F6, audit-3 #10). One repo fixture
  (fixbuild_adjacency) had itself encoded the old
  full-image convention next to a crop that did not
  contain its text block; it is corrected to the layout's
  convention.
- **Fidelity compares values and positions (audit-2 F1,
  audit-3 #5/#6, audit-5 A-F1/A-F4/A-F5).** Number
  variants are whole readings (1300 ≡ "one thousand
  three hundred", never fragments); a passage must align
  at the position its own cues imply; a quote may not
  drop its sentence's negation; a cue without "text"
  fails closed; --narration binds every cue's text to
  the sealed narration in order; divergence messages
  quote the shot's OWN cue (F10). Word-sync: the
  split-form carry is flushed at stream end (terminal
  prefixes no longer pass), timing corrections validate
  against the raw atoms with duplicates refused, and a
  liveness guard fails the checker itself when a mode
  was seen but not audited.
- **The seal reads what the record claims (audit-3
  #2/#3/#4, audit-4 F2/F7/F8).** Every required window
  gate's PASS is enforced (band_draw joins the manifest);
  receipt-era layers verdicts and exit_status are read;
  BLOCKED items carry reason keys and a loud override
  excuses ONLY the keys its row names in "excuses" (a
  row without excuses excuses nothing); re-derivation
  runs despite BLOCKED, and agreement compares violation
  kinds and the text_hold margin, not just shot ids.
  D15 re-derives the asset mix from the bound shotlist
  + pool (audit-2 F2/F3); asset_mix.py and
  narration_assembly.py join the receipt tools. The
  exceptions-register env override requires a test
  sentinel, and the seal diff records the register's
  path + hash, the asset_override shots, and claims
  re-derivation only when it can actually have run
  (audit-5 C-F5/C-F6/C-F7: git-seal path resolved
  absolute, date-only seals cross-checked, triage
  containment, duplicate JSON keys refused).
- **QC and proofing stop failing both ways (audit-4
  F3/F4/F5/F6, audit-5 G1–G3).** gemini_qc: money and
  decimal tokens parse whole, scale words fold on both
  sides, can't/won't/shan't expand correctly, currency
  and ambiguous-reading tripwires added, malformed
  findings are INCOMPLETE (never a silent PASS), unknown
  severities are refused, windowed runs report PARTIAL.
  proof_narration runs on a vendored dictionary (fails
  closed without one), honours "had had"/"that that",
  knows the double-l British forms, and is WIRED into
  the text_lock gate for entries from 2026-11-26
  (audit-3 #12 — sealed entries are not retro-failed).
- **Production wiring (audit-4, item 20).** A1's
  narration-bound assembly is a still_preflight layer:
  every statement's words/groups are diffed against a
  fresh assembly in narration order (groups-mode
  assembly added to narration_assembly), and the
  band-fit layer content-checks its edge strips instead
  of PASSing merely-saved files (F9).
- **Pinning (audit-5 D-2/D-4/D-5, item 18).** The
  harvest-5 verdict table runs at production tolerances
  (0.05/0.20); the previously orphan fixture directories
  (harvest-5 F1–F3/F17–F22/F27, harvest-6 f1/f4/f5/f7,
  rt/b*, the SRT boundary files) are loaded by
  tools/fix2_pinning_negative_tests.py at violation-kind
  level, with six of the auditors' 48 mutations as
  spot-checks that must lose their pinned verdicts. The
  asset-binding threshold is absolute 2 shared content
  words for episode data (the min() relaxation survives
  only for pools marked synthetic); validate_srt names
  an extra-words SRT instead of dying with IndexError.
- **DualLineChart stagger (audit-3 #11).** The
  name-vs-name stagger is a joint candidate search over
  both names with the callouts and the sibling as
  obstacles — a name can no longer land on the other
  series' final callout (the 53.88 px overlap case), and
  unplaceable names fail closed like every other name.
- **Back-tests.** Validator on sealed E9 data: band-fit
  lines byte-identical to v2.7/v2.8 on identical
  injections (E9_11 fails at 0.057/0.056/0.047/0.110);
  E9 D6 + D15 legacy paths clean ([]). Validator on
  sealed E8 data (canonical command in the v2.9
  baseline): 160 violations — the v2.7 baseline's "9"
  does not reproduce; v2.8 gives 158 and the delta is
  exactly the two designed v2.9 catches (E8_49 binding
  under the absolute threshold, E8_39 quote negation).
  Full battery at the bump: all tools negative suites
  PASS (incl. the five new fix2 suites), consolidated
  55/55, episode_state 142 OK, publication 44 OK,
  gemini_qc 35 OK, trust model 27/27.

## Library v2.10 — fix round 3: harvest-8, the face-overlap root fix, and the lab findings (2026-11-25)

Third consolidated fix round on v2.9 (base 5a3457d, branch
task/v210-fix3): the four coordinator-verified harvest-8
findings (ML.ai's audit of v2.9), the owner-ordered
face-overlap root fix, the E6 cross-fade class question,
and the lab episode's twelve findings (friction
#245–#256). No limit VALUE changed (only the version
string); the golden manifests built from
goldens/golden-props.json are BYTE-IDENTICAL between the
v2.9 and v2.10 layout engines. The stability transition:
v2.9's count closed at zero counted episodes; the count
starts at E10 under v2.10 (see the v2.10 stability
record). Each fix landed fixture-first.

- **Word-sync (A1, D5, D6, D7).** The terminal-carry
  remainder check no longer depends on the ASR atom's
  padded end sitting near the shot end — the flush keys on
  the atom's START (ML.ai's repro: 'bank' vs atom
  'bankers' ending 6.2 s in a 6 s shot was silent; ending
  5.9 it fired). expand_atom gains the spelled-decade
  family ('1970s' -> 'seventies'; 1900s/2000s special) and
  the British conjunction variant ('seven hundred and
  two' — the canonical expansion omitted 'and', so the
  spoken form could never pair). The full-consumption
  boundary exemption is measured from the earlier of the
  shot's cue end and its frame-quantized end (LAB_007's
  0.003 s miss; the E9 back-test added the cap: a cue
  shared across a split — E9_49/E9_50 share E9_104 — ends
  after the first shot, and the uncapped reference
  flagged the successor's quote as omitted speech; the
  differential on sealed E9 data is now identical to
  v2.9, 7 = 7).
- **Gemini QC diff (A2, A3).** Digit decimals normalize
  against their spoken form ('3.5' == '3 point 5' — the
  digit-headed number run now consumes a following
  'point' + fraction digits, mirroring the word-headed
  branch), and the 's-contraction family expands (it's ->
  it is, that's, there's, here's, what's, who's, he's,
  she's, let's). Possessives do NOT expand ('Nixon's' vs
  'Nixon is' still flags). test_gemini_qc 35 -> 42.
- **Validator provenance is loud (A4).** A band-fit check
  that cannot run — no --assets-dir, no pool, a block
  with no source_sha256, an unreadable asset — records an
  INCOMPLETE, printed as its own section ('this run is
  not a PASS') with a non-zero exit, never a silent skip
  and never a violation (the E8 canonical count is
  unaffected: 160, identical to v2.9). Two frozen
  fixtures that encoded the old skip were corrected to
  carry real provenance (the L418 pattern).
- **Face overlap (B, owner-ordered).** New preflight
  layer: YuNet (vendored, offline) over the placed key
  stills; a subject face >= 15% covered by the union of a
  shot's plates fails the preflight. E9_32's frame fails
  at 27.8%; depictions on objects take the recorded
  adjudication path; the detector being unavailable fails
  closed. Design + seal wiring (era-keyed at record stamp
  >= 2.10): docs/DECISIONS.md, 2026-11-25 fix round 3.
- **E6 cross-fade class (C): proven impossible.** Successive
  statement groups accumulate into disjoint plate slots
  with a common end frame; the exact shapes (the lab's
  S17/S2 verbatim + a split statement) are pinned by
  tools/fix3_crossfade_negative_tests.py. No code change.
- **Quotes at text lock (D1).** STAGE_RULES X7 +
  the quotes_plan evidence binding + _quote_plan_errors:
  a planned QuoteCard that is not a contiguous passage
  of the narration (or drops its sentence's negation)
  fails at text lock, not at scene stage.
- **Charts (D2, D4).** DualLineChart: unplaceable series
  names DEFER to the joint stagger instead of throwing
  in-loop (the same-value-at-the-minimum chart — the
  lab's exact failing configuration — now builds at both
  resolutions, both declaration orders); point markers
  are placement obstacles everywhere, with a final
  clearance assertion (the lab's S14 shipped a callout
  over a marker). Differential sweep (600 random
  configs): v2.9 built 528 with 131 clearance violations;
  v2.10 builds 595 with ZERO, gains 71, and loses exactly
  4 — each proven to ship a marker overlap under v2.9.
- **Layout at both resolutions (D3).** still_preflight
  also builds the manifest at 960x540 and binds
  manifest_540p_sha256; the record format stamps '2.10'.
- **Measurer (D8, D9).** measure_text_block (TOOL_ID
  2.10): a same-column continuation across a narrow empty
  channel rejoins the block (the SEC footnote's x1
  0.5799 -> 0.7945, pixel-proven 0.7941; the p.118 item
  0.6697 -> 0.7648 exactly), recorded as
  extent_corrected; a block sliced by the caller's
  --region is marked partial (own-edge test) and the
  validator refuses partial blocks, by flag or by
  re-derivation from pre-2.10 records.
- **Pipeline (D10, D11, D12).** episode_state CLI gains
  --tts-journal (the voice seal's documented path);
  samples packages carry gates/samples-record.json and
  the Actions join accepts either record kind; the two
  first-party ledger CSV writers are LF-only, with a
  guard suite and a RUNBOOK convention for packet
  authors.
- **Back-tests.** E8 canonical validator: 160 violations,
  identical to v2.9, no incompletes. E9: band-fit lines on
  injected measured blocks byte-identical to the v2.9
  record (E9_11 0.057/0.056/0.047/0.110; E9_40
  0.026/0.104); D6/D15 on E9's sealed entry return [];
  the word-sync differential on sealed E9 data is
  identical (7 = 7). End-to-end: the 2.10 preflight
  completes on the lab's real inputs, all nine layers
  PASS. Full battery at the bump: all 35 tools negative
  suites PASS (28 pre-existing + 7 new fix3 suites),
  consolidated v27 55/55, all 14 scripts suites OK
  (episode_state 153, gemini_qc 42, trust model 31/31),
  test_rules_docs 12 OK.

## Library v2.11 — the prevention-by-design build (2026-11-28) — FROZEN 2026-11-29

v2.11 is the build the frozen library now stands on. Its method, set
before the build started: prevention by design — intent-only data,
derivations carrying their inputs' failure modes, gates asserting
universal invariants independently of the builder, planted-defect
fixtures required before any green counts, and fixes by class, not by
item. The build ran as Batches 1–17 over the v2.10 base: the word-order
fidelity line hardened (locked-narration subsequence binding, ASR stamp
sanity, fail-closed fidelity at shotlist build), the trust model
completed (keyed HMAC seal — Batch 17 Q1; whole-frame flash
qualification — Q2; aggregate word-sync verdict — Q3; constructed
render environment — Q4), the face gate's seed-anchored measurement
ratified (Batch 16), and the two-act upload contract (Batch 10).

- **Merge and freeze.** The v2.11 line merged to main at a3f4aa0
  (2026-11-28; docs/DECISIONS.md, 2026-11-28 face-gate entry). Batch 17
  — the final fix round — merged at 0b83fb3 (2026-11-29 00:53 EST),
  whose commit subject records the act: "library FREEZES at this
  merge". The library is frozen at v2.11 from that commit.
- **Produced under v2.11:** Episode 11 (the Morgan–Belmont gold
  syndicate, published 2026-12-01) and Episode 12 (Jekyll Island,
  scheduled 2026-12-03).
- **The freeze rule from here:** after v2.11 the library does not grow
  by accretion. A change is allowed only for a viewer-visible escape
  in a shipped episode, fixed by removing a freedom — plus the one
  recorded exception: the owner's narrow tool-file exception of
  2026-12-01 (docs/DECISIONS.md, 2026-12-02) for `render_chunks.py`,
  `check_render.py` and the frozen `render.yml` copy, with template
  bytes (`src/`, contracts, goldens) untouched and hash-checked
  before and after. New templates arrive only through the v2.12
  additive programme (new names and contracts; existing templates are
  never modified in place).

## Library v2.12 — chart admission: AnimatedLineChart + the E13+ BarChart ban (2026-12-02)

The first admission under the template-expansion rules (shora round
closed 2026-12-01; v2.12 synthesis): additive only, one candidate,
the full path — lab proof, admission, golden set, negative controls.

- **AnimatedLineChart** (new file `src/animated-line-chart.mjs`;
  new entries in contracts.json + limits.json; new dispatch,
  registration and render cases in layout.mjs / templates.tsx —
  insertions and shared-set membership only; every existing
  template's own code is byte-untouched, proven by the admission
  diff and by re-rendering all 23 prior goldens in the pilot host:
  18 are 0.000% (LineChart 0.033%, DualLineChart 0.272% —
  environment noise, both under the 0.5% gate); the 5 DocPage
  goldens moved by the golden-input migration below, not by any
  template change).
  A time-true line chart: x proportional to the data's own x,
  a zero-anchored nice axis WITH tick labels (the visible
  difference from the frozen line family — declared here, per the
  lab contract), the draw front sweeping data-x at a constant
  rate (no spring), gaps (`value: null`, never interpolated
  across), break annotations (a re-denomination draws dashed
  with its note), claim-id binding on every plotted value,
  strict chart grammar (an axis override or extra-motion key is
  rejected by name), first/peak/last valueText callouts, an
  exactly-flat series rejected, near-flat the designed case,
  3..60 points, final state holds ≥ 2 s, 2 moving objects
  (contract cap 4). Lab-proven before admission (86/86 lab
  gates); the admitted builder's geometry is numerically
  identical to the lab core's on both lab series. Static
  fallback per scene remains the frozen LineChart (declared in
  the contract; the scene record opts in).
- **Goldens:** two new — G-AnimatedLineChart (Series A, the
  official gold price 1792–1973, claims C50/C14/C28/C51/C52) and
  G-AnimatedLineChart-B (Series B, US monetary gold stock
  1929–1937 with the 1934 revaluation break, claim C47). In the
  library render path the completed frame is a pure function of
  the final state: the Series A golden rendered from a
  near-instant draw window is byte-identical to the golden
  rendered from the normal draw window (final == static) WHEN
  the shot_id is held constant — the default backdrop drift is
  seeded by shot_id (layout.mjs), so the registered static
  variant (a different shot_id) carries a different drift by
  design and is not itself a registered golden.
- **DocPage golden-input migration (same round):** the five
  DocPage goldens still carried hand-set `props.band` (+
  `bandWindow`), deleted by v2.11 Batch 8 Class I — the last
  golden regen predated Batch 8 and no template change since
  had forced a regen, so the stale input sat unnoticed until
  this round's render failed all five with `props.band is
  deleted`. Each golden now carries `passage` + `band_derived`
  from the measured page (doc-b3c3-statute-sec3.jpg, 38-line
  inventory): pull-out [14, 32]; pan-h / pan-zoom / G-DocPage
  [11, 12]; pan-v redesigned to a tall excerpt (crop [0.035,
  0.122, 0.962, 0.812], passage [11, 31]) — the old 80%-square
  hand band is unrepresentable under the current gates (no real
  passage on this page is both tall enough for the pan travel
  and centred enough for the banded landing; [11, 32] missed
  the bottom safe margin by 3.3 px; line 10 is a
  measurer-merged artifact row and is excluded from every
  passage). The derived bands move the goldens (pan-h 44.106%,
  pan-v 68.732%, pan-zoom / G-DocPage 37.329%, pull-out 6.403%)
  — a golden-input correction, recorded in goldens.json, not a
  regression. `tools/run_edge_grid.py` follows the Class I
  regime now: a banded grid case with no hand band falls back
  to `band_derived.rect` as its ink footprint and re-grounds
  the record on the synthetic page; the synthetic line recipe
  is fixed-pixel (12 px lines, 9 px gaps) because proportional
  lines in a tight derived band measure 2 px apart and no band
  can derive. Grid still 79/79 with the DocPage case set
  unchanged (same 6 cases, same passages).
- **Render-loop marker finding (same round):** the golden
  render script wrote its ALLDONE marker on loop exit even
  when renders had failed — the marker now means every render
  returned rc=0, and any failure leaves a FAILURES marker
  naming the shots; verify a golden set by file inventory,
  never by the marker alone. The render watcher keys on both
  markers.
- **The E13+ BarChart ban, in code** (validate_shotlist.py): the
  owner ruling from E12 Gate 5 / the E13 topic prep is now a
  validator rule. Scoped by the shotlist's own declared episode
  field — numeric prefix ≥ 13 rejects any shot whose template is
  exactly 'BarChart'; E14 and later are covered by construction,
  no episode list exists to drift; a shotlist with no parseable
  episode field is legacy/fixture data and out of scope.
  AnimatedLineChart is a distinct name and is never caught.
- **Proof:** edge grid 79/79 (6 new cases); new suite
  tools/chart_admission_negative_tests.py — the ban scoping
  (E12 pass / E13 fail / E14 fail / no-field pass), the template
  negative controls at validator AND layout (two-point, axis
  override, concurrent-motion, flat, short hold, missing claim),
  and the frontAt invariants (constant-rate sweep, no segment
  spans a gap, break identity at partial draw).
- **Probation:** per the expansion rules the template is on
  probation through its first episode (E13); rollback is
  withdrawal of the template, recorded here if it happens.

## Library v2.12 — chart RE-LANDING: AnimatedLineChart returns, with friction 258 + A3 (2026-12-03)

The admission recorded above landed on main (`8f407e28`,
`eba73192`), was reverted (`3915cafa`, `39d045fb`, 2026-12-02)
because its integrity depended on the closed-packet receipt
build, and is now re-landed. The receipt build is on main
(`21eeaba`, CI green, the receipt-verify chain proven in CI run
47165945561), satisfying the first re-landing condition in
docs/DECISIONS.md (2026-12-03). The two admission commits were
re-applied verbatim onto current main; the re-landing adds only
what the condition names, plus the A3 fix E13's cold review
produced:

- **friction-258 `band_none` fix (root form):** the F4
  document-content policy requires a document-class asset in
  any non-DocPage template to declare `props.band_none`, while
  the chart's strict grammar rejected the key — no shotlist
  could satisfy both for a document-backed chart (proven on
  E13_45 over doc-frbny-reserves; the admission goldens carry
  photo backings, so the pair never fired together). The
  declaration is now admitted in the contract
  (contracts.json `band_none_declaration`; contracts.mjs
  regenerated), in the validator's AnimatedLineChart prop
  whitelist, and in the builder's PROP_KEYS. It is a
  declaration, not a visual prop; the layout ignores it
  (proven: chart geometry identical with and without it).
- **Document-backed chart golden:** G-AnimatedLineChart-Doc —
  the Series A chart over a document-class backing
  (doc-b3c3-statute-sec3.jpg) with `band_none` declared,
  rendered in the scratch pilot host with the library synced
  at the re-landing code commit (`fb19392`). The check pair is
  also a standing test (chart_admission_negative_tests:
  with the declaration both layers pass; without it, or with
  a blank reason, the validator fails the shot naming F4) and
  an edge-grid case (`band-none`; grid 80/80).
- **A3 tick-label inset** (E13 cold-review fix round 1,
  finding A3): the scaffold left the plot only 36*s inside
  the chart plate while the renderer end-anchors each y tick
  label at plot.x − 10, so wide labels crossed the plate's
  left edge onto the bright backdrop. The builder now insets
  the plot's left edge by the widest tick label, measured at
  the build's own resolution. On the golden series the labels
  previously crossed by 3.4 px (Series A) and 57.4 px
  (Series B); both now land exactly 8 px inside the plate.
  Both ALC goldens were regenerated for it (golden_diff
  0.609% / 1.477% of pixels — the designed geometry move).
- **The E13+ BarChart ban** returns with the admission
  commits, unchanged (validator rule, scoped by the
  shotlist's declared episode field).
- **Proof:** edge grid 80/80; chart_admission_negative_tests
  ALL PASS (the original 24 checks + 6 document-backed);
  the full golden set re-rendered under the re-landed library
  — every other registered golden 0.000% except the
  environment noise recorded at the original admission
  (G-LineChart 0.033%, G-DualLineChart 0.272%; those two
  registry PNGs are unchanged). No existing template's code
  changed: the only builder touched is AnimatedLineChart's
  own new module.
- **Probation:** unchanged — the template remains on
  probation through its first episode (E13, in production on
  episode/e13 with these same fixes already applied there).

## Programme item (h) — truthful completion markers + spec↔manifest parity (2026-12-05, lib-2.18)

Two recorded defects closed at the mechanism level:

- **Completion markers (FRICTION 257).** The v2.12 note
  above fixed the golden render loop's ALLDONE by
  convention in an ad-hoc host script. The convention is
  now code: `tools/completion_marker.py` is the format's
  one marker implementation. `finalize` writes
  `ALLDONE.json` — a JSON record carrying the per-step
  outcomes and counts, never a bare file — only when at
  least one step was recorded, every step succeeded, and
  every expected output exists; otherwise it writes
  `FAILURES.json` naming the failed steps and the missing
  outputs and removes any stale `ALLDONE.json`. `verify`
  re-derives the truth at consumption: it refuses a
  present FAILURES marker, a missing/malformed/bare
  marker, a marker whose own step list contains a
  failure, counts that disagree with the step list, and
  expected outputs missing now. `tools/render_goldens.py`
  is the in-repo golden driver built on it: one recorded
  step per registered golden (rendered AND its PNG
  present), exit 0/1 by the marker, exit 3 with a
  FAILURES marker naming the setup step when the run
  cannot start. A shell driver calls the module's CLI
  (`finalize`/`verify`) instead of touching a done-file;
  watchers key on the pair — ALLDONE.json =
  finished+complete, FAILURES.json = finished+failed
  (named inside), neither = still running. The sealed
  packets' archived Gate 5 driver scripts are records and
  are not rewritten; the contract binds new drivers.
- **Spec↔manifest parity (the NumberCard kicker class).**
  `tools/spec_parity_check.py` compares, per shot, the
  display text the shot data carries against the text
  elements the layout actually emitted in the manifest:
  a carried-but-never-rendered field and a
  rendered-but-undeclared element are both named per
  shot and template. Carried fields are classified
  fail-closed — display, declared non-display data
  (chart/flow data, camera/focal/focus geometry,
  band_none, …), or UNCLASSIFIED, which is itself a
  divergence: a new field cannot ride along unjudged.
  The one waiver is the EndCard kicker element, whose
  text is a format constant from limits, not shot data.
  Wiring: the classification half runs in
  `design_precheck` at authoring time; the full check
  runs as still_preflight's `spec_parity` layer (the
  module joins the receipt, H9 pattern). Refusals bind
  from episode 15 (PARITY_FROM_EPISODE, the
  episode-number era keying); earlier packets are
  recorded as findings and never re-judged. On E14's
  recorded data the check names exactly the six
  NumberCard kickers (E14_02/04/31/33/54/70) — a finding
  on the sealed episode, published as-is — and the
  golden set (26 shots, 20 templates) is clean.
  Standing suites: `tools/spec_parity_negative_tests.py`,
  `tools/completion_marker_negative_tests.py`.

## Programme items (i)+(j) — YuNet ingestion cap + preserved-material source types (2026-12-05, lib-2.19)

- **Ingestion cap (item (i), F19).** Face enumeration
  ingested the raw backing at native scale; one 80 MP
  archival scan (10016x8011) allocated several GB and
  OOM-killed still_preflight three times on E12, whose
  per-episode answer rewrote the assets at 4096 px. The
  cap now lives in `tools/face_overlap.py`:
  `INGESTION_CAP_LONG_EDGE_PX = 4000`. Detection (the
  enumeration pass set and `detect_faces`) ingests a
  COPY downscaled to a 4000 px long edge — the asset is
  never modified — and every detection is remapped back
  to raw coordinates through the same affine remap the
  scale passes use, so a recorded face box never moves.
  The enumeration result carries an `ingestion` record
  (capped, factor, native and detection sizes) and the
  pass list names the `ingestion-cap` pass when it
  fires. Measured on the real E13 Supreme Court original
  (10008x7752): the uncapped enumeration is OOM-killed
  on this VM; the capped path completes with 93 faces
  at ~1.3 GB peak RSS. Capped-vs-native agreement is
  pinned on a real oversized portrait scan
  (`tools/fixtures_cap/morgenthau-portrait-5000.jpg`,
  3977x5000): dominant face IoU >= 0.85, edges within
  10% of face width, eyes within 5%, every strong face
  matched both ways, an under-cap image's face list
  identical with and without the cap, and the detector
  instrumented at `_detect_on_image` to prove no input
  over the cap is ever fed. Standing suite:
  `tools/face_ingestion_cap_negative_tests.py`. The cap
  binds future ingestion only; sealed packets and their
  recorded boxes are untouched (E12/E13's shipped assets
  already sit at their own 4096 px ceiling — a re-run
  there takes the capped path at factor >= 0.977, inside
  the proven tolerance, and sealed packets are not
  re-run regardless).
- **Source types for preserved competitor material
  (item (j), F20).** The Gate 2 comparison guard
  (`scripts/stage_preflight.py`) called every preserved
  file in a packet's `transcripts/` a transcript —
  E14's preflight reported "3 transcripts" for three
  public descriptions, and E13's comparison had to be
  re-recorded for the same mislabel. Every preserved
  item now carries its type (`transcript` /
  `description` / `summary` / `notes`) from preservation
  time: the provenance sidecar `transcripts/manifest.json`
  (schema `timeledger.preserved-material.v1`), the
  recorded `-<type>` name marker, or the timed-caption
  format itself (`.srt`/`.vtt` with cue timings).
  `transcripts/` remains the standing intake folder for
  all preserved competitor material, real transcripts
  included. The guard types every file, reports the
  counts separately, refuses an untyped item as
  INCOMPLETE, refuses a stale or name-contradicting
  sidecar, and refuses a comparison record claiming more
  transcripts than the typed count (numeric claims, or —
  when none are preserved — an unnegated assertion that
  transcripts were retrieved/bound/used). On the sealed
  packets the guard now reports E13 as 0 transcripts /
  4 descriptions, E14 as 0/3, E11 as 0/3, and E1's real
  `.vtt` set as 3 transcripts. The convention is written
  in `docs/archive/TOOLCHAIN-RULES/research-story.md`. Standing
  tests: the `PacketComparisonSourceTypes` class in
  `scripts/test_stage_preflight.py`.
