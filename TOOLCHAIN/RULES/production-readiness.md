> **LEGACY — retained in-kit role guidance, not the active Phase 1 front path.** Current creative and editorial direction: `docs/CHANNEL.md`.

> **LEGACY — historical Studio/production workflow.** Do not use its old commands as the active Phase 1 path; see the repository README.md. Preserved for reference.

# Production readiness — v13.26 AudioFlow integration candidate

This is a targeted integration repair, not a new visual style or proof of episode quality.
The default path for NEW work is fail-closed production readiness. Protected legacy
hosts are not silently migrated or re-rendered. Custom SVG/Read/Amount hosts also
activate the readiness check in `check.py remotion`, so the old sync count of zero
cannot silently serve as coverage.

## Audio acquisition for new projects

Read `AUDIO_WORKFLOW.md` in either exported role (canonical: RULES/audio-workflow.md).
AudioFlow is the project-neutral acquisition/alignment route for newly adopted work;
AI2 executes it and AI1 independently checks real audio and media. Old `tts.py`/external
app assumptions do not govern an AudioFlow project. Adoption does not migrate old hosts,
change pins, promote estimated timing or bypass any existing final gate.

## One execution path
Use run.py workflow start PROJECT and workflow.json for the consolidated stage preflight. Existing host adoption still uses production_guard.py install/inspect with actual scope, not an automatic migration.

For new single-candidate work: one authorized opening sample of at most 60 seconds; replan against the real master via run.py audio audit-clock before diagnostic installation; one native full candidate via `production_guard.py render HOST --candidate-full`; actual whole-file review and owner decision AFTER that candidate exists; deliver those exact same bytes with project delivery. Do not request whole-file receipt before the file exists and do not run a routine full540 preview followed by another full encode.

The existing --preview-full and --full commands are legacy/explicit diagnostic contracts only. This document does not authorize them or convert experimental media into a gated final. No direct raw renderer bypass is introduced.

`install` copies the checked adapter and explicitly sets
`meta.production_guard_version` to `"1.0"`; it does not fill in approvals or timing.
The legacy skeleton's original metadata is preserved. Adoption is explicit before planning.
Do not use raw `pnpm render` / direct Remotion CLI for production rollout. Arbitrary
shell commands cannot be sandboxed by a Python script: this is the required workflow,
not a claim of tamper-proof enforcement. A guard failure is a stop, not an invitation
to disable it, rename components or manufacture evidence.

Diagnostic mode allows explicitly UNVERIFIED audio candidates for review, never
production acceptance. `--frames A-B` remains a proper bounded subset; do not trim a
frame simply to evade the full-range restriction. After explicit user authorization,
`--preview-full` is the separate full-length diagnostic route: all hard diagnostic
errors still block; retained rollout blockers stay visible; no anchors/reviews are
promoted. It renders the complete Main composition with draft props at 960x540,
without a frame-range limit, and records GATE_FULL_PREVIEW.json plus
out/guarded-full-preview.mp4. It is NOT final/rollout-ready. Missing essential timing
or failed structural/quantity checks still stop rendering; no timing is invented.

`--full` continues to require rollout readiness and then the unchanged existing
`check.py remotion --final` gates at 1920x1080. Preview authorization does not grant
final production/publication approval. The three render choices are mutually exclusive.
An independent reviewer must not confuse a full preview with verified final media.

## Existing data, explicit cue binding

Keep timing/spans authoritative; do not create a second timeline. Use existing
`motion-plan.json.windows[window].quantity_cues` for REQUIRED visible quantities:

```json
{
  "id": "receipts.property",
  "span_id": "2.14",
  "spoken_quote": "$750 million",
  "display": "≈$750M",
  "spoken_anchor_seconds": 187.2,
  "anchor_status": "UNVERIFIED",
  "first_frame": 237,
  "settled_frame": 249,
  "read_end_frame": 330
}
```

Numbers above illustrate fields, NOT approved project timing. `first_frame` must exactly
equal rounded global anchor minus the existing runtime window's rounded origin.
Endpoints must allow finite entry and a settled/read interval inside the safe
transition-free runtime interval. Reading adequacy is independently reviewed,
not inferred from a universal number of seconds. Lead is subtracted once.

