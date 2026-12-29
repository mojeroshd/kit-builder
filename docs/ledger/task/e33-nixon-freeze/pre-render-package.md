# E33 Nixon Freeze — Pre-Render Package

STOP before render. Parent runs the 4-account pre-render review.

- Branch: `episode/e33-nixon-freeze` from `origin/main` `d1d12c06`
- Title (59 chars, owner-locked): Nixon Froze Every Price in America. Then Shelves Went Empty
- Thumbnail text: FROZEN BY LAW (interim typeset in `publication/`; Flow final not generated)
- Hook: exact locked hook as cue 1. Gold window: one sentence only.
- Script: 1591 words, 106 cues (Part 1: 784 words / 291.64s; Part 2: 807 words / 302.20s)
- Voice: Charon, `gemini-3.8-flash-tts`, style "Investigative, conversational"; ASR check passed, no prompt leak. Seam silence 1.42s at 291.64–293.06s, music bridge in mix.
- Narration master: 597.46s. Episode with silent EndCard: 602.46s.
- Mix: AETHER – Density & Time, then LITE BRITE – Density & Time crossfaded (cleared music-bank-v1 only). REL -13.68 dB (target -13.83 ±1.0), LUFS -14.73 (target -14.5), true peak -1.59 dB. Mix MP3: `runtime/e33/samples/mix-mastered.mp3`
- Claims: C01–C26 in `claim-ledger.csv`, primary sources (15 Aug 1971 address, EO 11615 Federal Register pp.15727–15728, BLS CPI, Cost of Living Council / Phases I–IV to 30 Apr 1974, Jun 1973 second freeze, 1973 beef/poultry shortages). Approval distinguished: ~75% backed the package; Gallup freeze-specific 68% approve / 11% disapprove. Causality hedged; banned claims in `banned-claims.json`.
- Shots: 52 (51 narration + silent EndCard). PhotoCard 30, NumberCard2 5, KineticStatement 3 (chain/web/loop), AreaCompare 3, TimelineChart2 3, QuoteCard 3, AnimatedLineChart 2 (CPI trend), DocPage 2 (EO 11615 both pages, full margins uncropped). 32 unique assets, no repeats (dHash min pair distance 4: connally/hens, distinct subjects).
- Validator: PASS (52 shots, 106 cues exactly once, 32 unique assets).
- Still preflight: INCOMPLETE at face-overlap — 3 findings, all QuoteCard `no_raw_backing` (E33_39/41/50, quotes have no photographic backing; backing reuse fails validator no-repeat). All other layers PASS (validator, layout, geometry, word-sync, assembly, chart-plate-margin, photo-motion, spec-parity, stills pack, audio-denylist). Zoom-framing core FAIL recorded (10 findings: false/printed faces on dollar/steak/gas-pump/chicks, eye-target on Nixon-joint/Connally/SOTU portraits). EndCard advisory FAIL NOT_NEXT_IN_QUEUE (generic NEXT EPISODE, catalogue stale). Runs in `build/preflight-runs.jsonl`.
- Contact sheets (all shots): `runtime/e33/sheets/all52-sheet-*.jpg`; stills `runtime/e33/scenes/stills/` (156 probes).
- EndCard: silent, generic NEXT / NEXT EPISODE — catalogue queue after E33 is stale/unclear, no confirmed E34.

## Known risks for reviewers
- Modern stand-ins: supermarket/checkout/apartment/eggs/tractor/dollar images are modern, some foreign signage visible despite crops.
- Boycott photo (Aug 1973, Jewel Food Store) is grape-lettuce boycott, captioned generically "BOYCOTTS · 1973", not meat.
- Dead-chick image at cues 100–101 is graphic; live chicks used at cue 70.
- Burns (1955) and Shultz (later) portraits are not 1971–73 appearance; Nixon Congress photos captioned without claiming White House address location. White House / Capitol / Treasury / Fed Board (DC) landmarks exact; Chicago Fed quote carries no DC Fed image.
- DocPage passage band: measure_text_block --passage returned INCOMPLETE (neighbour ink interleaves) on the Federal Register page, so both EO pages show whole-page with caption, no highlight band. Text block measured and recorded in pool.
- Shot 72–73 uses Federal Reserve Board building for "empty shelf" beat (asset gap); caption is thematic, not institutional.
- Cattle and poultry-farm images are distant/weak.
- Voice seam quality and TTS pronunciation not yet independently reviewed — 4-account review to judge on mix MP3.
- Thumbnail is interim typeset only; Flow Nano Banana final not generated in this package.
- QuoteCards need unique backing assets or template change before render to clear preflight face-overlap INCOMPLETE; zoom-framing findings need focal/asset fixes or adjudication.

## Fix round after 4/4 fix-first pre-render review (2026-12-29)
- Shots rebuilt: 57 total (56 narration + silent EndCard), 51 unique assets, no repeats. Photo 36/56 (64%).
- Modern/foreign supermarket, checkout, currency, tractor, harvester, apartment, eggs, steak, Fed-building and flag-crop shots replaced with period US images (Documerica/NARA 1971-74 supermarket, checkout, butcher, grocery, Texas tractors, Palo Verde wheat harvest, Nebraska hen-house, Black Angus ranch, Portland no-gasoline Nov 1973), each viewed, licence bound to original Commons source page.
- Graphics: unique faceless backing for Kinetic/Number/Timeline/Quote (Treasury/Capitol/Eccles/White House lawn/Chicago Fed exact building/dams/cash register/butcher shelving/supermarket exterior/apartment city/street vehicles/bottles store); long blank shots split (8% number, gap kinetic, Phase Four quote, postponed-increases number removed); timeline spans/labels corrected (Phase One Aug-Nov 1971, Phase Two Nov 1971-Jan 1973, second freeze Jun-Aug 1973, beef ceilings off Sep 1973, authority expired 30 Apr 1974); loop causation caption HOARDING MADE IT WORSE.
- CPI timing: first chart now 1968 4.2% / 1969 5.5% / 1970 5.7% (BLS annual averages, claim C04 updated); no 1972 value shown during 1971 narration.
- Credits fixed class-wide to exact photographer/institution; no duplicate unknown-author, licence-only or generic credits.
- Narration unchanged (no TTS regeneration); captions unchanged.
- Validator PASS (57 shots, 106 cues exactly once, 51 unique assets).
- Still preflight PASS all core layers (validator, layout, geometry, word-sync, assembly, window-gates, chart-plate-margin, photo-motion, spec-parity, stills-pack, face-overlap, zoom-framing, endcard, audio-denylist). Record: build/preflight-record.json.
- EndCard NEXT / AMERICA'S DEBT / TIME AND LEDGER per series catalogue queue head (catalogue may be stale; no E34 owner-confirmed in this package).
- Disclosures: boycott photo is Aug 1973 Jewel grape-lettuce boycott captioned BOYCOTT PICKET 1973 (not meat); live chicks modern but period-neutral, no signage; Chicago Fed/Treasury/Capitol/Eccles/White House lawn backing photos are modern exact-landmark exteriors; several Documerica grocery/butcher images dated Jul-Oct 1974 (after controls ended Apr 1974), captions do not claim earlier dates; thumbnail still interim typeset, Flow final not generated.
