# E8 scene build report — Panic of 1792 (Frozen Format v2.2)

Built 2026-11-24 on branch `task/e8-1792-scenes` (worktree
`kit-wt-e8scenes`), following the E7 build pattern. This stage stops
BEFORE the cold reviews (D13/D14) and the scene_sample seal — the
coordinator runs those next.

## Counts

- Pool: **60 assets** (all public domain / CC0 / CC BY-SA as noted in
  each pool record; no watermarked or rights-managed material).
- Shots: **66** — KineticStatement 33, NumberCard 8, QuoteCard 5,
  BarChart 4, PhotoCard 2, MapShot 2, MoneyFlow 1, LineChart 1,
  AreaCompare 1, DocPage 1, EndCard 1.
- Cues: 85 locked sentences, each covered exactly once.

Template mix note (E7 F7 watch item — E7's middle read repetitive at
34/55 KineticStatement): E8 spreads the middle across 6 chart shots,
8 counting cards and 5 quote cards; KineticStatement is 33 of 66 and
every one rides a different period page or portrait.

## Data gates (all on the delivered shotlist)

- `validate_shotlist.py`: **PASS** — 66 shots, 85 cues covered
  exactly once, 60 unique assets, all text within limits, all holds
  satisfy D6.
- `build_manifest.mjs`: **OK** — 66 shots, 371 elements.
- `geometry_check.mjs`: **OK** — every resolved box in frame,
  single-line text fits its box, focals contained at both camera
  ends, bands land in the safe frame.

No library file was changed. Every fix during the build was
data-level (shot text, anchors, labels, attributions, focal points).

## Design decisions recorded

- **No ShareDonut.** The sinking-fund report capture in evidence
  (packet source S7) carries totals only — main act $325,378.62 face
  bought for $242,688.31 specie; supplementary act $38,714.51 /
  $25,969.96 — with no per-class composition. A donut would
  fabricate shares. The ~75¢ blend is carried by an AreaCompare
  (face $100 vs paid-in-specie $75) whose caption states it spans
  all three issues.
- **No TimelineChart.** The March 1792 arc spans 17 days; the
  template's date granularity is months (its goldens use month
  spans), so a timeline would misplace every event. The arc is
  carried by the sixes LineChart, the falls BarChart and the dated
  NumberCards.
- **No SlopeChart.** The share falls are spoken as percentages from
  different bases; indexing all three to 100 made the layout reject
  the chart (before-labels collide at one point). A BarChart of the
  spoken percentages (−30% / −45% / −20%) carries the same facts.
- **One DocPage, band_none by recorded reason.** The Buttonwood
  manuscript is handwriting — no machine OCR line record exists to
  bind a band to. The pool audit records the manuscript's own words
  as read from the page (they match the spoken quote), the shot
  presents a crop excerpt of the manuscript itself (the modern NYSE
  display plaque is outside the crop), and the caption carries the
  date. Every other document-class asset is period newspaper texture
  under typography or a chart, declared band_none at shot level: no
  specific printed line of theirs is spoken (the Feb 1 / Mar 10 /
  Mar 24 / Mar 31 Gazette issue texts were searched — the Gazette of
  the United States was a Philadelphia paper and carried no Duer
  coverage to band).
- **MoneyFlow arithmetic.** Per $400 share: $25 down + $375 of
  installments; three quarters of every installment payable in sixes
  = $281.25 → shown $281 "PAID IN SIXES"; cash $25 + $93.75 → shown
  $119 "PAID IN CASH"; 281 + 119 = 400 ✓.

## Cue derivation — a divergence found and fixed

The first cue pass was built from the claim ledger's sentence
column. Frame-checking the alignment showed that column was written
against an earlier draft: it places a March-9 sentence in paragraph
1 (the locked text places it in paragraph 7) and carries pre-شورا
wording in paragraph 2. The sealed locked text is `narration.md` —
the same text the voice stage synthesized (voice/spec.json,
locked_sha256 ad654885…). Cues were rebuilt from narration.md
itself: 85 sentences, difflib global alignment to the voice ASR
(1,513 / 1,725 tokens matched, 87.7% — the residue is Whisper's
numeral formatting, e.g. "$203,000" as one token), spans tiled
[0, 616.76] by the E7 convention, with a contiguous token partition
so every spoken word lands in exactly one cue. Several on-screen
group lines and anchors were re-pointed to the locked wording in
the process (e.g. the January 18 letter went to Seton, not Duer;
the takeover plan's spoken order is frighten-down first, corner
second). The packet's claim-ledger.csv sentence column should be
reconciled with narration.md at a later stage — the narration and
the voice are the sealed pair and agree with each other.

