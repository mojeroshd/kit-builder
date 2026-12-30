# E35 Pre-Render Package — Social Security / Ida May Fuller

Status: shotlist + stills + preflight DONE 2026-12-29. STOP: no render,
no upload, no external review in this task. Next step is the parent
agent's call (Neon pre-render review, then Render #1).

## Locked packaging
- Title: She Paid $24 Into Social Security. It Paid Her for 35 Years
- Hook: In 1940, Ida May Fuller got America's first Social Security
  check — she had paid in just $24.75, and the checks kept coming for
  thirty-five years.
- Thumbnail: INTERIM typeset only (`publication/thumbnail.jpg`,
  1280x720, proof in `publication/thumbnail-proof.json`, text
  "$24 -> $22,888" over the FDR signing photo). NOT a Flow generation;
  Flow Nano Banana thumbnail still to be produced before publishing.
  No stand-in is labelled as Ida May Fuller anywhere.

## Narration and mix
- 96 cues, `runtime/e35/scenes/cues.json`; narration master 538.17s,
  seam 266.8–268.22s (1.42s), last spoken word ends 536.3s.
- Mix: `runtime/e35/samples/mix-mastered.wav`, 543.17s
  (master + 5s EndCard), sha256
  `0247b0e324745aa6e56dec5cf14ea519f915640064de0a84926c96eb90d23b3a`,
  music REL -13.86 dB, master -14.63 LUFS.

## Shotlist stats (47 shots = 46 narration + EndCard)
- Photo shots 21/46 = 45.7% (cap 55%); 28 unique assets, no repeats.
- Templates: PhotoCard 19, PhotoFull 2, NumberCard2 6, QuoteCard 5,
  KineticStatement 3, AreaCompare 3, WaterfallChart2 2, UnitGrid2 2,
  DocPage 1, TimelineChart2 1, AnimatedLineChart 1, MoneyFlow2 1.
- Transitions (4): E35_07 dissolve, E35_24 wipe, E35_34 dissolve,
  E35_45 wipe.
- Motion: camera_path E35_02 (Ludlow aerial), parallax E35_07
  (dust storm, generated layers).
- DocPage E35_10: Social Security Act as enacted, Statutes at Large
  p.637, Sec. 804 employer tax 1%, highlighted `band_derived` passage
  (binarized excerpt crop, not a full page).
- Assetless black-gold QuoteCards: E35_40, E35_43, E35_46.
- EndCard NEXT = ENRON (catalogue queue head, unproduced).

## Charts exact to narration
- $24.75 paid in (gold) vs $22.54 first check (teal), AreaCompare;
  waterfall PAID IN $24.75 -> COLLECTED $22,864.17 (teal) ->
  LIFETIME $22,888.92. Paid-in bar near-invisible at honest scale,
  label readable. Derived claim C31 = $22,888.92 - $24.75.
- Ratios: 159.4 (1940, approximate, NumberCard + closing
  AreaCompare), line chart 1950 16.5 / 1960 5.1 / 2025 2.6,
  time-true x, zero-anchored y. 1940 kept off the line chart because
  its marker overlapped the 2.6 label at 540p.
- Scale 2025: 185M covered workers vs 70M beneficiaries.
- MoneyFlow 6.2% worker + 6.2% employer -> 12.4% combined (teal).
- Wage cap $184,500 (2026); average benefit $2,093.06; reserves
  $2.56 held end of 2025 (unit/context in label).
- 2025 waterfall in $ billions (validator has no trillion scale):
  INCOME $1,450B gold, SPENDING -$1,610B rust, GAP -$160B
  (derived claim C32). Rust/red is cost/spending only; teal/green is
  paid/collected; gold neutral.
- Trustees partial, never zero: UnitGrid2 78/100, "FULL TO Q4 2032 ·
  THEN 78% STILL PAYABLE"; combined 83/100, "FULL TO Q3 2034 · THEN
  83% STILL PAYABLE", source notes combined funds need a change in law.

## Gates (re-checkable pointers)
- Validator PASS (exit 0): "47 shots, 96 cues covered exactly once,
  28 unique assets, all text within limits, all holds satisfy D6";
  verdicts in `build/validator-verdicts.json`.
- still_preflight PASS (exit 0, `--source production`): all core
  layers PASS including face-overlap and zoom-framing; record in
  `build/preflight-record.json`, full output in
  `build/preflight-output.txt`, run log `build/preflight-runs.jsonl`.
  Only advisory: window_gates first_reveal FAIL (3 findings),
  recorded, non-blocking under the six-gate rule.
- Stills: 141 (47 shots x start/mid/final) in
  `runtime/e35/scenes/stills/`; contact sheets viewed in full:
  `runtime/e35/sheets/all47-sheet-0.jpg` … `all47-sheet-3.jpg`.
  Every on-screen string proofread on the sheets.

