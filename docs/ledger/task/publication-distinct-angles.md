# Publication distinct angles

- Step: PROJECT.md Stage 4; ADVISOR_HANDOFF Next action 3, private publication draft.
- Reuse: owner thumbnail decision in `docs/DECISIONS.md`; Studio catalog Kit publication package validator; `scripts/publication_step.py`, existing fixtures, and the verified 1929 opening handoff and Studio private release `test-1929-opening-02`.
- Goal: require three distinct primary SUPPORTED claims for the three angle pairs, test red then green, regenerate an honest opening draft, and compare acceptance and extended identities against the same main. No images, provider calls, media upload, publication or Gate 5.
- Plan: treat the first existing `claim_ids` entry as the primary claim; permit supported secondary claims but reject duplicate primaries. Distinct IDs are a structural minimum, not evidence of semantic distinction or a substitute for a truthful hook from the actual video. Before using opening claims C2/C3, verify each proposed hook against the actual opening and its source; numbers appearing only in the full episode cannot be attributed to the opening.
- Base: `81238e4f767f899aafc104bf1ba140e2f3519ac3`. Role boundary: the Studio catalog row is Studio-owned; C41 requires its update in the same merge for a changed reusable tool. Do not cross-execute Studio work or merge before that coordination is resolved.
- Tool image viewer returned `Computer helper failed before returning a valid result.`; friction search none; no visual inspection claimed. A path glob inspection returned `rg: docs/ledger/task/first-episode-1929*: No such file or directory (os error 2)`; friction search none; L152 says inspect inventory.

## Red, green and generated private draft

- Red first: `python3 -B scripts/test_publication_step.py` ran 31, failed 1: `AssertionError: ValueError not raised` for duplicate primary claim IDs; exact friction search none. The existing validator only checked each claim was SUPPORTED, so repeated IDs passed. Fixed generally by requiring three distinct primary IDs, defined as the first entry of each angle's existing `claim_ids`; secondary IDs may overlap, and every ID must remain SUPPORTED. This cannot establish semantic distinctness or entailment.
- Green: `Ran 31 tests / OK`. Added exactly two default registry IDs while preserving every previous row unchanged; updated only the publication suite's acceptance identity pin and README selected counts in the same change. No runtime file pin contains the publication script.
- Regenerated once from the actual verified handoff, release SRT and SHA manifest: [author](publication-distinct-angles-inputs/author.json), [draft](publication-distinct-angles-output/draft.md), [manifest](publication-distinct-angles-output/manifest.json). All ten actual SRT cues match locked narration. C1 is the chronology, C2 supports the market-value/loan distinction heard in S003, C3 is the broker-credit document shown in S003–S005 and its exact quote. C2's estimate figures are not stated in the opening and were not put into its hooks; C3's highlight is a single credit record, not proof of every dollar or causation. Three IDs alone do not prove quality or semantic truth.
- Studio catalog still points to the previous tool version; under C41 a Studio-owned catalog update is needed for the changed reusable tool. This Kit Builder role cannot perform Studio work. C40 conditions do not waive C41.

## Acceptance and same-main comparison

- Fresh publication tests: 31/31 passed; documentation tests: 12/12 passed. Default acceptance: 854 run, 0 failures, 0 errors, 36/36 suites; pinned historical handoff comparison passed with its one existing gap disclosed.
- Extended task at `eed18abbaba84fcd778a54f0f4b42383f3a5a74c`: 1487 run, 2 failures and 89 errors; same-main `81238e4f767f899aafc104bf1ba140e2f3519ac3`: 1485 run, 2 failures and 89 errors. All 91 identities counted, including the suite-import failure; 0 new and 0 removed. Extended is not green. Exact-result friction search: no prior match; L183 covers complete identity counting. Two extra tests are the approved new default registry cases.
- C41 remains a real merge blocker: the Studio-owned catalog row “Kit publication package validator” must be updated to reference the revised Kit tool version in the same merge. Kit Builder must not edit Studio. Do not merge/delete this branch until Studio coordination and all gates are satisfied. Reusable lesson L284 was independently appended and merged through the C36 route on main at `f69e4950049934283957394126fa7e1aaeaf545e`; it explicitly says this tool remains on a task branch pending Studio catalog coordination.

## Resume here

Studio catalog row updated on Studio main `595a551`. Main `5112313` was merged into this branch at `45014ac` and pushed; fresh task tests, documentation, default acceptance and same-main extended identities passed their respective C40 criteria as recorded below. Re-fetch main to confirm `5112313` remains current, merge this branch under C40 and delete its remote branch. L284 is already on main; do not duplicate it. Owner file a fresh sandbox may need: `Token.txt` setup credential; never record credential hashes. Do not upload media, publish, invoke providers or generate images.


## 2026-11-10 — Fresh same-main closeout

- Studio main `595a551` has the coordinated C41 catalog row naming `ec1eabb`. Kit main `5112313` was merged into this branch at `45014ac` and was still the fetched remote main during verification.
- `python3 -B scripts/test_publication_step.py`: ran 31, OK. `python3 -B TOOLCHAIN/tests/test_rules_docs.py`: ran 12, OK. Default: ran 854, failures 0, errors 0, skipped 0, 36/36 suites; pinned handoff PASS, 34 historically identical entries and one existing gap.
- Fresh same-main extended: ran 1485, failures 2, errors 89, skipped 0, 36/56 suites passed. Task at `45014ac`: ran 1487, failures 2, errors 89, skipped 0, 36/56 suites passed. All 91 failure/error identities, including the import-level suite error, match exactly: 0 new, 0 removed. Two additional registered tests explain the count difference. Extended is not green; known debt remains visible. Exact summary friction search: no match; L183 covers full identity comparison.
