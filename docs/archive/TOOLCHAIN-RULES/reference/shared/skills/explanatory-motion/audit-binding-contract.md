# Audit repairs — binding contract 0.2.0 (v13.12)

These strengthen existing gates, not a new publishing authority. Core/profile/direction/stagecraft versions and locked production runtime remain unchanged. Missing required bindings fail closed; do not silently migrate old approvals.

## Recorded approval (F01)
For APPROVED records or SAMPLE_APPROVED/READY_FOR_REVIEW status require binding_version=0.2.0, matching profile and run_key, approved_by, sample_file inside project under out/, actual sample_sha256 and source_baseline_sha256. Scope is exactly sample-only or full-rollout. --rollout/integrated FINAL requires full-rollout. Sample-only can remain a structurally valid sample record but never grants rollout.

source_baseline(root) in check_motion_approval.py hashes current src/public and ALL first-party root files except generated GATE_*.json and root .log diagnostics; props.draft.json is included. Read source-input-boundary.md for fail-closed local import limits. motion-plan.json is canonicalized excluding ONLY status and sample_approval to avoid recursive hashes and allow status progression. All other plan fields, source additions/deletions, assets and dependency/config changes invalidate the binding. This intentionally errs conservatively: it does not decide whether a visual change is material. A full rollout that changes source beyond this snapshot needs new evidence and real scope approval; no automatic carryover. Generated out/log reports do not count as source. Production source is never silently altered to match a hash.

To inspect the current source baseline without manufacturing approval, from AI2 root run:
`python -c "from check_motion_approval import source_baseline; import json; print(json.dumps(source_baseline('04_REMOTION_EPISODE'), indent=2))"`

The source/media-to-sample relationship and authenticity of user approval remain UNVERIFIED by code. AI1 independently verifies render provenance and the actual user statement/scope. Do not use synthetic test fixtures as real approval. Existing unbound/free-text approvals must be re-recorded against actual bytes and real consent, not auto-upgraded.

## Direction/timeline (F02/F03)
Either meta.motion_direction_version OR plan.direction_version activates validation; both must equal 0.2.0. Only both absent retain legacy opt-out. Declared direction requires usable timing, meta/timing fps consistency and span/window correspondence. Measured timing satisfying the runtime measured predicate takes precedence, else valid estimated timing is preview-only; FINAL's existing measured-timing requirement stays active.

Clock is narration-window-local: local 0 is the rounded narration window boundary; scene useCurrentFrame must subtract lead once. Absent clock keeps this same documented convention; any explicit other clock is blocked. local_duration_frames equals max(1, Math.round(end_seconds*fps)-Math.round(start_seconds*fps)) using an integer/fraction comparison matching positive Math.round, without adding 0.5, epsilon or Python banker's rounding. Boundary oracle cases are required. First window starts at zero; windows tile; last includes audio end. HOLD/BUILD continue owned windows. Nonadjacent reentry is rejected.

Lead/tail follow Episode.tsx. Holds cannot intersect the incoming or outgoing TransitionLayer phase even when inside the narration duration. The report records runtime duration, lead/tail, sequence duration and safe hold interval. Missing/invalid timing blocks declared-direction intent rather than approving a paper hold outside media. This remains an executable-configuration check, not actual motion/hold proof. Existing runtime/window/sync gates still apply.

## Pixel evidence (F04/F05/F06)
check_motion_hold.py compares RGBA for PNG and decoded video, records pixel format and alpha scope, validates ROI on actual selected dimensions, and rejects dimension changes in selected PNGs. No silent ROI crop/clamp. Preserve full-frame evidence and use ROI only when justified; valid ROI does not prove unobserved regions are stable.

PNG IDs come from filenames: digits.png, frame-digits.png or element-digits.png. IDs are numeric, not list indices. Every frame in [start,end) must exist; duplicate IDs/ambiguous PNG names fail. Filename IDs are absolute unless an explicit --frame-offset adds a capture origin to local IDs. This option is PNG-only. Reports bind exact frame IDs to filenames/hashes. Do not use sparse boundary captures as complete hold evidence. ERROR/CHANGE_DETECTED exit nonzero; only EXACT_HOLD exits zero, always publish_ready=false.

These repairs address reproducible independent code-audit findings, not independent AI1 media acceptance. Old prototype hold reports are historical evidence; re-run with the corrected checker before using them for a new handoff. No new production render or style approval is claimed by the repair release.
