# LAB scene_sample — agent-review triage (2026-11-25)

Stage: scene_sample. Deliverable of record:
`runtime/lab-v29/package/lab-sample-full.mp4`, sha256
`3adfa00d1a932e1237f2bcdb84943a60ada1a089ee3dc8f5a0dba8cf36ec96be`
(202.966 s, 6,089 frames, 960×540, narration + music bed mixed;
three 20 s D12 samples cut from it: sample-start/mid/end.mp4).

## Routes

- **agent-visual-review** (this agent): the 69-still pack (start/mid/
  final per shot, extracted from the full-timeline 960×540 proxy
  render) plus the three 20 s samples. Labelled honestly as an
  agent review — it is NOT the gemini-web cold review.
- **gemini-web**: NOT RUN — this agent has no live-browser control
  (lab finding F-COLD-1). The route is mandatory for the seal; the
  parent/coordinator must run it (verbatim prompts in
  ~/workspace/custom-skills/cold-review/SKILL.md) before
  scene_sample can seal.
- **gemini-api (gemini_qc)**: attempted twice. (1) On the 20 s mid
  sample — operator input error (the tool diffs against the full
  script); verdict INCOMPLETE. (2) On the full sample file with the
  full script (the designed input): video pass HTTP 503 "high
  demand" (the known provider outage on gemini-3.8-flash); audio
  pass completed — 18 findings, all in the tool's known
  normalization classes (script-file markup tokens diffed as
  dropped words; spelled-out numbers vs heard digit forms;
  licences→licenses). No finding indicates a narration defect
  beyond what the voice stage's V5/V6 adjudication and the
  word-sync PASS already settled. Route verdict: INCOMPLETE
  (provider), recorded, not blocking per the E6/E7 precedent.
  Reports: runtime/lab-v29/package/gemini-qc-sample-mid.json,
  gemini-qc-full.json.

## Agent-review findings — verdicts

1. **S14 futures start callout occluded by the SPOT dot** —
   ACCEPTED. Frame-verified on the proxy render (SegB frame 2050):
   the gold SPOT dot painted over "$46.80", hiding its middle
   digits. The layout gates pass this at both resolutions
   (dot-over-callout is not a checked collision) and the callout
   is mandatory (first/peak/last rule). Fixed data-side: the
   declared-construction futures series starts at $44.00
   (manifest geometry: callout clears the dot by ~15 px at 540p);
   SegB re-rendered (run 45688542004); verified clean on the new
   frame (SegB frame 1750).
2. **S1 caption plate covers the band's 4th line** — ACCEPTED.
   Frame-verified (S1 final still) and geometry-verified (1080p
   manifest: caption plate frames 387–528, y 916–974, over the
   band's end position; the band-fit gate works in page space and
   cannot see the frame-space caption). Fixed data-side: S1
   ships without the DocPage caption (source credit remains);
   SegA re-rendered (run 45690034338); verified clean (frame 515:
   all four banded lines readable, no plate).
3. **S10 band's left edge grazes the first line's initial letter**
   — ACCEPTED as a minor nit, no fix. The block was crop-verified
   exact at measurement; the rendered band's border stroke touches
   the "T" of the first line. Text remains legible. Recorded for
   the cold reviewer's judgment.
4. **S13 statement plate crosses the Morgan coin portrait** —
   REJECTED as a defect. The asset is a coin specimen (1879-S
   Morgan obverse, public domain), not a photograph of a person;
   the pool carries its face box and the geometry gate's face
   rules passed. Observation recorded.
5. **S8 final zoom ends on the bar's surface texture** — REJECTED
   as a defect. Focal/zoom within template rules; the counter and
   label are crisp. Composition preference only.
6. **S15 caption plate overlays non-banded page text** — REJECTED.
   Standard DocPage caption placement; the banded lines are fully
   clear of it (frame-verified).

## Gemini-web cold review (2026-11-25, coordinator-run) — triage

