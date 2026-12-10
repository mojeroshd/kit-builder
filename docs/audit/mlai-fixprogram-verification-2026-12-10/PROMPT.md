> Historical record: ML.ai fix-program verification pack, 2026-12-10; active rules are in docs/RULES.md.

# ML.ai verification-audit prompt — fix program (2026-12-10)

Paste this prompt into ML.ai (code.ml.ai, GitHub-connected). The account's
30-day unlimited window ends ~2026-12-24; this pack is the standing
use-or-lose job for it: verification audits of the fix program, one run
per landed fix branch or merged round, owner informed of every use.
Do not paste any token or API key into ML.ai.

---

You are verifying landed fixes in the GitHub repo `mojeroshd/kit-builder`
(owner spelling: mojeroshd, with an S). Fetch the files yourself from the
repo at the commit named in MANIFEST.md beside this prompt
(`docs/audit/mlai-fixprogram-verification-2026-12-10/MANIFEST.md` on
branch `fix/revival-facezoom`, based on main `5c6eaf89`). If a file in
the manifest is missing at that commit, say so plainly — do not
substitute another version.

Scope — verify, by execution where the environment allows, not by
reading alone:

1. Face/zoom authority. `calibration-facezoom.md` in this pack claims
   both layers FAIL the shipped owner-approved E16/E17 packets
   (E16: face 67 findings/24 shots, zoom 47/22; E17: face 108/22,
   zoom 28/13), that the check code is unchanged since 2026-12-05/06,
   and that advisory therefore stands under the lean contract
   (two-episode shadow served E15–E17; a check failing a shipped
   owner-approved episode is miscalibrated). Attack this: is any number
   wrong, is the shadow count wrong, does any consumer actually treat
   these layers as blocking today (`lean_contract.ADVISORY_LAYERS`,
   `still_preflight.py`, `render_chunks.py` preflight-record check,
   registry role/blocks_today), and is there an escape where an advisory
   marking excuses a finding it should not?
2. The fix program landed on main up to `5c6eaf89` (audit capability,
   catalogue, decisions, prose, seals merges). For each merged fix,
   state the claim it makes in DECISIONS.md and whether the code at that
   commit actually does it. Execute the standing suites named in the
   manifest where possible; report exact pass/fail counts, never
   "looks fine".
3. Registry honesty: every check that can refuse a release is registered
   with a truthful role/blocks_today; no advisory check blocks through a
   side consumer; no blocking check is invisible to the category report.

Rules of evidence: a finding counts only with an executed reproduction
(command + output) or a verbatim quote with file and line. Separate
"proven by execution" from "traced by reading". If you cannot execute,
say what you could not run and why — absence of a check is a failure to
verify, never a pass. Do not propose new machinery; report defects and
the smallest root fix for each.

Deliverable: one report — verdict per numbered item above
(CONFIRMED / REFUTED / UNVERIFIED with reason), then findings ordered by
severity, each with reproduction. End with what you did not check.
