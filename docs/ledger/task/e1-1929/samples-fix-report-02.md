# E1 Samples Fix Report — run -02 (2026-11-20)

**Release:** `test-e1-samples-20261120-02` (mojeroshd/Studio, prerelease,
redownload-verified). `e1-samples.mp4` SHA-256
`857a89374b87256b209ddaeaa1eaec5e0e7a8c35c00ab335677ffa27dff39ce9`,
3,536 frames (= plan exactly), −14.13 LUFS / TP −1.37. `e1-proof.mp4`
SHA-256 `8399c5ce23dbdc041ebeba69855bbd2bbbe7a6d8fb30562f4bd17b340e05bb99`,
943 frames (= plan), −14.18 LUFS. Endpoint per the owner's autonomy
suspension: corrected samples only — **no full render, no upload**.

Sources of the defects: owner's screenshots + owner's written review +
the Gemini full-video review the owner relayed. Each defect was first
adjudicated against frames of the shipped -01 reel; where a relayed claim
did not survive frame evidence, that is stated explicitly (V2).

Method notes: all four segments were re-rendered from ONE code state
(the -01 reel had been assembled from segments rendered at different
times from different code states — S2 predated the counter-fit fix,
which is part of how V3 shipped). Assembly is a stream-copy concat with
NO `-shortest` (E6 post-mortem) and a frame-count-exact check against
`data.ts`. Dense QC: 105 frames (every element's peak + mid-hold + a
2 s grid), 9 contact sheets, all reviewed; native-resolution crops for
the two counters the pixel scan flagged.

## A1 — SFX too loud / annoying — FIXED (rebuilt mixes)

Root cause beyond level: in-Remotion fixed volumes (0.30–0.85), no EQ,
no ducking, transient-heavy effects competing with the voice in 1–4 kHz.
The mixes are now built externally (`tools/build_mix_samples.py`,
E6 build_mix2 pattern) to the vetted new_13 targets and the compositions
play only the mix. Per-class EQ (impacts keep lows, 2.2/3.5 kHz cuts;
paper HP 250 + 3 kHz −9; coins LP 6.5 kHz + 4.5 kHz −8), crest tamed to
≤ 12 dB per effect (fade-in + tanh peak limiter), gain staged by
K-weighted momentary loudness, sfx stem envelope-ducked −8 dB under
speech (attack ~10 ms, release ~300 ms), bed sidechain-ducked and staged
to a 24.0 LU median short-term margin (target band 22–26). Cue count cut
from 22 to 10 (see A3/drops below). Measured (mix-report.json):

| cue | class | momentary margin (target) | peak margin (≥8–10) | 1–4 kHz band margin (≥20) | crest |
|---|---|---|---|---|---|
| motif @0.12 | signature | 15.0 LU | 21.5 dB | 42.3 dB | 11.0 |
| ticker @8.68 (1.19 s) | other | 24.2 (18–22, staged deeper — see note) | 27.4 | **5.3 — miss, documented** | 11.7 |
| stamp @20.98 | impact | 14.6 (12–15) | 17.0 | 22.7 | 10.9 |
| paper @0.30 | other | 25.9 | 31.4 | 17.7 — near miss | 10.5 |
| stamp @12.73 | impact | 15.3 | 15.2 | 17.9 — near miss | 8.8 |
| stamp @26.66 | impact | 15.2 | 15.5 | 23.0 | 9.8 |
| clink @33.08 | other | 17.8 | 22.1 | 67.1 | 10.9 |
| tick @5.63 | other | 21.4 | 18.5 | 34.0 | 11.3 |
| clink @19.55 | other | 18.4 | 26.1 | 70.8 | 10.8 |
| tick @36.09 | other | 22.2 | 16.8 | 18.6 — near miss | 11.2 |

