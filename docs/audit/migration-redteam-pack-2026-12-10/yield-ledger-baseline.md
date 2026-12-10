> Historical record: migration red-team evidence pack, 2026-12-10; active rules are in docs/RULES.md.

# Step 0 — Yield-ledger baseline (from the register's fired-evidence ONLY)

- Source: `check-register-2026-12-07/register.md` §2.6 (fired evidence) and §8
  (retire/merge candidates). Nothing here is invented, re-derived, or taken from the
  design answers. Where the register has no evidence, the cell says so.
- **Minutes: the register records NO critical-path minutes for any check — not one
  figure, anywhere.** Every row's minutes cell is therefore "not recorded". The
  adopted plan's condition (no demotion/merge/retirement lands until the yield
  ledger carries minutes and real exposures) is **not yet satisfiable** for any
  check; minutes must be measured from the next open episode onward.
- Definitions used (kept apart, per the decision record): **production real catch**
  = fired in production on the episode's own data and named a real defect;
  **retrospective catch** = fired when re-run later over a real, already-produced
  packet and named a real defect; **false positive** = fired, frame-/triage-proven
  not a defect; **machinery-gap INCOMPLETE** = fired because the machinery/ledger
  shape prevented judgement, not because the film was wrong.
- "No firing found" is **not** proof of exposure. Exposure is listed only where the
  register itself establishes that the check ran over that episode's real record.

