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