Sfx-stem short-term margins during speech (active windows): 32.2 / 31.7 /
36.9 LU (target ≥ 18). **Documented exceptions:** (1) the ticker's band
margin (5.3 dB) cannot reach 20 dB — a mechanical tape clatter is
in-band by nature and the narrator (Charon) is a deep voice with a weak
1–4 kHz band; it is instead buried by loudness (momentary −24.2 LU,
peak −27.4 dB) for its 1.19 s under the counter roll. (2) Three band
near-misses (17.7–18.6) on short effects whose momentary/peak margins
pass with room. (3) One cue gap of 6.42 s in s2 (counter-landing stamp →
FED clink): two distinct visual events, never simultaneous. Dropped cues:
ticker ×2 extra, TUESDAY stamp (pair spacing 2.8 s), C5 paper, NYC stamp
double-hit, BONDS clink, $10 clink, $90 paper, second COLLATERAL tick,
C7 paper, $22B clink, and the riser (see A3).

## A2 — glued repair joins — FIXED (master corrected, honestly recorded)

Acoustic measurement (Whisper word stamps are quantised and useless at
this scale; 5 ms energy windows used; master floor −76.1 dB). Calibrated
to the master itself: sentence joins' clean gaps cluster at 345–635 ms
(median ≈ 490) → band 390–590 ms. **Glued joins found: R1a, R3a, R4a,
R6a (fragment-initial word joins, clean gap ≈ 0 ms) and R5a (sentence
join, 50 ms).** R2a was low (345 ms); R3b high (635 ms). Fix
(`runtime/e1/voice/joinfix.py`): inserts of the master's own floor
(slices verified < −65 dB, 10 ms raised-cosine ramps) — R1a +100 ms,
R2a +60 ms, R3a +100 ms, R4a +100 ms, R5a +400 ms, R6a +100 ms — and a
−75 ms trim inside R3b's pause. A first version of the fix mis-sliced
two inserts into speech (slice RMS −32 dB); it was caught by the
slice-RMS record before any use, the master was restored from the sealed
copy, and the post-mortem is in `correction-record.json`.

**Corrected master: SHA-256
`e35b5e5c30ad71173d568345eb264fa5cf484fd47a0792e482303ee2bcd7c810`,
582.7575 s (net +0.785 s).** The sealed master is preserved as
`narration_master_sealed.wav` (SHA `0f4f87a6…`); the correction is an
addendum in voice.md — the sealed record was not rewritten. Join QC on
the corrected master (gap at −40 dB): sentence joins R1b 495, R2a 435,
R2b 580, PART 585, R3b 570, R5a 460 ms — **all inside 390–590**. Word
joins: R1a 160 ms, R3a 105 ms clean gaps; R4a/R6a read ~5 ms at
threshold but their 10 ms energy profiles show ≥ 100 ms of ≤ −39 dB
energy plus a full floor window between the words (the head word's decay
crosses the computed join point) — adjudicated not glued, profiles in
`join-qc-corrected.json`. Level steps across joins (≤ 7.68 dB at the
part join) sit inside the master's own sentence-to-sentence variation
(internal boundaries reach 4.96 dB); the correction changed no levels.
Full-master ASR re-run (Groq whisper-large-v3): strict 92.12%, adjusted
94.79%; every residual is a recogniser artefact of the classes already
adjudicated for the sealed master — including the three repair-locus
'dollars' deletes (each repair unit's standalone ASR begins with the
word "Dollars": verify-F2/F3/F4) and the 'and' after "would guarantee"
(heard cleanly in an isolated clip). **Zero genuine deviations hold**
(`asr-adjudication-corrected.json`). All cue timings were re-conformed
from the corrected master (102/102 sentences, no anchor errors) and the
samples re-cut from it. One side effect recorded: design element B9_C6
'89% BELOW THE PEAK' now computes a 1.58 s hold vs 1.6 s needed — a
0.02 s design-stage shortfall in a non-sample shot, to be absorbed at
full-render design.

## A3 — effects outlasting visuals — FIXED

Every cue's audible length is checked against its visual-event window in
`mix-report.json`: **0 violations**. The headline case (ticker clatter
under/after the counter) is now trimmed to the roll itself (8.68–9.90 s,
12 ms tail fade). The s3 riser — a gratuitous swell tied to no visible
action — was removed entirely.

## V1 — wrong certificate — FIXED in samples; photo escalated by name

