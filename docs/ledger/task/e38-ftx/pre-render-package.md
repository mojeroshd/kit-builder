# E38 FTX — pre-render package (STOP: no render, no upload)

Status: pre-render package complete. Next step is the Neon High
pre-render review (sole reviewer, "Deeper analysis -> Neon",
"Thinking level -> High") on this package before any render.
No render was dispatched and nothing was uploaded.

## Locked packaging
- Title: FTX Customers Were Offered 118%. He's in Prison (47 chars)
- Thumbnail text: PAID BACK? — interim typeset thumbnail
  `publication/thumbnail.jpg` 1280x720, sha256
  0a2bfdf84254bd059ca2c76ec66aebfe7317bec3d71858f7698738ae4ec8e511,
  focal 59% (>=40%), proof `publication/thumbnail-proof.json`,
  legible at 160x90 preview. Google Flow Nano Banana 3 x4 final
  thumbnail still owed before publishing.
- Hook (cue001 verbatim): "FTX customers were offered 118% of
  their money back — so why is Sam Bankman-Fried still serving
  25 years in prison?"
- EndCard NEXT: SILICON VALLEY BANK (catalogue queue head after
  FTX in_production), silent 5s after narration master end.
- Slot: Thu 2027-01-14 16:00 America/New_York (packaging.md).

## Script / claims
- 96 cues, 1423 words, 6 chapters x16 cues (script.md,
  narration.md). 46 claims (claims.md, claim-ledger.csv).
- 118% kept as the May 2024 projection for 98% of creditors by
  number; main classes 105% cumulative by 2026-07-31,
  convenience 120%; petition-date frozen dollar claims paid in
  cash; $65B is a borrowing limit, not theft; Anthropic estate
  sale 2024 ~$1.34B gross; Salame not customer-fund theft;
  fraud judged at the taking.
- claim-ledger.csv claim_value column extended with designated
  binding values (derived sums/scalings noted in-row) so the
  validator binds every displayed figure.

## Narration / mix
- Charon, gemini-3.8-flash-tts, style "Investigative,
  conversational", two parts (cues 1-48 / 49-96), seam
  295.49-296.91s masked by music bridge. ASR matched 96/96 cues.
- Master mp3 579.29s sha256
  0b831b52696d7a3835acac0b957dad90b4337ffc214285c1c819f78827dc066c
- Master wav sha256
  80b6d112eb1e85fe2d71a57d53b7af3bd1b51be6af73b8cb900512f726a6d6af
- Mix (music-bank-v1 rotation: Your Suggestions - Unicorn
  Heads, crossfade EBB - Density & Time) 584.29s incl. EndCard,
  sha256 c2c30ebd557a569304086e0a772efb7959e26a88e87af96b127e9f9805dcd2f5,
  REL -14.09 dB (target -13.83 +/-1.0), LUFS -14.78, TP -1.59.
  Record: build/mix-record.json. Runtime audio is gitignored.

## Shotlist (new format, main 653f224c)
- 90 non-EndCard shots + EndCard = 91; 96 cues covered once.
- PhotoCard 31 (34.4%), coded 59 (65.6%). Templates:
  PhotoCard 31, AreaCompare 8, WaterfallChart2 8, QuoteCard 8,
  NumberCard2 8, SlopeChart2 7, HeroObject 4, DualLineChart2 4,
  KineticStatement 3, MoneyFlow2 2, TimelineChart2 2,
  ShareDonut2 2, AnimatedLineChart 2, UnitGrid2 1.
- Opening HeroObject ledger (ftx-ledger, CUSTOMERS/ALAMEDA/
  ESTATE) animated tension in first 5s; 4 stages, 5 cumulative
  entries: OVER $8B TAKEN, OFFERED 118%, PAID 105%,
  ANTHROPIC SOLD $1.34B, CONVENIENCE PAID 120%.
- Visual events <=6.0s throughout (validator pacing PASS).
- 4 QuoteCard scan_chip document quotes (CFTC complaint x3,
  Ray declaration x1; court filings, public domain), quotes
  verbatim narration. One donut only; UnitGrid 98% (not 100%);
  no equal AreaCompare; 42 unique assets, no repeats.
- Hero photos >=1200px native crops only; low-res pool photos
  (02/03/10/11) used only as non-PhotoCard backgrounds
  pillarboxed at native resolution, never enlarged. Ellison has
  no licence-clear photo: name/diagram only.
- shotlist.json sha256
  b09918781b07d351b61a8390dc77bb1b3a8d10057e407b6232e32dc4fe86c804
  (note: hash of the shotlist as validated; rebuild via
  build/build_shotlist.py).

## Checks (pointers)
- Validator PASS (91 shots, 96 cues, 42 assets, D6 holds):
  build/validator-verdicts.json.
- Probe stills 273 (start/mid/final per shot) rendered from the
  frozen pilot; 8 contact sheets viewed, defects fixed
  class-wide (label fits, blank number holds, face framing,
  identity titles). Stills/sheets in runtime/e38 (gitignored).
- still_preflight PASS exit 0: build/preflight-output.txt,
  build/preflight-record.json (91 probes bound). Advisory only:
  spec-parity 6 (scan_chip field x4, MoneyFlow caption x2 —
  layout does not draw them), window-gates plate_lead/
  first_reveal advisory FAIL, recorded not blocking.
- Face adjudications: build/face-adjudications.json (86 rows).

## Caveats
- Interim thumbnail; Flow Nano Banana 3 x4 owed pre-publish.
- LUFS -14.78 vs -14.5 target (within mix iteration record).
- Several chart figures are derived designated values in
  claim-ledger.csv (sums/scalings of ledger rows).
- No Neon review yet; no render; no upload. STOP pre-render.