| Check | Production real catches | Retrospective catches | False positives | Machinery-gap INCOMPLETEs | Episodes exposed (per register) | Minutes |
|---|---|---|---|---|---|---|
| Claim-value binding (validator) | 0 named as a wrong-figure catch | 0 | 0 | **1 — E15**: designated mode could not run, sealed ledger has no `claim_value` column; Gate 4 stopped, no preflight record written (DECISIONS.md:3245) | Not established per-episode in the register | not recorded |
| Licence record check (validator) | 0 — "No in-production firing found"; every sealed preflight E11–E15 records validator PASS | 2 grammar findings over real strings (old prefix matcher "refused six real E14 strings", DECISIONS.md:2977; E13 newspaper string refused by pre-round grammar, DECISIONS.md:3082) — checker-grammar findings, not episode defects | 0 in production (the retrospective findings were of the checker, over real strings) | 0 | E11–E15 (sealed preflight records cited) | not recorded |
| Banned-claims scan (validator) | 0 real | 0 | **4 — E15** (cues E15_035/E15_099, shots E15_28/E15_77; refutations sat in the next cue, outside the per-source excuse rule; DECISIONS.md:3194). Checker-scope gap, since fixed by the era-split excuse rule | 0 | Not established per-episode in the register | not recorded |
| Word-sync audit (stamp-based form) | 0 real | 0 | **94 failed pairings — E9**, frame-verified ZERO true violations (LESSONS L393); blocked the E9 scene-stage seal | **1 — E15**: first lib-2.16 run INCOMPLETE on the real packet, master-locator machinery defect (DECISIONS.md:3255) | E9, E15 (firings cited); full exposure list not established | not recorded |
| Acoustic onsets (word-sync successor binding) | 0 (not in production at E14) | **1 class — E14**: 41 violations over 939 acoustically checked reveals on the sealed shotlist + real master, incl. the owner's own catch E14_13 (DECISIONS.md:3040). Note: word_sync had read PASS on E14 while this defect existed | 0 | 0 | E14 (retrospective audit) | not recorded |
| Validator focal/face audit | **E13** (first shotlist build: VALIDATOR FAIL, 25 violations incl. face-leaves-frame and focal-outside-face-box; validator-run1.txt, episode/e13) and **E15** (5 findings: E15_02/06/13/50/57; DECISIONS.md:3275) — production firings; the register does not split how many of the 25/5 were defects vs design fixes | 0 | 0 recorded | 0 | E13, E15 | not recorded |
| Face-overlap layer | **E15**: sealed preflight records `face_overlap: "FAIL"` (e.g. E15_04, occluders ≥15% of the derived face box); "57 findings = 56 violations + 1 incomplete reason" (DECISIONS.md:3299). Now advisory | 0 | 0 recorded | 0 (the 1 incomplete reason is counted inside the 57 findings; the register does not classify it further) | E15 (sealed record cited) | not recorded |
| Zoom-framing layer | **E15**: FAILed the design standalone, 32 violations (DECISIONS.md:3262) | **E14**: FAILed the shipped, owner-approved shotlist, 30 violations (13 EYE_TARGET) — later judged **partly miscalibration** | partly (the E14 half, per register) | 0 | E14, E15 | not recorded |
| EndCard check | 0 — in E15's production preflight it PASSed | **E14 (would-have-caught)**: against the current catalogue, E14's pre-fix "THE PANIC OF 1907" FAILs both prongs — but the gate was built after E14's Gate 4 had passed, so it never fired in production (DECISIONS.md:2866) | 0 | 0 | E15 (production PASS cited) | not recorded |
| Audio denylist | 0 — "No firing found" | 0 | 0 | 0 | E15 only (the only production record in scope is a PASS). Origin defect is E6 | not recorded |
| Window gates | 0 — "No firing found" | 0 | 0 | 0 | **E11–E15**: all five sealed preflight records show `window_gates: "PASS"` with empty violations in every sub-gate (verified by parsing the records) | not recorded |
| Chart-plate-margin | 0 in production | **E14**: on the sealed manifest, FAIL, 6 violations on E14_35 (axis label −5.77 px) — the defect the owner caught by eye (DECISIONS.md:3037). On E15 it measured 0 enforced-kind labels | 0 | 0 | E14 (retrospective), E15 (measured) | not recorded |
| Spec-parity | 0 (on E15 it ran in production and PASSed: 446 fields, 0 divergences) | **E14**: names exactly the six NumberCard kickers that never reached the screen, on the recorded packet (DECISIONS.md:3113–3114) | 0 | 0 | E14 (retrospective), E15 (production) | not recorded |
| Asset-mix D15 gate | **E11 (cap breach, in production)**: measured flat backing 66.036% vs the 40% cap; forced a full شورا waiver decision (register row W4). A breach of a style cap, waived — recorded here as the register records it, not as a film defect | 0 | 0 | 0 | E11–E15 (E12–E15 all measured under the cap) | not recorded |
| Band-fit (preflight layer) | 0 — PASS in every sealed record E11–E15 | 0 | 0 | 0 | E11–E15 (sealed records cited) | not recorded |
| check_render §D highlight proof | 0 real | 0 | **E12 ×14 and E13 ×3 — every named shot frame-proven false** | 0 | E12, E13 | not recorded |
| Determinism spot-check (F9) | **E14 (fired, no defect)**: 76 probes compared, 27 within the 0.5% threshold, 49 over — triage found no wrong content (frame-boundary extraction artefact). NOT_APPLICABLE on E11–E13 (no stills at the join) | 0 | 1 firing, no wrong content (register's classification; not labelled a checker false positive in so many words) | NOT_APPLICABLE E11–E13 (no stills at the join — an exposure gap, not a pass) | E14 only (E11–E13 not exposed) | not recorded |
| Flash leg (final_gates) | 0 real — fired on **E11, E12, E13, E14** (e.g. E13: "4 non-exempt flashes within 0.300s" at E13_04's opening; E14: a slow Ken Burns transition); in every case ruled/adjudicated, never a strobe defect. (Topic closed by the owner's ruling 2026-11-30; history only) | 0 | 4 episodes' firings, all ruled artefacts | 0 | E11–E14 | not recorded |
| check_render (whole tool) | Firings on E11, E12, E13, E14. **E13**: overall FAIL, 9 failures (doc zoom centre ×4, highlight ×3, photo-motion, DocPage content floor) — doc_zoom_centre and highlight proven false positives, the ink floor a marginal miss. **E12**: 19 FAILs, all adjudicated false verdicts of two checker defects | 0 | E12: 19; E13: at least 7 of 9 (×4 zoom centre + ×3 highlight) | 0 | E11–E14 | not recorded |
| final_gates (whole tool) | **Real defect caught — E15**: first assembled film failed (video 200.26 s vs 593.39 s audio; fps 88.858 vs spec 30 — a genuinely collapsed timeline, caught before delivery; DECISIONS.md:3303 / LESSONS L520). **E14**'s first assembly failed the same way. **E13**: media FAIL (bitrate 7,941 < 8,000 kbps) + flash FAIL | 0 | flash leg only (see its row) | 0 | E11–E15 (register: "Yes — E11–E15 (incl. a real defect)") | not recorded |
| Gemini QC (final-film viewing; P5 tool) | **E15 (real major defect)**: pass 1 found the same crowd photograph at ~00:10 (E15_02) and ~00:39 (E15_06) under two archive credits — two copies of ONE photograph. Upload blocked; fixed by amendment A52 | 0 | 0 | 0 (the later re-check's provider-side failures are not firings of the check; they are recorded in the E15 Gate 5 notes, not the register) | E15 | not recorded |
| Golden diff | 0 — "No firing found"; appears only as PASS/percentages on template-change proofs; a library-change tool, no episode catch E9–E15 | 0 | 0 | 0 | No episode exposure established (library proofs only) | not recorded |
| DocPage readability | 0 — "No firing found (E9–E15)"; its only recorded real-artifact run predates E9 (pre-format pilot samples) | 0 | 0 | 0 | Not established E9–E15 | not recorded |
| Small-speaker check | 0 — "No firing found (E9–E15)"; origin is the E6 pilot; in scope it only runs inside the E12/E13 audio builds with no failure recorded | 0 | 0 | 0 | E12, E13 (runs inside audio builds, no failure recorded) | not recorded |
| Unexpected-text scan | 0 in E9–E15 — "No firing found"; its one real catch is **E7** (the "HOUSEKEEPING." running head), before the window | (E7 catch predates the register's E9–E15 evidence window) | 0 | 0 | Not established E9–E15 | not recorded |
| Catalogue check | 0 — "No firing found"; the only real-data run recorded is a pass (13 published entries vs the uploads playlist, exact 1:1) | 0 | 0 | 0 | 1 real-data run (a pass); episodes not named | not recorded |
| Design precheck | 0 — "No production firing found"; its real-data proof is a fixture reconstruction of E13's run-1 defects (DECISIONS.md:3073); on the sealed E13/E14 mappings it PASSes; no E15 packet mentions it running | 0 (the E13 proof is a fixture reconstruction, not a catch) | 0 | 0 | E13, E14 (fixture/sealed-mapping runs); E15 not exposed | not recorded |
| Film parity check (shadow) | 0 — by design it has no floor and cannot fire; calibration over 3 episodes was still in progress in the register's window | 0 | 0 | 0 | Calibration runs only; no production exposure as a gate | not recorded |

## What this baseline does and does not establish

- It establishes the register's fired-evidence, sorted into the four kept-apart
  classes, for the checks the register has evidence about.
- It does **not** establish five actual exposures for the §8 zero-catch candidates
  (window gates and licence have E11–E15 record evidence; audio denylist has one
  production record, E15; catalogue check one unnamed real-data run; golden diff,
  DocPage readability, small-speaker, unexpected-text, design precheck have no
  five-episode exposure evidence in the register). "No firing found" must not be
  read as "ran five times and caught nothing".
- It contains **no minutes at all** (see the note at the top). Under the adopted
  plan's own condition, no demotion/merge/retirement may land on this baseline
  alone; exposures and minutes must be completed from the next open episode's
  production records first.