Bind literal display and revealing geometry together in the checked adapter:

```tsx
import {ProductionCue} from '../ProductionCue';
// Within the native screen-space reading layer, not a transformed world group:
<ProductionCue windowKey="Shot_2_13" cueId="receipts.property" lead={props.lead}>
  <Amount text="≈$750M" x={1380} y={790}/>
  {/* If a bar extent discloses this value, put its SVG in this same gated layer. */}
</ProductionCue>
```

One adapter per cue. Native labels remain stable; no camera/blur/scale inheritance.
The adapter must match the shipped source. The scanner parses ALL JSX in shot files,
including Read, Amount, native text and literal numeric props—not only old component
names. Uncovered numeric JSX, missing required cue/display, a wrong span or a cue
outside its window blocks. Dynamic readable/child expressions are conservatively
blocked by this first adapter; do not pretend an unsupported dynamic tree is covered.
Develop a separately tested adapter before broadening support, rather than inserting
a blanket exemption. Pure geometry expressions in SVG attributes remain possible.

Digit-based source coverage detects omitted quantities such as `$750 million` even
if no display node was authored. It is conservative about narrated years/dates.
It does NOT understand all number words, arbitrary runtime values, whether ancestors
hide content, every quantitative geometry or semantic relevance. The reviewed design
must inventory these in the same existing plan. No automatic fact/meaning approval.

Use the same adapter module's `ProductionContext` for numeric non-data context.
`kind="chapter"` must match the chapter derived from existing span beats and count;
`kind="citation"` must match an existing `necessary_text` entry and this window's
`source_refs`, with a literal `sourceRef`. It renders only its bound text, not arbitrary
children. This does not satisfy or exempt a missing narrated quantity. Example:
`<ProductionContext windowKey="Shot_2_13" kind="citation" sourceRef="SRC-1" text="FHWA · HF-210 (1997)"/>`.
Citation truth remains part of independent source/media review.
Word-based quantitative aliases unsupported by the digit matcher must stop for a
tested adapter/evidence mapping, not be silently reclassified as context.

## Actual audio is a prerequisite to rollout

`motion-plan.production_readiness.alignment` points to a project-local evidence file
with its SHA-256. The evidence contains `status: VERIFIED`, `checked_by`, Run Key,
actual audio SHA-256, current timing SHA-256, all source span IDs,
`unresolved_boundary_conflicts: []`, and `cue_anchors` keyed by `window/cue`.
Each cue's `anchor_status` must also be VERIFIED. These are recorded observations;
code checks identity/coverage/consistency, not the truthfulness of a listening claim.
ASR-only, span-start candidates and silence detection are not listening approval.
No actual audio capability means STOP before full production.

## Independent meaning check is mandatory

Reuse the existing `sample_approval` and its source/sample binding; do not auto-upgrade
historical approvals. Add `sample_approval.independent_review` with:

- `status: APPROVED`, distinct `producer_id` and `reviewer_id`;
- the same `sample_sha256` and `source_baseline_sha256` as the existing approval;
- `design_reviewed_windows`: ALL current windows reviewed against the locked narration;
- `sample_reviewed_windows`: the actual representative sample windows inspected;
- local `record_file` plus `record_sha256` for the real review;
- checks `visual_relevance`, `quantity_completeness`, `spoken_sync`, `reading` and
  `explanatory_motion`, each PASS only after actual inspection.

The reviewer checks that shapes/relationships explain the claim, not just repeat
topic icons. Repeated design wording is flagged for review, not automatically a
semantic failure; changing wording cannot prove meaningful animation. The producer
must not write or impersonate the independent verdict. A typed reviewer name or PASS
is structurally necessary but is NOT authenticated by code. The human/operator must
verify the actual separate reviewer, the consent scope and source-to-media provenance.
The existing user/style approval must also permit full rollout. Publication approval
remains separate, and every report retains `publish_ready=false`.

## Keep the accepted visual direction

Custom meaningful SVG, one primary semantic event, related parts allowed, stable
reading, independent concepts in separate shots, side-by-side only for an actual
relationship, local Inter and finite reading holds are unchanged.
No mandatory camera moves, arbitrary clip duration, new music, new voice or new pins.
Do not silence legacy gate conflicts by changing thresholds without a scoped,
tested replacement. This release does not resolve every legacy cinema heuristic.

