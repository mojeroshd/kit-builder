## rc6 story-directed SVG surface (new projects)
Read VISUAL_DIRECTION.md. New ledger.story-motion.v1 projects require image-first whole-episode treatment and actual finite SVG action, not just Reveal/text/rects. The exact typed Visual.motion.tsx template adds translate/rotate/scale/draw; AST exemptions cover ONLY exact adapter subtrees, never the whole file. Labels and quantitative reading geometry remain stable; entities, verbs and existing interval/hold clocks own the action. A directly linked payoff hold may follow a real action; a static episode cannot use that exception. Missing policy markers/scene direction/review scope block. Structural PASS never certifies artistic quality. Legacy accepted projects are not automatically migrated.

## New-project routing versus legacy compatibility
New Time And Ledger projects explicitly select authored-explanatory-svg@1 under CHANNEL_EXECUTION.md. The absence-to-legacy behavior below is preserved solely for backward compatibility, not a recommendation for creating a new host. C10 profile-specific required files and owner-approved-short@1 duration exceptions remain unchanged; read SHORT_RUNTIME_COMPATIBILITY.md. Do not add fake legacy assets or pad narration to pass a gate.

# Explicit production compatibility profiles

Read this shared contract before final checks or reviewing an authored SVG host.
This is structural compatibility, never approval, acoustic evidence or publication.

- Absent production_profile in src/data/meta.json retains legacy-cinema@1 and ALL
  legacy camera/layout/transition/motion requirements. Explicit legacy selection is
  equivalent; an unexplained production-profile.json is an error.
- authored-explanatory-svg@1 requires a complete src/data/production-profile.json.
  Unknown IDs, missing fields, invalid sources/adapters and partial windows fail closed.
  Never infer this selection from file names or use it to waive legacy-host defects.
- Schema production-profile-1 has exactly id, schema_version, audio, windows,
  reveal_adapter, preview_wrapper. The supported adapter is src/scenes/Visual.tsx;
  the wrapper is render-preview.py, byte-identical to profiles/authored-svg/render-preview.py.
  Only the explicit canonical render:preview script may differ from the legacy script.
  Other scripts/pins, source/import boundary and placeholder checks remain unchanged.
- audio must be {"mode":"unchanged-imported-master", "identity":
  "src/data/master-audio-identity.json", "offset_samples":0, "playback_rate":1}.
  Identity requires original bytes, imported mode, Run Key, positive integral decoded
  sample clock and exact duration. Final check additionally decodes the actual master.
  Natural unmodified silence is not a stitched gap; finite ordered nonzero spans,
  narration/source ownership, FPS, duration and final measured-evidence checks remain.
  No trimming, span stretching, silence deletion or timing-status promotion is allowed.
- Window keys must cover exactly the runtime/source/plan windows, in owned narration
  order. Storyboard TS supports one literal shots array, identifier or quoted keys,
  string values/string arrays; computed/spread/duplicate/ambiguous syntax is rejected.
- Each window declares relation {kind,intent}, narration_evidence (file/JSON-pointer
  references to all owned narration), visual_encoding and quantitative_geometry.
  Relation intent must equal the authored plan, with before/action/after and explicit
  unsupported inferences. Structure cannot prove semantic/visual quality; AI1 must
  inspect actual media within its genuine scope before approval.
- diagram requires a purpose-built SVG component/shape. quantitative-rects requires
  every direct rect declared with rect index, source {file,pointer}, positive scale,
  x baseline, group and unit. Exact source values set widths; grouped values share
  scales/units. No rounded-label geometry substitution. Explicit ratio_literal plus
  component 0/1 may select a literal narrated ratio; this is NOT a currency alias or
  permission to equate cents with dollars. Existing numerical guard remains mandatory.
- temporal-reading is an explicit static quantity reading card with a time-change
  relationship and at least two source-bound ProductionCue quantities. It is not a
  general text-slide exemption. Every quantity still passes normal literal/source guards.
- Finite Reveal opacity adapter is recognized by AST, not a claimed READY status.
  Actual reveals and quantity entries must fit the union of finite declared motion;
  reachable settled reading must last at least 15 frames before the cut. Whole-plane
  holds cannot overlap motion. Attention intervals tile the complete window. Unsupported
  dynamics, ambiguous geometry and incomplete declarations fail, not silently approximate.
