# Motion and snapshot diagnostics

Use tools/motion_diagnostics.py with FFmpeg/FFprobe already available. No Rust engine, GPU package or Python image dependency is added. capture produces native-frame PNGs, a scaled strip, optional blended onion image, and a hash-bound snapshot.json marked UNAPPROVED. A strip/onion is an auxiliary view, never a replacement for individual native-frame inspection or actual playback. Keep diagnostic ghosts out of delivered narrative media.

```bash
python tools/motion_diagnostics.py capture out/sample.mp4 --frames 0 29 30 31 89 90 91 --out QA_CAPTURE
python tools/motion_diagnostics.py capture out/sample.mp4 --plan src/data/motion-plan.json --window Shot_1_1 --global-start 0 --out QA_EVENT_BOUNDARIES
python tools/motion_diagnostics.py capture out/sample.mp4 --frames 150 160 170 180 --onion 150 160 170 180 --out QA_TRAJECTORY
python tools/motion_diagnostics.py compare QA_CAPTURE out/revised.mp4 --out QA_DIFF
```

Frame indices are zero-based; plan intervals end-exclusive. Global-start must be the actual composition offset. Explicit frames OR plan/window, never both. Event sampling includes adjacent frames around reveal, attention, motion, hold and presentation boundaries; it does not inspect every frame of a transition. Limit each capture to 128 frames and each onion to 16; split long scenes. These tools accept decoded video, not a fictional semantic simulator.

Snapshot comparison verifies frame hashes, dimensions, total frame count and rational frame rate, then produces per-frame pixel-change counts/max delta and amplified diff PNGs. Unapproved references can be compared but are not accepted baselines. A claimed approval must bind the exact reference_set_sha256, approved_by and scope; authenticity remains UNVERIFIED. Never auto-update or overwrite evidence after a difference. Pixel-match does not grant semantic, audio, style or publishing approval. Independent browser renders can differ at moving edges despite unchanged authored parameters; interpret diffs with that limit.

Continue tools/check_motion_hold.py on every declared stationary interval, both source and decoded media. Continue legacy code tests; inspect native frames around fast transitions, source-vs-codec changes, crop/occlusion and first-frame asset readiness. AI2 produces diagnostics; AI1 independently evaluates them and actual media. Human comprehension requires real observations, not synthetic answers or guessed scores.

## Capture-aware triage — v13.16
Before comparing paths read capture-path-provenance.md. First classify the artifact: producer source, diagnostic separate render, final video decode, or auxiliary derivative. Then ask: source state wrong in every order? Inspect authored state/data/readiness. Wrong only by evaluation history or context? Inspect state AND browser compositor; pure math tests don't settle pixel behavior. Wrong only across browser/platform/capture paths? Record scope; don't infer an app bug or compare unlike producers as identical baselines. Source temporally fixed but decoded frames vary? Investigate encoding/alpha/chroma. Consistent hue shift? Inspect actual conversion and color interpretation before calling it animation jitter. Only viewer's meaning wrong? Review semantic encoding, not bitrate.
No global GPU-hint/snap/concurrency workaround, no tolerance inflation in exact holds. Use renderer-fixture-spec.md only as planned diagnostic; current status NOT_RUN. Capture mode must come from actual logs, not platform/version. Existing corrected hold checker and actual-media review remain required.