## Real-sample execution method (not a template gallery)

Before authoring a shot, write its viewer question, the supported relationship,
source-owned quantities (including number words and geometry), the visual event
that answers the question, and its settled reading phase in the existing plan.
Use a bespoke relationship drawing when it explains the claim. A generic icon
with a renamed title is not an explanatory design. Keep unrelated tasks in
separate shots; joint framing must earn a relation, comparison or consequence.

For required quantities, bind the literal display AND every value-revealing
shape to the same checked ProductionCue in the actual scene. Use the existing
window clock and subtract lead once. Anchor to the uttered quantity, not simply
the span start or end. A proposed anchor stays UNVERIFIED until actually checked
against the audio; a plausible clip or code pass does not promote it. Keep entry
finite and reserve settled reading inside the actual cut. Do not stretch timing
to fit a template or change narration to fit a design.

Choose representative samples by failure risk, not a fixed duration: sequential
quantities/part-of geometry; a supported matching relation; a change in legal
receipt destination. Inspect decoded media with its real narration before
rollout. An excerpt uses one documented source offset; any editor-only preroll
is explicit and excluded from delivery. Preserve master bytes and supplied
timing; conflicting boundaries require actual listening, not silent rewriting.

The maintenance bundle `tests/probe/narrated-samples.zip` and its adjacent
JSON retain three producer-rendered excerpts with source/cue/audio/media hashes.
The user reported that these clips appear correct. This is sample-specific
feedback only: all candidate spoken anchors remain UNVERIFIED and independent
AI1 acceptance/full-rollout consent are absent. These examples are evidence of
the method and its limits, NOT approved clocks or reusable slide templates.
If an exported role lacks the maintenance media, request those files before
claiming to have reviewed them; the contract alone is not media evidence.

The default tests also run the current guard against the archived real scene
sources and negative mutations. They prove integration/coverage and continued
rollout blocking—not comprehension, audible synchronization, all-frame stability
or that future chapters will look correct. Never convert sample feedback into
a fabricated independent verdict. Source/adapter/data/font/timing changes or
unrepresented design patterns require new scoped checks. No full-episode render
is authorized by these records.

## Explicit production compatibility

Read PRODUCTION_PROFILES.md (canonical RULES/production-profiles.md) before final
checks of an authored explanatory SVG/imported-master host. Explicit complete profile
selection replaces only inapplicable cinema/stitched-gap requirements; all real evidence
and approval gates remain. Missing selection retains legacy checks. Never infer approval.

## Explicit reviewed-estimate release policy (C09)

Default remains measured-only. An operator may explicitly select `reviewed-estimate@1`
in host `render-policy.json` after owner consent. This is a **different production
acceptance policy**, not proof of exact word boundaries and not a VERIFIED timing import.
The existing paragraphs requiring measured timing apply to the default policy.

The optional validator requires a current full presentation-source baseline, actual
master/timing/sample hashes, unchanged reviewed-preview clock/content, explicit owner
consent, original external model response and complete audio/video review of every
source span and quantitative cue. The review must accept perceptual synchronization,
quantity agreement, reading, explanatory meaning and cuts/drift; each candidate cue
anchor must lie in its observed approximate spoken interval. Incomplete/changed evidence,
unknown policy, missing consent, same producer/reviewer or source mutation fails closed.
Original response retention verifies consistency, **not cryptographic reviewer identity**.

This path currently supports only the explicit unchanged imported-master SVG profile.
It keeps `estimated=true`, `alignment_status=UNVERIFIED`, every original `anchor_status`
and raw observations. It does not waive numeric sign/currency, shape coverage, finite
reading, sample clock, duration, pinned dependencies, import safety or final file checks.
No new time is fabricated. Exact phonetic boundaries remain unverified. A full reviewed
historical preview is continuation evidence, not proof that current source produced it:
record the actual source delta, then produce a new final output with its own provenance.