## Asset acquisition

Wikimedia Commons rate-limited this machine mid-run (HTTP 429,
treated as a hard stop for the rest of the build) after 9 files.
The balance of the pool was built from the Library of Congress
(tile.loc.gov renditions) and Internet Archive page scans of the
Gazette of the United States (11 issues, Feb 1 – Apr 28, 1792;
mastheads and folios read on the pages: 317, 333, 345, 361, 369,
377, 385, 393, 401, 409, 417). Every image with legible text was
identity-read from the image itself and recorded in the pool
manifest; Gazette inner pages carry their issue's running head and
folio. Two downloads were REJECTED at audit: a second print of the
same Old City Hall view already in the pool (one composition, two
prints — the sepia 1789-captioned copy was kept), and a tighter
crop of the same Duer miniature (the fuller-caption copy was
kept). A Tontine Coffee House subscription receipt (May 7, 1792)
was dropped at design: no narration line fits it without a date
contradiction.

### Assets that could NOT be obtained (coordinator: escalate per the photo-access rule — never silently substituted)

1. **Alexander Macomb portrait.** Commons holds two public-domain
   copies ("Alexander Macomb (1748-1831).jpg", 346×414;
   "AlexanderMacomb.jpg", 1237×1541) but the 429 wall blocked the
   fetch and the sitter's identity could not be verified from the
   image itself. The Library of Congress's Macomb prints are his
   son, General Alexander Macomb of War-of-1812 fame — the wrong
   man, rejected. Macomb's beats ride Gazette texture instead.
2. **1792 half disme / period coin images.** Smithsonian CC0 files
   located on Commons, blocked by the 429 wall. The Met's
   collection API search endpoint returns HTTP 410 Gone.
3. **Continental currency note.** Commons files located (e.g. the
   $55 note, Jan 14 1779), blocked by the 429 wall.
4. **Bank of New York building, period image.** None found on
   Commons or at the Library of Congress.
5. **Debtors' prison (the Provost), period image.** None found on
   Commons or at the Library of Congress.
6. **Printed sinking-fund report page.** Only the Founders Online
   text capture exists in the packet sources; no page image was
   obtainable, so the report's numbers are carried by the
   NumberCard and the AreaCompare, not by a document shot.
7. **Duer's March 22 letter, manuscript image.** Not found.
8. **Larger Thomas Jefferson portrait** (Rembrandt Peale, 1800,
   2512×2996 on Commons) — blocked by the 429 wall; the pool uses
   the smaller Charles Willson Peale 1791 portrait (360×506), which
   is also the more era-correct likeness.

## Samples

Sample windows (13 segments, 231.2 s at 960×540) cover every
template used and every risky shot: SampleA E8_01–02 (PhotoCard,
groups), SampleB E8_03–04 (MapShot, words), SampleC E8_09–10
(decimal NumberCard), SampleD E8_11–12 ($10M count, MoneyFlow),
SampleE E8_22–23 (loans BarChart, Duer PhotoCard), SampleF
E8_28–29 (King QuoteCard), SampleG E8_32 (specie BarChart),
SampleH E8_35–36 (sixes LineChart, falls BarChart), SampleI
E8_47–48 (AreaCompare), SampleJ E8_52–53 (Hudson MapShot),
SampleK E8_58–59 (static-zero NumberCard), SampleL E8_62–63
(Buttonwood DocPage), SampleM E8_65–66 (epitaph, EndCard).

- Samples file: `runtime/e8/frozen/audio-samples/e8-samples.mp4`
  — SHA-256: `c8a7f1310528f27381b8072297d785f29e69e1d48b10efca27b4fac3868d721e`
  (6,935 frames, 231.17 s, 960×540 — exactly the planned windows).
