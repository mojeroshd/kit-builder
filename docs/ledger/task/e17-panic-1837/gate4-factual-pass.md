# E17 — D16 factual pass (scene_sample stage), 2026-12-09

Scope: the episode's factual state at the close of Gate 4.
Routes: (1) a fresh-eyes pass over the three delivered sample
windows and the rendered stills, reading every on-screen item
against the locked narration, the claim ledger, the series
catalogue and queue, and the pool (the D16 pass); (2) the
preflight validator's claim and licence binding audit; (3) the
credit-hold triage below, verified on re-rendered stills.

## Findings

1. D16 FRESH-EYES PASS — ZERO MISMATCHES. Every on-screen item
   in the three windows (beginning 0–20 s, middle 305.45–331.67 s,
   end 615.36–635.36 s) and the key stills outside them was read
   against its claim: the hero card counts to the dollar figure
   and its label carries the exact certified $37,468,859.97; the
   Woodbury letter's own table shows New York's $5,352,694 share;
   the September 1837 report page itself prints $42,468,859.97,
   $37,468,859.97, $1,165,575.18 and $9,367,214.98, matching
   C09/C10 as bound; the specie-clock chart plots exactly the
   three designated C15 values ($7.2M / $2.8M / $1.5M, Rousseau);
   the fourth-instalment card rests on exactly 9,367,214.98.
   An independent scan of all on-screen text surfaces against
   the 15 banned-claim patterns is clean. The EndCard names
   THE CONTINENTAL DOLLAR, the catalogue queue head, exactly.
   All items ACCEPTED as verified; no finding was REJECTED,
   and none was left untriaged.

2. CREDIT-HOLD FINDINGS — ACCEPTED AND FIXED. The full
   preflight's window gates (D6 covers credits) failed six
   shots whose full credit lines outlasted their on-screen
   spans (E17_19, E17_32, E17_42, E17_46, E17_62, E17_70).
   Fix, on the E16 pattern: the six on-screen credits shortened
   to the standing short form (short title + source) in the
   pool record; the full identification and licence text stay
   in the pool record unchanged. Stills for the six shots were
   deleted and re-rendered; the rebuilt preflight passes
   window_gates.

3. TTS JOURNAL MARKER — ACCEPTED AND FIXED. The first full
   preflight stopped INCOMPLETE at word-sync: the packet's
   TTS journal named no single accepted master (the ACCEPTED
   line for take "main" had never been appended at the voice
   stage, although voice.md records the acceptance and its
   basis). The marker line was appended with that recorded
   basis (commit 02ee443); the re-run binds the master and
   word-sync passes (998 reveals verified against acoustic
   onsets).

4. ADVISORY LAYERS — RECORDED, NOT REPAIRED (lean release
   contract, 2026-12-06). face_overlap FAIL (108 findings) and
   zoom_framing FAIL (28 findings) are recorded in the
   preflight record as advisory. The portrait shots were
   viewed on their stills: aim is on the measured eye line in
   every portrait (Woodbury hero, Van Buren ×2, Biddle); two
   end frames (E17_52 Van Buren daguerreotype, E17_67 Biddle
   engraving) sit tight on the face because both source
   portraits are themselves tight head studies — the same
   advisory class E16 shipped with. All other preflight
   layers PASS: validator, layout (1080p and 540p), geometry,
   word_sync, assembly, window_gates, stills_pack, band_fit,
   face_stage, endcard, chart_plate_margin, spec_parity,
   audio_denylist, asr-binding.