## Identity and honesty rules applied
- No Ida May Fuller photograph exists in the pool; no stand-in is
  labelled as her. Ludlow is a modern aerial captioned as her
  hometown today; the Act/check story is carried by graphics,
  KineticStatement over the Act title page, and the DocPage.
- Modern photos honestly captioned: Ludlow today, SSA office 2011,
  SSA HQ Baltimore, Mid-Atlantic SSA center (sign cropped out because
  the card plate covered it; building/tree remain), Seattle rally
  2013, retired couple Lisbon 2011.
- Rejected pool material: 1943 card with a real SSN visible;
  2025 Trustees cover/highlights (narration uses 2026); USAID-branded
  warehouse; Townsend images (not narrated; the Townsend car is used
  once as a dimmed QuoteCard backdrop E35_38 with no Townsend label).
- Perkins/Eleanor 1961 image illustrates the disability-fund line; it
  is not a 2100 projection visual. Brochure/document backing text is
  partly covered by plates in places; headline text stays readable.
- Claim ledger gained derived C31/C32 and a `claim_value` column;
  banned-claims gained machine patterns (investment-return,
  checks-stop and fraud patterns deliberately omitted because the
  narration refutes those ideas verbatim; they stay judgement-only).
- TTS journal had no ACCEPTED master row; a factual ACCEPTED row was
  appended at shotlist stage so preflight could bind the sealed
  narration master (see `build/tts-journal.jsonl` note).

## Risks for review/render
- E35_34 tree dominates the frame (building partly behind it).
- E35_38 backdrop sign text is partly legible behind the quote plate.
- Ratio line chart excludes 1940 (shown separately, approximate).
- Thumbnail is interim typeset, not Flow; produce Flow thumbnail
  before publishing.
- Advisory first_reveal findings remain (non-blocking).

## Neon pre-render fix sweep (2026-12-29, fix-first 11 items)
Verified each item on script/audio/stills; real defects fixed class-wide:
- Check number now spoken "double-zero, triple-zero, zero-zero-one"
  (was ambiguous grouping); arithmetic corrected: her $24.75 share was
  LARGER than one month of the $22.54 benefit (was "smaller").
  Part 1 narration regenerated once (275.06s, ASR-verified, no prompt
  leak); Part 2 unchanged. New master 546.43s, seam 275.06-276.48s,
  master wav sha256 54f6bb7cb2e00f6f…; mix 551.43s, REL -14.19 dB,
  -14.65 LUFS, mix sha256 c891cffaa207dec2…. No trailing bleep/artifact
  measured at either part end; part loudness matched (-0.18 dB P2 gain).
- $2.56 card: value "$2.56", label "TRILLION · RESERVES END OF 2025",
  reveal on "surplus" (was unit-less and revealed on "decades").
- Waterfalls: E35_21 title "PAID IN vs LIFETIME COLLECTED", step
  "THE REST $22,864.17"; E35_33 step "PAID OUT -$1,610B" (formatter
  binds the signed delta; label now says money out).
- MoneyFlow Sankey (disconnected target) replaced: E35_29 AreaCompare
  "PAYROLL TAX TODAY · 12.4% COMBINED", WORKER 6.2% / EMPLOYER 6.2%.
- Taxes TimelineChart (empty placeholder boxes) replaced: E35_11
  Frances Perkins PhotoCard "TAXES FIRST, BENEFITS LATER",
  "1% + 1% · FIRST $3,000 OF WAGES", claim C07 bound.
- UnitGrids 78/83: final states verified exact (78/100, 83/100);
  reveal stays word-synced to the spoken percent (early reveal fails
  the word-sync core gate), fill completes ~2.2s after the word.
- $2,093.06: label "NOV 2026 · AVERAGE BENEFIT / MONTH", reveal on
  spoken "average".
- Lisbon 2011 couple replaced: E35_19 retired coal miner, Rhodell WV
  1974 (Jack Corn, public domain), captioned as such.
- 1961 SS card replaced: E35_09 Edwin E. Witte, January 1935
  (public domain), "NOT A SAVINGS ACCOUNT".
- E35_01 label order fixed: "PAID IN · CHECKS FOR 35 YEARS".
- Portrait pad offsets for Witte/Perkins/miner put eye lines at frame
  centre (zoom-framing gate); stale face-adjudication rows removed/
  corrected. Templates now: PhotoCard 20, PhotoFull 2 (22/46 = 47.8%),
  NumberCard2 6, QuoteCard 5, AreaCompare 4, KineticStatement 3,
  WaterfallChart2 2, UnitGrid2 2, DocPage 1, AnimatedLineChart 1.
  28 unique assets, no repeats. Captions regenerated from locked text.
- still_preflight PASS exit 0 (`--source production`), all core layers
  PASS; only advisory window_gates first_reveal (4 assetless
  NumberCard holds: E35_14/28/30/32), non-blocking. 141 stills
  re-rendered, contact sheets viewed in full.
