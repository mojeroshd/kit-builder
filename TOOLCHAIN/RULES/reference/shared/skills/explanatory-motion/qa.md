# QA and evidence ownership

## AI2: self-test, not final acceptance
Run the existing plan/text/storyboard/pack, sync, cinema, brand and SOURCE/FINAL gates unchanged. For explicitly adopted motion profile run `python check_motion_profile.py 04_REMOTION_EPISODE --out GATE_MOTION_PROFILE.json`. It validates direction coverage and finite motion/hold declarations, not beauty or comprehension. Gate reports always remain publish_ready=false.

Before handoff capture: exact package/media hashes; Run Key and pipeline version; motion-system/preset version; locked-file baseline hashes and unchanged comparison; render command, fps/resolution/codec; font/asset readiness; motion-plan and cinema coverage; source frame evidence for each declared hold; decoded-media hold results; small-screen readability; unresolved findings. Deliver `AI2_VISUAL_EVIDENCE.md` and gate reports. Never claim a test was run from code review alone.

For stability check the original rendered PNG frames first, then decoded video. Source changes imply animation/assets/rasterization; stable source with decoded changes implies encoding. Use `tools/check_motion_hold.py` on a declared stationary ROI or whole frame. A moving scene needs an explicitly stationary ROI, not an indiscriminate frame difference. Treat zero difference as an exact-hold test, not proof that motion, comprehension, fonts or audio are correct. If strict decoded comparison fails, investigate it; do not auto-raise a tolerance to make it pass.

Use asset gates and pure frame-based rendering first. One render worker and all-intra encoding are diagnostic/escalation options, not mandatory distribution defaults. CSS timers, wall clocks, unseeded random values, asynchronous font fallback and perpetual sine drift are forbidden for these directed holds. Grain/noise must also freeze or stay outside a declared stationary ROI.

## AI1: independent review and acceptance
Verify attached bytes against hashes. Apply `FINAL_QA_PROMPT.md` and `VISUAL_REVIEW_PROTOCOL.md`; inspect actual video at native and phone scale, not only a contact sheet. Check direction/relation, payoff, justified text, quantitative integrity, readability and post-settle stability. Reproduce suspicious intervals where possible. A self-reported OK does not establish independent approval. Missing media/tests → UNVERIFIED; demonstrated failure → CORRECTIONS REQUIRED. AI1 issues acceptance/corrections; AI2 repairs and re-hands off. AI1 does not author/edit production source.

## User: style adoption
Record real user approval bound to sample hash, preset version and scope. Never fabricate approval; invalidate it after a material style revision. Acceptance of a small diagnostic clip is limited to that clip unless user explicitly expands it. AI1 review does not replace user adoption approval, and user style approval does not replace factual/technical QA.

Before full rollout run the motion-profile command with `--rollout`; the integrated FINAL gate also requires a structurally complete approval record. Authenticity/scope must still be independently checked by AI1; a typed APPROVED flag is not human evidence.

## Required structural bindings — v13.11
Read audit-binding-contract.md. Approval must match actual sample bytes/current presentation source, Run Key/profile and explicit sample-only/full-rollout scope; only full-rollout qualifies for --rollout/FINAL. Actual user consent and render provenance remain independently checked. Declared direction requires timing/fps/clock parity with runtime and holds outside transition phases. Use corrected hold checker with complete numbered PNGs, explicit offset if local capture numbering is used, RGBA and in-bounds ROI. Re-run old hold evidence before reusing it in a new handoff. No automatic approval migration.

## Binding 0.2.0 precedence (v13.12)
Read source-input-boundary.md. It supersedes the v13.11 binding version while retaining all prior scope/hold rules. Samples are under out/. Capture actual root props/modules; unsupported local imports block binding. Do not auto-upgrade .1.0 records. Runtime rounding must pass original and near-half-frame JavaScript oracle cases. Independent code re-audit and actual AI1 media review remain distinct.

## Import policy 0.3.0 (v13.13)
Read runtime-resolution-contract.md. TypeScript declaration resolution is not runtime evidence. Verify supported self-package/# runtime targets separately; type-only imports do not authorize values. Preserve source/media/environment evidence and current coverage digest. Prior format 0.2.0 remains, but old coverage cannot be silently carried forward. No independent acceptance from producer tests.

## Semantic selection handoff — v13.14
Read semantic-pattern-contract.md. AI2 reports design choice, actual before/action/after, criterion, invariants, source/time/identity correspondence, reveal events, predicted wrong readings and the separate media/human/independent statuses. AI1 applies the same contract independently to actual media; resource tests/producer reports cannot issue acceptance. Source/decoded/ROI/parent evidence must declare tested geometry/clock/layout; no promotion of four informed-viewer readings to universal accuracy. Same-looking replacement remains untested. No new executable publication gate or FINAL verdict grammar.

## Auxiliary tools and adoption — v13.15
Read tool-adoption-contract.md and applicable supplemental references. New image workbench exit=0 means derivatives generated, NOT exact hold/publish approval. Preserve original full numbered RGBA/source and decoded artifact evidence through existing check_motion_hold.py; contact sheets/diffs are auxiliary. Validate actual licenses/notices, font readiness, data-scale/source truth, immutable asset/input hashes, one clock and target pinned integration separately. AI1 inspects actual media; no candidate API/guide or synthetic fixture grants acceptance.

## Research-informed evidence refinement — v13.16
Load capture-path-provenance.md before capture/hold handoff. Bind per-artifact effective mode/browser/context/clock/concurrency and actual color/decode commands, not just requested flags. Explain whether PNGs were actual consumed inputs to THIS video, separate diagnostic captures, or UNVERIFIED. Image-sequence capture may not use the same path as a video; no invented same-render linkage. Keep source temporality, decoded temporality and color/chroma fidelity separate. Existing exact RGBA/ROI/ID and approvals stay unchanged.
renderer-fixture-spec.md/json is DESIGN_ONLY/NOT_RUN, not a composition, benchmark or new executable gate. Resource tests do not execute it. Submitted browser-probe evidence is an inert prior report, not a local rerun or target test. AI1 must independently inspect actual evidence/media; research/source review cannot grant acceptance. No new dependencies/build/render in this documentation release.

## Proportionate preflight — v13.17
Use reusable-explanation-workflow.md / pre-render-review.prompt.md for expensive/new or consequentially changed sequences. AI2 constructs and resolves corrections; AI1 independently reviews actual media. Source geometry and reviewer-reported audio times are separate evidence classes. Check fade endpoints and readable tail, not just nominal cues. Preflight never satisfies FINAL QA or waives mandatory current evidence/gates. Existing exact/diagnostic tools remain scoped; no new gate or forced global encoder choice.

## Required SVG-primary routing
Before asset/reading-region design read `svg-primary-contract.md` and `svg-layout-clearance.md`; before APIs read `native-api-adoption-v1318.md`; before handoff read `svg-flow-qa.md`. Existing module IDs, formal versions, locks, adoption boundaries and gates remain unchanged.


## Required v13.19 focus routing
Read `single-focus-contract.md` before storyboard, animation or meaningful revision; all focus, attention coverage, timing and QA requirements remain mandatory. Technique/dependency selection additionally requires `research-adoption-v1319.md`, never installation authority.

{{shared:shot-typography-routing}}


## Required episode-learned craft
Before storyboard, reveal/connector revisions or excerpt/media review, read mirrored explanatory-motion `entry-connection-readable-tail.md` (skill-local file of that name). Whole-entity entry, typed/anchored connections and actual post-settle readable endings are mandatory. Source closure, stills and structural checks do not constitute current moving-media acceptance.
