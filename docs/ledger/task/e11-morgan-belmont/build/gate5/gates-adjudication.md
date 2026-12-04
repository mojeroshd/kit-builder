# E11 Gate 5 — driver finished, gates FAILED (adjudication by coordinator, frame-verified)

Driver end 2026-11-30T14:58:53 UTC, render_chunks rc=1. Film: out/final.mp4
611,022,892 bytes, sha256 1618b198e2c1cc29e2a86c2e534c9398d0e10e3bed8a9724d84992b7bb175e6f.
run-record.json 2,140,986 bytes. Frames 17966/17966, vdur=adur=598.87,
LUFS -14.93, TP -1.62, silence 0, black 0, sync_offset PASS (worst lag +0.0000s).
check_render 5945.9 s; final_gates 5858.5 s.

## FAILs (5)

### check_render — 3 blocking
1. **E11_14 doc zoom centre is not the document centre** — frame at landing
   (SegA f3140) viewed: dense Gold Certificates table, fully legible, highlight
   band on the discussed row, well composed. No viewer-visible defect.
   Checker measures a geometric centre offset invisible to a viewer.
2. **E11_49 doc zoom centre is not the document centre** — frame at landing
   (SegB f5345) viewed: contract page, "Fifth" clause, legible, clean framing.
   Same class as E11_14. No viewer-visible defect.
3. **E11_01 docpage content floor** (ink 0.017 < 0.02 at frame 84) — frame at
   t=2.8 s viewed: the participations ledger page, full of handwritten figures
   incl. the $31,157,700 total and "Closed". NOT blank. Checker claim
   ("wrong crop, blank leaf") is wrong on the evidence.
   **CORRECTION + exact re-measurement (2026-11-30, answering Duck's
   challenge):** frame 84 IS the landed frame by the checker's own
   definition (land_s 2.5 + 0.3 settle) — the prompt's "mid-move" phrase was
   imprecise. Reproduced with the checker's exact formula (region = landed
   page rect, ink = gray <110, matte excluded): **0.0174** — the checker
   measured correctly. The real story is the threshold: the page's ink is
   FADED HANDWRITING (region gray percentiles 5%=153, 50%=199). Ink
   fraction by threshold: <110 → 0.0174; <130 → 0.0262; <150 → 0.0433;
   <170 → 0.1049 (inside the E6 print calibration band 0.10–0.28). The
   floor was calibrated on printed pages; this is a light-ink manuscript
   page — the right page, the right crop, fully legible to a viewer.
   Waiver case stands on this corrected reasoning (calibration class, not
   a film defect).

### final_gates — 2
4. **media: average video bitrate 7944 kbps < floor 8000** (OQ-11) — REAL
   numeric miss, 0.7% under. Not a content defect. Fix options: re-render
   with a higher bitrate target (full box re-render, ~7 h), or re-encode the
   assembled film at a higher target and re-run final_gates on it.
5. **flash: 4 non-exempt flashes within 0.300 s** (edges 28.367–28.667) —
   inside the first 0.5 s of E11_05 (DocPage starts 28.12). Frame at f851
   viewed: document mid-zoom, highlight drawing on. These are camera-settle
   luminance steps, not flashing. Owner ruled the flashing topic unimportant
   (2026-11-30); F-1 شورا B stands: episodes' flash verdicts rest on the
   coordinator's independent scan (flash_scan.py) — to be run on the film
   after transfer.