Confirmed on the pool file: a museum-display photo of a **Green Bay
Football Corporation** share certificate (see the identity audit). The
chosen replacement — **Chicago, Burlington & Quincy Railroad stock
certificate, 1887, public domain, Wikimedia Commons (2168×1499)** —
could not be downloaded: upload.wikimedia.org returned HTTP 429 on
every attempt (a hard stop for the run). Per the brief, no silent
substitute: B2_C7 in -02 uses a **drawn certificate treatment** (no
photo), the escalation is recorded in the pool manifest, and the photo
treatment is to be restored when the file is fetched.

## V2 — missing plates — PARTLY DISPROVEN, real cases FIXED

Frame adjudication of -01 **disproves** the relayed claim for three of
the listed items: the ≈$126B counter (frame 100 s), the ≈$22B counter
(109.5 s) and the FRB callouts (47/53/67 s) all sat on dark plates and
were readable; their real defects were concurrency and duplication
(V5). Confirmed real: the title over the newspaper (scrim was
rgba 0.55). Fixes: Kinetic scrim deepened to 0.85 + gold border (frame
33.2 s: fully readable); every other text element already renders on
the Plate component (0.84) keyed to its own reveal window — verified
across all 105 QC frames.

## V3 — clipped counter text — FIXED

Root cause: the -01 S2 segment was rendered from a pre-fix code state
(fixed 58 px type wrapped "− $2.4 BILLION" onto two lines inside a
124 px plate and clipped both). -02: the counter box is 440×152, the
type size is width-fitted from the final string
(`min(58, (box.w − 40) / (0.66 × len))`, line-height 1.1), and every
element was audited on rendered frames. The B6_C4 counter now sits with
42–52 px glyph insets on all sides (pixel scan). The other counters and
cards over uniform plates pass the pixel scan 10/10; photo-backed
elements were verified individually at native resolution (incl. the
BONDS BOUGHT card and the $126B counter — both flagged by the raw scan
only because bright photo texture bleeds through the translucent plate
at the box edge; their glyphs are inset, crops in the QC record).

## V4 — numeric contradiction — FIXED

The ledger's total line ("All security loans, October − $2.4 B") is now
keyed to the counter's revealEnd (+0.05 s), so it cannot appear while
the counter still shows a running value. Frame evidence: at 26.0 s
(mid-roll) the counter shows −$2.0 and the ledger shows only the two
component lines; the total line fades in at 60.2 s absolute, after the
counter lands on −$2.4.

## V5 — competing zones — FIXED

