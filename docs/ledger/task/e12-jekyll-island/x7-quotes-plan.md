# Episode 12 — X7 quotes plan (Gate 2, for text lock)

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

"that bill would have no chance whatever of passage by Congress"
— Frank A. Vanderlip, Saturday Evening Post, February 9, 1935,
spoken in The Warning. It is a contiguous passage of the locked
narration and an exact substring of Vanderlip's sentence as
quoted in full in research-brief.md §1 (claim C11). The
narration's sentence ends at "Congress"; the surrounding
paraphrase ("Exposure would be fatal, he wrote") is narration,
not quotation — the boundary was set by the Duck red-team round
(finding D10) so the card and the read end exactly at the quote.

## Deliberately NOT quotations

- The Stephenson-carried wordings (claims C06, C45) were REFUTED
  as verbatim by the Gate 2 verification (Mullins spliced and
  altered them; C45's meaning was inverted). They are paraphrased
  in the narration and will never appear as quotations.
- Warburg's uniform-rate line (C13) is unresolved against the
  printed page; the narration states the plan's own §41 rule
  (C14) instead.
- Two prose quotations of documents appear in the narration and
  are verified under X5, but are not QuoteCards: the 1912
  Democratic platform sentence (C32) and "a sum sufficient" (C02).
