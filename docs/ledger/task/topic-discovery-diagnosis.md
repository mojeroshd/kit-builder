# Topic discovery diagnosis

- Step: PROJECT.md Stage 4; ADVISOR_HANDOFF next action 3. Reuse: [owner decisions](../../DECISIONS.md), [research history and diagnosis](first-episode-topic-research.md#offline-topic-discovery-diagnosis--2026-11-10), [channel profile](../../CHANNEL.md), RUNBOOK and existing native tool. Base: `563f28ab3e725d15e783712d35ee18c643e79a70`.
- Task: record the owner's era/visual decision; assess the evidence on outlier discovery and an offline plan, without any provider request, upload, publication or rule change.
- The native dry-run initially failed with `ModuleNotFoundError: No module named 'typer'` because the activated path referred to the old sandbox; the actual pinned dependency directory fixed it. A source-only invocation then failed with `Error: [Errno 2] No such file or directory: '<redacted>/TOOLCHAIN/SYSTEM/scripts/python/research/TOOLS/youtube-outlier-research-v1.10.1/schema.sql'`. Friction searches returned no match; L234 identifies the missing assembled SQL asset. The documented front builder assembled the pinned tool and the offline estimate succeeded. A separate `rg` lookup referenced a nonexistent `opportunity.py`; friction returned no match, then the existing `insights.py` was located. No provider call resulted.

## Resume here

Decision and channel direction are recorded; complete the evidence-linked diagnosis and offline plan in the existing research ledger, link from the advisor handoff, run docs tests and default acceptance plus extended same-main comparison, push and merge under C40. Retain the v3.1 topic receipt gate; the older research is evidence, not consent. No provider calls, uploads or publication. Fresh sandbox may require owner `Token.txt`; never record credential hashes.
