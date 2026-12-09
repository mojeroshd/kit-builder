# E16 — D16 factual pass (scene_sample stage), 2026-12-08

Scope: the episode's factual state at the close of Gate 4.
Routes: (1) an independent fresh-eyes agent pass over the
three delivered sample windows and the rendered stills,
reading every on-screen item against the locked narration,
the claim ledger, the series catalogue and queue, and the
pool (the D16 pass); (2) the preflight validator's claim
and licence binding audit; (3) the credit-hold triage
below, verified on re-rendered stills and on a frame of
the rebuilt sample file.

## Findings

1. D16 FRESH-EYES PASS — ZERO MISMATCHES. Every on-screen
   item in the three windows verified against its claim
   (qualifiers preserved: ABOUT / ESTIMATED ride the cards
   whose claims are qualified), the locked wording, and
   the shotlist; the banned-claims scan is clean; the
   EndCard names THE PANIC OF 1837, the catalogue queue
   head, exactly. All items ACCEPTED as verified; no
   finding was REJECTED, and none was left untriaged.
   (Scope note recorded by the pass itself: the 162½
   figure begins just after the beginning window cuts at
   20.00 s, so it is outside the sample — not a defect.)

2. CREDIT-HOLD FINDINGS — ACCEPTED AND FIXED. The full
   preflight's window gates (gate_text_hold; D6 covers
   credits) failed eight KineticStatement shots whose full
   archive credit lines outlasted their on-screen spans.
   All eight findings ACCEPTED as real. Fix: the on-screen
   credits shortened to the channel's standing short form
   (short title + source), in the pool record and the
   shotlist together (the credit binding keeps them
   equal); the full catalogue identification stays in the
   sourcing/licence records (the batch meta files' source
   pages and licence-verbatim quotes) and the pool
   identity text; no licence field changed.
   - E16_01: "The Gold Room bulletin board on Black Friday,
     September 24, 1869 · Library of Congress (LCCN
     2006685436)" → "Gold Room bulletin board · Library
     of Congress" (span 3.10 s, needs 2.80 s)
   - E16_15: "$50 Legal Tender Note, Series 1862 ·
     Smithsonian National Numismatic Collection, via
     Wikimedia Commons" → "$50 Legal Tender Note, 1862 ·
     Smithsonian National Numismatic Collection"
     (5.00 s / 3.60 s)
   - E16_23: "Fall River steamer Bristol in drydock · New
     York Public Library (E. & H.T. Anthony stereoscopic
     view)" → "Fall River steamer Bristol in drydock ·
     New York Public Library" (5.20 s / 4.00 s)
   - E16_25: "Jay Gould, by Eastman Johnson · Smithsonian
     National Portrait Gallery, via Wikimedia Commons" →
     "Jay Gould, by Eastman Johnson · Smithsonian
     National Portrait Gallery" (4.23 s / 3.60 s)
   - E16_39: "Jay Gould, seated · Library of Congress
     (item 2005691512)" → "Library of Congress"
     (1.50 s / 1.20 s). Source alone: the shot is 1.76 s,
     the asset appears in no other shot, and even a
     minimal subject + source credit (4 units, 1.60 s)
     exceeds the span.
   - E16_48: "Thomas Nast, 'What a fall was there, my
     countrymen!' · Harper's Weekly, October 1869 ·
     Library of Congress (LCCN 97519098)" → "Harper's
     Weekly" (1.47 s / 1.20 s). Source alone, same reason:
     the shot is 1.72 s and the asset appears nowhere
     else.
   - E16_58: "Henry Adams, 1858 · Massachusetts Historical
     Society, via Wikimedia Commons" → "Henry Adams,
     1858 · Massachusetts Historical Society"
     (3.60 s / 2.80 s)
   - E16_59: "James Fisk Jr., engraving · Goodspeed, Life
     of Col. James Fisk Jr. (1872), via Wikimedia
     Commons" → "James Fisk Jr., engraving · Goodspeed's
     Life of Col. James Fisk Jr. (1872)" (5.67 s / 4.80 s)
   Each shortened credit verified on its shot's
   re-rendered stills (mid frames viewed; statement,
   plate and framing unchanged), and the full preflight
   re-run passes window-gates with text_hold=pass.

3. SAMPLES REBUILT AFTER THE FIX — DELTA RECORDED. The
   D16 pass ran on the sample file of sha256 075a0003….
   Of the eight changed shots only E16_01 (0–3.36 s) sits
   inside a sample window (the beginning window, 0–20 s);
   the other seven fall outside all three windows. The
   sample set was therefore rebuilt with build_samples
   from fresh window renders off the corrected pilot
   (new input identity b0a3102c…; new samples sha256
   4b2860a8…), and the sole on-screen difference from the
   reviewed file is E16_01's shortened credit, verified
   on a frame extracted from the rebuilt samples.mp4 at
   1.7 s: "Gold Room bulletin board · Library of
   Congress", bottom-left with the gold bar, as on the
   stills. The factual verdict of finding 1 carries to
   the rebuilt file on that evidence.

4. ADVISORIES STANDING, NOT TRIAGED HERE. The preflight
   record carries face_overlap (63 findings) and
   zoom_framing (46 findings) as FAIL recorded under the
   lean release contract (2026-12-06) — advisory at this
   stage, reported in the record, binding only at the
   full-render / final-viewing stage. Neither ACCEPTED
   nor REJECTED at this stage.

## Verdict

PASS. The six blocking categories stand: claim binding
PASS, licence record PASS (validator), design framing
PASS (layout + geometry), word-sync PASS, render
integrity PASS at this stage's layers (assembly,
window-gates, stills pack, spec parity, endcard, audio
denylist), final viewing reserved to the full-render
stage.