- check_render on the samples file: **CHECK FAIL (1)** — map
  visibility E8_52: route reads on only 0.57 of sampled points
  (< 0.75) — the line is too faint against the map (format v2.0).
  Everything else passed: both MapShots' registration drift
  ≤ 5.4 px (limit 24), E8_03 visibility 0.86, all black-screen /
  centre-content / plate / credit gates clean across the 26
  sampled shots. Log: `runtime/e8/frozen/check_render_samples.log`.
  Frame evidence: at the held end state the gold route over the
  1796 state map reads thin where it crosses the map's busy
  engraved eastern edge; the travelling coin is glued (drift
  small), so this is a route-siting/contrast defect, not a
  registration one. Data-level remedies for the fix round:
  re-route the path over plainer ground on the same map, or
  re-site it along a stretch the checker samples cleanly. NOT
  fixed in this run — recorded here for the coordinator's fix
  round, which must re-render SampleJ, re-join the samples file
  and re-run this check before the seal.
- final_gates / small_speaker on the samples file: final_gates
  **PASS** — 6935/6935 frames, 0 silence events, 0 black events,
  −14.71 LUFS, TP −1.6 dBTP (`final-gates-samples.log`).
  small_speaker **PASS** — bed:narration REL −13.80 dB on the mix
  (approved −13.83 ± 1.5), band loss −1.61 dB, gap recovery
  1.0 (`small-speaker-samples.json`; stems joined from the
  per-sample narr/bed wavs, measured on mix-mastered.wav).

## Stills pack

Built with `tools/build_stills_pack.py` from a full-episode 960×540
proxy render (all 66 shots, three probes per shot, spoken line
under each row): `runtime/e8/frozen/stills-pack/` — pack SHA-256:
`c87f75c73230f1d99d445033f7ade6d3561348a0e84b9d01fb4221a80b66964d`
(66 shots, 22 sheets, 17 muted-probe questions in questions.json).
The v2.2 still-preflight record binding these data files
(`preflight-record.json` in the runtime tree; copies of the pack
and the record are in this packet as `stills-pack.json` and
`preflight-record.json`) was run by `tools/still_preflight.py`:
validator PASS, layout PASS, geometry PASS, stills pack PASS —
66 probes bound, and the record's shotlist/pool/cues hashes match
the delivered files byte for byte.

## Finish-up addendum (2026-11-24, second agent)

The first build run ended after the samples render; the items
above the line were completed in a finish-up run: the samples
funnel (check_render, final_gates, small_speaker), the
full-episode 960×540 proxy render (`runtime/e8/frozen/render-proxy/`,
21 chunks, all joins frame-verified), the 198 probe stills
(`runtime/e8/frozen/stills/`), the stills pack and the
still-preflight record. One defect stands open for the fix round:
the E8_52 map-visibility CHECK FAIL recorded in the Samples
section. `bands.json` in this packet is an empty map by content,
not by omission: the shotlist carries zero banded shots (46
`band_none` declarations; the single DocPage is the Buttonwood
manuscript, band_none by recorded reason), so there are no band
records to carry.

## Surprises

- The claim-ledger sentence column diverging from the locked
  narration (above) — caught only because a group anchor word did
  not exist in the cue it was supposed to be spoken in.
- Whisper's word timings glue figures to neighbouring words
  ("bought $200,000", "debts$645") — several count anchors point at
  those glued tokens exactly as spoken.
- Two of the first portrait downloads were the same image in
  different crops/prints (the Duer miniature; the Old City Hall
  view) — the identity audit caught both before they could become
  repeat-image defects.

## Fix-round addendum (2026-11-24, third agent)

Two items were worked: the open E8_52 map-visibility defect and
the owner-supplied Macomb portrait. One landed; one did not, and
the failure is recorded here as-is. No library file was changed;
no stage was sealed.

### Macomb portrait — swapped into E8_24 (done)

