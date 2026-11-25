# LAB v2.9 — Text lock review record (X1/X2)

Independent review: two reviewers who did not write the draft.
First review: 6 of 8 sheet items FAIL (see fix log below). The author
fixed every FAIL and watch item; an independent re-reviewer re-issued
the full sheet against the fixed text (`self-check.md`): **all 8 items
PASS, no FAIL or watch items remain**, X3 audit clean, section shares
all within the ±5-point flex.

## Fix log (first review → fix → re-review verdict)

1. Hook misdated the report ("In March 1980 … wrote this"; the report
   is October 1982) → opening now dates the report correctly. PASS.
2. Ledger never named who profited → "Who profited? Nobody." added;
   "The family kept its oil." names what was retained. PASS.
3. Closing opened an unnamed question → the closing now names it
   ("whose money backs a market, and who pays when it fails"). PASS.
4. Exhibit beat ended flat → "… — and for six days, officials feared
   it might break the financial system." PASS.
5. Break restated the liquidation rule three times; two ambiguous
   referents → the "futures could be sold, but not bought" clause was
   cut; "the family's own oil company", "silver Engelhard already
   held". PASS.
6. "Six big brokerages" rested on the GAP_SCOPE C22 figures → claim
   C26 added (report p. 5, six broker-dealers, SUPPORTED); the
   sentence cites C10;C26. PASS.
7. Undeclared approximations (123M position sentence; 19,350 / 96.8M
   futures sentence) → declared_rounding entries added. PASS.
8. Three factual FRAMING sentences unmapped → CLAIM-bound to C11,
   C15, C17. PASS.
9. Verdict-line justifications sat in the map's declared_rounding
   column → cleared; the justifications live here instead:
   "The brokers were kept whole." / "The position was unwound, not
   defaulted." / "The risk moved to the banks." are verdict lines on
   the C18 refinance (obligations refinanced through the Placid Oil
   bank loan; no broker default occurred); "Who profited? Nobody."
   (C18;C19) records that the settlement record names no profiting
   party; "The family kept its oil." rests on Placid Oil remaining
   owned by Hunt family trusts (report p. 7).

## Reviewer calls rejected on frame-verified evidence

- Quote Q1 (Exhibit, C01) was marked MISMATCH against the pdftotext
  layer (stray period after "to", lowercase "u.s."). The printed page
  images govern: report p. 3 ends "…might seriously disrupt the" and
  p. 4 opens "U.S. financial system." — the quote matches the printed
  page exactly; the txt differences are OCR artifacts. The
  re-reviewer inspected both page images directly and resolved the
  item SUPPORTED.
- The "precarious" gloss was called an overstatement of C12. The
  printed p. 118 sentence itself reads "…the precariousness of Bache
  Group's overall financial situation as described elsewhere in this
  report." C12's quotation was corrected to that image-verbatim
  sentence (status SUPPORTED); the re-reviewer resolved the item
  SUPPORTED on the image.

## Post-sheet delta (one word, coordinator-verified)

After the re-review, the author corrected one word in the Machine
paragraph: "about three dollars" → "about two dollars", with the map
row's declared_rounding updated to the doubly-sourced basis (report
p. 32, printed page image: silver "then selling for about $2 per
ounce" in the early 1970s; the $2.80–$3.10 range is the late-1973
first major buys, p. 31). The sheet's evidence quote for that row
predates the correction; the correction is recorded here so the
sealed record shows it, and the changed sentence was verified by the
coordinator against the p. 32 page image.

## Machine proof

`proof_narration.py narration.md --allowlist proof-allowlist.txt` →
PROOF PASS (675 words, 0 notes), run directly by the coordinator on
2026-11-25. Note: the wired episode_state check applies to entries
with applicability date ≥ 2026-11-26 (PROOF_FROM); this entry is dated
2026-11-25, so the gate may not fire at record time — the proof was
run and passed regardless, and the allowlist is bound in the evidence
as `proof_allowlist`. Recorded as a date-edge observation, not a
defect.
