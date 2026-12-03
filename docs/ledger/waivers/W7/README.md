# W7 evidence bundle — D6 receipt staleness from the AnimatedLineChart admission

Status: EVIDENCE COMPLETE; waiver REGISTERED as row W7 of
`docs/exceptions-register.json` on the D6 register-waiver path
built for it (see "Mechanism" below). The ledger self-check
reports the two findings WAIVED, with their diagnostics still
printed; the receipts are never marked fresh.

## The finding being addressed

The v2.12 AnimatedLineChart admission (re-landing on main,
2026-12-03) changed FOUR files that the D6 preflight receipts of
two published episodes hash-bind:

- `TOOLCHAIN/FROZEN_FORMAT_V1/tools/validate_shotlist.py`
- `TOOLCHAIN/FROZEN_FORMAT_V1/src/limits.json`
- `TOOLCHAIN/FROZEN_FORMAT_V1/tools/build_stills_pack.py`
- `TOOLCHAIN/FROZEN_FORMAT_V1/src/layout.mjs`

The ledger self-check reports, for E11
(`docs/ledger/task/e11-morgan-belmont/episode-state.json`,
scene_sample) and E12
(`docs/ledger/task/e12-jekyll-island/episode-state.json`,
scene_sample): "gate code changed since the preflight ran
(validate_shotlist.py) — the receipt is stale" and "the gate
config (limits.json) changed since the preflight ran — the
receipt is stale". Only two of the four files were ever
REPORTED: the D6 trust check breaks at the first stale tool.
The full surface was enumerated by hashing every receipt-bound
file (all ten receipt tools, limits.json, deliverable-spec.json,
deliverable_spec.py, face_overlap.py) at both revisions —
exactly the four files above differ; everything else is
byte-identical. CI run 47178749211 on the admission commit:
every job green except the ledger self-check (59 checks,
2 failures, 1 waived).

## شورا ruling (2026-12-03)

Xingchi Sol, Fable 5.2 and GPT-6.2 Astra (one voice family) each
ruled ACCEPT WITH AMENDMENTS: grant W7 only as an evidence-backed
waiver — machine-checkable proof that the admission changed no
validation applicable to E11/E12, exact scope binding (episodes,
stage records, receipts, commits, file hashes), the staleness
finding kept visible as waived debt (never suppressed, receipts
never marked fresh), fixed expiry 2027-03-03, no automatic
renewal, no re-sealing, no rebuild. Basis classification: "hash
staleness from a non-applicable additive admission" — explicitly
NOT a general "additive changes are safe" exemption.

## Bundle contents

- `revisions.json` — exact revision data: pre-admission revision
  21eeaba27dc5ad33362d96f5d2fe488f0d949588, admission commits
  40d882c071783a0c62c7dabec274d7e28af8e935 (all four files) and
  fb19392d5c5df3c6c2e11485181a9a75dd9e4ed5 (validate_shotlist.py),
  admission revision 3fc25584d31756f060d638bafb2f434667f56902,
  before/after SHA-256 of each bound file, and the two receipts'
  identities. Both receipts record the pre-admission hashes
  exactly (validate_shotlist.py bd1781ea…, build_stills_pack.py
  dfe0e8dc… and layout.mjs 222e141b… in the receipt tools map;
  limits.json d27f2b8d… as config_sha256).
- `audit_structural_diff.py` + `audit-output.json` — structural
  proof for the validator and limits (AST, not line counts).
  Verdict: PASS. After removing exactly the enumerated additions
  from the post-admission validator — `import re`; the name
  AnimatedLineChart in three template sets; the E13+ BarChart ban
  block (4 statements, guarded by `_ep_num >= 13`); the single
  `elif tpl == "AnimatedLineChart"` grammar branch (which
  contains the friction-258 `band_none` whitelist entry) — the
  remaining AST is identical to the pre-admission AST.
  limits.json: the only change is the added
  `templates.AnimatedLineChart` key; removing it makes the two
  documents deep-equal. The BarChart ban is enumerated as its own
  class: it adds violations only for shotlists declaring an
  episode number >= 13, so by its own guard it cannot reach E11
  (declares e11-…) or E12 (declares e12-…).
- `audit_structural_diff_2.py` + `audit-output-2.json` —
  structural proof for the two further files. Verdict: PASS.
  build_stills_pack.py is parsed to an AST: removing the single
  added `"AnimatedLineChart"` member of CHART_TEMPLATES makes
  its AST identical to the pre-admission AST — the file's only
  change. layout.mjs is audited by exact anchored segments (no
  stdlib JS parser): the one builder import line, the
  CHART_TEMPLATES Set gaining exactly one member (member lists
  compared as lists; the comment above it updated to say so),
  the one builder binding block, and the two new
  `case 'AnimatedLineChart':` blocks (chartRegistration and
  layoutShot) are extracted, checked, and removed; the
  reconstructed file equals the pre-admission file BYTE FOR
  BYTE (SHA-256). Any other change anywhere in either file
  fails this audit.
