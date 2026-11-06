# Standing duties and reconstructed ledger — task ledger

- Goal: make standing duties remain in scope despite narrow prompt authority lists, reconstruct the missing previous ledger, and align the Studio skill copy.
- Base: `c2460689922c0bc5e5d449e0ad4e990a341af2bf`; checkout realpath `/data/kit-builder`. Branch `task/rules-standing-duties` created and pushed before edits. Read `docs/RULES.md` and the whole journal first, then `docs/ADVISOR_HANDOFF.md`.
- Plan: add C39, search active wording for an exhaustive authority-list claim, reconstruct the previous ledger from evidence, update the Studio skill, run documentation and acceptance checks plus a same-main legacy comparison, capture any nonduplicate lesson, push passing steps, merge and delete the task branch.
- Search: active entry, rules, setup, handoff, creative, pin and skill documents contained no wording found that makes an authority list exhaustive; the broader wording search hit historical `CURRENT_STATE.md` and `docs/FRICTION_LOG.md`, not active authority guidance. No unrelated wording replaced.
- Search friction: Git grep's default regex rejected a noncapturing-group expression; this Git build did not support `-P`. Repeated the inventory with ripgrep successfully. No gate was relaxed.
- Verification and commit results follow in a subsequent pushed step; no tests or approvals are assumed by this plan.
