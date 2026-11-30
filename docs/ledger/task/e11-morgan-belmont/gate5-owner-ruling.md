# E11 Gate 5 — Owner Ruling (full_render released under a frozen-gate limitation)

Date: 2026-11-30. Episode: E11, the Morgan–Belmont gold syndicate of 1895.
Authority: شورا decision of 2026-11-30 (Gate 5 disposition round; record in
`runtime/e11/full-render/shora-gate5/shora-gate5-record.md`), adopted under
the owner's standing delegated approval of 2026-11-23. Vote count: A ×6,
C-in-substance ×1 (Hark). The synthesis adopts Hark's route because its
mechanism claims were verified in the frozen code by the coordinator and
the A route is not executable without breaking the freeze or editing the
run record.

## The deliverable this ruling binds

- File: final.mp4 (the box-assembled film, transferred and hash-verified)
- Bytes: 611,022,892
- SHA-256: 1618b198e2c1cc29e2a86c2e534c9398d0e10e3bed8a9724d84992b7bb175e6f
- Frames 17,966/17,966; duration 598.87 s; loudness −14.93 LUFS (PASS);
  sync offset PASS (worst lag +0.0000 s); frame count PASS; A/V parity PASS.

## The five FAIL outcomes released by this ruling

The run record (`run-record.json`, sha256
7847fce66eb15c524ef81e932d0d1dacf89ec1561d0c6e84447222ff85b63431) is kept
EXACTLY as the box wrote it. No one edits it; no re-run swaps a FAIL for
NOT_APPLICABLE. The stage cannot machine-seal: the seal's final_gates
binding requires exactly one final_gates:final = PASS with no blocking
sibling and never consults the exceptions register (verified in
episode_state.py, `_final_gates_binding_errors`). full_render therefore
stands as BLOCKED BY A FROZEN-GATE LIMITATION, released by this ruling.

1. check_render `A:E11_14:doc_zoom_centre` = FAIL — "doc zoom centre is
   not the document centre". Frame evidence: the landing frame is a dense,
   fully legible Gold Certificates table; the highlight band sits on the
   narrated "Ten thousand dollars" row, fully inside the frame with
   margins. The zoom deliberately targets the narrated row. Not a viewer
   defect (probe-e11_14-end.jpg).
2. check_render `A:E11_49:doc_zoom_centre` = FAIL — same check. Landing
   frame: the contract page ("Fifth" clause), legible, clean framing, the
   framed passage fully inside the frame. Not a viewer defect
   (probe-e11_49-end.jpg).
3. check_render `G:E11_01:docpage_content_floor` = FAIL — ink fraction
   0.017 < 0.02 at frame 84. Reproduced with the checker's own formula:
   0.0174. Frame 84 shows the participations ledger page, dense
   handwriting including the $31,157,700 total and "Closed" — not blank.
   The page's ink is faded handwriting (region gray percentiles 5% = 153,
   50% = 199); at a <170 threshold the fraction is 0.1049, inside the
   printed-page calibration band. The floor was calibrated on print; this
   is a light-ink manuscript page. Timing verified: inter-frame motion
   stops exactly at frame 75 = the manifest's land_s (2.5 s); frame 84 is
   9 frames after the stop, fully settled. Calibration class, not a film
   defect (probe: frame 84 viewed; motion trace in gates-adjudication.md).
4. final_gates `media` = FAIL — average video bitrate 7,944 kbps vs the
   8,000 kbps floor (0.7% under). Root cause is a library defect, not an
   episode defect: the frozen encode pin ENCODE_VIDEO_BITRATE = "8M"
   (render_chunks.py:800) sets the VBR target EQUAL to the floor, and a
   document-heavy film undershoots a VBR target by design. Visually nil.
   Recorded for v2.12 (adjudication item 14a). No honest path exists to
   gate and sign an externally re-encoded file; hand-writing a PASS into
   the record would be the F-4 laundering path and is refused.
5. final_gates `flash` = FAIL — "4 non-exempt flashes within 0.300 s",
   edges 28.367 / 28.467 / 28.567 / 28.667 s (the opening of E11_05).
   Frame-mean luminance trace t=28.2–28.9 s: monotonic drift 0.7534 →
   0.7450, largest single-frame step 0.0022, zero opposing swings,
   saturated-red area 0.0. The hits sit at exact 0.1 s spacing on a
   moving highlight edge — a local-edge artifact. The coordinator's
   independent scan (flash_scan.py) flagged three windows — t=510.23,
   t=521.33, t=562.07 — each frame-verified as a single shot transition
   (one monotonic step at the cut, zero opposing swings ≥0.10). No window
   in the film meets the real-flashing test (>~3 opposing swings ≥10%
   within 1 s over a large area).

Full evidence: `runtime/e11/full-render/gates-adjudication.md` (including
Duck's three evidence challenges and Hark's two settling tests, all
answered by measurement) and the probe frames in the same directory.

## Conditions

1. Upload PRIVATE only, and only the exact file whose SHA-256 is named
   above. The final_package rules carry no film-identity machine check
   (red-team F-8), so the coordinator verifies the hash by hand at
   upload time.
2. The owner's own viewing explicitly covers t≈28.4 s, t≈510 s,
   t≈521 s and t≈562 s at full speed (the coordinator both wrote the
   scan and adjudicated its flags; the owner's eyes close that gap).
3. This ruling is episode-only and expires 2027-02-28. It sets no
   precedent for the library or for other episodes.
4. Disclosure (stage rule F2): the box driver installed packages
   (pip + npm ci) during SETUP, before the render invocation; the render
   itself fetched nothing. Recorded here because the stage entry that
   would carry the attestation cannot be machine-created.
5. v2.12 backlog (red-team adjudication item 14): (a) encode target set
   above the floor with margin; (b) a governed waiver or
   blocked-by-limitation path for run-record outcomes; (c) wire
   --adjudications from render_chunks to check_render.
