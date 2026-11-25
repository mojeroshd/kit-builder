# E9 cold review — ChatGPT web route (D13) — triage record

- **Route:** ChatGPT web (visual only)
- **Date:** 2026-11-25
- **Reviewed file:** `audio-samples/e9-samples.mp4`
- **Reviewed file sha256:** `d89242da13148d11dcb93b9f95612e0dd506543f3cfe110f8beb71fefdc8c5d2`
  (960×540, 30 fps, 11,487 frames, 382.9 s — verified by ffprobe on the
  exact file. The reviewer saw a transcoded copy; shots below were located
  by content via the shotlist / samples window map, not by reviewer
  timestamps alone.)
- **Conversation:** https://chatgpt.com/c/6b0646f1-4c88-83e8-999c-bc25eef5aa44
- **Frame evidence:** extracted with ffmpeg from the exact reviewed file;
  frames kept at `runtime/e9/cold-review-chatgpt-frames/` (file names cited
  per verdict below).

Samples window map used for location (cumulative, samples-file time):
SampleA = E9_01–02 (0.0–22.1 s) · SampleB = E9_03–04 (22.1–34.5 s) ·
SampleJ = E9_31b–33 (210.9–237.7 s; E9_32 at 219.4–231.8 s) ·
SampleP = E9_49–51 (360.3–382.9 s; E9_49 at 360.3–365.2 s,
E9_50 at 365.2–369.1 s).

## Frame-verified points

### 1. Opening black (~3 s of completely black screen claimed) — REJECTED (reviewer error)

Frames extracted at t = 0.0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0 s
(`open_0.0.png`, `open_0.5.png`, `open_1.0.png`, `open_1.5.png`,
`open_2.0.png`, `open_2.5.png`, `open_3.0.png`), plus a fine fade probe at
0.03–0.40 s:

- t = 0.0 s: pure black — this is frame 0 of the designed fade-in only
  (mean luminance 0.0).
- Fade probe: mean luminance rises steadily — 5.1 at 0.03 s, 17.7 at
  0.10 s, 36.3 at 0.17 s, 54.0 at 0.30 s, 60.4 at 0.40 s — i.e. the
  fade-in completes in ≈0.4 s.
- t = 0.5 s and every later probe (1.0, 1.5, 2.0, 2.5, 3.0 s): the full
  E9_01 PhotoCard is on screen — Nixon's photograph, the "RICHARD NIXON /
  The Oval Office — Sunday night, August 15, 1971" card plate at
  bottom-right, and the credit line at bottom-left (mean luminance
  61.0–65.0, the shot's normal held level).

There is no ~3 s black stretch. Cross-check: final_gates on this exact
file reported **0 black events** (11487/11487 frames) — consistent with
the frames. **Verdict: REJECTED — reviewer error.**

### 2. Text over Nixon's face, particularly the eyes — ACCEPTED (confirmed on E9_32; rejected for the PhotoCards)

Per-shot verdicts, held frames viewed at full 960×540:

- **E9_01 (PhotoCard, Nixon address photo)** — `nixon_E9_01_mid_5.0.png`,
  `nixon_E9_01_final_8.0.png` (also `open_0.5.png`–`open_3.0.png`):
  the "RICHARD NIXON" plate sits bottom-right over Nixon's suit/torso;
  the credit line runs along the bottom edge. Face and eyes fully clear.
  **REJECTED for this shot.**
- **E9_04 (PhotoCard, Camp David group photo, WHPO-7020 frame 17A)** —
  `nixon_E9_04_mid_29.6.png`, `nixon_E9_04_final_33.5.png` (samples
  29.6 s / 33.5 s): the "CAMP DAVID" plate sits bottom-right over the
  floor / lower-right seated figure's legs; every face in the group
  portrait, Nixon's included, is clear of text and plate; the credit
  line runs along the bottom edge. **REJECTED for this shot.**
- **E9_03 (KineticStatement over the wide address film frame)** —
  `nixon_E9_03_held_23.8.png` (samples 23.8 s): the centred statement
  plate crosses the lower face / chin area; the eyes remain visible
  above the plate. Partial overlap of the face, eyes not covered.
- **E9_32 (KineticStatement over the Nixon close-up,
  `nixon-address-close.jpg`)** — `nixon_E9_32_mid_225.0.png`,
  `nixon_E9_32_final_231.0.png` (samples 225.0 s / 231.0 s; the shot sits
  at samples 219.4–231.8 s ≈ 3:39–3:52, matching the reviewer's
  3:40–3:55 segment): the centred statement plate sits **directly across
  Nixon's eyes** in both the mid state (2 lines revealed) and the final
  held state (3 lines revealed) — the eyes are behind the plate for the
  whole hold; in the final state the plate also covers the nose bridge.
  **CONFIRMED DEFECT for this shot.**

**Point verdict: ACCEPTED** — the claim is true where it matters: on
E9_32 the narration plate covers Nixon's eyes for the full hold. It is
not true of the two PhotoCards (E9_01, E9_04), where plates sit
bottom-right and all faces are clear.

### 3. Text over Connally's face (close-up near the end) — ACCEPTED (confirmed on E9_49)

- **E9_49 (KineticStatement over the Connally close-up profile,
  `connally.jpg`)** — `connally_E9_49_mid_362.5.png`,
  `connally_E9_49_final_364.8.png` (samples 362.5 s / 364.8 s; the shot
  sits at samples 360.3–365.2 s): the centred statement plate runs
  horizontally across the middle of Connally's profile face. In the mid
  state the single line "History puts one more sentence in Connally's
  mouth" covers the cheek and the nose bridge; in the final held state
  the second line "From Rome that autumn" stacks below it, so the two
  plates together cover a significant central band of the face. The eye
  (above the plate) and the mouth (below it) remain visible — but a
  significant part of the face is covered for the whole hold.
  **CONFIRMED for this shot.**
- **E9_50 (QuoteCard)** — `connally_E9_50_quote_367.0.png` (samples
  367.0 s): no photograph at all — the attributed Connally quote stands
  alone on the card background. No face, nothing covered. Not applicable.

**Point verdict: ACCEPTED** — on E9_49 the plate does cover a
significant central part of Connally's face (mid-face / cheek / nose
bridge), though not the eye or the mouth.

