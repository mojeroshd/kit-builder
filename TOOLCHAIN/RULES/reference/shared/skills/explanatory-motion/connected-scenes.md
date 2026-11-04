# Reusable connected scenes

Use the SAME scene component as a standalone Composition and as a child of the full composition; do not fork source. Keep fps, dimensions, duration, default props, fonts, styles and asset readiness consistent. Register only against APIs present in the pinned project.

A scene receives presentation props plus references into the existing validated semantic data. Every semantic entity retains its source/claim/span bindings. Keep meaning-specific behavior separated from theme. Reflow is not transformation; classification does not invent a chooser.

Define clock ownership explicitly: scene local frame versus parent/episode frame; translate offsets exactly once. Standalone preview must receive equivalent offsets/props and bounded test data. Do not depend on parent-only styles/effects providers without recreating the same wrapper independently.

Acceptance: scene-alone and parent-integrated native frames at identical local times; first/last/settle and reveal boundaries; seek/repeat/shuffled evaluation; source and decoded held frames; full progression review by AI1. Check parent scaling/clipping, audio/caption clock if present and transition overlaps. Test a second supported content/theme instance before calling a component reusable across domains. A standalone PASS does not inherit parent acceptance.

Source: https://github.com/remotion-dev/skills/blob/7ba4dcf8ebe1626b00baa41e1f2478113719b60b/skills/remotion-markup/connected-compositions.md
