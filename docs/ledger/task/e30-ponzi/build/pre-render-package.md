# E30 Ponzi 1920 — Pre-render package (STOP: parent runs 4-account review; no render/upload done)

## Packaging (locked)
- Title: "The $20 Million Postal Loophole That Fooled All of Boston" (57 chars, ≤60 PASS)
- Thumbnail text: 50% IN 45 DAYS (locked; 4 tokens, over Phase 2 ≤3-word cap — deviation recorded in packaging.md, text unchanged per owner lock). Interim typeset 1280x720:
  `docs/ledger/task/e30-ponzi/publication/thumbnail-interim.jpg`
  sha256 `7f3734fc034025a5c566f866194c40a82e8b7b5a8d3d208cc40662d1529812bc`
  Previews `thumbnail-interim-preview-320x180.png`, `-160x90.png` — viewed, text readable at 160x90.
- Hook verbatim cue 1; cues 2-5 correct it ($20M headline estimate vs Supreme Court $9,582,000 in / $14,374,000 notes; Boston Post/Barron checked July 1920).
- EndCard: NEXT / PLAZA ACCORD (E31 catalogue queue head), silent, last shot E30_73, no cue_ids, starts 514.28s = 2.22s after last spoken word (512.06s).

## Script / claims
- `narration.md` sha256 `327c1831e98dc2efdc825fccb8ac1c7f22186d94e39918a60363af50edee666f`
  1,489 words, 129 cues, 7 chapters (hook / broke immigrant / coupon loophole / money arrives / somebody checks / August / prison, deportation, a name). Seam after ch.3, chapter card FIFTY PERCENT.
- `claim-ledger.csv` sha256 `75b204ce9045bd3a2ab8f9a919287c6de25aa01b6e5d1b1d52b1a10fc8aa60fc`
  Claims C01-C21 (IRC arbitrage, 50%/45d + 100%/90d, $150 capital, $1M/week, Barron 160M vs 27K coupons, Hanover Trust, arrest 12 Aug 1920, guilty plea Nov 1920, deportation 1934, death Rio 1949, $61 coupons, Pulitzer 1921). $20M treated as headline estimate only; no exact investor census claimed.
- `banned-claims.json`: $20M as exact court count, nobody checked, Ponzi invented the scheme, exact investor census, coupons cashable in bulk.

## Narration
- gemini-3.8-flash-tts, voice Charon, style "Investigative, conversational", two parts, ONE attempt per part, no 429 (journal `build/tts-journal.jsonl`).
- Part 1 197.33s sha256 `3fdda92c911dafcea036b1b2f52ab97f94f95167952916098e172e738efc8723`
- Part 2 313.13s sha256 `b0e29af414f01b43a4ea13e9bdc76be0b08cab6746eb80b497f37814542cf0a0`
- Master `runtime/e30/voice/narration-master.wav` 514.28s sha256 `8641b1585a4a1c1a513e2eb1d02459e3d49334ff55d2960eeb83e52cf4f2681e`;
  MP3 sha256 `ff09fd1b3fe816d1db853cdc5d4faa97c9e866bfc9e0e2828dcbe514a3c60047`.
  Seam 197.33-198.95s; last spoken word end 512.06s.
- ASR: zero prompt-leak both parts (no style text in transcripts); alignment sealed, 1,480 tokens.
- `build/captions.srt` (129 cues); `narration-alignment.json` sha256 `1350c0ff2d23b8a91c838402c118f433b43f5f346dd437f9aae87c29e1742f24`.

## Image pool
- `pool.json` sha256 `11674f326d915df841ccd77c4af9a84a95b03b04fd8a9dfadab94db5903536a7`
  57 pool assets, 57 assigned unique, every image visually inspected on labelled pool contact sheets (`runtime/e30/sheets/pool-sheet-0..6.jpg`) vs narration line/year; licence bound to original Commons/LOC source page: 53 public domain, 1 CC0, 3 own-work schematic maps ("generated in house").
- dHash no-repeat: min Hamming distance 2 (c074 School Street / c024 Taft padded portrait — different subjects, dark padding drives similarity); no duplicates, no similar-image repeats by eye.
- Assets: `runtime/e30/assets/` (57 prepared jpgs); candidates/metadata `runtime/e30/pool/` (144 candidates fetched, licence-filtered).

## Shotlist (Phase 2 gates)
- `shotlist.json` sha256 `da8afbb06a43890f831de5cbf8d56526da2974a80af00071e008d8dd0dc4366c`
  73 shots = 72 non-EndCard + silent EndCard; cues 1-129 exactly once in order.
