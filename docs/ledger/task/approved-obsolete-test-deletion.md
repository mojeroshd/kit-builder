# Approved obsolete-test deletion

Step: PROJECT.md Backlog “Repository cleanup”.

Reuse: [cleanup proposal](cleanup-deletion-proposal.md), [registration results](cleanup-test-registration.md), documentation test, acceptance and pinned EP2 rebuild. Starting main `b65eff0f194547d1019f8423226bf9bd3f4ca595`; branch `task/approved-obsolete-test-deletion`.

The owner explicitly approved the three-file proposal and loss of 26 non-runnable test methods in the [task chat](https://app.notion.com/chat?t=4136d1a593ca800985ab00a964680095). No other deletion is authorized.

- Rechecked all four hashes against the proposal on current main. Retain `TOOLCHAIN/tests/test_front_ku1.py` and its 19 registered, passing tests.
- Delete only `TOOLCHAIN/tests/test_front_ku2.py` (16 methods), `TOOLCHAIN/tests/test_front_ku2_simple.py` (5) and `TOOLCHAIN/tests/test_ku3_research_policy.py` (5). Their imports fail against missing `front_ku2`; the proposal documents further missing dependencies and uncertainty about policy coverage.
- Documentation test passed 7/7; acceptance passed 708/708 across 28 suites with no failures, errors or skips. EP2 rebuild matched SHA-256 `05b3d4266481a1e1ee9cdd79476f34033e067dd630caf672c441ea238d4e40a4` and 34 historical entries, with one pre-existing gap. No provider calls.

## Resume here

Push the passing scoped deletion, merge under C40 and delete this task branch. Continue with the separately requested docs single-source task. No silver-project replay or public action.