For the explicitly selected legacy reviewed-estimate branch only, use `production_guard.py inspect HOST --phase rollout` then existing guarded `render HOST --full` (1080p); it is not the default new-project path. New single-candidate projects retain --candidate-full and same-byte later acceptance. Opening/legacy diagnostic previews may use scale=0.5; complete candidate scale=1. The renderer's
root policy selection is not a sandbox: raw Remotion commands can evade gate orchestration,
so operators must use the guard. Runtime validates the selected clock/master; the Python
gate authenticates local hashes/coverage before launch. Publication still requires separate
owner authorization and `publish_ready=false` remains in reports.

Required artifacts are local under `out/reviewed-estimate/`: approval JSON, full provider
response, parsed report, explicit owner policy/render consent and source continuation delta.
A new project must create its own real evidence; do not reuse this episode's acceptance.
Use the inspected `python run.py test` offline source suite for maintenance. Branch-specific reviewed-estimate tests are NOT automatically included or authorized here; inspect their side effects before any separately scoped adoption.


## Exact render execution and channel-phase binding
The official guarded route enforces the enclosing adopted channel project's before-preview/before-final phase itself. Per-attempt reports live under out/render-receipts/; the existing GATE_* report remains the latest-attempt pointer. Successful reports bind exact output bytes and current source/project/tool identities, not only dimensions. Fresh temporary output is committed only after the unchanged gates, a successful renderer and unchanged-input checks. A handled failure retains its failure receipt and any partial temporary media; a killed process retains out/.render.lock. Inspect and reconcile before manual recovery; never delete the lock to trigger an unreviewed retry. Rendering output hashes do not authenticate a reviewer or grant publication.
The final project delivery route accepts only the exact canonical final produced by a completed execution binding. Historical gate files stay readable evidence, not freshly bound outputs. Do not retroactively rerender or mutate locked accepted episodes. No actual episode render was performed to implement this correction.

Final delivery binds the retained out/render-receipts/<execution_id>.json, not a mutable latest GATE alias. Portable project packets include the explicitly referenced channel receipts, their hash-bound inputs and final execution receipt; they never recursively include all out/ or the environment. Original source/reviewer/media identities still must match.


## Execution receipt checkpoints — scoped A
The guarded route persists STARTED before readiness inspection, RENDERING before dispatch,
the observed renderer_exit after the top-level process wait returns but before stream joins,
and complete child diagnostics before output probing or commit. The exit checkpoint is not
a complete child diagnostic: streams can still be draining and no end time or tail is invented.
The ledger.render-execution.v1 schema and existing statuses/UUID/input/tool/output bindings
are unchanged. STARTED does not prove dispatch; RENDERING alone does not prove a live process.
A nonterminal receipt, a missing receipt or a silent stream proves neither success, renderer
failure nor hang. Even renderer_exit=0 is not COMPLETED; the existing drain, output and
unchanged-input checks and commit are still required. Delivery and preview acceptance must
continue to reject every nonterminal receipt, including ones with a zero renderer exit.

An ordinary exit-checkpoint write failure is retained as a receipt error while the existing
stream drain/close continues. A renderer failure retains its own exit code and error; a
secondary failure writing its failure receipt cannot replace that primary outcome. Any
observed checkpoint error blocks successful completion even if a subsequent save succeeds.
The per-attempt receipt remains authoritative for its execution ID; GATE_* is only the latest
alias. Each file replacement is atomic individually, not a transaction across the two files;
a partial save, unavailable storage or abrupt process death cannot guarantee a final receipt.
Do not merge an unmatched alias, infer an exit code, retrofit historical evidence or promote
an existing MP4. Keep the actual UUID, source/tool inventory and exact output binding.

This is receipt visibility only, not a hang detector. No elapsed/silence threshold, heartbeat,
retry, termination, recovery or lock-policy change is introduced. The existing KeyboardInterrupt
and lock behavior is intentionally not repaired by this scope; do not generalize the retained
lock behavior of abrupt termination to every interruption. Diagnostics remain top-level Remotion
observations, not direct FFmpeg stderr, with the existing bounded tails/scanner and sanitation.


## Bounded diagnostic implementation scope — TAL-01
`production_guard.py render HOST --frames A-B` now scopes scene/quantity/finite-SVG
implementation checks to all runtime Sequences intersecting inclusive A-B, including
transition leads/tails. Timing, source ownership, Run Key and imported master identity
remain global. A malformed in-scope scene or missing overlapping seam scene blocks.
The receipt lists checked and unchecked windows. This is NOT full episode coverage.