The partnership shot (cues B5_S4+B5_S5, "HE PARTNERED WITH
ALEXANDER MACOMB…") rode Gazette texture because no portrait of
Macomb was obtainable during the build. The owner has since
supplied the verified portrait of Alexander Macomb (1748–1831),
the father — not the uniformed general, who is his son (see
`runtime/e8/owner-supplied/IDENTITIES.md`). Pool entry
`macomb-1748` was added through the build's own machinery
(identity read, credit "Alexander Macomb — miniature portrait
(Wikimedia Commons)", license: public domain, face box recorded,
focal on the face at 0.47/0.33) and E8_24's backing re-pointed
to it; template, timing, statement text and zone are identical.
gaz-0331-p2 is now unused and stays in the pool. The rendered
framing (cover-filled face behind the statement plate) matches
the episode's other portrait-backed KineticStatements — the
Jefferson shot E8_48 (360×506 source) is the direct precedent.
The coin and banknote files in the same folder were not used:
no narration line fits them, and they were not forced in.

### E8_52 route visibility — re-siting attempted, NOT fixed

The delivered siting (east strip, x 0.845→0.790) scores 0.57
against the 0.75 gate. A re-siting onto the Hudson channel
itself (x 0.739→0.744, located by a darkness scan of the map;
registration improved to 1.1–2.2 px and the route reads clearly
to the eye) scored **0.14** — worse, and it was reverted. The
measurement ground was then mapped before any further attempt:
the checker's ring values were reproduced exactly from a raw
frame, and every honest corridor on this map (river, west bank,
west interior, east strip) rings at a mean warmth of 42–56 —
the aged paper itself sits at R−B ≈ 45–49 after the series
grade, the gold centre scatters ±9 around ≈67 with occasional
dips, and the final sample point is structurally lost to the
travelling coin at the route's end (E8_03, which passes at
0.86, loses the same point). The delivered east strip is the
best honest siting found on this asset; no re-siting within
the route's geography reaches 0.75 without gaming the metric,
so the original points stand — the re-rendered SampleJ is
frame-identical to the delivered build's (framemd5 match).
This defect is therefore a format-level question (route
rendering over warm-graded antique maps), not closable at data
level. It remains open for the coordinator's decision.

### Verification chain on the final state

- validate_shotlist: PASS (66 shots, 85 cues exactly once, 60
  unique assets, D6 holds; the face-geometry check engaged on
  the new pool entry and passed).
- build_manifest: OK (371 elements). geometry_check: OK.
- check_render (samples): **CHECK FAIL (1)** — map visibility
  E8_52: 0.57 (< 0.75), as delivered; every other check passes,
  including E8_03 visibility 0.86 and E8_52 registration
  (drift 3.8 px ≤ 24 px).
- final_gates on the joined samples: PASS — 6935/6935 frames,
  0 silence/black events, −14.71 LUFS, TP −1.35.
- small_speaker_check: PASS — bed:narration REL −13.80 dB
  (approved −13.83 ± 1.5).
- still_preflight: PASS (validator, layout, geometry, stills
  pack), 66 probes bound to the new hashes.
- Joined samples SHA-256:
  `74180ba4a60d84b83f7d34a3a5fbede62bf6f11ef10d8c9d313561e75ab1298a`
- Stills pack SHA-256:
  `0979db39b85804357cff364885e65efa88e42fcbcb41f97296b619f64b48e0f2`
  (shotlist `af1d4f3a…`, pool `f26b088e…`, manifest `f28be72f…`
  as bound in preflight-record.json; packet copies verified
  byte-identical to the runtime files).

Also added to this packet: `evidence-correction-note.md`,
disclosing that the sealed text_lock record binds self-check.md
under the label `story_craft_sheet` while the actual X1 sheet
is §3 of review.md. No sealed file was edited.

## Decision addendum — E8_52 river siting adopted (2026-11-24, fourth agent, coordinator decision)

The fix round above left E8_52 open: the delivered margin
siting scored 0.57 on the checker's visibility metric, the
river siting 0.14, and no honest siting reached the 0.75 gate.
The coordinator then frame-verified the delivered stills
personally and found the deciding fact the metric cannot see:
**the delivered route runs down the map's blank right margin,
east of the Hudson river printed on the 1796 map itself** —
geographically wrong ground for a shot titled "UP THE HUDSON".
The route was decoration beside the river, not a route up it.

DECISION: the river siting is adopted. E8_52's `props.path`
points are now the Hudson channel siting the fix round
measured — [[0.739, 0.90], [0.736, 0.82], [0.732, 0.74],
[0.741, 0.67], [0.744, 0.60]] — set in the build spec and
regenerated through the build's own machinery; the shotlist
diff against the fix-round state is exactly this one field
(pool byte-identical; the E8_24 Macomb swap stands untouched).
Registration on the river siting is 1.1–2.2 px (limit 24) and
the route reads clearly to the eye along the printed channel,
past Livingston and Kinderhook to the coin below Albany —
verified on the re-rendered stills and on a native 1920×1080
held-end-state frame (`runtime/e8/frozen/stills/E8_52__final_1080.png`).

