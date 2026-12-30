# E37 Bernie Madoff — pre-render package

STOP: no render dispatched, no upload. Next step is the Neon High
pre-render review (script, narration audio, visual contact sheet).

## Film
- Title: Bernie Madoff: The $65 Billion That Never Existed
- Thumbnail text: $65B NEVER EXISTED (interim typeset over the DOJ
  mugshot in publication/; Google Flow Nano Banana 3 x4 still owed
  before publishing)
- EndCard NEXT: FTX (unproduced future topic)
- Narration master: runtime/e37/voice/narration-master.mp3, 562.5s,
  sha256 be838e5c5e60435f5d41c0e899e9b103680ec475d59d1893d3105ea3a331d85a
- Narration WAV sha256 a95b88b7184ae7dbbfa4564423cf958bd23414c35a8c1b04f352c29da2c78ad4;
  seam silence 291.16-292.58s; mix 567.5s with 5s EndCard tail
  (build/mix-record.json). An ACCEPTED row binding the WAV master was
  appended to build/tts-journal.jsonl at shotlist stage so
  still_preflight could locate the sealed master.

## Shotlist
- 46 narration shots + EndCard (47 total), 96 cues covered exactly once
- Templates: PhotoCard 13, PhotoFull 1, AreaCompare 8, QuoteCard 8,
  NumberCard2 7, KineticStatement 3, TimelineChart2 3, DocPage 2,
  UnitGrid2 1
- Flat photo share 14/46 = 30.4% (Cinematic Floor cap 55%)
- Asset-backed runtime 341.9/562.5s = 60.8%; 26 unique assigned assets
- Non-cut transitions: E37_06 dissolve, E37_14 wipe, E37_21 dissolve,
  E37_29 wipe, E37_37 dissolve (5)
- camera_path: E37_06 NYSE facade, E37_13 Palm Beach, E37_29 MUI form (3)
- DocPage measured passage bands (measure_text_block):
  E37_25 House hearing title, E37_28 SEC OIG-509 DTC paragraph
  (build/doc-band-hearing.json, build/doc-band-oig.json)
- Asset-less black-gold QuoteCard: E37_46 (final lesson)
- Every chart/number figure claim-bound to claim-ledger.csv C01-C20
  with exact units; $64.8B always labelled paper/fictitious balance,
  never cash stolen; Picard 72.8% and MVF 93.7% shown as different
  denominators, never added; recovery figures never summed across
  Picard/MVF/Picower/JPMorgan.
- NumberCard shots start at their number cue after sheet review
  removed long blank matte holds (E37_09/34/36 restructured).
- Modern/substitute photos captioned with photo dates (NYSE 2024,
  Lipstick Building 2015, Palm Beach 2012, courthouse 2012, SEC 2009);
  undated house-arrest and Butner photos carry no photo date.

## Checks (2026-12-30)
- validate_shotlist: PASS — 47 shots, 96 cues exactly once, 26 unique
  assets, text fidelity 8 quotes, 0 adjudicated differences
  (build/validator-verdicts.json)
- still_preflight: PASS exit 0 — validator, layout (1080+540),
  geometry, word-sync, assembly, chart-plate-margin, photo-motion,
  spec-parity, stills pack, band-fit (2 banded), face-overlap,
  zoom-framing, endcard, audio-denylist all PASS
  (build/preflight-record.json, build/preflight-output.txt)
- Advisory only: window-gates first_reveal FAIL, 6 findings, recorded
  not blocking (six-gate rule; same class as E36)
- Contact sheets viewed, all 47 mid stills:
  runtime/e37/sheets/all47-sheet-0.jpg .. all47-sheet-3.jpg
  (141 stills in runtime/e37/scenes/stills/)
- Face adjudications: build/face-adjudications.json (42 rows);
  statue/crowd/pedestrian false-face crops fixed class-wide
  (nyse-facade, lehman-crop, palm-beach-crop)

## Pool caveats
- 13 kept source images + 17 detail crops + 2 document excerpts;
  nasdaq.jpg and markopolos-1981.jpg rejected (pool.md).
- CC photo credits are generic "Wikimedia Commons contributor" and
  source-page URLs were not carried into the pool: verify exact
  author strings/URLs before publishing.
- Detail crops derive from the kept sources; they are not
  independent sources.

## Neon High pre-render FIX FIRST — fix sweep (2026-12-30)
- Confession location corrected: apartment, not office (cue 36);
  both narration parts regenerated, Charon, master 562.5s,
  mp3 sha256 67e680674d036836b88d69b67eee33e85c218b70753b0b4ee115ec4dad7c06ca,
  seam 280.58-282.0s, ASR 96/96 cues. Picard respelling pick-ARD
  retained; voice pitch medians 94.7-119.4 Hz gradual, no speaker switch.
- Figures reconciled: allowed claims $20.3B (2,659 claims, Dec 2026)
  replaces stale $17.5B; Picower $5B inside Picard total, $2.2B +
  JPMorgan $1.7B inside Justice/MVF total, percentages different
  denominators, never added (claims.md, claim-ledger C01-C29).
- Blank cards / labels / visuals swept class-wide: 49 narration
  shots + EndCard FTX; PhotoCard 20, PhotoFull 1, AreaCompare 7,
  QuoteCard 7, NumberCard2 7, KineticStatement 3, DocPage 2,
  TimelineChart2 1, WaterfallChart2 1; flat photo 21/49 = 42.9%;
  27 unique assigned assets; transitions E37_06/17/24/32/46;
  camera_path E37_06/16/33.
- CC credits tightened: all 7 Commons sources verified by
  byte/pixel identity (Red Carlisle, Robert Scoble, Choinowski,
  Ryan Schwark, Volkan Yuksel, AgnosticPreachersKid, Ken Lund);
  exact author + licence + source_page_url in pool.json/pool.md.
- still_preflight PASS exit 0 (validator PASS, all layers PASS;
  advisory first_reveal only). Contact sheets all47-sheet-0..4
  viewed (150 stills). Next: Render #1 540p draft, halves-small
  for Neon High; no upload of the draft.
