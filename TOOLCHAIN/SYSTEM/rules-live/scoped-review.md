### Required scoped review amendment — load in full before governed actions
The current display name is exactly **Time And Ledger**. Compatibility IDs, Run Keys,
legacy filenames, the literal `## LEDGER & TIME LOCK`, frozen evidence and licenses
are not display names and must not be rewritten. No platform handle change is asserted.

Before narration/audio review, load TASK_BRIEFS/audio.md, the applicable AUDIO_WORKFLOW.md sections, plus
OWNER_PREFERENCES.json for reusable production defaults only. Record an explicit fresh-project
Google processing decision once with
`review_evidence.py record-consent --project-root ... --provider Google --data-category audio_previews --condition free_account_product_improvement --decision GRANTED --intent-ref current-chat:...`.
Use `--decision REVOKED` to record a revocation instead.
Then resolve it via
`review_evidence.py consent --project-root ... --project-id ... --provider Google --data-category audio_previews --condition free_account_product_improvement`.
A valid same-scope project-local decision already GRANTED suppresses repeated questions;
a recorded revocation is final. Fresh records bind to the project UUID and exact root, not
mutable PROJECT.json bytes. A role export is never permission. This supersedes historical
shared-grant wording.
No historical project grant is bundled in this clean base. The decision record is an
operator declaration, not human authentication, and never authorizes execution, spending
or publication. Records are never overwritten; a later revocation uses an immutable
project-local tombstone. Compatibility migration tools are retained for an actual,
separately supplied original project only; a shared template,
same display ID or reference asset is never consent. Current project identity, scope,
revocations and existing record protections remain authoritative. No migration is a new
permission, retry grant or identity authentication service.
Missing/malformed/mismatched consent requires a scoped decision only if processing is
actually needed. A current revocation is authoritative. No consent here authorizes
execution, spending, credentials, unrelated confidential data, Checkpoint B or publication.
A genuinely missing execution authorization remains separate.

PRELISTEN amendment for NEW explicitly selected AI-mediated review: finish structural
and factual checks and one primary full-text narrative review against locked evidence.
PRELISTEN runs AFTER the independent Checkpoint B text audit and exact owner narration authorization, inside its bounded narration plan, solely to review that approved text. Record the current text/settings/model/voice/destination and
maximum requests; verify model/audio capability and resolve scoped consent first.
Default review budget: one primary review, one focused verification of necessary fixes;
further review only for a concrete unresolved/failed/new material defect. A full-script Listen Lock needs coverage of the complete script, not an extrapolated sample. Text Lock requires the independent text audit, never prior synthesis. Diagnostic
previews are NOT full production audio clearance. No synthesis is authorized by this
maintenance change, standing processing consent or this instruction alone.

Use an actually audio-capable reviewer on the actual preview. Retain original structured
response, exact text/audio/report/synthesis-settings identities, coverage, limitations, English result and
accessible Persian owner summary. Record AI audio analysis as AI-mediated audio review,
NOT human listening; owner acceptance is owner acceptance, not a personal listen-pass.
Unresolved BLOCKING/REQUIRED issues keep PENDING; OPTIONAL style never blocks or causes
regeneration. If actual audio review is unavailable, keep that review/approval BLOCKED; text-only AI cannot
substitute. Continue independent authorized work and use POLICIES.md for a bounded owner-assist listening/review task. Genuine qualified-human full read-aloud/listening remains an alternative;
the owner need not read English aloud. Never fabricate the legacy human listen-pass line.

For the AI route, select `AI-mediated PRELISTEN` in adjacent `00_PLAN.md` / `## DECISIONS`.
Text Lock: first run `check.py text 01_SCRIPT.md`; Checkpoint B independently audits this
text. Use `--text-lock --text-audit reviews/text.json` to unlock storyboard/pack checks.
Checkpoint B remains a separate explicit owner decision covering the exact bounded
narration plan. No pre-B synthesis exception exists. PRELISTEN follows B under that plan.
Set `Listen-pass done: reviews/listen.json` to the specific human/AI evidence file. Bare
“done”/fix-count prose is not proof. Human evidence uses time-and-ledger.listen.v1 with
exact script/audio hashes, full coverage, performer/reviewer, findings and limitations.
AI evidence uses the PRELISTEN template with original audio/report/settings bytes and
owner acceptance, honestly labeled AI-mediated, not human listening.
Then `check.py text 01_SCRIPT.md --stamp --listen-review reviews/listen.json` establishes
the separate Listen Lock. `--prelisten-review` is an AI compatibility alias, not a pre-B
route. No missing receipt auto-passes. Final render rechecks the exact consumed master;
changed text/audio/evidence invalidates affected locks. Source review and static checks
never establish acoustic correctness, independent acceptance or publication authority.