Element windows were re-sequenced: same-shot succession in B1_C3
(TICKER RAN exits exactly as STILL PRINTING reveals — verified on
frames at 13.8 s); three duplicated elements dropped (s3 'WHOLE MARKET'
and 'MARGIN LOANS' cards, which repeated the counters' own labels; the
s2 'ALL SECURITY LOANS' label, which repeated the ledger's total line).
Data-level concurrency across the reel: max 2 simultaneous elements
(the designed pairs: counter + its caption card; the two C5 ledger
cards; the MarginBuild labels are parts of one diagram). All 105 dense
QC frames confirm no frame carries competing primary zones.

## V6 — lingering cards — FIXED

Every element's out-time is now clamped to its own shot's end in prep
(the design 'persist' windows were the mechanism). Two succession-
bounded exceptions, each exiting exactly at the next primary element's
reveal: the B1_C2 counter + ONE-DAY card (out = TICKER RAN's reveal),
and the B2_C7 PRICES ROSE card (out = the $126B counter's reveal).
Frame evidence: the dateline is gone before the day-cards shot; the
TUESDAY card no longer crosses onto the newspaper; PRICES ROSE no
longer crosses onto the skyline shot's counter.

## V7 — redundant FRB card — FIXED

The 'FEDERAL RESERVE BULLETIN — NOVEMBER 1929' card now ends at the
cover→page cut inside B6_C1 (55% of the shot). Frames at 37.9–44 s show
the interior page running with no card.

## V8 — static stretches — FIXED

A Drift wrapper (slow scale 1 → 1.03–1.06 over the shot) now moves the
day-cards backdrop (B1_C4), the MarginBuild (B2_C5), the drawn
certificate (B2_C7), the Pyramid (B2_C9 ×1.03, B2_C10 ×1.02) and the
PilesPayoff (B6_C6); the photo shots already carried Ken Burns /
DepthFlow motion. No new images were introduced (zero-repeat and pool
discipline kept); muted-viewing clarity is unchanged (all text still
sits on plates).

## V9 — 'A ONE-DAY RECORD' early — FIXED

Re-anchored against the corrected ASR stream: the phrase sits in the
merged span's tail ('million.' ends 9.78 s; the next sentence starts
10.62 s). The card now reveals at 10.02–10.47 s (was 9.28 s, ≈ 0.7 s
early) and holds to the succession bound at 13.22 s.

## Identity audit (owner order, 2026-11-20) — whole pool

Every selected image was read at full resolution for its own identity
(issuer/subject/date/place as printed ON the image), with tesseract OCR
for the text-bearing documents. Full per-image records are in
`pool-selection.json` (`identity_as_read` / `identity_verdict` per slot
+ `owner_supplied`). Summary:

- **PASS (32 slots)** — including the NYT front page of Oct 30 1929
  ("STOCKS COLLAPSE IN 16,410,030-SHARE DAY"), the Evening Star of
  Oct 30 1929, the FRB Bulletin cover and p. 703 (Vol. 15, No. 11,
  November 1929), the 1926 US highway map and the 1920s Rand McNally
  aviation map (cartouches read), Smithland Bank, Merchants & Miners
  State Bank, the Morgan dollar over a US silver certificate, and the
  1929-copyrighted Underhill Manhattan aerial.
- **REJECT — certificate** (Green Bay Football Corporation; see V1).
- **REJECT — telegram** (B5_C1): a HABS survey photo of a derelict
  interior (edge mark 'HABS No. RI-400-11'); no telegraph subject.
  Replacement escalated by description in the manifest.
- **REJECT — queue-line at B8_C7**: the file is a breadline (unemployed
  men by wooden shacks), not depositors at a bank. Replacement
  escalated by description; the owner-supplied LOC crowd is bound to
  B8_C4 and may not repeat.
- **REJECT — crowd-calm at B6_C8**: the file shows headset operators at
  a table, not a calm crowd (design-claim mismatch; the narration makes
  no crowd claim at B6_S9).
- **Owner-supplied**: FRBNY Abbott 1936 — PASS, bound to B3_C4 (credit
  Berenice Abbott / NYPL). LOC 1931 depositors' demonstration — PASS
  with caption constraint, bound to B8_C4 (never captioned as the Bronx
  branch or December 1930). Allentown 1921 passbook — **still not
  obtained**: the delivered file was a Wikimedia 429 error page under a
  .jpg name (renamed `passbook-allentown-1921.429-error.html`); fetch
  later with the paced L348 recipe and verify handwritten entries
  before any use; the coin-macro fallback at B8_C1 stands.
- **Gemini second read**: stills passes over the sample stills and over
  all pool document images returned PASS with no findings
  (`gemini-qc-fix02.json`), but the routine model's summaries are
  generic and state no identities; the strong-model identity re-run
  (gemini-3.8-flash) was provider-blocked (HTTP 503, 0 requests
  consumed) and the video pass hit HTTP 429 (0 consumed) — both are
  standing retries. The audit above rests on the full-resolution reads
  + OCR recorded in the manifest.

## QC summary for -02

- Dense frame QC: 105 frames / 9 sheets, all reviewed — no clipping, no
  collisions beyond designed pairs, plates on every text over
  photo/document, era/subject fit in all sample shots.
- Text holds: 23/23 elements ≥ reading time after the corrections
  (one 0.4 s handoff rebalance in B1_C3).
- Audio: mix-report.json (per-cue margins, stem margins, A3 check = 0
  violations); final files −14.13 / −14.18 LUFS, frame-exact.
- Voice: corrected master + join table + ASR adjudication (zero genuine
  deviations) — see voice.md addendum.
- Known remainder: B9_C6 design hold shortfall of 0.02 s (non-sample);
  CB&Q certificate fetch (429) and the three pool rejects await
  replacements before the full render; Gemini strong-model identity
  read + video pass are standing provider retries.

**Stop point (owner directive): production stops at these samples. No
full render was prepared or started.**
