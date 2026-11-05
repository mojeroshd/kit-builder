> **LEGACY — in-kit renderer/role workflow.** Current creative and editorial direction: `docs/CHANNEL.md`.

# Canonical typography policy sources

Edit these retained contracts here, then run `python run.py build`.
Blocks are exported byte-for-byte to their compatibility paths. Existing precedence is unchanged.
Do not edit block boundary markers. Relative links describe the exported reading context; use `where` to resolve a destination.

<!-- MODULE: typography-contract.md -->
# Approved local typography — required v13.20 craft

The latest owner-approved V30.2 channel decision is Inter ONLY for display, financial figures and explanatory copy. It supersedes the older dual-family static preset for NEW work, not an automatic migration of an approved/locked episode. Motion, palette, data, narration, timing, faceless constraints and render/review authority do not change.

## Roles and assets
- Display/short headings: local Inter, typically600, variable range100–900.
- Financial figures: local Inter, typically650, tabular-nums; no universal monospace claim.
- Body/labels/qualifiers: local Inter, typically400–500, same local variable face.
One active family. Use the bundled UNMODIFIED InterVariable.woff2 and OFL.txt in the activation kit; no network or system-font fallback. Old alternative font assets/licenses remain maintenance/history, not new-work identity. Retain OFL notices when redistributing local copies. Free/open licensed is not public domain or arbitrary-asset clearance.

## New-project activation, not locked-project migration
The skeleton and role kit both load Inter. For a new host copy the activation kit's public font/license and src loader/roles, or retain the identical skeleton Inter asset. Use display/numeric/body roles explicitly. Never silently overwrite an approved project's font/theme/render fingerprints. Missing local assets are a blocker, not a reason to fall back. Legacy locked projects keep their actual bound font files until separately migrated and reviewed.

Use loadFont from the existing exact-pin @remotion/fonts, gate local FontFace readiness, and cancel rendering on failures. A font listing/check alone does not prove all glyphs: validate actual text, digits, signs, currency symbols, punctuation, italics/weights and language coverage. This English/Latin preset does not authorize Persian/Arabic or other-script fallback; obtain a separately compatible licensed local face when needed, never missing-glyph substitution.

## Layout and stable reading
These previews approved hierarchy/personality—not a fixed giant headline or a text-only slideshow. Scale type for the shot and player; fewer words, not lost meaning. Keep body/qualifiers readable on phone. Use semantically short headings, clear label/value spacing and aligned numbers. Re-measure with the REAL loaded fonts and effective transforms; do not reuse stale font bounds or squeeze text to evade collisions. Reserve reading regions and inspect intermediate/swept strokes/effects, not only final cards.

Keep reading text in native stable screen space: no inherited object/camera rotation, scale, translation, blur, per-frame weight/letterspacing changes or rough glyphs. Opacity-only staged entry is allowed; settle exactly before the read hold. Do not animate a number early via bar extent/count-up, introduce false precision or use tracking as a substitute for readability.

## Evidence boundary and closure
Approved source stills, asset hashes and consent scope are under release evidence. Current exact-pin Remotion font probe/typecheck/negative-asset check are technical evidence only; inspect their actual results, do not assume PASS. Still evidence is not a new full chapter, encoder buffers or universal decoded stability. Real current-target frames/reading holds and existing media review remain required. No mandatory external provider or endless optional-polish audit. Unresolved material blockers stop delivery; optional preferences do not reopen accepted chapters.

## Explicit preset precedence
Read sibling typography-preset.json as the current owner-approved V30.2 NEW-WORK Inter font-role authority. The protected legacy preset.json remains byte-identical, including its Inter typography field, for compatibility; that old field is not the new-work font authority. This authority changes typography only, never palette or formal profile/catalog/schema versions. Activate the kit and wire the roles; no implicit legacy project migration.

Native-layout lesson: CSS line-height or old Inter baselines cannot be copied blindly into SVG. The actual font's ascent/descent/bounds may exceed its nominal fontSize. Measure the loaded face and separate baselines/reading boxes accordingly; do not weaken overlap checks or hide descenders.
For `authored-explanatory-svg@1`, this contract and SVG profile contracts define visual failures. Legacy-cinema continuous ambient motion and three-static-frame hard-fails do not apply; preserve readable holds.
<!-- END MODULE: typography-contract.md -->

