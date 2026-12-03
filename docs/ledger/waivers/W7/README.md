# W7 evidence bundle — D6 receipt staleness from the AnimatedLineChart admission

Status: EVIDENCE COMPLETE. Registration of the waiver itself is
BLOCKED on a checker-mechanism gap (see "Mechanism finding" below);
this bundle is the evidence the شورا ruling made a precondition of
any W7 registration, and it stands whichever remedy is chosen.

## The finding being addressed

The v2.12 AnimatedLineChart admission (re-landing on main,
2026-12-03) changed two files that the D6 preflight receipts of two
published episodes hash-bind:

- `TOOLCHAIN/FROZEN_FORMAT_V1/tools/validate_shotlist.py`
- `TOOLCHAIN/FROZEN_FORMAT_V1/src/limits.json`

The ledger self-check therefore reports, for E11
(`docs/ledger/task/e11-morgan-belmont/episode-state.json`,
scene_sample) and E12
(`docs/ledger/task/e12-jekyll-island/episode-state.json`,
scene_sample): "gate code changed since the preflight ran
(validate_shotlist.py) — the receipt is stale" and "the gate config
(limits.json) changed since the preflight ran — the receipt is
stale". CI run 47178749211 on the admission commit: every job green
except the ledger self-check (59 checks, 2 failures, 1 waived).

## شورا ruling (2026-12-03)

Xingchi Sol, Fable 5.2 and GPT-6.2 Astra (one voice family) each
ruled ACCEPT WITH AMENDMENTS: grant W7 only as an evidence-backed
waiver — machine-checkable proof that the admission changed no
validation applicable to E11/E12, exact scope binding (episodes,
stage records, receipts, commits, file hashes), the staleness
finding kept visible as waived debt (never suppressed, receipts
never marked fresh), fixed expiry 2027-03-03, no automatic renewal,
no re-sealing, no rebuild. Basis classification: "hash staleness
from a non-applicable additive admission" — explicitly NOT a
general "additive changes are safe" exemption.

## Bundle contents

- `revisions.json` — exact revision data: pre-admission revision
  21eeaba27dc5ad33362d96f5d2fe488f0d949588, admission commits
  40d882c071783a0c62c7dabec274d7e28af8e935 (both files) and
  fb19392d5c5df3c6c2e11485181a9a75dd9e4ed5
  (validate_shotlist.py), admission revision
  3fc25584d31756f060d638bafb2f434667f56902, before/after SHA-256 of
  each file, and the two receipts' identities. Both receipts record
  the pre-admission hashes exactly (validate_shotlist.py
  bd1781ea…, limits.json d27f2b8d… as config_sha256).
- `audit_structural_diff.py` + `audit-output.json` — structural
  proof (AST, not line counts). Verdict: PASS. After removing
  exactly the enumerated additions from the post-admission
  validator — `import re`; the name AnimatedLineChart in three
  template sets; the E13+ BarChart ban block (4 statements, guarded
  by `_ep_num >= 13`); the single `elif tpl == "AnimatedLineChart"`
  grammar branch (which contains the friction-258 `band_none`
  whitelist entry) — the remaining AST is identical to the
  pre-admission AST. limits.json: the only change is the added
  `templates.AnimatedLineChart` key; removing it makes the two
  documents deep-equal. The BarChart ban is enumerated as its own
  class: it adds violations only for shotlists declaring an episode
  number >= 13, so by its own guard it cannot reach E11 (declares
  e11-…) or E12 (declares e12-…).
- `check_nonapplicability.py` + `nonapplicability.json` —
  enumeration of the sealed shotlists' template identifiers.
  Verdict: PASS. E11 uses 9 templates, E12 uses 9; every one is
  known to the pre-admission validator; neither uses
  AnimatedLineChart. `band_none` declarations in both shotlists sit
  under pre-existing templates (BarChart, DocPage, KineticStatement,
  LineChart, NumberCard, PhotoFull, QuoteCard) — band_none predates
  the admission (the pre-admission validator already contains it,
  for the F4 document policy); the admission admitted the name only
  inside the new template's own branch.
- `run_replay.py` + `replay/` — dual-version replay: both sealed
  shotlists run through the validator at the pre-admission and
  admission revisions with byte-identical inputs (packet
  shotlist/pool, the cues files whose hashes equal the receipts'
  bound cues_sha256, the episodes' assets dirs, packet narration).
  Verdict: PASS — for both episodes the two revisions produce
  byte-identical output ("VALIDATOR PASS: 76 shots, 94 cues…" for
  E11; "VALIDATOR PASS: 79 shots, 89 cues…" for E12). Raw outputs
  in `replay/e11-pre.txt`, `e11-post.txt`, `e12-pre.txt`,
  `e12-post.txt`; comparison in `replay/replay-summary.json`
  (which also records the runtime-restart interruption of the
  first replay run and how the one missing run was recovered).
- Regression record: CI run 47178749211 (admission commit
  3fc2558) — rules-docs suite, unit suites, acceptance
  (`run.py test`), receipt-verify and edge-grid all green; only
  the ledger self-check failed, on exactly the two findings above.

Reviewer sign-off: the re-landing's two-stage review (stage 1,
spec compliance) verified the same additive discipline by diff
before landing; this bundle's machine proofs above are the
independent, reproducible check the ruling required. The bundle
builder is the executing agent; countersignature by the
coordinator is recorded in the landing commit message / DECISIONS
entry when the waiver is registered.

## Mechanism finding (why W7 is not registered by this bundle)

The ruling's checker-behaviour condition — "classify only exact
W7 matches as waived; do not mark receipts fresh" — presumes the
checker can read a register row for D6. It cannot, today:

1. `docs/exceptions-register.json` is consulted by
   `episode_state.py` only for attestation-level waivers
   (`_waiver_errors`, called for attestations answered 'waived')
   and for the one machine rule that grew a dedicated path, D15
   (`_d15_waiver_errors`, W4's route). D6 is a machine rule
   (NA_FORBIDDEN_RULES includes D6) and has no register path:
   `_d6_machine_errors` never loads the register.
2. Empirical probe (2026-12-03, this worktree): a W7 row for rule
   D6 scoped to the E11 record was added to the register and
   `scripts/episode_state.py check … scene_sample` returned the
   identical BLOCKED output; the row was reverted. A register-only
   W7 would be a paper waiver: the ledger self-check would still
   fail, and the CI "waived" counter (which counts check outputs
   beginning with `WAIVED`) would not move.
3. The only existing excusal for D6 staleness keys (stale_tool,
   stale_config) is the packet loud override (overrides.json,
   H6/Batch-17), and it is sealed shut for these two entries by
   design: both entries carry `overrides_sha256: null` (no
   overrides file existed at seal time), so any overrides.json
   created now hashes differently and its rows are inert for these
   entries (Batch 17 B17-2; test B17-H5b proves the construction).

Registering W7 in the register + STAGE_RULES.md alone therefore
cannot satisfy the ruling's own success condition (ledger
self-check green with the findings reported as waived). The
remaining remedies are governance choices for a fresh ruling:
(a) build a D6 register-waiver path in episode_state.py analogous
to `_d15_waiver_errors`, bound to this bundle's identities, then
register W7 on it; (b) restructure the admission's grammar/limits
out of the two bound files; (c) revert the admission landing.
This bundle's evidence supports (a) or (b) equally; it does not
choose between them.
