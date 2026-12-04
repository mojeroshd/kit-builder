# E14 pre-Gate-5 fix round — record (2026-12-04)

Base: branch episode/e14 @ 6f10a19 (Gate 4 seal verified:
full_render may run). Inputs: the five external factual sweeps
forwarded by the owner, and the owner's viewing of the round-4
samples. Every sweep allegation was verified against the packet
(claim ledger, Gate 1 verification record, locked narration)
and primary sources before any change.

OWNER ORDER (this episode, relayed during the round): no new
sample is cut, the release asset on tag e14-samples-20261204
is NOT replaced, and the scene_sample seal is NOT re-amended.
The owner will not review another sample; after these fixes,
production goes straight to the full render on YouTube
(private) for his final viewing. That order is the reason this
record closes without a new sample or seal amendment. Note:
the five shots changed by this round (E14_32, E14_33, E14_35,
E14_51, E14_60) lie in NONE of the three sealed sample windows
(A = E14_01/02/03, B = E14_43/44/45, C = E14_74/75/76), so the
sealed samples still represent their windows frame-for-frame.
The scene_sample seal continues to bind the pre-round
preflight record (3013200e…) and the samples (a760c350…); the
Gate 5 full_render record must bind THIS round's shotlist and
preflight record (below) as its inputs.

## Workstream A — factual fixes

