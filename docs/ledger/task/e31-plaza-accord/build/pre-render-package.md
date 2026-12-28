# E31 Plaza Accord — pre-render package (2026-12-28)

Title: The Secret NYC Hotel Deal That Broke Japan's Economy (53 chars)
Thumbnail interim: THE PLAZA TRAP (1280x720, 320x180 + 160x90 previews viewed)
EndCard: NEXT / BLACK MONDAY / IN ONE DAY (silent)

## Fact-lock
- G5 communiqué 22 Sep 1985: 18 numbered paragraphs + 5 country statements,
  no numeric target, no page count verified. Script says "a short communiqué";
  never two-page memo, never "devalue" as the commitment (para 18:
  "some further orderly appreciation ... is desirable").
- Yen 240.10 (20 Sep 1985) -> 121.25 (31 Dec 1987): dollar roughly halved
  against the yen over 2 1/4 years (FRED DEXJPUS). Script wording matches.
- BOJ 2.50% 23 Feb 1987 held to 31 May 1989. Bubble causality hedged
  (multi-factor, Germany control case). Claims C01-C21 in claim-ledger.csv.

## Narration / mix
- Charon, gemini-3.8-flash-tts, style "Investigative, conversational".
  P1 241.67s + P2 325.83s, one attempt each, ASR zero prompt-leak.
- Master 571.32s wav sha256 438590c5ae19590af0a7af6a23f9ea746ef1fb691f30ba4b900d7e683da084c5
  (mp3 2fc356b63ffd0adf09ef8afa9209ae037e6ddcbe9423e180216b01a9de53425e), seam 241.67-243.29s.
- Mix 576.32s sha256 e51d721a0e1b190b9ffe86978e10d00cc88f9b57715bec864d851470ae95c3d0,
  REL -13.85 dB, LUFS -14.77, music Your Suggestions -> EBB (music-bank-v1 only).
- Review audio: runtime/e31/samples/mix-mastered.mp3
  sha256 97b52f7bde5d1c8d008203f7fa4ad9db84f3c3ffc8583883e60d0f542471552d

## Visuals
- 66 shots (65 + silent EndCard), 140 cues exactly once, 43 unique assets,
  licences bound to original Commons source pages in pool.json.
- Templates: PhotoCard/PhotoFull 40, NumberCard2 6, AreaCompare 6,
  AnimatedLineChart 4, KineticStatement 3 (chain / web land-loop / web ledger),
  DualLineChart2 2 (yen vs mark index; Japan vs Germany rates), DocPage 1
  (communiqué para 18, props.passage highlight), QuoteCard 1, MapShot 1,
  WaterfallChart2 1. MoneyFlow2 attempted, dropped (validator backing rule).
- Contact sheets (all 66 final stills): runtime/e31/sheets/all66-sheet-0/1/2.jpg
  sha256 348d4f34... / 1ca2e086... / 7ab4bcbf...
- Known visual risks for reviewers: modern photos of Plaza Hotel / BOJ /
  Bundesbank buildings captioned as place, not period photo; MapShot land
  shapes crude; E31_42 rates chart Germany line near axis; E31_63/E31_64
  NYSE floors similar (dHash 6).

## Gates
- validate_shotlist PASS (66 shots, 140 cues, 43 assets, D6 holds).
- still_preflight: validator/layout/geometry/word-sync/photo-motion/
  face-overlap/endcard/audio-denylist PASS; zoom-framing core FAIL
  (8 eye-target findings on padded portraits, same class as E30) and
  window-gates advisory first_reveal FAIL recorded in preflight-record.json.
  No other layer failed.

## Status
STOPPED before render per parent instruction. Awaiting parent pre-render
4-account review (Neon, Hydrogen, Helium, Qwen). Max-r2 after that.
Old E30 draft G_bDwvW-lVI: verified absent 2026-12-27/28 (videos.list
0 items, not in channel uploads); final RnC-pkEYpoU scheduled 2027-01-14.
