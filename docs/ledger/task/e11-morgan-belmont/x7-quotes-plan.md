# Episode 11 — X7 quotes plan (Gate 2, for text lock)

Rule: docs/STAGE_RULES.md X7 — every planned QuoteCard is declared
in the text_lock evidence as a `quotes_plan` file: a JSON list of
{text, source} entries; every planned quotation must be a
contiguous passage of the locked narration, and is verified
against the source corpus under X5.

**The binding artefact is `quotes-plan.json` in this directory**
(a JSON list of {text, source}); the coordinator binds it as the
text_lock entry's `quotes_plan` evidence ({artifact, sha256}).
This document is the human-readable plan behind it.

## The plan: one quotation

The script contains exactly **one** verbatim quotation. A
mechanical scan of the spoken body of `narration.md` finds
quotation marks on exactly one line — The Exhibit — and the
proofing pass (narration-proofing.md) records the same result.

| # | Quoted text | Source | Where it lands | Treatment |
| --- | --- | --- | --- | --- |
| 1 | `Closed` | J. P. Morgan & Co., Syndicate Books, Vol. 1 (ARC 108), printed folios 20–24 — the American syndicate account's final settlement, September 20, 1895; claim **C29** | **The Exhibit**, first paragraph: "…the account of the United States Coin Purchase Syndicate was closed with a single word: "Closed."" | One QuoteCard on the syndicate-book page visual (the book scan is held locally, hash-verified — see asset-availability.md): the single closing word shown as written in the book, while the narration speaks it inside its sentence. No other QuoteCards are planned; no other passage of the narration is a verbatim quotation. |

The declared text is the word itself, `Closed`, without the
narration's sentence period: the period is the narration's own
punctuation, and the corpus carries the word with the period
outside the quotation marks (below).

## Verification (run at Gate 2 with the gate's own code; re-run by the gate at text lock)

Both halves were executed against this packet on 2026-11-29 via
`episode_state._quote_plan_errors` and `episode_state._quote_errors`
with a test entry binding `narration.md` and this plan:

- **Contiguity (X7 half): PASS.** `Closed` aligns as a contiguous
  passage of the narration — the single token inside the
  quotation marks in The Exhibit's first paragraph. The sentence
  carrying it contains no negation, so A3's negation-coverage
  rule is not engaged.
- **Source (X5 half): PASS.** The passage appears verbatim in
  the packet's source-side corpus: `research-brief.md` records
  the final settlement with "account marked "Closed"" (the
  gate's comparison is whitespace-normalised, mark-folded and
  case-insensitive). The claim ledger's C29 source quotation
  carries the same word from the books' printed folios 20–24;
  the ledger itself is not corpus and is not relied on for
  this check.
- **Why not `Closed.`:** declaring the text with the period was
  tested and FAILS the X5 half — the brief writes `"Closed".`
  (period outside the marks), so `closed.` is not a verbatim
  substring of the normalised corpus. The word as written in
  the book is `Closed`; that is what the plan declares.
- **No undeclared quotations:** because X5/X7 verify only what
  the plan declares, the scan above is the completeness basis:
  one quoted passage in the script, one entry in the plan.