### A1. E14_33 NumberCard — FIXED
Screen showed "$147,000,000 / OF NEW PAPER IN THREE YEARS".
C18: MORE THAN $147,000,000 of Treasury notes of 1890 had been
issued BY JULY 15, 1893; C17's $155,931,002 is the full-period
total (it stands on E14_31's card). The old label dropped the
qualifier and read as the period total. The value text cannot
carry the qualifier (12-char cap; "$147,000,000" is 12), and
the kicker never renders on NumberCards (the layout emits no
kicker element — the standing library item already logged at
Gate 4), so the qualifier rides the label: now
"$147,000,000 / OR MORE BY JULY 15, 1893". Label wording is
priced by the final-value-hold gate (the label's word count
feeds the required hold): an eight-word form required 3.6 s
against the shot's 2.75 s and failed closed; the five-word
form passes. Frame-verified on the re-rendered final still.

### A2. Source credits — FIXED (4 of 5), one verified as-is
- E14_51 (doc-occ-1893-p2): the 503 count is Wicker's
  all-classes compilation (C19; EH.net encyclopedia). The OCC
  counted 158 NATIONAL banks; the old credit ("Comptroller of
  the Currency · Annual Report 1893") named the wrong source
  for the figure the shot states. Credit now "Wicker · EH.net
  Encyclopedia". The pool's identity_as_read keeps the backing
  page's true provenance (OCC AR 1893 p. 14, the non-national
  suspension tables, with its own caveat that 503 is not
  printed there). The neighbouring doc-occ-1893 shot keeps
  the OCC credit — its statement IS the Comptroller's count.
- E14_35 (chart): source line "TREASURY ANNUAL REPORTS ·
  1893–1895" was wrong — C16 records the AR table was never
  extracted; the points are Ford's, Cleveland's December 1894
  message's, and Carlisle's letter's. Now "FORD · CLEVELAND'S
  MESSAGE · CARLISLE'S LETTER". Precision: MAR "~$101M" and
  SEP "~$93M" (the sources give approximations; "$101.0M"
  asserted a tenth the sources do not carry). "≈" is
  unmeasured in garamond700 and fails the layout closed;
  "~" is measured. APR "$97.0M" stands — its source figure is
  exact ($97,011,330). Frame-verified on the final still.
- E14_60 (timeline): source line now "CARLISLE'S LETTER ·
  TREASURY ANNUAL REPORT 1895". "THE CONTRACT" bar started
  1895-01 (amendment 16 widened it for label fit); C11 dates
  the contract February 8, 1895, and a January start asserts
  a January contract on screen. A Feb–Mar bar's label fits
  neither inside nor beside it (the FEB 1895 milestone label
  holds the beside space — layout-verified), so the bar now
  spans the contract's actual life inside the chart,
  1895-02 → 1895-06 (signed February 8; last deposit June 24,
  1895 — new ledger row C29), and the axis extends to
  1895-07 to hold it. Frame-verified on the final still.
- E14_32 (doc-ar1893-notes): credit was "U.S. Treasury
  Annual Report 1893". The shot's statement speaks Cleveland's
  figures — "a little more than $54,000,000 of the notes went
  out — and about $49,000,000 came back out of the reserve in
  gold" — which are the August 8, 1893 message's own, near-
  verbatim (message text checked in full). Credit now
  "President Cleveland · Message of August 8, 1893". The
  backing page remains the AR 1893 Treasurer's table, as the
  identity record states (it carries the redemption side).
- E14_36: VERIFIED, NO CHANGE. The allegation was that
  "Cleveland wrote that the decline itself was the danger"
  (credited to the December 1894 message) is unsupported, the
  nearest text being in August 1893. The December 1894
  message's finance passage argues exactly that the depletion
  itself is the danger: "its further depletion in the near
  future seemed so certain"; "The demands that increase our
  danger also increase the necessity of protecting this
  reserve against depletion"; "when dangerously depleted".
  The credit stands.

### A3. Ledger rows — ADDED (C28–C38, line-level appends)
Gate-1-verified facts the sweeps found unrowed, each citing
its Gate 1 section: C28 the Europe clause (AR 1895 p. LXX);
C29 the June 24, 1895 last deposit (p. LXX); C30 the 4% rate
and $17.80441/oz (pp. XXVII, LXX); C31 July 8, 1895
$107,571,230 (Cleveland's December 1895 message, verbatim;
recounted AR 1896; NOT in AR 1895 — the full FRASER text was
searched, see the doc-ar1895-final pool record); C32 the
withdrawals $31,907,221 (Dec 1894) and $45,117,738 (Jan 1895)
(AR 1895 p. LXIX); C33 "maintained since 1879" (fund at
$114,193,360 on Jan 1, 1879); C34 the 7 examiners (OCC AR
1893 p. 3); C35 "at the market price" (Act of July 14, 1890
§1, 26 Stat. 289); C36 the EndCard line (Proclamation 2039,
March 6, 1933; series catalogue); C37 Sherman and C38 Bryan
credit identities.

### A4. Narration-wording verification — NO TEXT CHANGES
(the narration is locked and sealed; verdicts only)
(i) "the last man in line is paid in silver" (Machine):
SUPPORTED. The sentence is framed as the holders'
fear-arithmetic ("every holder of paper could do the
arithmetic of fear: IF the gold runs out, the last man in
line is paid in silver") — a conditional mechanism, not an
assertion that anyone was paid in silver. It matches
Cleveland's own August 1893 trajectory (depletion "must be
followed by the payment of all Government obligations in
depreciated silver") and C24 (redemption metal was the
Secretary's discretion; gold in practice).
(ii) The holder-entitlement sentence (Rules: "so that any
holder of that paper asking for gold would be paid on the
day he asked"): SUPPORTED, with the nuance the same section
itself states two sentences later — the legal form was the
Secretary's discretion ("The law let the Secretary… redeem
in gold or in silver, as he chose. In practice, the Treasury
paid gold"). The sentence states the fund's purpose and the
public assurance, which is how the August 1893 message
itself frames it: the parity declaration "so controls the
action of the Secretary… as to prevent his exercising the
discretion nominally vested in him". No contradiction of
C01/C24 stands.
(iii) "an endless chain": THE PHRASE'S TRUE HOME IS THE
DECEMBER 1894 MESSAGE, NOT AUGUST 1893. The narration says
"Cleveland described the loop himself, in his message to the
special session in August 1893: … an endless chain." The
August 1893 message describes the loop in substance (notes
"may be reissued"; gold "replenish[ed]… only to be again
exhausted") but does not contain the phrase. The verbatim
sentence is December 1894 (Richardson Vol. IX, p. 553; the
packet's own doc-cleveland-message-1894 record quotes it):
"Thus we have an endless chain in operation constantly
depleting the Treasury's gold and never near a final rest."
Gate 1's C24 said "in substance" and was exact. Verdict: a
real, minor attribution imprecision baked into the sealed
narration — the words are Cleveland's, for the same loop,
from his next annual message. No fix is possible without
unlocking the sealed text; recorded here so Gate 5 and the
owner see it knowingly.

### A5. Banned claim B1 — RECORDED, NO CHANGE
The banned phrase ("500 banks failed") reaches the screen at
E14_50 inside the locked narration's quote-to-refute: "Most
tellings of this story will tell you that 500 banks failed.
The record does not say that." Two readings stand: (1) Gate
1's rule as written — the claim "must NOT reach the screen",
no exception stated; (2) the locked text's design — the
phrase appears only as the named false telling, immediately
refuted with the true counts (503 suspensions, most
reopened). The narration is sealed; this round changes
nothing and records both readings for the Gate 5 decision.

### A6. Numbers-reading audit — REPORT ONLY
Owner's rule: the story's key figure read in full once; the
rest rounded in the ear, exact on screen. Against the locked
text:
- Read in full, once, as the spine: $41,340,181 (the reserve
  at the signing — also restated in the Ledger spine),
  $62,315,400 (the contract — stated at the Exhibit and
  restated in the Ledger), $107,571,230 (the recovery,
  Echo). The two contract/spine figures are each read in
  full TWICE (opening + ledger restatement) — deliberate
  bookending; strictly, the rule says once. Recorded.
- Read in full, once, as evidence (Ledger/Machine/Break):
  $155,931,002; 168,674,682.53 oz; $97,011,330; $83,042,347;
  $58,633,295.71; $58,538,500; $74,108,149; $64,873,024.06;
  $31,907,221; $45,117,738; $65,116,244.62; $1,534,516.72;
  counts 158 / 86 / 65 / 7 / 503; $41,500,000 and $38,300,000
  (clearing-house, round as issued); 3,500,000 oz;
  4,500,000 oz/month; $150,000,000 (1900 statute).
- Rounded in the ear WITH their qualifiers, exact or
  tilde-marked on screen: "a little more than $54,000,000",
  "about $49,000,000", "more than $147,000,000" (screen now
  "OR MORE BY JULY 15, 1893" per A1), "about $101,000,000 /
  $96,000,000 / $93,000,000" (screen "~$101M" / unlabelled /
  "~$93M" per A2), "more than $125,000,000" (Reading debt),
  Lebergott's 18.4-in-100 (flagged in the text itself as an
  estimate, not a count).
Verdict: the text follows the rule in substance; the two
observations (double full-read of the two spine figures;
several non-key evidence figures read digit-exact with
cents) are recorded, not changed — the text is locked.

## Workstream B — the owner's viewing fixes

### B1. NumberCard count-up animation — MECHANISM PROVEN;
### the frozen template cannot animate these four plates
### honestly. NOT shipped as a silent static; decision
### escalated with options.
The four static cards are E14_02 ($62,315,400), E14_04
($41,340,181), E14_31 ($155,931,002), E14_70 ($107,571,230).
Mechanism (frozen library, TOOLCHAIN/FROZEN_FORMAT_V1/src/
layout.mjs NumberCard case + format.mjs; measured in design
amendment 15): the value plate is sized from the FINAL string
(fit.width + 2×24px padding), while the R8-F4 worst-case-fit
gate enumerates EVERY frame string of the continuous count
through the shared formatter and fails the layout closed if
the widest intermediate exceeds the plate. The widest
intermediates exceed the plates: S2 "$40,065,068" 944.69px vs
plate 930.16; S4 "$32,420,400" 930.35 vs 869.36; S30
"$108,668,909" 1012.41 vs 980.87; S70 "$104,040,709" 1012.10
vs 965.91. The value font is fitText-fixed (150px start, 84px
floor, maxWidth 92% of the safe width) — no spec lever
shrinks it; any continuous path from 0 to these finals
crosses the wider digit mixes, and a partial-band count
would display figures the narration never said and still
fails (S4's 90–100% band alone contains "$40,065,068").
Shortening the count to dodge the enumeration would be
gaming the gate that exists to keep text inside its plate.
Options: (i) ROOT FIX, programme-level — size the plate to
the count's widest enumerated string (the gate already
computes it) in a future library version through lab
screening; E14 has not rendered yet, so if that version
lands before Gate 5, the four cards animate with no other
change. Not executable inside this round: the library is
pinned per episode and mid-episode edits to it are banned.
(ii) The owner accepts the four static cards knowing the
cause (he rejected static on sight in the samples; the
static was recorded in amendment 15, not silent — his order
supersedes the amendment, so this needs his knowing
acceptance). (iii) $M-form values ("$62.3M") — every
intermediate stays narrow and the count fits, but the cards
lose the exact-figure register the episode's spine is built
on (the exact figures ARE the story; the chart milestones
already carry the $M forms). Recommendation: (i) if the
programme can land it before Gate 5 renders; otherwise the
owner chooses (ii)/(iii) with this mechanism in front of
him. The four cards remain static in the current shotlist —
flagged here and in the round's report, not silently.

### B2. E14_01 (Cleveland) natural framing — SOURCING
### EXHAUSTED at production resolution; no swap made;
### options escalated with one live route named.
The owner's rule: the shot starts from the full picture with
the torso visible, then zooms toward the eyes. The current
asset (Bell, c.1888; LOC cph.3f06237; 2192×3190) holds no
torso in any 16:9 slice: the head is 0.357 of the frame
height, a cover slice is 0.387, so the head alone is 0.92 of
the frame height at minimum cover (reframe round, recorded).
Every candidate was downloaded and viewed:
- Bell "No. 4" cabinet card, LOC item 96511406
  (LC-USZ62-91490, c.1888, "half-length"): the photograph
  inside the card is the right composition (head ≈ 0.30 of
  the photo's height, seated, torso present) — but the only
  obtainable file is the PPOC web JPEG at 514×640 for the
  whole card. LOC's high-resolution file sits behind
  endpoints that refuse this agent (the JSON API and the
  /pictures/ route both returned 403; the standing
  instruction is not to retry them in any form). LIVE ROUTE
  LEFT: the parent agent's real browser may reach the LOC
  item page / image service where this agent cannot; if the
  high-res file measures as the web copy suggests, the swap
  is a small follow-on round (pool record, face box, re-aim,
  stills, preflight).
- Bell cabinet-card original of the SAME sitting
  (LCCN2001696910, 2759×4096): same bust geometry (head
  ≈ 0.375 of the photo area). No gain.
- Sarony 1892 (cph.3a53297): head-and-shoulders, 787×1000.
- Gutekunst 1903 / NARA 518139: head-and-shoulders; also
  1903, not the period of the story.
- Bain "seated" (LCCN2014648289, 3029×3684): a tight bust —
  head ≈ 0.42 of height. Worse.
- Seated at desk (LCCN96525249 — already in the pool as
  photo-cleveland-2, 1536×1158): composition is ideal
  (landscape, full torso, desk), but it shows the elderly,
  white-haired ex-president (c.1908) — the wrong age for the
  February 1895 lead — and it is already used at cues 20–21;
  the no-repeated-image rule bars a second use.
- In his library (cph.3b04568, 1484×1120): a genuine seated
  full figure, but a Princeton retirement interior, face
  ≈ 0.09 of frame height — the end-zoom to the eyes would
  need ~4–5× magnification off a 1484px file; mush.
- Eastman Johnson's 1891 White House portrait (painting,
  3901×5290): seated, three-quarter, period-correct age,
  resolution ample — but a painting, not a photograph, and
  not an LOC holding; a medium change for the lead shot is
  an editorial decision above this round.
Verdict: no period-correct, production-resolution, fuller
photograph of Cleveland is obtainable through this agent's
routes; the hunt is documented, not asserted. E14_01 is
unchanged this round (the reframe round's state stands:
minimum-cover start, push 1.14, residuals recorded in
natural-framing-round.md). Decision for the parent/owner:
pursue the LOC high-res fetch of LC-USZ62-91490 via the live
browser, or choose between the desk photograph (age +
duplication defects) and the painting (medium change).

## Close-out
- Changed shots (shotlist diff, old vs new): E14_32, E14_33,
  E14_35, E14_51, E14_60 — exactly the five intended; no
  collateral change. Pool diff: the two credit fields only.
- Stills: the five shots' stills were deleted and
  re-rendered (228/228 present); E14_33, E14_35, E14_60
  finals frame-verified by eye in this record.
- still_preflight: PASS on every layer (validator, layout,
  layout 960×540, geometry, word_sync, assembly,
  window_gates, stills_pack, band_fit, face_overlap,
  face_stage). New record sha256
  9b9bf488d13bc26e27fde90063e59c2d1fea438dc7993793489cf66992900382;
  shotlist sha256
  641c49887e471b053b875f9151d0b65378921ed7c78698ea35a78905d997d5f9;
  pool sha256
  c64eea7aba17f579d4f89298972c8a6cb2a3bc0adfca9adb2c5195bf8cff30e4;
  stills pack sha256
  240af8be6181de19b48c3a4ecb5062c3309daea28ad0791f3e9a9b02d5d6c3c1.
- Per the owner order: no sample re-cut, no release-asset
  replacement, no seal amendment. Gate 5 proceeds from this
  record.
- Friction noted for the log: (1) a label's word count is
  priced into the final-value-hold gate — qualifier text on
  tight shots has a hard word budget; (2) "≈" is unmeasured
  in the frozen garamond700 metrics while "~" is measured —
  approximation marks must be chosen from the measured set;
  (3) a one-month event bar at a timeline's right edge cannot
  carry its label inside or beside — span events by their
  true life (signing → completion), not their instant.

## Addendum (2026-12-04) — B1 discharged: the four cards animate under NumberCard2 (lib-2.14)

The library root fix for R8-F4 landed on kit main and was
adopted here. The design authority is docs/DECISIONS.md on
main, "R8-F4 root fix: NumberCard2" (2026-12-04) plus its
same-day correction entry.

- **Mechanism**: NumberCard2 fits the value box to the
  count's widest enumerated string — the R8-F4 gate's own
  enumeration, now shared by the fit and the gate — so
  every frame the count can draw fits its plate by
  construction; a widest string that cannot fit at the
  minimum font fails closed at design time. The frozen
  NumberCard is untouched and NOT superseded (E14_33 and
  E14_54 keep counting under it legitimately).
- **Landing**: implementation main cd883ce, tagged
  lib-2.13, CI run 47438498541 green. The adoption stills
  then caught a defect no layout-level proof could see:
  lib-2.13's templates.tsx declared the NumberCard2 alias
  AFTER the TEMPLATES map that references it (temporal
  dead zone — "Cannot access 'NumberCard2' before
  initialization" at render). Repaired on main at d8908df,
  tagged **lib-2.14**, CI run 47440299716 green; the
  successor suite now carries a standing source-order
  proof for the whole TEMPLATES map. Lab-3 screen:
  SCREENED-CLEAN (lab-record.md, conditional on this
  adoption's preflight + mid-count verification — both
  discharged below, with one named exception).
- **Adoption on this branch**: cherry-picks 8c946bf
  (library) + fe2dcce (the TDZ repair); shots commit
  ae4e65d. E14_02 / E14_04 / E14_31 / E14_70 only:
  template NumberCard → NumberCard2, static values
  replaced by the original design's ASR-anchored counts
  (final_onset pattern, re-derived through the harness's
  anchors_for from the sealed ASR; the pre-amendment
  arguments were never committed, so they were re-derived,
  not restored verbatim): counts run 0 → final completing
  at the figure's spoken onset at 2.16s / 6.07s / 13.38s /
  5.31s shot-relative. Shotlist diff vs 03d5a63: exactly
  these four shots; the pool reproduced byte-identical.
  New shotlist sha256
  350273e6dc174eec27c32fd8e6b8a7124b6c05da6b19f27499ee12f88dc58fd8;
  pool sha256
  10a29074395ab77e4fef6e296b7bf3f742381434f0f8143351ceff9e623fbbdb
  (the Bell-swap pool, unchanged by this adoption).
- **Pin**: the episode-state record stays pinned to
  lib-2.12 — the machinery refuses mid-episode re-pins.
  The four cards render under lib-2.14 by cherry-pick, as
  recorded here; Gate 5's full_render record binds this
  addendum's shotlist.
- **Frame verification (mid-count)**: E14_31 rendered at
  shot-relative 4.0s shows $2,616,007 and at 8.0s
  $71,067,137 — true intermediates (the component's
  smoothstep at those times), both fully inside the
  widened plate; the final still shows $155,931,002
  inside its plate. The count animates; no frame can
  overflow by construction, and the R8-F4 gate verified
  the construction in the preflight's layout layers.
- **Collision note**: the B2 Bell-swap commit 03d5a63
  landed on this branch mid-adoption (same worktree) and
  its rebuild overwrote the adoption's first, uncommitted
  spec edits; the adoption was re-applied on top of
  03d5a63 and the shotlist diff above is measured against
  it. E14_01's stills were re-rendered to match 03d5a63's
  design before the preflight.
- **Preflight (2026-12-04, clean tree at ae4e65d)**:
  PASS on asr-binding, validator, layout (both
  resolutions), geometry, word-sync, assembly,
  window-gates (count_window=pass), stills-pack and the
  remaining layers — **except face-overlap, which FAILs
  on E14_01 alone**: "unregistered-face at frame 12 — a
  face on the composited stills matches no face derived
  from a registered backing asset". This failure is
  PRE-EXISTING and not the adoption's: the Bell-swap
  workstream's own preflight log
  (runtime/e14/scenes/preflight-bell-swap.log, run on the
  pre-adoption state) records the identical failure line.
  No adopted card is named in any failing layer. Because
  the preflight fails closed, **no new preflight record
  was written**; the packet's standing record remains the
  fix-round one (9b9bf488…). Gate 5 must not start until
  the Bell-swap workstream registers the swapped asset's
  face and a full preflight passes on the combined state;
  that fix belongs to that workstream (this adoption's
  brief changed no other shot, E14_01 included).
- Per the owner order: no new sample cut, no release-asset
  replacement, no seal amendment. B1 is discharged; B2 was
  resolved separately by 03d5a63.

## Addendum — E14_01 Bell cabinet-original swap closed (2026-12-04)

- **The swap** (commit 03d5a63): photo-cleveland is now the
  Bell cabinet-card original itself — Library of Congress
  LCCN 2001696910 (reproduction LC-USZC2-6237), the
  Wikimedia Commons master of the same item, 2759×4096,
  fetched in full and identity-verified by eye against the
  superseded asset (same sitting: Cleveland, face turned to
  his right, heavy moustache, bow tie, dark double-breasted
  coat). The pooled file is the full card — the photograph
  on its mount: head, shoulders, chest and torso; the
  mount's lower margin carries the photographer's imprint
  and the right edge is hand-lettered 'CLEVELAND - PHOTO -
  BUST', both disclosed in the pool identity record.
  Processed asset 2560×3801; every other pooled asset is
  byte-identical before/after (hash-diffed, 77 files). The
  superseded restored crop (LC-USZ62-6237) stands preserved
  under assets-original/ under a distinct name.
- **Face**: measured with the production enumerator — one
  face, box (0.2519, 0.2295, 0.5847, 0.5073), score 0.921.
- **Camera**: focal (0.38, 0.22); scale 1.00 → 1.022;
  tx −10 → −8 (the shot's established drift direction).
  Proven with the repaired gate's own assessor
  (zoom_framing_check): PASS — start fill 0.702, end fill
  0.717, asset share 0.266, the start window reaches past
  the face box top and bottom, dy −0.045. On the recorded
  face box the same path gives start fill 0.733 / end fill
  0.749 — under the 0.75 cap under both enumerations.
  Stills frame-verified by eye: start = the widest cover
  framing the card holds (head whole with backdrop above
  it, shoulders and collar at the frame's foot — the head
  alone is 0.353 of the card's height against a 0.379
  cover slice, so the chest's full depth cannot share the
  widest window); mid = the push under way, statement
  plates clear of the eyes; final = head-and-shoulders,
  eyes on the band, the face not filling the frame.
- **THE EXCEPTION (exactly one, named)**: check_render §E
  photo-motion floor (deliverable-spec
  photo_min_scale_travel 0.10, photo_min_camera_path
  0.14). This shot's camera path is 0.042 with scale
  travel 0.022 — below the floor. At the floor's minimum
  travel (scaleTo 1.10) the end face fill is 0.772 on the
  gate assessor's enumeration and 0.806 on the recorded
  face box, against the 0.75 cap: the two frozen constants
  collide on this asset and no legal authoring value
  satisfies both. RULING (coordinator, on the owner's
  explicit order for this shot — start from the full
  picture with the torso visible, zoom toward the eyes,
  face not filling the frame): the owner's order resolves
  the collision for this shot; a continuous push to the
  largest scaleTo that keeps the end fill ≤ 0.75 is not a
  static shot, so the floor's premise ('the shot reads as
  frozen') fails for E14_01. The exception is ONE-SHOT —
  E14_01, check_render section E, metric photo_motion,
  this camera only. It is NOT a spec change and waives
  nothing else. still_preflight carries no travel check,
  so nothing in the preflight below is waived or
  adjudicated; the exception binds at Gate 5, where §E
  runs, and its release goes through the hardened
  adjudication path (adjudicate_run_record.py) citing
  this addendum, the ruling, and the measured collision.
- **The face-overlap failure the adoption addendum left
  open is discharged**: the corroborated
  'unregistered-face' event on E14_01 was a detector false
  positive on the card's hand-lettered edge inscription
  (event 1502.59, −8.4, 165.75, 258.54, score 0.646;
  viewed crop build/face-crops/E14_01-event.png, sha256
  b42b458c8d90aa5b5f51f0bef26744cd04f6a479853be3212372
  29626d37778c). A false_face adjudication row (F-1b)
  stands in face-adjudications.json (14 rows, sha256
  58db4b563ae7…): the gate's own gate-fixed re-detection
  over the event's raw preimage (2256.33, 508.91, 220.8,
  344.39) finds no face. Cleveland's registered face is
  protected; max plate coverage 0.0793.
- **Preflight (2026-12-04, on the combined state — the
  swap commits and the NumberCard2 adoption commits)**:
  PASS on every layer (asr-binding, validator, layout,
  layout 960×540, geometry, word-sync, assembly,
  window-gates, stills pack, face-overlap). New record
  sha256
  8c9e26f527122737b322e5f520366097cc4c45106434e7d809e63f51a999182a,
  binding shotlist
  350273e6dc174eec27c32fd8e6b8a7124b6c05da6b19f27499ee12f88dc58fd8,
  pool
  10a29074395ab77e4fef6e296b7bf3f742381434f0f8143351ceff9e623fbbdb,
  stills pack
  48fccfaf9ef807e5578d10d788b811aa63158e170b285fe8ef570f6b76782856,
  data
  e5b690a110c5ff0dd8fdd7fdce07891f55a67ed91e831d704d54e2b557e67e20.
  This record supersedes the fix-round record (9b9bf488…)
  as the packet's standing preflight record; Gate 5's
  full_render record binds this one.
- Per the owner order: no new sample cut, no release-asset
  replacement, no seal amendment. E14_01 sits inside
  sample window A, so the sample on record still shows
  the superseded crop; under the owner's Gate 5 order for
  this episode the full render goes to private YouTube
  for his whole-film viewing instead of a new sample.