- `check_nonapplicability.py` + `nonapplicability.json` —
  enumeration of the sealed shotlists' template identifiers.
  Verdict: PASS. E11 uses 9 templates, E12 uses 9; every one is
  known to the pre-admission validator; neither uses
  AnimatedLineChart. `band_none` declarations in both shotlists
  sit under pre-existing templates (BarChart, DocPage,
  KineticStatement, LineChart, NumberCard, PhotoFull, QuoteCard)
  — band_none predates the admission (the pre-admission
  validator already contains it, for the F4 document policy);
  the admission admitted the name only inside the new template's
  own branch.
- `run_replay.py` + `replay/` — dual-version validator replay:
  both sealed shotlists run through the validator at the
  pre-admission and admission revisions with byte-identical
  inputs. Verdict: PASS — byte-identical output for both
  episodes ("VALIDATOR PASS: 76 shots, 94 cues…" for E11;
  "VALIDATOR PASS: 79 shots, 89 cues…" for E12).
- `run_layout_pack_replay.py` + `replay/layout-pack-summary.json`
  — dual-version layout + stills-pack replay: each revision's
  build_manifest.mjs (which imports its own tree's layout.mjs)
  at 1920x1080 and 960x540, then each revision's
  build_stills_pack.py on the sealed inputs (the exact chain
  still_preflight.py runs). Verdict: PASS — manifests
  byte-identical between revisions at both resolutions, every
  file of both pack output trees byte-identical, and the
  pre-admission outputs reproduce the sealed records'
  manifest_sha256, manifest_540p_sha256 and pack_sha256 exactly,
  proving the replay is the seal-time computation. (The first
  run's e12 pack leg reported FAIL on an operator-supplied wrong
  expected constant; the summary records the correction.)
- Regression record: CI run 47178749211 (admission commit
  3fc2558) — rules-docs suite, unit suites, acceptance
  (`run.py test`), receipt-verify and edge-grid all green; only
  the ledger self-check failed, on exactly the two findings
  above.

Reviewer sign-off: the re-landing's two-stage review (stage 1,
spec compliance) verified the same additive discipline by diff
before landing; this bundle's machine proofs above are the
independent, reproducible check the ruling required. The bundle
builder is the executing agent; countersignature by the
coordinator is recorded in the landing commit message / DECISIONS
entry.

## Mechanism (how W7 is registered)

The bundle's first version recorded a blocker: the checker could
not read a register row for D6 — `docs/exceptions-register.json`
was consulted only for attestation-level waivers and the one
dedicated D15 path, and the packet loud override is sealed shut
for these two entries by design (both carry
`overrides_sha256: null`). A register-only W7 would have been a
paper waiver. The coordinator approved remedy (a) from that
record: a dedicated D6 register-waiver path in
`episode_state.py`, analogous to `_d15_waiver_errors` but
stronger — because the finding is a hash mismatch, the row binds
the mismatch itself and the checker VERIFIES every bound value
at check time:

- the row's `d6_staleness` binding names the exact records
  (state-record path, scene_sample stage, episode slug, sealed
  preflight binding hash), the causing admission commits, ALL
  FOUR bound files with before/after SHA-256, and this bundle's
  path + content digest (`_bundle_digest`);
- a row whose files list binds only a SUBSET of the four (or
  any other path) carries no full binding and is inert — it
  waives nothing, exactly as if absent;
- the surface check requires every bound file to be stale in
  exactly the bound way (receipt recorded the before hash, disk
  hashes to the after hash) and every OTHER receipt-bound value
  to still match disk — staleness beyond the bound set is a
  different finding and stands;
- expiry is judged at check time: the expiry governs the
  authorization to waive the finding, not the validity of the
  films or receipts — on expiry the findings return as unwaived
  debt pending an explicit شورا renewal;
- the waived findings leave as a loud WAIVED line carrying the
  underlying mismatch verbatim (via `public_waiver_notes`); the
  receipt is never described as fresh, and the trust checker's
  other BLOCKED items are untouched — the `_d15` path and every
  existing checker behaviour are unchanged.

The path's first draft bound only the two REPORTED files; the
four-file correction above is why it was widened before
registration — against the real surface the two-file version
could never have verified (build_stills_pack.py and layout.mjs
are stale too, so its surface check would have failed closed).

Negative battery (scripts/test_episode_state.py,
D6StalenessWaiver, 16 tests): tampered bundle byte → no waive;
wrong after-hash → no waive; wrong before-hash → no waive;
expired → no waive; wrong-episode scope → no waive; wrong
record path → no waive; wrong preflight binding → no waive;
subset binding (2 of 4) → inert; foreign path in binding →
inert; staleness beyond the bound set → no waive; entry removed
→ BLOCKED returns; non-target BLOCKED items and a stale_tool
finding for an unbound tool stand even when the waiver
verifies. Positive: the registered W7 entry waives exactly the
E11/E12 scene_sample findings and nothing else.