Static imports of deferred scene modules are handled ONLY in a temporary diagnostic
host copy: each explicitly omitted window exports an empty component, outside the
requested frames. Original source/master are unchanged; no placeholders are added to
production. The renderer uses this copy and writes to the original per-attempt temporary
output. The original input inventory is checked before/after. A later full-preview or
final render never uses these substitutions and still requires all actual windows.
This is not arbitrary partial-project support: global clock/runtime/import safety
contracts remain, and unsupported source dependencies still block. No review or
production approval is inferred from a bounded render.


### structural2: implementation closure is not global capture
For a bounded authored-SVG diagnostic with omitted windows, source_baseline captures
and hashes ALL existing first-party input bytes (including deferred scenes/helpers)
and enforces the global path/symlink boundary. Parsing/import validation traverses the
canonical src/index.ts entry, required visual adapters, supported Remotion config roots and their
resolved local dependency closure, with only exact Episode dispatcher imports of
omitted windows substituted. Type/runtime package targets, local aliases and literal
imports still require captured safe inputs. Unsupported computed imports still block.
A helper reachable only from a deferred scene may be incomplete without blocking the
opening. A shared/reachable malformed helper still blocks. A deferred scene referenced
outside the canonical dispatcher is not silently replaced for an active scene.
The receipt exposes checked/unchecked code files, captured files and omitted windows;
no build/AV/whole-episode approval follows. Missing global clock/master/source data
still blocks. Full preview/final retain all-file implementation validation. This finite
entry contract is not support for arbitrary custom bundler roots or tree-shaking proofs.

## structural3: bind the checked entry to guarded execution
Guarded bounded, full-preview and final render commands explicitly pass `src/index.ts`
then `Main` then the private output. The isolated diagnostic copy keeps the same
entry/composition; only its output is redirected to the original private temporary
path. Never infer the output from the obsolete argv[5] position.

Remotion config is a finite static surface, NOT arbitrary JS/TS. Only a canonical
`import {Config} from '@remotion/cli/config'`, optional empty module export and direct
one-literal calls to these setters are supported:
- setVideoImageFormat: jpeg/png; setJpegQuality: integer 0..100;
- setOverwriteOutput: boolean;
- setChromiumOpenGlRenderer: angle/egl/swangle/swiftshader/vulkan/angle-egl;
- setDelayRenderTimeoutInMilliseconds / setTimeoutInMilliseconds: positive safe integer;
- setBrowserExecutable: nonempty literal string (environment path, not verified installation).
The shipped skeleton and literal browser executable setting remain supported.
Empty/no config is supported. Any other config statement/import, aliases, bracket or
computed access, callbacks, dynamic arguments, custom entry or resolver/bundler changes
are rejected before dispatch, even if the chosen target appears healthy or is hash-captured.
This intentional supported-surface restriction is NOT a claim of semantic analysis or
of compatibility with arbitrary previously executable config files. Keep unsupported
config blocked; rewrite to the enumerated literal form, or separately design/test an
explicit contract expansion. Do not silently discard config or waive the gate.

Capture remains global. Implementation parsing remains scoped for bounded diagnostics;
future-only unfinished helpers stay allowed outside the active entry/seam closure.
Full-preview/final all-file checks, exact SVG adapter limits, journal and project-local
consent remain in force. Software tests and mock dispatch grant no media acceptance.

### v15 environment route — reuse first
Use run.py setup --project PROJECT (no --fetch) before any installation request. It discovers/verifies owned exact runtime files and prepares a separate PROJECT/04_REMOTION_EPISODE without source/audio/permission/account carryover. Repeating the same binding only revalidates bytes; no download/install/render/copy. Only when no accessible runtime exists and actual installation consent is present add --fetch; the fixed shared slot avoids fresh independent installs per chat. Missing other-chat files cannot be inferred into existence. Registry metadata is not readiness or authority; before guarded dispatch source cache and project dependency bytes are checked. Unbound existing dependencies, incomplete slots and hash mismatches stop without overwrite/repair/fallback. Exact pins/security and independent/project review gates remain unchanged; optional model profiles not covered.
