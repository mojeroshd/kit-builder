# Episode 11 — X4 duration plan (Gate 2, bound to the actual script)

Rule: docs/STAGE_RULES.md X4, source TOOLCHAIN/RULES/story_craft.md
v17 and TOOLCHAIN/RULES/adaptive-duration.md — bind a duration
plan to the actual script; never stretch, pad or speed the
narration to hit a duration target.

- **Script:** `narration.md` in this directory — 1,662 spoken
  words (the packet's own counts, in the script's header table,
  after the 2026-11-29 red-team fix pass; the Ledger card is
  screen text and is not counted).
- **Policy:** `adaptive-understanding.v1`. This document carries
  the field set of the machine plan (`ledger.adaptive-duration.v1`)
  for the Gate 2 packet. The hash-bound JSON twin
  (`narration.duration-plan.json`) is generated against the
  production-format script at text lock: the production parser
  does not accept this packet draft format (verified 2026-11-29 —
  the toolchain's template command returns BLOCKED, "valid actual
  script required"), so no JSON plan is asserted here that the
  validator could not check.

## The story in one promise

- **Audience promise:** the famous Morgan–Belmont rescue of 1895,
  settled from the syndicate's own account book — what the
  rescuers actually took, and who paid.
- **Causal answer:** the Treasury's gold drained through the
  endless chain (redeemed notes reissued and presented again), so
  two public bond sales could not hold the reserve; the private
  contract of February 8, 1895 refilled it, and the American
  syndicate booked a profit of 4.925% on its participations.
- **Evidence boundary:** the surviving book is the American
  syndicate's account only; the London account's profit and the
  managers' commission total are unknown and are spoken as
  unknown; the press's four-million figure was a hypothetical,
  never a booked profit.

## Pacing

- **wpm_min 150, wpm_max 170** (`time_stretch: false`,
  `padding: false`) — inside the 110–170 advisory band, so no
  deviation reason is required.
- **Basis (actual matching narration evidence, not a template
  default):** the channel voice's sealed masters —
  E8: 1,725 words in 616.76 s = **167.8 wpm** implied, per-piece
  149–184 wpm (docs/ledger/task/e8-panic-1792/voice.md); E1
  master 164 wpm; E7 master 165.1 wpm. The range brackets the
  master-level family (164–168) and the slowest measured piece
  pace (149), because this script is number-dense like E8's and
  pace varies by take. No new synthesis was made to calibrate.
- **Planning table** below uses the range midpoint, **160 wpm**;
  the budget window uses the full range.

## Sections (every section of the script, in order)

| # | Section | Words | Est. seconds @160 wpm | Question it answers | New understanding | Loss if removed |
| --- | --- | ---: | ---: | --- | --- | --- |
| 1 | The Exhibit | 75 | 28.1 | What does the book record, against the press's four million? | The evidence is a primary document — the account itself, closed September 20, 1895 — and the famous figure is contested. | The hook and the evidence promise vanish; the episode becomes a retelling. |
| 2 | The Question | 82 | 30.8 | Whose money rescued the Treasury, what did the rescuers take, who paid? | The three questions The Ledger will answer, and the standard of proof: the book, not the newspapers. | No promise to pay off; the settlement lands without a frame. |
| 3 | The Rules | 178 | 66.8 | Why was the Treasury's gold a finite, drainable pile? | Notes are redeemable claims on the reserve; the Sherman Act added claims; a redeemed note is reissued — the rule that made the pile mortal. | The endless chain is unintelligible; the crisis reads as bad luck. |
| 4 | The Machine | 284 | 106.5 | Why did two successful 1894 bond sales fail to stop the drain? | The chain in motion: redemption recycles the claims; the December/January withdrawals; Congress refuses gold-bond authority. | The syndicate contract looks like a choice instead of a forced move. |
| 5 | The Warning | 147 | 55.1 | Was the failure foreseen? | Stewart's April 1892 warning is documented, in print, in time — and not proven heard and shrugged off; the evidence boundary is stated aloud. | Either a false "ignored warning" claim, or the foreseeability beat is missing entirely. |
| 6 | The Break | 306 | 114.8 | What did the government do at $41.3 million? | The February 8, 1895 contract: terms, the Europe clause as written with its performance caveat, best efforts, the lapsed 3% window; $65,116,244.62 delivered; the reserve restored. | The rescue's price and terms — the thing being settled — never enter the episode. |
| 7 | The Ledger | 409 | 153.4 | What did the rescuers actually take, and who paid? | Booked profit 4.925% = $1,534,516.72 on $31,157,700 (American account only; London unknown); the managers' lines; the commission total unknown; the press figure a hypothetical; the public pays thirty years of 4% interest. | The payoff and the honesty boundary both vanish; the episode asserts what it promised to prove. |
| 8 | The Echo | 181 | 67.9 | Did the rescue cure anything? | It worked and did not cure: the chain unrepaired, the reserve relapsing by December, the 1896 public issue, and the legend's political afterlife against the book's smaller story. | No verdict; the episode ends at the settlement instead of at its meaning. |
| | **Total** | **1,662** | **623.3** | | | |

## Budget

- **Non-overlap holds:** 0 s — none planned at Gate 2; any hold
  already covered by speech is not added again, and no hold is
  invented to reach a clock.
- **Ending:** `ending_seconds` 0 — the spoken ending sits inside
  The Echo; no separate non-narrated tail is planned. (If scene
  design later implements an end-card tail, the plan is revised
  before audio, not widened after it.)
- **Narration window:** 586.6–664.8 s (1,662 words at 170–150
  wpm); **final window** the same (ending 0). Midpoint ≈ 623 s.
- **Position: `longer`** against the 540–600 s planning
  reference.
- **Runtime reason:** the script runs ~160 words past the
  ~1,500-word reference because of three causal steps the
  comparison identifies as this episode's full-length advantage
  — the delivered-gold total in The Break, Congress's refusal in
  The Machine, and the post-contract exchange operation in The
  Ledger. Each changes what the evidence shows; none is filler
  or repetition (narration.md header; X1 review).
- **Scope split decision:** one promise only — no split. The
  London account is a boundary of this story, not a second one.

## Editorial checks

- **Compression loss:** cutting to the reference window would
  force dropping one of the three causal steps above — the
  delivered total, the refusal, or the exchange operation — and
  each deletion changes the meaning of the evidence, not just
  the length.
- **Redundancy removed:** the شورا fix pass already cut the
  draft's duplications: the booked figure no longer appears in
  both The Exhibit and The Ledger (F-1), the spoken figures in
  The Ledger are rounded except the payoff (F-3), and The
  Warning's disclaimer was compressed to one clause (F-12).
- **Visual vs spoken:** the exact figures live on the Ledger
  card (screen text) so the ear carries cents only on the
  payoff figure and the delivered-gold total that anchors the
  premium; the chain is carried by the map-flow visual, not
  by extra narration; the book's page carries the "Closed."
  moment (see x7-quotes-plan.md).

## Limitations

Pre-audio estimate only: the actual decoded narration governs
later, and pace varies by take and by number density (E8's
pieces ran 149–184 wpm). This plan binds editorially — it is not
a clock promise, not production consent, and not a reason to
regenerate audio for duration alone.
