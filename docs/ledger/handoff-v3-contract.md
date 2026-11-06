# Handoff v3 contract — task ledger

Branch: `handoff-v3-contract`, created and pushed from `606c148`. Owner scope: v2 frozen for published v2 releases; new handoffs use v3, no plate catalogue; do not change v2 rules or fixtures, releases, tags, Teapot Dome locked assets or Studio. Do not export the Teapot Dome handoff in this task.

## Red check

A proposed minimal synthetic v3 payload with per-shot visual intent and no catalogue, routed to the existing v2 verifier, was rejected before any new v3 logic existed. Unittest summary: `Ran 1 test in 0.003s`, `FAILED (errors=1)`; exact failure: `ValueError: Unsupported handoff schema`. The exact red scaffold and output are retained in `docs/evidence/handoff-v3-red/`, outside the formal test suites; the candidate is minimal and is not proof of a complete v3 contract. A full valid-v3 fixture and green regression are still required.

## Frozen v2 README conflict

The owner simultaneously requested an explicit marker in `TOOLCHAIN/SYSTEM/contracts/handoff-v2/README.md` and no change to v2 rules or its baseline. `front_handoff_v2.py` embeds that README into the v2 ZIP and its verifier requires the embedded bytes to match the current README (apart from a pinned pre-K25 exception). In a disposable contract copy, prepending `v2 only` led the unchanged verifier to reject an otherwise passing pinned baseline: `V2 README or gap appendix changed`. The actual v2 file was not changed. The owner resolved this conflict: frozen directories are never edited; version status lives only in `TOOLCHAIN/SYSTEM/contracts/VERSIONS.md`, outside versioned directories.

## State

The owner-corrected asset rule is recorded in AGENTS.md, the withdrawn fallback is removed from active instructions and the friction history, and the existing v2 specification is explicitly labelled frozen without changing its text. `docs/BASELINES.md` identifies the v3 transition as in progress. No v3 validator, successful sidecar, Teapot Dome export, release, tag, or merge is claimed. Waiting for resolution of the README conflict before editing the frozen file or its verifier.

## Verification at stop

- Acceptance: 594 tests, 0 failures, 0 errors, 0 skipped; 19/19 suites PASS.
- Legacy: 1224 tests, 2 failures, 89 errors, 0 skipped; 0 new failure/error IDs versus main.
- V2 baseline: PASS; SHA-256 and size match the pinned document-only baseline.
- Withdrawn fallback phrase search across tracked repository: 0 matches. V2 specification body, v2 README and the two v2 rule files are byte-identical to `606c148`.
- Main was not merged. The v3 implementation, production-valid fixture, green regression and v3 contract README remain unfinished.

## Part 2 — assembler inspection, before new contract files

`front_handoff_v2.py` sets the v2 contract directory explicitly and embeds named files:

```python
CONTRACT = Path(__file__).resolve().parents[2] / 'contracts' / 'handoff-v2'
```

```python
        'schema/manifest.schema.json': (CONTRACT/'manifest.schema.json').read_bytes(),
        'schema/ledger.schema.json': (CONTRACT/'ledger.schema.json').read_bytes(),
        'schema/shots.schema.json': (CONTRACT/'shots.schema.json').read_bytes(),
        'schema/episode.schema.json': (CONTRACT/'episode.schema.json').read_bytes(),
        'README.md': (CONTRACT/'README.md').read_bytes(),
```

```python
    for name in ('words', 'spans', 'accepted-timing', 'owner-timing'):
        payload['schema/' + name + '.schema.json'] = (CONTRACT/(name + '.schema.json')).read_bytes()
```

No contracts-directory glob occurs in `_assemble`. The only glob in that function is `rs.root.glob('Episode_Claim_Ledger*.csv')`, which enumerates the project root, not contracts. The separate output-directory export uses `shutil.copytree(CONTRACT, staging/'schema')`, copying only the v2 directory, not its parent; a sibling VERSIONS.md is not embedded. Inspection confirms the requested scope, not a claim that no other glob exists anywhere in the module.
