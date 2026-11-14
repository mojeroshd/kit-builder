# Sweet-Spot / Optimum workflow simplification

## Goal and plan

Step: PROJECT.md stages 4 and 5. Reuse: owner decision, `docs/RULES.md`, `docs/RUNBOOK.md`, `PROJECT.md`, `TOOLCHAIN/tests/test_rules_docs.py`, `front_acceptance.py`, and Studio catalog's channel asset bank. Record the owner's exact decision, apply the exact advisor text, align documentation, preserve the 12 registered documentation test names, run only documentation and default acceptance, then merge independently.

Risk: rules and documentation do not themselves change the consent verifier, prove asset licensing, establish account billing state, or authorize public upload. Do not invent a new owner reply or bypass a platform or verifier refusal.

## Progress

- Started from Kit main `89ef5563e1425a7238b0b100be225a3674b14592`; created and pushed `task/sweet-spot-simplification` before edits. Studio origin/main was `dbab49f08dcdd80aab3e12eb368cedfb3aeacb64`; no Studio files or provider APIs are changed.
- The requested rules and owner decision are documented; the 12 documentation test method names remain unchanged. The former roadmap backlog is preserved in Git at the base revision and in its historical ledgers.
- Existing `front_safety.py`, `front_cli.py` and v3.1 verifiers still enforce fresh epoch and scoped receipt checks; no runtime change or live automatic consent rebinding is claimed. The new S41 text is an owner policy, not independent confirmation of all third-party copyright terms, attribution requirements or privacy/access.

## Friction search

The first sandbox call returned `sandbox infrastructure error`; the restored sandbox had stale absolute dependency links and bootstrap returned `FAIL: [Errno 2] No such file or directory: '/vercel/sandbox/data/kit-sandbox'`. Friction 114 and L155/L159/L200 already cover the relocation repair; old links and activation were preserved outside the checkout and bootstrap rebuilt them. No new lesson or credential exposure.

## Validation

At tested revision `47850267897cb5c94ea57eceda3c41d35da2c485`, `python3 -B TOOLCHAIN/tests/test_rules_docs.py`: 12 tests, OK; all 12 registered method names match the base. Static comparison confirmed exactly the 13 advisor-supplied rules changed, verbatim; all other rule texts and IDs remain unchanged. `python3 -B TOOLCHAIN/run.py test`: 873 ran, 0 failures, 0 errors, 0 skipped, 37/37 suites passed; pinned handoff and historical comparison PASS with one existing export gap. `git diff --check` PASS. Extended was not run, as explicitly requested.

## Resume here

Documentation and default acceptance passed at the tested revision above. After this ledger-only update, rerun the documentation test and diff check, push, verify main is unchanged, fast-forward and push main, then verify before deleting the task branch. The setup token is outside the checkout; no other owner attachments or provider calls are required. Preserve actual owner messages and do not misrepresent policy-only changes as runtime proof.