CHECKER ADJUDICATION: the check_render map-visibility metric
is adjudicated unreliable on this asset, and its FAIL is
recorded as adjudicated, not fixed. Grounds (the fix round's
ring measurements, reproduced there from a raw frame): the
graded antique paper sits at R−B ≈ 45–49 in EVERY corridor of
this map (river, both banks, interior, margin), and the gold
route centre scatters ±9 around ≈67, so the metric's
separation window cannot be met honestly anywhere on this
asset. Decisive proof: the metric ranks the geographically
wrong margin siting (0.57) above the correct river siting
(0.14) — on this map it measures paper warmth along the line,
not whether a viewer can read the route. The format-level
question the fix round raised (route rendering over
warm-graded antique maps) stands for the library; at episode
level the geography-correct, eye-verified siting governs.

Verification chain on the adopted state:

- validate_shotlist: PASS (66 shots, 85 cues exactly once, 60
  unique assets, D6 holds). build_manifest: OK (371 elements).
  geometry_check: OK.
- SampleJ re-rendered only (608 frames verified), samples
  re-joined; every other sample window untouched.
- check_render (samples): **CHECK FAIL (1)** — the single
  failure is the adjudicated line, verbatim: "map visibility
  E8_52: route reads on only 0.14 of sampled points (< 0.75)
  — the line is too faint against the map (format v2.0)".
  Everything else passes, including E8_03 visibility 0.86 and
  E8_52 registration (drift 1.1 / 1.3 / 2.2 px ≤ 24 px).
  Log: `runtime/e8/frozen/check_render_samples.log`.
- final_gates on the joined samples: PASS — 6935/6935 frames,
  0 silence/black events, −14.71 LUFS, TP −1.6.
- small_speaker_check: PASS — bed:narration REL −13.80 dB
  (approved −13.83 ± 1.5).
- still_preflight: PASS (validator, layout, geometry, stills
  pack), 66 probes bound to the new hashes; E8_52's three
  probe stills re-extracted from the re-rendered proxy chunk
  (the only other still touched, E8_51's final probe, differs
  at grain level only — max channel diff 18, one pixel > 16).
- Joined samples SHA-256:
  `3db1e1bfcf217a2ffe5acedad3e5b39daf885c29abe44c605788e780b162a95c`
- Stills pack SHA-256:
  `b33769a958e183686745f25cd1fa38f1dffe52da860220a435ef4fb1ea19e819`
  (shotlist `6fe51873…`, pool `f26b088e…` unchanged, manifest
  `1e2bc434…`, cues `ae4c1f9e…` unchanged — as bound in
  preflight-record.json; packet copies verified byte-identical
  to the runtime files).

## Fix-round addendum — library v2.3 + cold-review round-1 data fixes (2026-11-24, fifth agent)

