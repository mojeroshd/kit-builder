# E12 Gate 5 — full-render adjudication, addendum 2 (Duck's conditions)

Duck (Opus 5.5) replied ACCEPT, with two conditions before the record closes
(chat https://duck.ai/?chatID=5fca08c6-51cb-4f5e-896c-1e3de1cc8947).
Both are met here. Sim's conditions were answered in addendum 1; Xingchi
accepted without conditions (shora-full-reply.md).

## Duck condition 1 — frame evidence for the 7 smoke highlight names, from THIS film

All 7 smoke-stage highlight names (E12_20, 21, 22, 23, 24, 26, 27) now have
three frames each pulled from final.mp4 (sha aa1c600b…5a95d2) and viewed by the
coordinator — 21 frames in frames-full/ (E12_26/27 mid + end−1 s from the
first pull; the 17 new ones extracted this round). Verdict per shot:

- E12_20 (charter passage): early t130.8 band drawing from the start, mid
  t134.7 fully painted, end t138.1 fully painted (title plate animating in
  at the bottom is a separate element).
- E12_21 (§35 sole depositors): early t139.6 drawing, mid t144.5 and end
  t148.8 fully painted over exactly the spoken passage.
- E12_22 (§1 authorised capital): early t150.3 drawing, mid t155.1 and end
  t159.4 fully painted.
- E12_23 (§60 state banks): early t160.9 drawing, mid t162.5 and end t163.6
  fully painted.
- E12_24 (ownership proportion): early t165.1 drawing, mid t166.6 and end
  t167.7 fully painted.
- E12_26 (§38 rediscount): early t180.6 drawing from the start; mid/end
  already confirmed in the first adjudication.
- E12_27 (§41 discount rates): early t192.2 drawing from the start; mid/end
  already confirmed in the first adjudication.

No band is missing, late, misplaced, or too small in any of the 21 frames.
Duck's REJECT trigger on this condition does not fire. The 5 zoom-centre
names need no new frames (manifest-only check, per Duck).

## Duck condition 2 — per-shot deltas from the full run, hashed

check_render-outcomes.json, sha256
aff29d07f77a118697d4863af5290cecc58175ee2198425b9110709a77598d23
(3,819 B; the file itself is preserved in the stage record). All 14 highlight
deltas, cited from it:

| shot | oracle delta | probe frame (segment-relative) |
|---|---|---|
| E12_20 | — (variant line: "1 spoken line(s) carry no ink on the reference frame") | — |
| E12_21 | 1.5 | 4490 |
| E12_22 | 2.2 | 4807 |
| E12_23 | 2.4 | 4932 |
| E12_24 | 0.0 | 5056 |
| E12_26 | 3.3 | 5746 |
| E12_27 | 4.5 | 5899 |
| E12_28 | 1.9 | 368 |
| E12_29 | 2.8 | 602 |
| E12_30 | 1.1 | 742 |
| E12_31 | 0.0 | 994 |
| E12_38 | 0.0 | 2210 |
| E12_40 | 0.0 | 2795 |
| E12_60 | 0.0 | 1485 |

All 13 numeric deltas lie in 0.0–4.5; E12_20's variant line is identical to
its smoke-run line. Every reported probe frame equals starts[sid] + band_to−5
from the manifest (exact for 10 of 13; within 1 frame for E12_38, E12_40 and
E12_60, which is the fractional-second rounding of shot boundaries at 30 fps
— the shots start at non-integer frame positions). No delta outside the range,
no probe frame inconsistent with the oracle's indexing. Duck's REJECT trigger
on this condition does not fire.

## Duck risk 3 — the 0.0-delta mechanism, confirmed from the oracle source (no clamping)

Duck asked whether the reference index might be clamped back to the same
frame. Read of pixel_oracle.py (measure_band, warmth, diff_mask) settles it —
there is NO clamping anywhere in the code. The mechanism:

1. measure_band differences the band frame against the reference frame and
   takes the DENSE region of the changed-pixel mask as the band bounds.
2. With a cross-shot reference (a different page), the changed pixels are the
   whole text block, so the dense bounds span the page's text area — not the
   band. warmth() then measures mean(R−B) inside that huge rect minus its
   surround strips (same cream paper) — the result collapses toward 0.
   A 0.0 delta between two near-identical cream pages is the EXPECTED output
   of this measurement, not a sign of clamping.
3. The one outlier proves the rule: E12_27's delta is 4.5, the highest.
   E12_27 is the last shot of SegA — its reference frame (band_to+1) lies in
   SegB, so ffmpeg extraction from SegA.mp4 fails and the checker's coded
   fallback fires (ref = band_to−1, opacity 0.2). A 1.0-vs-0.2 fade pair
   measures ~4.5, still under the 6.0 floor. The fallback is in the source
   (check_render.py L1527–1529); it fired exactly once, on the one
   segment-boundary shot.

v2.12 fix note (recorded in the brief): the oracle must use an in-shot
pre-draw reference, and the segment-boundary fallback must be handled
explicitly — the fix is not just "change the reference", it must also cover
the boundary case E12_27 exposed.

## Duck risks 4–7 — folded into the record

- Controls for the fixed checks (added to the v2.12 brief): positive control
  (a correct full-length band must PASS); a band ending before the shot ends
  must be handled correctly (the case where the old reference landed inside
  the shot); an on-centre push-in must PASS.
- Abuse limits on the named-FAIL path (added to the brief): sign-off from
  both council voices plus the owner for each named FAIL; the path is
  unavailable for any check that has shipped with passing negative controls
  in the current version.
- Hash continuity at upload: the exact file is re-hashed at the moment of
  upload and recorded; any remux, metadata edit, or tool touch between
  viewing and upload voids the ruling.
- Flash in plain words: the viewing message states that 4 flashes in 0.267 s
  is above the common 3-per-second threshold, with the ~7 s timestamp, so the
  owner's informed viewing is clear in the record.