## Coordinator's independent scan (flash_scan.py) — run on the transferred film 2026-11-30- Scan verdict: FAIL — 3 coherent-flash windows, first at t=510.23 s.
  The scan did NOT flag t≈28.4 s (the frozen checker's location).
- t=510.23 s frame-verified: the boundary between two KineticStatement shots
  (501.59–510.25 prospectus page → 510.25–521.24 Morgan photo). Frames show an
  ordinary dissolve: statement plate fades out over the page, new shot's plate
  fades in over the photo. The central dark plate band (>25% of frame) goes
  dark→light→dark within ~1 s, which the cell detector reads as a zigzag.
  NOT strobing — a designed transition. The other 2 windows are the same
  transition class.
- Conclusion: neither checker's FAIL corresponds to actual flashing.
  Frozen checker flagged a camera settle (28.4 s); the scan flagged designed
  dissolves (510.23 s etc.). Frame evidence for both is in this file +
  scan510/ frames + probe frames.

## Duck's evidence challenges — settled by measurement (2026-11-30)
Duck (vote A) challenged three adjudications; measured answers:
1. **Item 5 luminance numbers (t=28.2–28.9 s, 21 frames):** whole-frame mean
   luma drifts monotonically 0.7534 → 0.7450; largest single-frame step
   **0.0022** (flash thresholds are ~0.10); NO oscillation; saturated-red
   area 0.0 throughout. Large changes are LOCAL only (max per-pixel delta
   0.937 at the moving highlight edge; mean per-pixel delta 0.079). The
   frozen checker's 4 hits sit at exact 0.1 s spacing — a local-edge
   artifact, not a frame-wide swing. Adjudication HOLDS, now with numbers.
2. **Item 3 ink at the landing frame:** see the correction under FAIL 3 —
   frame 84 is the landed frame; checker-exact reproduction 0.0174; the
   page is faded handwriting (threshold sensitivity table there).
3. **Items 1–2 highlight position:** E11_14's landing frame (probe file
   probe-e11_14-end.jpg) shows the highlight band on the "Ten thousand
   dollars" row, fully inside the frame with margins on every side.
   E11_49 carries no highlight band (framed passage page); the passage
   text sits fully inside the frame (probe-e11_49-end.jpg).

## Hark's settling tests — run 2026-11-30, both settle FOR the adjudications
Hark (vote C-in-substance) named two measurements that would settle its
open questions; both were run on the transferred film:
1. **Item 3 timing (landing vs motion stop):** inter-frame motion energy
   over E11_01 frames 45–130 falls steadily, then drops ~70× in one frame
   AT frame 75 (0.00203 → 0.00003) — exactly land_s = 2.5 s — and stays at
   the noise floor afterwards. The checker's frame 84 is 9 frames AFTER
   the stop, fully settled. The manifest's landing time and the actual
   motion stop coincide; no cue leads the settle. Hark's stated condition
   for accepting the item-3 adjudication is met.
2. **Item 5 traces:** at the frozen checker's window (t=28.2–28.9 s) the
   frame-mean luma's largest step is 0.0022 with zero opposing swings
   (see Duck challenge 1). At the scan's first window (the t=510.246 s
   dissolve): frame-mean luma is flat ~0.469, makes ONE monotonic drop to
   ~0.287 at the shot cut, then flat ~0.29 — exactly one transition, no
   oscillation, zero opposing swings ≥0.10. Hark's test (">~3 opposing
   swings ≥10% within 1 s = real flashing") is NOT met at either window.
   The remaining two scan windows are being recomputed exactly (the scan
   prints only the first); traces follow in the record when known.
3. **Scan windows 2–3 (recompute finished 2026-11-30):** the scan's three
   violation windows are t=510.23, t=521.33 and t=562.07 (3 coherent
   flashes each). Frame-mean traces: t=521.33 — flat ~0.298, ONE step up
   to ~0.709 at the shot cut, flat after; zero opposing swings.
   t=562.07 — flat ~0.462, ONE drop to ~0.17 at a cut, flat after; zero
   oscillation. All three windows are single shot transitions. Hark's
   test is not met at ANY window; Sonnet 5.5's open condition (verify
   windows 2–3 before sealing) is satisfied. The شورا decision stands
   and does not reopen.

## Consequence
The record carries FAIL outcomes; the seal blocks FAIL (F-14). full_render
cannot seal as-is. Path: transfer film + record locally, run flash_scan.py,
then شورا decides: (a) waiver/adjudication for the 3 check_render FAILs,
(b) bitrate fix route, (c) flash per شورا B + scan result. No re-render
launched before شورا.
