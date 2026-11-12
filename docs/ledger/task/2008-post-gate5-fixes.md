# 2008 post-Gate-5 fixes — Part 1

## Goal and plan

Step: PROJECT.md Stage 4, ranked fix pass after 2008 Gate 5. Reuse: [owner route-test closeout](../../DECISIONS.md#2026-11-13--2008-gate-5-route-test-closeout), [ranked fix-pass list](../../../PROJECT.md#fix-pass-after-2008-gate-5), `docs/RUNBOOK.md`, `checkpoint.py`, `front_safety.py`, `workflow_state.py`, existing v3.1 consent packets, [publication ledger](2008-gate5-publication.md), Studio catalog rows Kit route view and Kit v3.1 consent packets. Search both repositories and private release inventories before building; do not perform Studio work, public publication or provider calls.

C02 risk: an old checkpoint, ambiguous consent wording or a misleading restore summary can misdirect a fresh operator; preserve all existing approvals, pinned baselines and actual evidence.

## Evidence and progress

- Gate 5 test closeout merged to main at `024074e5ac2fda1a4f331a714b7be8fa42726d5e`; the owner did not authorize publication. New branch pushed before work.
- The new-chat template lacked an explicit newest-full-stage reconciliation and a through-next-stop attachment inventory. Existing documentation test enhanced first: targeted red `Ran 1 test` / `FAILED (failures=1)` with `AssertionError: 'newest full checkpoint of the latest stage' not found`. The template now names those requirements and preserves existing restore and fresh-consent safeguards.
- C41: transcribed only the exact advisor-supplied sentence requested in the task prompt, without authoring additional rule text. The existing documentation check was red for the missing sentence before the edit; cross-repository catalog coordination remains required. No pin/index references to `docs/RULES.md` were found in the tracked runtime pins, module manifest or role locks.
- Existing v3.1 consent packet work at `3a154ee` is already an ancestor of main; it covers topic, audio and handoff packets, not evidence that every consent stop or offline alignment is covered.
- Embedded-master summary: a synthetic front checkpoint reproduced `master audio NOT supplied` despite an embedded master (targeted red: `Ran 1 test`, `FAILED (failures=1)`). The corrected restore reports manifest- and restored-byte-verified embedded master; contradictory binding reports unverified, no master retains the prior missing status, and older automatic-master archives with no binding are handled. This confirms archive integrity only, not provenance or listening. Green: `Ran 1 test in 0.054s` / `OK`; full front suite: `Ran 92 tests in 7.238s` / `OK`; docs suite: `Ran 12 tests in 8.916s` / `OK`.
- C25: updated only the checkpoint runtime pin, module release hash, and two role locks in the same change; structured comparison proved all other metadata unchanged. The previously recorded pin and module hash did not match the pre-change source: see friction 208. `checkpoint.py` is statically reachable in the broad frozen-EP2 test inventory, but is not among the nine frozen handoff export fingerprints; do not infer full isolation from that fact. Fresh default/historical acceptance remains required before any merge.
- `front_safety.cap()` invokes `workflow_state.policy()` with no project/channel argument; no project-bound channel path was found in the inspected front code. Do not invent one.

## Friction search

An inspection used a mistyped working directory and returned `sandbox infrastructure error`; search returned 48, 133, 183, and the corrected canonical path worked. A search guessed absent `front_init.py` (`No such file or directory`); inspect tracked `front_cli.py` instead. The red documentation failure is intentional regression evidence.

## Resume here

Continue the ranked fix pass: investigate project-channel policy isolation without inventing a project channel, then inspect action-specific consent stops including offline alignment. The embedded-master fix is implemented with synthetic regression coverage; run fresh frozen EP2/default acceptance. Preserve exact verifier wording and existing consent scope. C41 now contains the exact advisor-supplied ordering sentence; no other rule text was authored. Do not perform Studio work. For any reusable tool behavior change, arrange the required Studio catalog row within the same task before merge. Run requested docs, default and same-main extended comparisons; push each passing step. No new owner attachments are needed for offline fixture work; the setup token already exists outside the repository. No public publication is authorized.