This section supersedes the route status recorded above: the
gemini-web route HAS now run, executed by the coordinator (the
parent agent, which holds live-browser control) after the lab
agent flagged F-COLD-1. Both reviews ran on 2026-11-25 at
gemini.google.com, in two separate chats, with the cold-review
skill's verbatim prompts and no production context: (A) the
stills review — the 8 contact sheets of the assembled pack plus
the pack's 5 muted-viewer questions; (B) the video cold review —
the delivered sample file `lab-sample-full.mp4` (sha256
3adfa00d…, the complete 202.966 s lab film in its 960×540 sample
encode). Raw reviewer texts of record:
`runtime/lab-v29/cold-review-raw-gemini-web.md` (stills chat
https://gemini.google.com/app/414fccd8b03dd24d ; video chat
https://gemini.google.com/app/12933acb2fe3396f). Triage below is
the coordinator's; every material claim was frame-verified by
the coordinator against the frozen stills before a verdict was
recorded.

### Muted-viewer probe — gemini-web route readings (the D14 readings of record)

The stills_review record's muted_probe now records THIS route's
readings (the agent-executed probe in the section below stands
as previously recorded, labelled as such):

- Q-S8: **match** — reviewer read 340M OZ / TOTAL REPORTED U.S.
  SILVER STOCKS = expected.
- Q-S9: **mismatch — reviewer misread, no defect.** Reviewer read
  "195M OZ / HUNT BROTHERS' HOLDINGS"; the coordinator
  frame-verified S9__final.png: the card shows 96.8M OZ /
  MILLION OUNCES IN FUTURES — 19,350 CONTRACTS, exactly the
  expected reading.
- Q-S14: **match** — title SILVER — SPOT VS FUTURES, 1980 and
  the values $14.00 / $10.80 read correctly.
- Q-S16: **mismatch — reviewer misread, no defect.** Reviewer
  read "96.8M OZ / SILVER BOUGHT ON MARGIN, MAR. 26, 1980"; the
  coordinator frame-verified S16__final.png: $10.80 / SILVER —
  THE CLOSE, MARCH 27, 1980, exactly the expected reading.
- Q-S18: **mismatch — partial read, no defect.** The amount
  $1,100M was read correctly; the line under it was not read
  from the contact sheet. The coordinator frame-verified
  S18__final.png at full resolution: LENT BY A GROUP OF BANKS —
  THROUGH PLACID OIL, crisp and complete. Sheet-scale legibility
  note only.

### Findings — verdicts

- **LF-COLD-1 — ACCEPTED (minor).** The chart's endpoint label
  cluster at MAR 27 crowds: the SPOT name sits on the endpoint
  marker and the $10.80 label is tight against the markers.
  Raised by both review routes (stills S13/S14; video
  1:57–2:03), noted independently by the lab agent, and
  coordinator frame-verified on S14__final.png. Carried to the
  pre-E10 fix round (chart endpoint-label placement). The lab
  film is NOT re-rendered for it — the lab is a pipeline
  exercise, never published.
- **NOTED — lab design observations, not defects.** (a) S18's
  NumberCard occludes part of its source table's printed title
  (video 2:34–2:42; stills S18). (b) One modern CC silver-bar
  asset reads contemporary (video 0:45–0:55; stills S8/S9) —
  asset curation, lab only. (c) The reviewer reports the TTS
  pronounces "Bache" as "Bosh" (video 1:36–1:46) — unverified
  by ear; carried as a watch item for E10's voice stage.
- **REJECTED — word-by-word on-screen text called "karaoke"**
  (video 0:18–0:22 et al.): settled owner design — word-by-word
  typography is the channel format, not a defect.
- **REJECTED — flat voice + "synth drone" music** (video,
  throughout): settled flat single voice; the mix is measured
  REL −13.50 dB against the approved −13.83 with real tracks
  (see scene-sample-record.json) — the reviewer's impression
  does not override the measurement.
- **REJECTED — "Who silver was it?"** (video 0:16): reviewer
  mishearing. The narration is locked and proofed and word-sync
  consumed every word; no such line exists in the locked text.
- **REJECTED — counter counting 195→340 "confusion" and the
  $14.81 countdown start** (video 1:05–1:12, 2:16–2:20):
  counters count through values by settled design; the
  coordinator frame-verified S8__mid.png — 308M OZ under the
  correct TOTAL REPORTED U.S. SILVER STOCKS label mid-count.
- **REJECTED — "$1,100M is awkward"** (stills S18; video
  2:34–2:42): the deliberate comma-grouped figure exercise;
  the format is the exercise's point, not a defect.
- **REJECTED — the S4 image/line mismatch claim, the five
  identical "plain white background with a tiny figure" claims
  (S3/S5/S6/S12/S20), and the S23 "blue sky and single tree"
  claim** (stills): a row-misattribution / hallucination
  pattern. The coordinator frame-verified S23__final.png — a
  plain dark EndCard with text only, no imagery; the
  oil-licences content sits at its designed place per the
  video review's own timestamps (2:43–2:53).
- **REJECTED — the dense opening document page** (stills S1;
  video 0:00–0:16): the locked Exhibit format; a pacing note
  only, not a defect.

### Verdict

Cold review complete. One minor ACCEPTED finding (LF-COLD-1),
carried to the pre-E10 fix round; no lab re-render. F-COLD-1 is
closed by this section: the mandatory gemini-web route has run
for both the stills pack and the delivered sample file, and its
triage is recorded here.

## Muted probe (agent-executed on the stills pack's key frames)

One question per NumberCard/chart key frame, answered from the
muted frames alone: Q-S8 "340M OZ — total reported U.S. silver
stocks" match · Q-S9 "96.8M OZ — 19,350 contracts" match ·
Q-S14 "futures ends higher, $14.00 vs spot $10.80" match ·
Q-S16 "$10.80 — the close, March 27, 1980" match ·
Q-S18 "$1,100M — lent by a group of banks through Placid Oil"
match. (5 questions, 5 match — agent-answered, labelled as such;
the gemini-web route's own probe remains outstanding with the
cold review.)
