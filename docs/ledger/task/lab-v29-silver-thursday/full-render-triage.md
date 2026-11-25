# LAB full_render — cold-review triage (2026-11-25)

Stage: full_render. Artifact of record: `full-render-record.json`
— final film `runtime/lab-v29/full/lab-full.mp4`, sha256
`89ec9a0124a101704674ba90706ef92f787af10e75ebab78b25a802e3e592d50`
(202.967 s, 6,089 frames, 1920×1080; Actions run 45691994909,
join CHECK PASS, check_render 0 blocking).

## What was reviewed, stated plainly

The mandatory gemini-web cold review (coordinator-run,
2026-11-25; raw texts `runtime/lab-v29/cold-review-raw-gemini-web.md`)
covered the COMPLETE lab film — every shot, the full timeline
and the narration+music mix — in its scene_sample encode
(`lab-sample-full.mp4`, sha256 3adfa00d…, the exact file bound
at scene_sample; identical edit, timeline and mix recipe to the
1080p render). The full triage of that review, with the
coordinator's frame verification of every material claim, is
recorded in `scene-triage.md` (gemini-web triage section) and
stands as this stage's findings triage as well; this file
records the full_render-specific dispositions. The 1080p render
itself was frame spot-checked by the lab agent (recorded in
full-render-record.json: frame 3690, S14 — start callouts clean
at $50.00/$44.00; segments frame-verified after their joins).
This entry's cold_review binds the stage manifest per the
gate's manifest rule: full-render-record.json declares the
film's hash under `final_video` (89ec9a01…) rather than a
machine-recognised media field, so the binding hash is the
manifest's own.

## Findings — verdicts

- **LF-COLD-1 — ACCEPTED (minor), carried to the pre-E10 fix
  round.** The chart's endpoint label cluster at MAR 27 crowds
  at both resolutions: in the stills/video review the SPOT name
  sits on the endpoint marker with the $10.80 label tight
  against the markers (S14__final.png, coordinator
  frame-verified); in the 1080p full render the staggered SPOT
  name grazes the MAR 27 axis label (full-render-record.json
  observation, frame 3690). Same class — chart endpoint-label
  placement. No lab re-render: the lab is a pipeline exercise,
  never published; the fix belongs to the library, in the fix
  round.
- **REJECTED for this stage — the balance of the gemini-web
  findings**, with the reasons recorded in scene-triage.md:
  settled owner design (word-by-word typography; flat single
  voice; counters counting through values), measured mix
  (REL −13.50 dB vs approved −13.83, verified again on the
  final file per full-render-record.json), reviewer mishearing
  and row-misattribution claims frame-verified as such, and
  the deliberate comma-grouped figure exercise. None indicates
  a defect in the rendered film.
- **NOTED — the "Bache" pronunciation report** (reviewer heard
  "Bosh") remains unverified by ear and is carried as a watch
  item for E10's voice stage; it does not block this lab seal.

## Verdict

Full render stands as rendered through the governed route
(preflight-bound package → Actions join → check_render PASS).
Cold review complete for the film's content; one minor
ACCEPTED finding (LF-COLD-1) carried to the pre-E10 fix round;
no re-render.
