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

Documentation and default tests pending. Extended is explicitly forbidden for this task and will not be run.

## Resume here

Run only `python3 -B TOOLCHAIN/tests/test_rules_docs.py`, `python3 -B TOOLCHAIN/run.py test`, and `git diff --check`; record exact results, push passing steps and merge under the owner-authorized policy. The setup token is already outside the checkout; no other owner attachments or provider calls are required for this task. Preserve actual owner messages and do not misrepresent policy-only changes as runtime proof.
