# RED-TEAM BRIEF — Episode 11 papers (Morgan–Belmont gold syndicate, 1895)

You are an adversarial reviewer. Your job is to BREAK this episode's papers
before they are locked — not to praise them. Every claim you cannot break,
say so in one line. Every break must quote the exact sentence and cite the
pack file that proves the break.

## What you are attacking

The near-final narration script of a documentary episode and the research
papers behind it. The text is about to be LOCKED; after lock, changes are
expensive. This is the last cheap chance to catch errors.

## Files in the pack

- `research-brief.md` — the verified research brief (facts as cleared for
  use, including a banned-figures section)
- `gate1-verification.md` — independent verification of the brief against
  primary sources (28 claims checked)
- `claim-ledger.csv` — 30 claims C01–C30 with status
  (CONFIRMED / UNRESOLVED / CONTRADICTED)
- `narration.md` — the narration script under attack (8 sections)
- `narration-claims.md` — sentence-by-sentence trace from narration to claims
- `source-map.md` — where each fact comes from
- `comparison.md` — how three competitor videos treated the same story

## Attacks to run

1. **FIDELITY** — find any narration sentence that says more than its claim
   allows: overstatement, wrong scope (the booked profit in the syndicate's
   own book covers the AMERICAN syndicate's account only; the London
   account's profit is unknown), or a figure used past its evidence.
2. **BANNED FIGURES** — the press figures for the syndicate's profit (claim
   C30) are a newspaper's hypothetical arithmetic and may appear ONLY
   labelled as such, in the same sentence. The C28 newspaper item is
   UNRESOLVED and must not be stated as fact anywhere. Hunt for violations,
   including subtle ones.
3. **NUMBERS** — recompute every number in the narration from the claim
   ledger: totals, percentages (4.925% on $31,157,700 participations),
   dates, the interest figure. Any mismatch is a break.
4. **CHRONOLOGY** — read the narration in order; flag any place the timeline
   jumps backwards without the script signalling it.
5. **IDENTITY** — the episode's Belmont is August Belmont Jr. (the son).
   His father (d. 1890) must never be substituted in text or implied
   visuals. Flag any ambiguity.
6. **QUOTE** — the only verbatim quotation is the single word "Closed" from
   the syndicate's book. Flag anything else presented as a verbatim quote.
7. **EAR** — the script is spoken, not read. Flag sentences a listener
   cannot parse on first hearing (number piles, unclear referents,
   garden-path sentences).

## Rules

- Judge only from the pack. If a break needs a source outside the pack,
  mark it UNVERIFIED and say what source would settle it.
- Do not rewrite the script. Report breaks; the producer decides fixes.
- Scope: this attacks the EPISODE's papers only. If you spot a
  production-toolchain issue, note it in one line under "Out of scope" —
  it will be recorded, not acted on.

## Output format

For each break: `[severity: BLOCKER / MAJOR / MINOR]` — the exact quoted
sentence — the pack evidence (file + claim ID) — one line on why it breaks.

End with: total breaks by severity, and one verdict line:
LOCK / LOCK WITH FIXES / REWRITE (name the section).