Library synced to **v2.3** (kit main `5650a8a`): sync_library
reported "synced 13 files -> PILOT/src/frozen (kit
5650a8aeb418)" and the pilot's synced `src/frozen/limits.json`
reports version **2.3**. The three round-1 ACCEPTED template
defects (EndCard kicker clip, NumberCard decimal count,
LineChart callout collision) are fixed in the library itself;
this round applies the four DATA fixes the stills triage
accepted, re-renders everything they touch, and re-binds the
pack and preflight. No stage was sealed; no cold review was
run (round 2 is the coordinator's).

### The four data changes (shotlist diff vs the decision-round state — exactly these, nothing else; pool byte-identical)

- **E8_04** — `props.statement.text` and the matching
  `words[]` entry: "Page" → "page" ("This is the story of the
  crash that page answered. America's first."). Applied through
  the build machinery: the ASR capitalizes the common noun, so
  a `"page": "page"` entry was added to DISPLAY_FIX in
  build_shotlist.py (E8_04 is the only statement in the episode
  containing the word).
- **E8_38** — statement text and the `groups[]` entry:
  "'TOO LONG AND TOO PAINFUL TO REPEAT.'" → "'TOO LONG AND
  TOO PAINFUL TO DETAIL.'" (spec.py; the locked narration
  reads "too long and too Painful to detail").
- **E8_48** — `props.statement.zone`: "center" → "lower"
  (spec.py KSG zone argument).
- **E8_14** — `props.statement.zone`: "center" → "lower"
  (spec.py KSG zone argument).

### Re-renders

- Samples (960×540): SampleB, SampleC, SampleH, SampleI,
  SampleM re-rendered and re-joined (388 / 627 / 519 / 464 /
  271 frames verified); the joined samples file was rebuilt
  by build_audio_e8.py (master −14.71 LUFS, TP −1.6, REL on
  the final file −13.81 dB).
- Proxy (960×540, for stills): chunks SegA 0–899 / 900–1799 /
  1800–2699, SegB 0–899, SegD 0–899 / 900–1799 / 1800–2699,
  SegE 900–1799, SegF 2700–3174 re-rendered (every chunk
  frame-verified), segments re-joined (3121 / 3005 / 2974 /
  3139 / 3089 / 3175 frames verified), and all 198 probe
  stills re-extracted (none missing).

### Frame verification (held-final stills, `runtime/e8/frozen/stills/E8_XX__final.png`)

- **E8_66** — kicker reads **NEXT** whole, letter-spacing
  intact, no clipping (library L1 confirmed on episode data).
- **E8_09** — held value reads **$64.5M**, decimal preserved
  (library L2 confirmed).
- **E8_35** — final-point label **95** sits clear of the
  endpoint ring and is legible; 110 / 126 also clear of their
  markers (library L3 confirmed).
- **E8_48** — plate now in the lower zone; Jefferson's eyes
  are fully clear of it; the credit (bottom-left) is
  untouched and clear of the plate.
- **E8_14** — plate now in the lower zone across the torso;
  Jay's face including the mouth is fully clear; credit
  untouched.
- **E8_04** — on-screen text reads "that page answered"
  (lowercase page).
- **E8_38** — on-screen text reads "TOO LONG AND TOO
  PAINFUL TO DETAIL."

### Verification chain on the final state

- validate_shotlist: PASS (66 shots, 85 cues exactly once,
  60 unique assets, D6 holds). build_manifest: OK (371
  elements). geometry_check: OK — all under the v2.3 tools.
- check_render (samples): **CHECK FAIL (1)** — the single
  failure is the adjudicated line, verbatim: "map visibility
  E8_52: route reads on only 0.14 of sampled points
  (< 0.75)". Everything else passes, including E8_03
  visibility 0.86 and E8_52 registration (drift 1.1 / 1.3 /
  2.2 px ≤ 24 px). Log: `runtime/e8/frozen/check_render_samples.log`.
- final_gates on the joined samples: PASS — 6935/6935
  frames, 0 silence/black events, −14.71 LUFS, TP −1.6.
- small_speaker_check: PASS — bed:narration REL −13.80 dB
  (approved −13.83 ± 1.5).
- still_preflight: PASS (validator, layout, geometry,
  stills pack), 66 probes bound to the new hashes.
- Joined samples SHA-256:
  `e4ad8d2bca8370484d012d285874011fd196a64791ce25be135a37bfc725aa2b`
- Stills pack SHA-256:
  `6b26b39fc1a547d6480dc49614079c0068f63d231aec8b3e9c3383ded135fba5`
  (shotlist `56b48b5a…`, pool `f26b088e…` unchanged,
  manifest `b9507571…`, cues `ae4c1f9e…` unchanged — as bound
  in preflight-record.json; packet copies verified
  byte-identical to the runtime files).

Note: `runtime/e8/frozen/e8-samples-review.mp4` is still the
round-1 review encode of the previous samples file — round 2
needs a fresh encode of the new samples file above.

## Fix-round 2 addendum — E8_11 Washington plate over the eyes (2026-11-24, sixth agent)

ONE shot: **E8_11** (NumberCard, count to $10,000,000, label
"CAPITAL OF THE BANK OF THE UNITED STATES", over the Gilbert
Stuart portrait of George Washington, pool asset `washington`,
1920×2514). ChatGPT's round-2 cold review flagged the card's
dark panel sitting across Washington's eyes and nose on the
held frame; the coordinator frame-verified it on
`stills/E8_11__final.png` (only the top of the forehead and
the mouth/chin showed). Same accepted defect class as the
round-1 E8_14 / E8_48 fixes (graphic panel over the subject's
face). No library file was changed; no stage was sealed; no
cold review was run (round 3 is the coordinator's).

### Levers used (data level only, in the brief's preference order)

The synced v2.3 templates wire `props.camera` into NumberCard
(its photo element carries `cameraFor(shot)`, and PhotoBg
renders exactly that path), but the camera is horizontal-only
— `translate(tx%, 0) scale(s)` — so the vertical reframe is
carried by the focal, with the camera gentled in support:

- **props.focal** (spec.py FOCAL dict, `washington`):
  {0.47, 0.28} → **{0.49, 0.39}**. The old point sat on the
  hairline. The new point is the measured centre of the face:
  visual grounding on the pool copy puts the eyes' midpoint
  at (0.487, 0.350), the nose tip at y 0.390, the face
  spanning y 0.239 (top of head) – 0.463 (chin). The focal
  stays on the face, as required.
- **props.camera** (spec.py `e8_11` wrapper, the e8_09
  build-then-extend pattern): **{scaleFrom: 1.02, scaleTo:
  1.16, txFrom: −1.2, txTo: 1.2}** replacing the seed default
  (1.04 → 1.20). Camera path 0.164, above the photo-motion
  floor (travel ≥ 0.10, path ≥ 0.14).

The shotlist diff against the fix-round-1 state is exactly
E8_11's `focal` + `camera` fields — value, anchors, label,
timing, credit and narration untouched; pool byte-identical.

### Re-renders

- Proxy chunk SegA-001800-002699 (900 frames verified) —
  E8_11 sits in SegA at frame 2376; SegA re-joined (3121
  frames verified); all 198 probe stills re-extracted.
- SampleD (E8_11 + E8_12) re-rendered and re-joined (745
  frames verified); samples re-joined by build_audio_e8.py
  (master −14.71 LUFS, TP −1.6, REL on the final file
  −13.81 dB). All 13 sample windows re-joined (stream copy)
  to restore the full segments index for the checker.

### Frame verification (held-final still, `runtime/e8/frozen/stills/E8_11__final.png`)

- **Before:** panel across the middle of the frame covering
  the eyes and nose; forehead top and mouth/chin only.
- **After:** both of Washington's eyes are fully visible
  above the panel with clear separation from its top edge;
  the panel now crosses the nose/mouth line (the E8_48
  disposition: eyes clear, plate low on the face); the
  hairline is essentially intact; the held value reads
  **$10,000,000**, the label is unchanged, and the credit
  "George Washington, by Gilbert Stuart, 1796" is in full.
  The mid-count still ($6,456,608 mid-roll, by design) shows
  the eyes already clear. A frame grabbed from the re-rendered
  SampleD.mp4 at the held moment is byte-identical to the
  proxy still (sha256 6f284b7c…), so the fix holds on the
  samples file the reviewers watch.

### Verification chain on the final state

- validate_shotlist: PASS (66 shots, 85 cues exactly once,
  60 unique assets, D6 holds). build_manifest: OK (371
  elements). geometry_check: OK (focals contained at both
  camera ends included) — all under the v2.3 tools.
- check_render (samples): **CHECK FAIL (1)** — the single
  failure is the adjudicated line, verbatim: "map visibility
  E8_52: route reads on only 0.14 of sampled points
  (< 0.75)". Everything else passes (133 elements probed),
  including E8_03 visibility and E8_52 registration (drift
  1.1 / 1.3 / 2.2 px ≤ 24 px). Log:
  `runtime/e8/frozen/check_render_samples.log`.
- final_gates on the joined samples: PASS — 6935/6935
  frames, 0 silence/black events, −14.71 LUFS, TP −1.6.
- small_speaker_check: PASS — bed:narration REL −13.81 dB
  (approved −13.83 ± 1.5).
- still_preflight: PASS (validator, layout, geometry,
  stills pack), 66 probes bound to the new hashes.
- Joined samples SHA-256:
  `703d7e4a0095b09e46c14953c04b82ef6b68427597ad2523605e6aa949f5873a`
- Stills pack SHA-256:
  `3390788b4973af7a1afaac25bb0e7870d18c5f7f8e4a98231c89d102939c11aa`
  (shotlist `ad5ebd96…`, manifest `732d635d…`, pool
  `f26b088e…` unchanged, cues `ae4c1f9e…` unchanged — as
  bound in preflight-record.json; packet copies verified
  byte-identical to the runtime files).

Note: the round-2 review encode
(`runtime/e8/frozen/e8-samples-review2.mp4`) predates this
round — round 3 needs a fresh encode of the new samples file
above.
