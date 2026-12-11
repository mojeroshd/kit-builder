> **LEGACY — retained in-kit role guidance, not the active Phase 1 front path.** Current creative and editorial direction: `docs/CHANNEL.md`.

> **LEGACY — historical Studio/production workflow.** Do not use its old commands as the active Phase 1 path; see the repository README.md. Preserved for reference.

# Source-bound scene recipes

Read STYLE_BRIEF.md. Motion comes from motion_tokens.json; identity comes only from current BRAND_DIRECTION.json and local Inter. Springs remain reference-only. Generation is code authoring, NOT Text Lock, audio verification, listening approval, independent AV findings, sample approval or render consent.

## Command

`run.py scene compile PROJECT --spec RELATIVE_SPEC --host 04_REMOTION_EPISODE`

The default word cache is the host's src/data/words.json. If absent, accepted audio/owner/words.json is read only after checking its intake-receipt hash. `--words` may point to that accepted local file. The ONE source for shot windows is the adapter output src/data/timing.json. No independent estimated timeline is authored. Word ownership and matches are recomputed; incoming shot_id/matched are not trusted. Source facts and spec are local JSON; no generated fact is evidence of truth.

## Compact schema

Schema `ledger.scene-spec.v1`; shots array. Each entry has shot_id, template, cue_word, params and source {file, pointer}. The JSON pointer must resolve to exactly params, binding the factual record. A repeated cue needs cue_occurrence (one-based). Frame = round(spoken word start × FPS) − shot start frame + cue_offset_frames.typical (3). A bounded explicit offset (0–6) requires offset_reason when not typical. The original spoken anchor is never shifted; offsets are manifest-bound and revalidated by the native guard.

| Template | Required params |
| --- | --- |
| amount_reveal | amount, unit |
| timeline_date | year, min_year, max_year, event |
| money_flow | source_entity, destination_entity, amount, unit |
| ledger_compare | left_label, right_label, left_rows, right_rows, unit; rows are {label, value} |
| map_route | map_kind (sourced or schematic), land_path, route_path, origin/destination {x,y}, origin_label, destination_label |
| document_quote | quote (max 12 words), citation (max 3 words) |
| short_beat | text (max 4 words), exact source pointer |
| hold_previous | empty params, no source; optional existing-field emphasis |

Map geometry is bounded literal M/L/Q/C/Z source geometry, with one connected open route and exact sourced endpoints. Schematic maps visibly say SCHEMATIC; country metadata remains available for genuine sourced map work. Never invent geography. Monetary geometry is explanatory, not a moving bar or invented magnitude scale. Timeline position uses the exact sourced domain. All numerical labels remain stationary in ProductionCue; numeric coverage still has to satisfy the normal full-script guards.

## Validation, limitations and preservation

Unknown templates, missing/unknown parameters, word/line limits and missing/ambiguous cue words are returned together in SCENE_COMPILE_REPORT.json before any shot writes. The existing SVG structure and first-party import scanners run on staged sources. Four exact finite easing presets, token durations/strokes/radii/shadow/margins, and settled holds are used. Template geometry additions are [ESTIMATED] channel constraints, not new measurements of the old reference.

Compiler v2 supports explicit consecutive shot_ids and hold_previous continuations as one native composition window; no remount or repeated entrance. Owner timing and words are never rewritten. Use cue_shot_id for the primary cue anywhere in the group. Optional cues entries are {shot_id, cue_word, emphasis:{target:VISIBLE_PARAM_FIELD}}; repeated words require cue_occurrence. hold_previous uses params:{} and no source; optional emphasis has the same cue fields and may only underline an already-visible field after it settles. It never introduces another fact. Adjacent shared ownership is projected to spans/storyboard/cinema, bound in the manifest and backed up before replacement. Nonadjacent groups, overlapping ownership and discarded internal non-cut transitions fail.

short_beat uses params:{text:SHORT_LITERAL} with an exact source pointer, at most four words. It is only for shots/windows under 60 frames. Its explicit tokens are entrance12, minimum native hold15, minimum supported length30 at30fps (default cue offset3). Ordinary recipe minimums, including45, are unchanged. A cue/transition must still leave the required safe hold. Below30 it falls back to hold_previous only if there is an immediately preceding generated visual and no required display. Set required_claim:true to forbid dropping a claim. Narrated digits or numeric requested text cannot fall back silently; full-script numeric guards are never waived. Blocked windows include concrete previous/next merge suggestions, exact resulting frame/second lengths and spoken-word cue instructions; suggestions are never applied automatically.

Transitions use existing native kinds only, with explicit integer transition_frames0..18 (lead and tail cap9). Narration cue frames stay round(word_start*fps)-window_start+offset. ProductionCue receives the native props.lead; finite literal Reveal/Motion times add the same lead once. The plan conservatively covers both native narration and literal scanner event coordinates and starts reading holds after both settle, inside the unchanged timeline safe interval. No scanner, primitive, Episode clock or owner timing rule is widened. If it does not fit, compilation fails with suggestions. If a full-script quantity cannot be represented within the template word budget, split the authored source design or use that exception; do not discard the coverage gate. Generated scenes are drafts, not publish-ready by generation alone. No full candidate rendering occurs here.

Unmanaged differing shot/adapters block compilation. Changed previously generated files and merged motion plans are preserved by hash in a local source-history folder before replacement; nothing is deleted. A hash-bound manifest binds timing, words, spans, facts, spec, brand/tokens, adapters, plan and generated shots. Changes invalidate compiled cue offsets. A routine bundle, if present, is checked; checkpoints are never gated.

`run.py scene log-exception PROJECT --shot-id ID --file LOCAL_TSX --reason TEXT --intent-ref current-chat:OWNER_REF` records the exact source hash and reason in runlog.jsonl; it is NOT a scanner bypass. Existing Text Lock, immutable master/receipt, actual reviews, render consent, cost, duration and packaging safeguards all remain mandatory.