## Remaining points — settled-grounds verdicts (no further checking, per triage rules)

- **Documents / tables readability** — REJECTED. The muted probe read the
  key figures correctly on 17/17 questions at full resolution;
  documents-as-evidence is the settled format and highlights draw on
  progressively over exactly the spoken lines.
- **Static charts / long document holds** — REJECTED. Shots hold for the
  spoken lines' reading time by design (D6 reading-time holds).
- **Teal area-graphic clarity** — REJECTED. The muted probe answered its
  figure correctly; the chart reads as designed.
- **Quote size / repetition** — REJECTED. Settled template ruling
  (QuoteCard format is frozen).
- **Caption-over-static-document pacing** — REJECTED. Settled template
  ruling; text reveals are bound to the spoken words.
- **Dark grade** — REJECTED. Series grade 3 (warm unified) is the settled
  owner-approved grade.
- **Sound** — NOT JUDGED by this route. ChatGPT itself declined to judge
  sound; the sound verdict belongs to the Gemini web route plus the
  machine checks (final_gates PASS, small_speaker PASS on this file).

## Summary lines

- Opening black (~3 s): **REJECTED** — reviewer error; fade-in ≈0.4 s,
  full opening card on screen from 0.5 s; final_gates: 0 black events.
- Text over Nixon's face / eyes: **ACCEPTED** — confirmed defect on
  E9_32 (plate across the eyes for the whole hold); partial lower-face
  overlap on E9_03; rejected for E9_01 and E9_04 (faces clear).
- Text over Connally's face: **ACCEPTED** — confirmed on E9_49 (plate
  band covers a significant central part of the face; eye and mouth
  remain visible); E9_50 carries no photograph.
- Documents / tables readability: **REJECTED** (settled grounds above).
- Static charts / long document holds: **REJECTED** (settled grounds).
- Teal area-graphic clarity: **REJECTED** (settled grounds).
- Quote size / repetition: **REJECTED** (settled grounds).
- Caption-over-static-document pacing: **REJECTED** (settled grounds).
- Dark grade: **REJECTED** (settled grounds).
- Sound: **NOT JUDGED** by this route.

---

## Post-fix addendum (2026-11-25, library v2.6, data-only fixes)

Full record: `scene-postfix-v26-report.md`. New samples file sha256
`1fc761ff3a28a5ed3cb2db4f3a6d42504806e709d48a066648deb1fa0d1be972`.
Before/after frames: `runtime/e9/postfix-evidence/before|after/`.

- **Point 2 / E9_32 — FIXED (headline defect), residual recorded.**
  `statement.zone` center → `lower`. New held frames (full-res
  stills + samples frame 6930): both eyes and brows fully visible
  for the whole hold — the accepted defect (plate across the eyes)
  is gone. Residual: the plates (y 622–890) now cross the lower
  face (nose/mouth/chin). No fully face-clear zone exists for this
  shot: the source is exactly 16:9 (no crop slack for focal), the
  face spans ~4%–93% of frame height, and zones left/right fail
  the statement fit at the font floor (manifest-verified). The
  coordinator's focused cold re-review judges the new placement.
- **Point 2 / E9_03 — FIXED in full.** `statement.zone` center →
  `lower` (plate y 446–547 → 705–807, over the torso). Full-res
  still + samples frame 726: the whole face, chin included, is
  clear. No residual.
- **Point 3 / E9_49 — FIXED (eye/nose/mouth clear), residual
  recorded.** `statement.zone` center → `left`. New held frames
  (full-res stills + samples frame 10944): the eye, nose, mouth,
  chin and cheek are all visible; the two long lines' plates
  (x 73–1070, y 345–649) still cross the profile's front edge
  (forehead / top of the nose bridge). Zone `lower` was measured
  worse (plates across nose tip + mouth); no zone clears the
  whole face in this framing. For the focused cold re-review.