No active API token/request-to-currency estimate, price table/refresh, projected monetary
report or estimate-only approval gate is permitted. Existing request counts, quota units,
rate limits, bounded plans, external-action authorization, cache/resume/cancel protections,
credential restrictions and historical/unknown usage remain. Legacy wording about cost
or STOP must be read as bounded external authority, NOT a request for a monetary estimate
or a grant of unlimited requests. Do not rewrite archived reports or reset usage.

Before research evidence export use EVIDENCE_TOOLS.md / review-pack on stored data;
keep accepted, needs-review and rejection reasons, stable IDs, uncertainty, raw judgments
and transcript coverage. Evidence-use lanes (exact topic / analogous mechanism /
packaging form) are orthogonal to relevance. Multi-use never duplicates source counts.
Adjacent views are not exact-topic demand; summaries are not quotations/verification;
creator agreement and replay intensity do not prove independent facts or retention.

Before storyboarding or scene implementation, read PIPELINE_GRAPHICS_RULES.md in full.
Use meaningful supported objects, relationships and progressive explanation, not repeated
text-box slides or decorative motion. About five seconds without progression is advisory,
not an automatic cut, gate or retention law. Earned reading holds can be longer. Reveal
quantities, equivalent geometry and conclusions no earlier than governing narration;
keep bank/parent, creditors/equity, price/settlement, charge-off/capital, conditional
rights and dated estimates distinct. Preserve object identity across continuations.
No new renderer/dependencies, frozen-episode edits or media generation follows here.
Keep Checkpoint C's continuous bounded 960x540 opening plus seam/AV review and owner
acceptance. Render success, faster compute or static checks are not visual acceptance.


Before execution/recovery/escalation read `POLICIES.md`; continue authorized independent branches and use `OWNER_ASSIST.template.md` only for a genuine dependency. Before timing/subtitles read `ALIGNMENT_PILOT.md`; known text must be aligned to the exact audio, and candidate/model timestamps are not verified word cues. Before each cross-role/session handoff fill the existing current receipt using `CONTINUE_HERE.template.md`; do not restart budgets or closed reviews. Before storyboard/meaningful visual changes load mirrored explanatory-motion `entry-connection-readable-tail.md`. These are mandatory working routes, not new checkpoints or permission to weaken gates.

Before project initialization, narration preparation or a different-client handoff read `CLIENT_PROFILES.md`. Current Time And Ledger defaults remain binding for this channel. Only explicitly selected, hash-bound client configuration changes the documented audience/voice/delivery seams; no old memory, approval, consent or budget transfers to another client. Timing imports remain candidates, never measured proof.

Before selecting a model or reviewing its modalities, consult `semantic/MODEL_SUPPORT.json` and retained exact-model capability evidence. Model migration is BLOCKED until that evidence verifies the required model and modalities. No implicit model migration, fallback, or cache bypass is authorized.

## LR01 — source-preserving Listen Lock receipt routing
For an already Text-Locked script with no `Listen-pass done:` line, do not insert a
new metadata line after the immutable pre-audio duration plan was bound. Use the
existing `text --stamp --listen-review SCRIPT_LOCAL_RECEIPT` route with the explicit
contained receipt and the existing adjacent `00_PLAN.md / ## DECISIONS` selection
for AI-mediated PRELISTEN. The native lock records `evidence_binding: explicit-receipt@1`
without rewriting script/B/plan/audio. On every later read, this field only locates
that same contained receipt: all original Text Lock, plan, human/AI evidence,
source/audio/report/settings and consumed-master validations run again. Missing,
malformed or unversioned state never creates a lock implicitly. Existing marked
scripts keep their original path and lock shape; empty, duplicate or mismatching
markers cannot fall through to the headerless path. Relative containment and
symlink refusals are unchanged. Copies in a script-local evidence bundle must retain
exact artifact hashes and disclosed provenance; copying is not new acceptance.
This local routing repair grants no listening findings, new request, timing/media
verification, owner acceptance, render or publication authority.

## Immutable source-review continuation

A format-only receipt or reference relocation must retain the original receipt and exact reviewed-content identity. A historical reviewed snapshot is not the live brief. Changes to evidence pointers, installed dependency paths or review transport are not new content approval.

For changed sources, send only the bounded consequential delta plus its actual dependencies and contract implementation. Raw hashes are not normalized/native coverage identities. If the defining implementation is absent, recover it through a supported attachment before computing; never copy a producer aggregate and call it independently reproduced. Preserve focused closures and unchanged findings instead of reopening the entire research/script review.
