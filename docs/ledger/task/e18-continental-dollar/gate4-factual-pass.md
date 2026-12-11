# E18 Continental Dollar — D16 fresh-eyes factual pass (Gate 4), re-run

Re-run pass on the r49 master (614.98 s narration, film end
621.48 s), 2026-12-10. Packet: narration.md (re-locked B-3),
claim-ledger.csv (C01–C28), claims.md (banned B1–B10),
banned-claims.json, shotlist.json (93 shots), pool.json
(84 assets), build/design.md (era claim corrected),
narration-claims.md, spoken-figures.json, quotes-plan.json.
Stills: runtime/e18/scenes/stills-sheet-1.jpg … -4.jpg (all
four viewed, E18_01–E18_93 mid probes). Samples: full-mix
D12 set (0–20 s, chart 298.931–320.051 s, 601.48–621.48 s).

## Verdict: PASS

The three blocking defects from the first pass are fixed and
verified on the new stills. No new blocking factual defect
reaches the screen. Advisories below do not block under the
six-category release contract.

## First-pass blocking findings — disposition

- B-1 FIXED. E18_42 ("How much fake paper circulated, nobody
  knows…") is now backed by photo-archive-boxes, not the
  genuine $30 bill. That asset now backs E18_74's 3% card,
  where no counterfeit claim is made.
- B-2 FIXED. E18_62 ("Two days later, the day Madison wrote,
  Congress asked the states…") is now backed by
  photo-congress-room, not the Washington-to-Cooke 1776
  manuscript. No wrong document is presented as evidence.
- B-3 FIXED. Narration re-locked, re-narrated whole (r49):
  "Sixty-three million in 1778, and ninety-nine million more
  in 1779" — $99M is the ledger-derived balance
  (200 − 6 − 19 − 13 − 63, C03/C04), declared derived.
  E18_28 counts to $63,000,000 labelled "PRINTED THAT YEAR"
  only. Advisory: the $63M card holds through the spoken
  ninety-nine clause (no 1779 card in the design); label is
  year-neutral and the spoken figure correct — presentation
  note, not a factual defect.

## Changes since first pass, checked

- E18_26 now KineticStatement ("So Congress printed. Six
  million dollars in 1775.") — the 2.1 s shot cannot meet
  count-span + final-hold minima on r49 timing. Figure on
  screen verbatim; C03 covered by E18_27/E18_28.
- E18_07 label shortened to "WHO LOST"; $195,000,000 derived
  as before.
- E18_45 Franklin now carries BENJAMIN FRANKLIN label
  (closes A-11).
- Four credits shortened for D6 reading time (E18_19, E18_20,
  E18_26, E18_53); all PD/CC0, no attribution lost.
- design.md era claim corrected: mixed-era pool declared,
  identity_as_read is per-asset truth (closes design half of
  A-7/A-8).

## Advisories carried (non-blocking)

- A-1 E18_66 rests on exactly 100 while narration says "fell
  past a hundred for one" (C06).
- A-2 Derived figures unmarked on screen: E18_07 $195M,
  E18_05 97.5¢ (declared in packet).
- A-3 "About" dropped: E18_29 77%, E18_74 3%, E18_77 $2M.
- A-4 E18_13 June 22, 1775 card backed by May 10, 1775 bill.
- A-5 E18_07 backed by Virginia state bill (credit names it).
- A-6 QuoteCards E18_41/E18_52 front-truncated, no ellipsis;
  E18_78 "So who paid?" / THE LEDGER is a chapter card.
- A-7/A-8/A-9 Later/modern/earlier-century atmosphere images
  under era narration; pool identity candid; evidence
  documents genuine. Includes E18_42 modern shelving.
- A-10 E18_69 scale page (1828 table, 1777 columns) under
  Mar 1778–Mar 1780 values; E18_83 Providence Gazette under
  counterfeiting-unknown line.
- A-12 All 84 assets open licence in record (PD ×70, CC0 ×8,
  CC BY 4.0 ×5, CC BY 2.0 ×1); CC BY credits on screen; no
  source URLs in pool.json, so type-checked only.

## Checked clean

- Numbers trace to claim-ledger rows and match narration,
  incl. corrected 1778/1779; hero 200,000,000 → 5,000,000.
- Kinetic text verbatim (preflight validator/assembly/
  word-sync PASS). Quotes exact, attribution/date correct.
- Banned B1–B10 none asserted; counterfeiting volume
  explicitly unknown, no figure invented.
- 84 asset shots, 84 unique, no repeats. EndCard names
  THE GREENBACKS (queue head).
- Preflight with --data: validator, layout, geometry,
  word-sync, assembly, window-gates, stills-pack, band-fit,
  face-stage, endcard, chart-plate-margin, spec-parity,
  audio-denylist PASS; face_overlap + zoom_framing FAIL
  advisory under lean contract (build/preflight-record.json).

## Triage verdicts

- B-1: ACCEPTED — fixed, verified on E18_42 still (archive
  boxes backing, no genuine note as counterfeit).
- B-2: ACCEPTED — fixed, verified on E18_62 still (congress
  room backing, no wrong manuscript).
- B-3: ACCEPTED — fixed, verified in r49 narration ($99M
  derived) and E18_28 card label "PRINTED THAT YEAR".
- $63M card holding through spoken $99M: ACCEPTED as advisory
  (year-neutral label, spoken figure correct).
- A-1 to A-12 advisories: ACCEPTED as non-blocking under the
  six-category contract, recorded above for owner viewing.
- New blocking findings this pass: none. REJECTED: none.

## Spot re-check after render-join gate fixes (2026-12-10)

Scope: only the shots changed by the join-gate fixes
(build/render-gate-fixes-2026-12-10.md); narration, claims
and all other shots unchanged since the PASS above.

- E18_04: label "200,000,000 IN CIRCULATION · THE REAL
  DEBT" now reveals at count start (0.2 s) instead of
  count landing (4.82 s). The label names the starting
  figure the count descends from ($200,000,000 →
  $5,000,000, C15); mid still verified. No new figure,
  no claim change.
- E18_27: same Teniers money-changer asset, brightened
  exposure only; identity, credit and licence unchanged.
  Mid still verified: figures readable, $13,000,000 /
  "1776 · THEN 1777" unchanged (C03).
- E18_03: Madison portrait darkened slightly; identity,
  label "JAMES MADISON / MARCH 20, 1780" and credit
  unchanged. Mid still verified, portrait unharmed.

Verdict: PASS — no factual change reaches the screen.
