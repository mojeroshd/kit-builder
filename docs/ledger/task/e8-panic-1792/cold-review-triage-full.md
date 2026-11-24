# E8 full render — cold review triage (F7)

**File reviewed**: `audio-full/e8-full.mp4` (the joined Actions
render), SHA-256
`350b017c9a9e75faa0b3b711ef49893e259bf570c59c95511697a30e84798248`,
478,408,050 bytes, 18,503 frames, 616.77 s, 1920x1080.
Reviews ran on the 540p review encode regenerated from this exact
file (`e8-full-review540.mp4`, SHA-256 `a6b8ad5956e488aff81d968f491e57a70805d2c7fefb499b0a48338d268d4610`),
per the review-copy rule; every finding below was frame-verified
by the coordinator on the delivered 1080p file itself or against
the production records.

**Routes**: gemini-web (mandatory; chat
https://gemini.google.com/app/fad10bbad3603f40, 2026-11-24) and
chatgpt-web (visual second opinion; chat
https://chatgpt.com/c/6b05b924-2a04-83e8-863f-e8bd282433af,
2026-11-24). Both used the cold-review skill's video prompt
verbatim.

**Verdict: PASS — no accepted defect.** Every specific claim from
both routes was checked against the delivered file's frames or
the production records; dispositions below.

## Rejected findings — with evidence

- **Counter mid-roll values read as "unexplained flashes".**
  REJECTED. The number cards count continuously through their
  spoken anchors and hold the spoken figure; the reviewers'
  ~1 fps samples catch mid-count values. Every held value on the
  delivered file matches the narration (muted-probe verified at
  full size in the F8 review of this same build). Intermediate
  values mid-count are by design (owner ruling, 2026-11-21).
- **"Narration cuts out at 05:00" / a line about "the real
  purpose of art". REJECTED.** That phrase exists nowhere in this
  episode's narration. The voice master was ASR-verified at the
  voice seal with zero genuine deviations, and final_gates on the
  delivered file records 0 silence events across all 18,503
  frames. The claim is a reviewer transcript artifact.
- **Pronunciation claims. REJECTED.** "Bagehot" IS pronounced
  "Bad-jet" — the narrator is correct. "Button with tree" and
  "sell" are the reviewers' own ASR mishearings of the verified
  master (the spoken words are "buttonwood tree" and "cell";
  the voice stage's Whisper ASR transcript and the locked text
  agree).
- **Opening statement "clipped". REJECTED.** The on-screen text
  is the designed two-group statement; the full text is present
  on the delivered file's stills (F8 pack, E8_01/E8_02 rows,
  verified at full size).
- **E8_35 final-point framing. REJECTED.** The LineChart
  last-callout collision this refers to was a genuine template
  defect at the samples stage; it is fixed in library v2.3 and
  the delivered frame was verified clear by the coordinator.
- **"NOW THE LEDGER" wording note. REJECTED.** The on-screen
  statement is the episode's designed condensed headline of the
  spoken line that opens the Ledger section; statement headlines
  are the format's settled device, and the spoken line itself is
  locked text.
- **Progressive-reveal fragments and the static / repetition
  classes. REJECTED as episode defects.** Word-by-word reveal
  fragments mid-animation, long holds bound to their narration,
  and the recurring statement/chart devices are the locked
  Frozen Format — the channel's settled visual language (owner
  rulings 2026-11-20/21/22). The repetition signal is carried on
  the format-level watch list, not actioned on E8.
- **540p / small-text-at-review-scale notes. REJECTED
  (review-scale artifact).** The review copy is a 540p encode by
  design; delivery is 1920x1080, and legibility passed the 1080p
  stills checks and the F8 muted probe.

## Sound (gemini-web, the sound-capable route)

No defect reported. The route judges that the backing supports
the mood without overpowering the voice; no SFX are present
(narration + music only, per the owner's 2026-11-21 order). The
mix is machine-measured on the delivered file: REL −13.88 dB
against the approved −13.83 dB baseline (small-speaker gate
PASS), −14.76 LUFS, true peak −1.24 dBTP. ChatGPT web, by its
known limit, does not judge sound.

## Coordinator's fixed checklist on the delivered file

Black/empty stretches: final_gates 0 black events, 0 silence
events; appearance audit clean (check_render, 371 elements).
Text timing/collisions and counters: check_render probes PASS
(the single FAIL line is the pre-adjudicated E8_52
map-visibility metric — the metric is unreliable on the 1796
map asset and the route's river siting is frame-proven correct;
see full-render-record.json). Readable text: 1080p stills + F8
pack. Asset identity: pool audit + F8 stills review of all 66
shots; 60 unique assets, no repeat. Music: REL −13.88 dB PASS.
SFX: none. Determinism: the shipped checker's FAIL is a checker
defect (frame-inaccurate `-ss` extraction on edit-list MP4s +
a probe bound to the crossfading last frame); the corrected
frame-accurate measurement shows the render reproduces the
sealed preflight — full evidence in full-render-record.json.

## Closing note

Both routes converge on the standing format-level signal — the
middle of the episode feels visually repetitive to a first-time
viewer — while the identity, number cards, sources and ending
work. That signal is already carried on the format-level watch
list from the samples rounds; it is not an E8 defect and does
not block this seal.
