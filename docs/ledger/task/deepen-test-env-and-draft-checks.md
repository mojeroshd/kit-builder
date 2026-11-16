# Deepen test environment and draft checks

Step: 4 — improve the kit after its launch test.
Reuse: L123, L155, L327, L330–L333; friction 235 and 243; `front-requirements.lock`, `bootstrap_sandbox.py` (`PY_EXTRAS`); Studio CATALOG visual direction and pre-attempt anti-churn checklist (cross-repository context only; no Studio changes). Existing `stage_preflight.py`, `front_test_runner.py`, and `prepare_authored_draft.py` are the implementation seams.

Risk: duplicated readiness/environment and draft policies can drift while network, secret and lock guards must remain fail-closed.

Plan: capture red tests, consolidate shared interfaces, verify active suites and untouched producer hashes, then merge and remove task branch.
