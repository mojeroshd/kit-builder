# E3 (1907) — Gate 1 close-out + Gate 2 research and narration

Branch: `task/e3-1907-gate1-gate2`. Step: PROJECT.md stage 5 (routine
production, five-gate path). Reuse: owner-accepted Gate 1 shortlist
`docs/ledger/task/e3-topic-shortlist.md` (cherry-picked from
`task/e3-topic-shortlist`, commit c7510c8); Federal Reserve History
essays (Moen & Tallman, Panic of 1907; Federal Reserve Act Signed into
Law); Pujo Committee report and hearing transcript; Cleveland's
February 8, 1895 message and syndicate contract (congress.gov serial
set); Bruner & Carr, *The Panic of 1907* (2007/2009) as scholarly
cross-check.

## Goal

Close Gate 1 for the owner's approved topic (Panic of 1907 → birth of
the Federal Reserve; DECISIONS.md, 2026-11-19), then complete Gate 2
research and a full English narration draft (~1,300–1,450 words) with a
source-mapped claim ledger and a mandatory independent B review, ready
for the owner's text approval. No Text Lock is issued in this task;
no TTS, no Studio work.

## Plan

1. Bootstrap + stage preflight (gates 1 and 2). DONE — bootstrap OK in
   `~/workspace/studio-work/kit-sandbox`; preflights diagnostic only,
   project checks NOT RUN (no project created yet).
2. Record owner topic decision in docs/DECISIONS.md (C43). DONE.
3. Research from primary/credible sources; build claim ledger (CSV,
   the claim authority) + human-readable source map. DONE — see packet.
4. Author 00_PLAN + narration per story_craft / CHANNEL.md. DONE.
5. Independent B review (reviewer subagent, not the author): factual
   accuracy vs source map, engagement, question answered, timing.
   Fix material flaws; record fixes. DONE — Review B verdict
   FIX-FIRST (0 blockers, 2 MAJOR + 12 MINOR; story-craft sheet 8/8
   PASS); fix pass applied; independent re-review verdict DELIVER
   (all items CONFIRMED). See `e3-1907/review-b.md`.
6. Run documentation test + default acceptance suite; merge to main
   per C40/C41 when green; delete task branch. DONE — see Results.

## Packet (docs/ledger/task/e3-1907/)

- `Episode_Research_Brief_1907-panic_E3.md` — brief with
  `## RESEARCH TO STORY` and `## TOPIC DECISION` JSON blocks.
- `Episode_Claim_Ledger_1907-panic_E3.csv` — claim authority.
- `source-map.md` — every narration claim → source, locator, excerpt.
- `00_PLAN.md` — opening gap, promise, question chain, beats.
- `duration-plan.json` — adaptive-duration pre-audio plan (beats,
  estimated seconds at ~150 wpm).
- `narration.md` — the draft narration for owner text approval.
- `review-b.md` — independent B review and fix log (step 5).

## Open formal items (disclosed, not hidden)

- The v16 owner-supplied competitor-transcript stage
  (research-story.md) has NOT been run for this episode: demand
  evidence is the shortlist's captured public metadata. The formal
  transcript comparison remains open and must be resolved on the
  production path before any Text Lock; this packet does not claim
  it. The narration below is a Gate 2 draft for owner text approval,
  not a lock.
- No project folder, consent receipts or front CLI state were created;
  those belong to the post-approval production steps.

## Results

- Gate 1 closed: owner topic decision recorded in docs/DECISIONS.md
  (2026-11-19, scope = topic selection only). Shortlist evidence
  cherry-picked into this branch (c7510c8).
- Standing rule added (owner decision, 2026-11-19): the 8-item
  story-craft review sheet is a mandatory recorded artifact of every
  episode's Gate 2 independent text review
  (TOOLCHAIN/RULES/story_craft.md; DECISIONS.md).
- Research packet complete: 30 claims (C01–C30), all SUPPORTED,
  mapped in source-map.md to sources S1–S10 (Federal Reserve
  History; Pujo report and Dec 19, 1912 hearing transcript;
  congress.gov serial set for the 1895 syndicate; Tallman & Moen
  1990; Bruner & Carr; Morgan Library & Museum; Chernow). Known
  fabrications deliberately excluded (Wilson "unwittingly ruined"
  line; "Money is gold" attribution; $30M NYC loan).
- Narration: 1,448 words (≈9.65 min at 150 wpm), 10 beats, hook →
  lock-in → Pujo/character testimony → Aldrich/NMC/Jekyll Island →
  Federal Reserve Act (Dec 23, 1913) → Morgan's death (Mar 31,
  1913). Review B: FIX-FIRST → fixes applied (Gary & Frick named
  for the Nov 4 White House trip; Knickerbocker "suspended", not
  "died"; "Because" restored to the character quote; Belmont named
  as 1895 co-lead; Pujo metric corrected to "resources and
  capitalization"; unmapped superlative removed; solitaire and
  East 36th Street mapped via Chernow S10) → re-review DELIVER,
  sheet items 4/6/8 re-confirmed PASS on the final text.
- Tests (bootstrap environment, kit-sandbox checkout, Python 3.13,
  LEDGER_TEST_ZOD set): documentation test test_rules_docs.py 12/12
  PASS. Default acceptance suite: branch head and main (1b29df2)
  run under identical conditions — both 872 ran, 0 failures, 57
  errors, 31/37 suites passed; all 57 errors are the single
  pre-existing environmental error `ValueError: Owner verification
  requires a non-root isolated agent` (this VM exposes only a root
  identity and blocks non-root access to the home tree, so the
  owner-verification tests cannot run here for ANY branch; main is
  affected identically). The branch introduces zero new failures
  versus main. A fully green default-suite run still requires a
  non-root environment (last recorded green: 882 tests, 0 failures,
  2026-11-18). Extended suite not run (comparison only, never a
  gate, C41).
- Merged to kit main; task branch deleted.