- Unused skeleton templates may be MOVED outside active presentation source, preserving
  their bytes and recording them as project inputs. There is no folder/name exclusion:
  an active TEMPLATE ONLY source, unsafe import or changed wrapper is still rejected.

AI2 authors/validates structural evidence; AI1 independently reviews the compatibility
change and actual media only when supplied. Producer tests and synthetic approved fixtures
are NEVER real episode approval. All anchors, raw observations, input identities, model/
consent/cache gates, source binding, final measured timing, genuine scoped approvals and
publication separation remain. For new single-candidate projects use one opening sample then --candidate-full and same-byte whole-file acceptance/delivery. --preview-full is explicit diagnostic only; legacy --full remains final-gated. Never set production_ready/publish_ready based on this profile.

## Bounded compatibility review corrections

The audio waiver is conditional on checked runtime ownership, not JSON declarations:
byte-identical canonical final master/identity/diagnostic adapters, existing canonical
clock/window/entry helpers, AST-checked finite Episode shell (one frame-zero master
outside shot Sequences), direct Main root and local scene-map imports. Unsupported
runtime variations fail closed. Canonical contracts contain no episode narration or
amounts. Diagnostic and final master identities must agree. Valid imported-master tail
silence is preserved; last span may not exceed master duration. Legacy duration matching
and stitched gaps remain unchanged.

The storyboard grammar rejects executable statements and mutations after its exported
const literal. Reveal usage must bind to its actual canonical import, with no shadowing.
Scene transforms/unsupported frame-dependent or unresolved geometry/visibility fail
closed, not assumed equivalent to raw rect dimensions. Group baselines are shared along
with scale/unit. Optional offset_sources is a list of explicit source references whose
sum, multiplied by the same scale, gives a stacked segment offset from the group's base
x. Separate panels declare distinct groups; moving a shared baseline is not a repair.

The supported Main root must derive BOTH initial durationInFrames and final-props
calculateMetadata duration from the canonical selected timing/FPS. Literal/truncated
metadata output is unsupported. The frame-hook exception is confined to the exact
Reveal and canonical Motion subtrees, not an entire helper file. Named aliases, namespace/default hook access,
TypeScript import-equals and dynamic module access are unsupported. Calls/constructors
outside exact finite adapters are rejected, except the presentation-only zero-argument
getInputProps read. This is a declared finite authoring surface, not a JS sandbox or
proof of arbitrary plugins/helpers; unsupported forms need an explicit future decision.


## Finite SVG helper boundary — TAL-02
The static SVG scanner follows project-local literal helper imports transitively
(with a finite 256-module bound, captured inputs and no symlink escapes). An allowed
component spelling alone no longer exempts its imported implementation from scanning.
Motion outside the exact finite adapter and unsupported indirection fail closed.

The scanner does NOT expand arbitrary prop-dependent JSX. All non-scene helper rects,
helper-owned timed reveals, dynamic readable helper children and numeric helper labels
are explicitly unsupported: keep quantitative geometry, numbers and timed reveals in
the owning scene with its declarations/ProductionCue. Static supported non-quantitative
path helpers can pass. Re-exports, unresolved modules and external custom visual
helpers are unsupported, not implicitly validated. Canonical ProductionCue remains the
separately byte-checked adapter. Visual.tsx and EpisodeVisual.tsx have the SAME helper ownership and geometry checks as newly discovered modules; initial scan membership is not an exemption. Only the exact canonical Reveal subtree in Visual.tsx and exact Frame/Canvas `({children})=><g>{children}</g>` pass-through subtrees exempt their own unresolved adapter fields/children. Additional exports or modified bodies are not exempt. Aliases do not change the defining implementation checks; unsupported indirection still blocks.
This bounded finite profile is not a prohibition on all motion design: choose a
supported implementation before storyboard; unsupported techniques need an explicit
reviewed adapter/profile extension, never a claimed automatic verification.

Guarded command/config entry binding: follow the finite structural3 config surface in production-readiness. Custom entry/resolver config is unsupported, not an escape hatch for diagnostic scope.
