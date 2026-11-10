# Topic discovery diagnosis

- Step: PROJECT.md Stage 4; ADVISOR_HANDOFF next action 3. Reuse: [owner decisions](../../DECISIONS.md), [research history and diagnosis](first-episode-topic-research.md#offline-topic-discovery-diagnosis--2026-11-10), [channel profile](../../CHANNEL.md), RUNBOOK and existing native tool. Base: `563f28ab3e725d15e783712d35ee18c643e79a70`.
- Task: record the owner's era/visual decision; assess the evidence on outlier discovery and an offline plan, without any provider request, upload, publication or rule change.
- The native dry-run initially failed with `ModuleNotFoundError: No module named 'typer'` because the activated path referred to the old sandbox; the actual pinned dependency directory fixed it. A source-only invocation then failed with `Error: [Errno 2] No such file or directory: '<redacted>/TOOLCHAIN/SYSTEM/scripts/python/research/TOOLS/youtube-outlier-research-v1.10.1/schema.sql'`. Friction searches returned no match; L234 identifies the missing assembled SQL asset. The documented front builder assembled the pinned tool and the offline estimate succeeded. A separate `rg` lookup referenced a nonexistent `opportunity.py`; friction returned no match, then the existing `insights.py` was located. No provider call resulted.

## Completed and validation

- Owner wording and interpretation: [decision register](../../DECISIONS.md#2026-11-10--topic-eras-and-credited-imagery); channel profile aligned without a rule change. The existing [research ledger](first-episode-topic-research.md#offline-topic-discovery-diagnosis--2026-11-10) owns confirmed/unconfirmed findings and the proposed route; ADVISOR_HANDOFF links to it.
- Offline native `dry-run` and a synthetic three-topic `--plan` succeeded: 24 + 9 search calls and an estimated 6,048 + at most 18 general units, respectively; actual provider calls zero. L234 resolved the source-only schema stop. This does not establish current account headroom, current authorization or a valid v3.1 exploratory topic receipt.
- At branch `9a216d1d80c005ba637ffb21993bb667913deca0`, documentation tests: 12/12 PASS; default acceptance: 852 tests, zero failures/errors/skips, 36/36 suites; handoff baseline PASS, one existing disclosed gap. Extended selection on the exact same-main `563f28ab3e725d15e783712d35ee18c643e79a70` and branch: each 1,485 tests, 2 failures, 89 errors, zero skips; 91 suite-qualified identities each, zero new, zero removed. Extended remains failing debt. Subsequent changes are documentation-only records.

## Resume here

Diagnosis and offline plan are complete. After this validation record, rerun documentation tests, verify the compared main is unchanged, then use the preapproved C40 merge/delete route. The broader exploratory-research scope has not been proven compatible with the v3.1 topic-receipt gate; do not bypass it. Older evidence is not consent. No provider calls, uploads or publication. Fresh sandbox may require owner `Token.txt`; never record credential hashes.
