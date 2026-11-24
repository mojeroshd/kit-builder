# E7 full render — cold review triage (F7)

**File reviewed**: `audio-full/e7-full.mp4` (the F8-fixed build),
SHA-256 `793b88bbd75850a72875c7b0bedbdf5ea4bd90a20043966d09690664b7b1a6e9`,
442,575,316 bytes, 17,982 frames, 599.40 s, 1920x1080.
Reviews ran on the 540p review encode regenerated from this exact
file (`e7-full-review540.mp4`), per the review-copy rule; every
finding below was frame-verified by the coordinator on the
delivered 1080p file itself.

**Routes**: gemini-web (mandatory; chat
https://gemini.google.com/app/c65ab57ac9b912f7, 2026-11-24) and
chatgpt-web (visual second opinion; chat
https://chatgpt.com/c/6b04f793-3b20-83ea-a584-fe6c309c633f,
2026-11-24). Both used the cold-review skill's video prompt
verbatim. Gemini API route: not part of F7 (it is the P5
final-package check; its E7 attempts to date returned HTTP 503
with 0 requests consumed).

**Verdict: PASS — no accepted defect.** Every specific claim from
both routes was checked against the delivered file's frames or
the production records; dispositions below.

## Gemini web findings

- **G1 — Counter at 00:26–00:34 "shows 13, jumps to 425,
  flickers". REJECTED.** Frame sequence on the delivered file:
  118 OF 578 ABOARD at 27.5 s, 381 at 28.5 s, held final 425
  (muted-probe verified at full size in the F8 review). The count
  rolls continuously through its spoken anchors; the reviewer's
  ~1 fps samples caught mid-count values. Intermediate values
  mid-count are by design (owner ruling, 2026-11-21).
- **G2 — Statement at 00:36–00:40 "fades away while the line is
  still finishing". REJECTED.** Frames at 39.5 s and 40.5 s show
  the statement fully opaque on its per-line plates; no fade
  inside the spoken window.
- **G3 — Credit "Tomes, Panama in 1855" contradicts the
  engraving's printed "CITY OF ASPINWALL" and stays frozen across
  the railroad map (02:46–03:17). REJECTED.** The credit names
  the source publication (Tomes, *Panama in 1855*), not the town;
  frames at 168 s (the Aspinwall plate) and 190 s (the Panama
  Rail-Road map plate) show the same credit because both plates
  come from that book — each credit is the pool-bound credit for
  its asset, validator-enforced. The map's own printed title is
  visible and correct.
- **G4 — "Same crowd engraving reused" at 06:16. REJECTED.**
  The 06:16 shot (E7_34) is backed by `monte.jpg`; the similar
  earlier shot (E7_11, 01:36) is backed by `faro.jpg` — two
  different engravings from the same Harper's Weekly issue
  (Oct. 3, 1857), verified side by side from the pool files.
  Shotlist asset binding contains no repeated file.
- **G5 — "$3 MILLION flashes briefly before $4 MILLION"
  (06:22–06:24). REJECTED.** Frame at 382.5 s shows $2 MILLION
  mid-count; the card counts continuously to the held $4 MILLION
  (muted-probe verified). Mid-count values are by design.
- **G6 — Portrait at 05:24–05:36 (E7_29) is unnamed; a viewer
  may wonder whether it is Herndon. NOTED, no change.** The
  portrait is Alexander Grant, fireman of the Central America
  (Harper's Weekly, Oct. 17, 1857, photograph by Brady) —
  identity verified in the pool audit; the shot passed the
  samples review and the F8 stills review, whose accepted
  finding on this shot (headless framing) is fixed in this
  build. Portraits in this format are period evidence carrying
  the source credit, not labelled likenesses.
- **G7 — Format-level observations (text cards over archival
  images, all-caps statements, period textures under modern-era
  narration, map route styling, monotony of the device).
  REJECTED as episode defects.** These describe the locked
  Frozen Format itself — the channel's settled visual language
  (owner rulings 2026-11-20/21/22). The same review praises the
  hook, the reframing, the banking explanation, the Ledger
  accounting and the closing synthesis. The repetition signal is
  carried to the format-level watch list for E8 planning (see
  closing note), not actioned on E7.
- **G8 — Sound. No defect reported.** The sound-capable route
  reports clean vocal presence and no audio glitches, and raises
  no music-audibility complaint. The mix is machine-measured on
  the delivered file: REL -13.84 dB against the approved
  -13.83 dB baseline (small-speaker gate PASS), -14.8 LUFS,
  no SFX present (narration + music only, per the owner's
  2026-11-21 order).

## ChatGPT web findings (visual route only — it cannot judge sound)

- **C1 — "Completely black opening frame" (0:00–0:01).
  REJECTED.** Frame at t=0.0 is black and the opening card is
  fully present by t=0.5: a sub-half-second designed fade-in,
  below the owner's >=1 s black-stretch defect threshold;
  final_gates recorded 0 black events on the delivered file.
- **C2 — "Herndon portrait at 3:50–4:00; text competes with the
  face". REJECTED.** The shot at 236–243 s is E7_22, a statement
  over a newspaper page (Harper's Weekly, Nov. 21, 1857); its
  mid still shows the word-by-word reveal in progress over the
  page. There is no portrait and no face in this shot; the
  reviewer's shot identification is wrong.
- **C3 — Court document at 08:30–08:45 "cropped, looks like a
  zoomed screenshot". REJECTED (standing adjudication).** This
  is E7_47, the band_none DocPage; the exact observation (page
  shown as the record as a whole, passage line-ends exiting the
  right edge) was recorded and adjudicated in Phase 1 and
  re-confirmed in the F8 triage. No specific printed line of
  this document is spoken, so no band is required (owner Q&A,
  2026-11-23).
- **C4 — Final sentence "ends with a comma" at ~09:40.
  REJECTED.** The locked narration sentence continues across
  the visual boundary ("...keep paying gold a little longer —
  and with it, belief."); the on-screen split is the reveal
  design over one spoken sentence. The text is locked and was
  شورا-approved at text lock.
- **C5 — End card "very brief" (09:55–09:59). REJECTED.**
  E7_55 runs 7.43 s (592.0–599.4), more than double the reading
  time of its two lines.
- **C6 — Small credits/sub-lines and map detail "hard to read".
  REJECTED (review-scale artifact).** The review copy is a 540p
  encode by design; the delivered file is 1920x1080, and
  credit/sub-line legibility passed the 1080p D12 stills and
  the F8 muted probe. Same adjudication as samples round 5b.
- **C7 — "Approve with changes": reduce newspaper repetition,
  more movement, larger source labels, more deliberate
  documents, vary caption treatment. REJECTED as episode
  changes.** These are proposals against the locked format
  (see G7); the review simultaneously judges the visual
  identity professional and worth keeping, and its number
  cards, source material, cartoons and ending are praised.
  Its technical note (the review file is 960x540) is the
  review-copy rule working as intended; delivery is 1080p.
- **C8 — Sound. Route declined to judge (by its known limit).**
  Its measured loudness (-14.8 LUFS) matches the machine
  measurement on the delivered file exactly.

## Coordinator's fixed checklist on the delivered file

Black/empty stretches: final_gates 0 black events, 0 silence
events; appearance audit clean (check_render, 345 elements).
Text timing/collisions and counters: check_render section A +
pixel probes PASS (SegD re-probed on this build; the Phase 2
full PASS covers the unchanged segments, whose bytes are
identical). Readable text: D12 1080p stills + F8 pack. Asset
identity: pool audit + F8 stills review of all 55 shots. Music:
REL -13.84 dB PASS. SFX: none. Documents: E7_33/E7_35/E7_47
landed frames verified in Phases 1–2 and re-confirmed in F8.

## Closing note

Both routes converge on one honest signal — the middle of the
episode feels visually repetitive to a first-time viewer — while
also converging that the identity, number cards, sources and
ending work. That signal is a format-level input for the
stability build / E8 scene planning (template variety within
the locked format), recorded here so it is not lost; it is not
an E7 defect and does not block this seal.