- Mix: PhotoCard/PhotoFull 49/72 = 68.1% (≤70%), KineticStatement 5, NumberCard2 5,
  DocPage 4, MapShot 3, AreaCompare 2, TimelineChart2 2, ShareDonut2 1, QuoteCard 1.
  Distinct animated templates 8 (≥4); max single animated 5 (≤8 and ≤25% of 23 non-photo);
  no Kinetic back-to-back; no static Python jpg text/chart cards in PhotoCard;
  first 30s archival photo + Kinetic + NumberCard + DocPage stamp.
- Validator: PASS (73 shots, 129 cues exactly once, 57 unique assets, text limits, D6 holds).
- Manifests: `build/manifest.json` sha256 `435458941d37e2427d65c958a201471bf73f3bac29ebe88145bbf4319a20d925` (73 shots, 389 elements), `build/manifest-540p.json`.
- Project prepped: `~/workspace/studio-work/front-projects/e30-ponzi/06_FROZEN_PILOT`.
- Stills: `runtime/e30/scenes/stills/` 219 probe stills (start/mid/final per shot);
  all72 contact sheets `runtime/e30/sheets/all72-sheet-0/1/2.jpg` (24 each, final stills).

## Preflight (still_preflight, production source)
PASS layers: asr-binding, validator, layout (1080 + 540), geometry, word-sync
(acoustic onsets bound to accepted master), assembly, window-gates,
chart-plate-margin, photo-motion, spec-parity, stills-pack, audio-denylist.
OPEN (honest): face-overlap FAIL 48 findings (mostly E30_58 bank-run engraving
detector faces; also E30_48/E30_50/E30_56/E30_67 landmark/area);
zoom-framing core FAIL (E30_01/E30_32/E30_36/E30_48/E30_57/E30_62/E30_69
eye-target/face-out-of-frame under camera moves);
endcard NOT_NEXT_IN_QUEUE advisory on E30_72 (EndCard E30_73 itself silent/last/no-cues,
NEXT PLAZA ACCORD = catalogue queue head); first_reveal advisory.
Preflight exit 1, no record written. Parent reviewers: judge face/zoom findings
on all72 sheets; fix round may need plate/camera tweaks before render.

## Commits (branch episode/e30-ponzi)
- 17dbd141 text lock (script/claims/packaging/catalogue)
- 6fed3bf3 pool+shotlist+manifests+interim thumbnail
- 68907fda shotlist validator PASS
- final package commit: see git log

## Weak spots for reviewers
- Thumbnail text 4 tokens over ≤3 cap (owner-locked, recorded).
- $20M is headline estimate; script corrects to court count in cues 2-5.
- IRC coupon image (c114) is a later USPS specimen of the same instrument, captioned as the coupon itself; Fiume 1920 stamp (c016) illustrates postage, not Ponzi.
- Boston Post front pages shown are 1919/1922 issues (masthead/carrier), not the 24 July 1920 Ponzi page; captions name the paper/date of the story, not the issue shown.
- Schematic maps are own-work lat/lon plots (no coastline); labels/route only.
- Some carriers are period-generic (Montreal bank buildings, hospital ward, steerage) where no Ponzi-specific photo exists; each matches the spoken line's subject/year class.
- Interim thumbnail is typeset, not Flow-generated.

## Cap-3 update (merged origin/main 014cecc1 PR #21)
- Merge commit d4a61718 brings cap-3 (KineticStatement/TimelineChart2 ≤3) + SCENE-AS-EVENT docs.
- KineticStatement 5→3: E30_05 (cues 7-8) → WaterfallChart2 ($100 promise + $50 new money = $150 paid out); E30_71 (cues 126-127) → AnimatedLineChart (160M required → 27K exist). TimelineChart2 stays 2.
- Mix now: Photo 49/72, NumberCard2 5, DocPage 4, KineticStatement 3, MapShot 3, AreaCompare 2, TimelineChart2 2, WaterfallChart2 1, ShareDonut2 1, QuoteCard 1, AnimatedLineChart 1 — 10 distinct animated.
- Validator PASS (73 shots, 129 cues, 57 assets); manifests rebuilt (365 elements); changed stills E30_05/E30_71 re-rendered + viewed; all72 sheets regenerated.
- Preflight: same open face-overlap/zoom-framing/endcard-advisory as before, no new failures from changed shots.
