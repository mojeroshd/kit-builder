# Limited timing source transition LT01

This is an optional evidence consumer, not an approval writer or render command.
Default exact-baseline approvals are unchanged. A changed source without an explicit
contained `sample_approval.source_transition = {file,sha256}` remains BLOCKED.
An unexpected transition reference on an equal target is rejected, not ignored.

The original sample, owner approval, source baseline and complete original raw
snapshot remain separately identified. The transition may only reference them as
design evidence; it must never relabel them as the target or as newly observed AV.
The only permitted target changes are timing.json estimated true→false and
alignment_status UNVERIFIED→VERIFIED, plus existing cue anchor_status declarations
and the production_readiness.alignment reference. All numbers, clocks, spans,
source code, fonts, geometry, reading intervals, dependencies, policy and diagnostic
timing.estimated.json remain exactly unchanged. No general status projection exists.
The canonical diagnostic/final timing/audio branch genuinely differs and is declared;
no identical output or unperformed rendering/hearing is claimed.

The explicit limited inspection binds the retained reported acoustic tasks, exact
master/script and target timing, complete scene cuts/span IDs and displayed cues,
with a distinct source auditor and limitations. An uncertain onset cannot pass as
an onset. A supported after-phrase display retains its distinct use and requires
0.10s margin and upward frame rounding after reported phrase end. This is bounded
reported perceptual suitability, not forced word alignment or precision guarantee.

Every reuse revalidates paths, hashes, original native terminal sample completion,
raw snapshots, exact allowed diff, current source and evidence staleness. References
must be project-local under out with no symlinks. Missing/rejected/revoked original
approval, incomplete evidence, foreign or stale identities and other changes fail.
The ordinary native independent sample AV, muted review, rollout scope, channel
current-source review, runtime, execution/provider consent and final/publication
gates remain separate and unchanged. A sample-only approval remains sample-only.

The consumer returns different original and target baseline identities. Source
review is not human authentication. There is no implicit fallback, automatic bridge,
episode updater, retry, rendering, budget reset or grant.

Tests: tests/test_limited_timing_transition_lt01.py (synthetic fixtures only).
