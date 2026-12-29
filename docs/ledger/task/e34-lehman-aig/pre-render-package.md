# E34 pre-render package — STOP before render/upload/review

Episode: E34 Time And Ledger
Title: Washington Let Lehman Die. Then It Saved AIG in a Day (53 chars)
Thumbnail text: LEFT TO DIE
Hook (verbatim opening): On September 15, 2008, America let Lehman Brothers collapse — the next day, it committed $85 billion to save AIG. Why one, and not the other?
Branch: episode/e34-lehman-aig (from origin/main d1d12c06)
Worktree: ~/workspace/studio-work/kit-wt-e34

## Text / voice
- Script 1518 words, 105 cues; claim ledger C01–C19; banned-claims.json present.
- Narration gemini-3.8-flash-tts, voice Charon, style "Investigative, conversational", two parts 267.46s + 297.01s, seam 267.46–268.88s, master 568.09s, last spoken word 565.72s.
- Narration master mp3 sha256 0d96b1bbbadd4473cb2bf12c3da9e01ae84b1d557aa922d2001faa82d32b5a04; wav sha256 22ea2844d04a6b02846c15554949c6931b7518bafd550726924644cdb4cf3704.
- ASR aligned; narration-alignment.json sealed (1481 tokens).
- Captions build/captions.srt, 105 cues.

## Shotlist
- 53 narration shots + silent EndCard = 54 shots; 105 cues covered exactly once.
- PhotoCard/PhotoFull 28/53 = 52.8% (cap 55%).
- Templates: NumberCard2 6, AreaCompare 6, KineticStatement 3 (web/chain/loop+fray), QuoteCard 3 (E34_09 assetless), DocPage 2 (band_derived, passage lines [9,9] and [7,7], view [0,0,1,1]), MoneyFlow2 1, MapShot 1, SlopeChart2 1, AnimatedLineChart 1, ShareDonut2 1.
- transition_in: E34_10, E34_24, E34_36, E34_44 (dissolve 0.6s, reveals delayed past transition).
- camera_path E34_02; parallax E34_28 (e34-bofa-l0/l1.png, push 0.7, layers generated in front project).
- Pool 42 assigned unique assets, no repeats; licences bound to original Commons/GPO source pages in pool.json.
- Validator: ADVISORY FAIL 1 (E34_39 DocPage push-in repeats E34_38; pan/pull variants are unrepresentable on these bands — measured and rejected by the layout), exit 0. All other validator checks pass.
- Stills: 162 probe stills (54 shots x start/mid/final) in runtime/e34/scenes/stills; contact sheets runtime/e34/sheets/all53-sheet-0..4.jpg, all viewed.

## Mix
- runtime/e34/samples/mix-mastered.mp3 (573.09s incl. 5s EndCard), sha256 b5f14b229e104c71c9e06ee4f37e24bbe4280b554329b303c21f721bd90da14c; wav sha256 7150e8847a02115df94c509e9d6a1495b06c4c3125cae552dc417ee399aa5753.
- Music: cleared music-bank-v1 rotation E34, EBB - Density & Time (880.38s, covers episode; note same track name as E28 pick — rotation order for E34 starts with EBB). No SFX/horn.
- Measured iter2: REL -14.10 dB (target -13.83 ±1.0), LUFS -14.74 (target -14.5), TP -1.59 dB. Seam bridge +6dB over 267.46–268.88s, duck by 271.28s. Record build/mix-record.json.

## Thumbnail
- publication/thumbnail-interim.jpg 1280x720 LEFT TO DIE, previews 320x180 and 160x90 (jpg + proof pngs), thumbnail-proof.json produced by thumbnail_contract.py proof.
- Interim typeset only: Flow/Nano Banana generation NOT done (subagent has no live browser). Final Flow thumbnail still owed before upload.

## Preflight (build/preflight-output.txt)
- PASS: asr-binding, validator, layout (1920 + 960), geometry, word-sync, assembly, window-gates (first_reveal advisory), chart-plate-margin, photo-motion, stills pack, band-fit, audio-denylist.
- Advisory: spec-parity 5 NumberCard caption fields not drawn by layout; window first_reveal.
- INCOMPLETE face-overlap (exit 3, no record written): E34_09 no_raw_backing (assetless QuoteCard required by brief — structural), E34_53 resolution_limited (Bush 19 Sep 2008 source is only 515x352 on Commons, verified on file page).
- Zoom-framing core findings recorded: E34_01 crowd edge face out of frame at end state, E34_44/E34_53 eye-target unreachable. Viewed stills show faces clear of plates; these are framing-model findings for reviewer/owner decision.
- EndCard FAIL NOT_NEXT_IN_QUEUE: SOCIAL SECURITY is not in docs/series-catalogue.json (catalogue stale: in_production E23, queue America's Debt/Bretton Woods). Catalogue/owner fix required before render; EndCard kept per owner brief.

## Risks / reviewer attention
- AIG protester sign reads "WALL STREET MADOFF WITH MY TAX $$$" (2009 protest photo, E34_44).
- Fannie HQ photo carries both Fannie/Freddie line (no exact Freddie HQ found); several exact-landmark backing photos are modern (AIG HQ 2016, NYSE facade, White House, Capitol dusk, Goldman/Citi towers).
- MapShot shows USA only under "BANKS IN AMERICA AND EUROPE" label (narration line).
- DocPage E34_39 band highlights SEC. 115 heading; the $700,000,000,000 line is visible lower on the same whole page but could not be band-derived (neighbour ink).
- Claim sources weaker than primary for Valukas leverage/Repo 105 (Wikipedia examiner-report page), Dow 504 (Invertopedia), Dow closes C19 (mypivots market record), AIG CDS (FCIC testimony PDF).
- Music EBB repeats E28 track name per E34 rotation order.

## STOP
No render, no upload, no external review dispatched. Next steps for parent/owner: catalogue EndCard fix, Flow thumbnail, 4-reviewer pre-render gate, then render decision.
