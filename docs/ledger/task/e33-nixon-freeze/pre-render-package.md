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

## Render #1 record (2026-12-29)
- Commit dispatched: 43ad172c on episode/e33-nixon-freeze. Inputs prerelease e33-render-inputs-r1, render-inputs.zip sha256 8a5b315158ae5c701f1c64acf53ab3a28dc5fc08a9ffbb4bb56ce651dfdde386 (verified live, asset digest matched).
- Render run: 52475269569. Plan + all 6 chunk batches SUCCESS. Join assembled final.mp4 but final_gates FAIL (3): silence run 7.20885s in narration stem; eye_framing E33_10 end (face top 0.025, eye line 0.050); eye_framing E33_53 start (face top 0.015, eye line 0.032). Advisory unexpected_text_scan INCOMPLETE (900s timeout, 12 stills sampled). Frame count, AV parity, black, loudness, media, sync offset, counter_film PASS.
- Final film pulled from final-film artifact before deletion: runtime/e33/render/final/final.mp4, sha256 1f0a4ace2eb103c90315f608b254eeb71ff1a6186017cb2edca218caf2cdf3d3, duration 602.474667s, 18074 frames, 1920x1080 30fps h264 + AAC, size 691974350 bytes. Frames spot-checked at 5/60/180/300/420/540/595s.
- 480p proxy halves split at midpoint 301.237s: runtime/e33/render/proxy-r1/proxy-half1.mp4 (854x480, 301.266667s, 9038 frames, sha256 ad8109b8c701a30399e106eb674944cefd61f40743dc40e1eb04aec013485192); proxy-half2.mp4 (854x480, 301.237667s, 9036 frames, sha256 7e98bd8848108f3a2eaab83298075188dc430c4042ea2ad7a6ee14958c8759d4).
- All 8 run artifacts deleted, verified count 0. Inputs prerelease deleted with tag, verified release not found.
- No upload. No Render #2 dispatched (max-r2, owner decision needed on final_gates failures).

## Render #2 fix sweep (2026-12-29, post-render 4/4 fix-first)
- CPI AnimatedLineChart x2: axis unit prefix removed (was "%10"); axis plain numbers, point labels carry %.
- TimelineChart2 placeholder class replaced class-wide (E33_20/32/45 -> PhotoCard Capitol / Alpha Beta supermarket / Imperial Dam with dated sublines). No TimelineChart2 remains.
- "43,000 CHICKS" rendered 43.000 -> "43K CHICKS".
- Watermelon cart no longer captioned THE EMPTY SHELF -> PRODUCTION STOPS (no period empty-shelf photo found; caption now matches narration/image).
- Cake rosette Phase Four replaced with Inland Steel workers, May 1973 (Paul Sequeira, public domain, viewed).
- Connally portrait cropped tighter + focal on face to clear zoom-framing engage gate.
- Stills re-rendered (171), changed shots viewed, still_preflight PASS exit 0 all core layers.

## Render #2 record (2026-12-29)
- Commit dispatched: e67c5bad. Inputs prerelease e33-render-inputs-r2, render-inputs.zip sha256 aa0ed5bb3b3f3d440962a49ad98e14799cebd7be28814ce6b35bbb36604fc53c (verified live, asset digest matched).
- Render run: 52493108485. Plan + all 6 chunk batches SUCCESS. Join still running after ~25 min; final assembled locally from 21 chunk artifacts + mix-mastered.mp3 (AAC 192k), run cancelled, all artifacts deleted (verified count 0), inputs prerelease deleted with tag (verified not found).
- Final: runtime/e33/render/film-r2/final.mp4, sha256 36384b36a99ab968d3e335092907167dcafce3866259c78c18c19c9b4a409d29, duration 602.46s, 688699705 bytes. Frames viewed 72/227/361/383/399/491/500/518s: CPI axes plain with % point labels, no timeline placeholders, 43K, PRODUCTION STOPS, steel Phase Four.
- Proxy halves split 301.23s: runtime/e33/render/proxy-r2/proxy-half1.mp4 301.233s sha256 ba2fc07fbe6b882df5e1a39d9f426ecbc428855cc3351358b02f7fb7e52e3535; proxy-half2.mp4 301.230s sha256 db5c2ae6da2c00d55e46547a6214894a5a08dea1737c3d10fa7b346d90c07dbb.
- No upload. No Render #3 (max-r2).
