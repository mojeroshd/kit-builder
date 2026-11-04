# Bounded Studio controls, protected semantics

Keep two layers: validated semantic data/runtime contracts, and a presentation-only editable surface. Optional Studio schemas may expose approved colors, safe positions, bounded depth, finite camera framing and presentation timing inside existing allowed windows. Do not expose locked narration, claims, quantities/units, IDs, source refs, sync spans, protected event order or arbitrary scripts/assets as editable styling.

Keep independent editable elements in separately addressable JSX/source nodes where useful. A map over a repeated template is appropriate when deliberately editing the template as a group; do not promise independent editing for every generated item. The upstream preference for inline constants/styles improves parseability but must NOT replace data-driven bindings or stable animation helpers.

Use the existing constrained-revisions/change-plan baseline. Whitelist allowed fields and ranges, validate before render, log the actual diff and re-run affected checks. Unknown/out-of-bound edits => stop/DRAFT. Editable controls are candidates until a real Studio edit is applied, saved, diff-inspected and rendered in both standalone and parent contexts. Never use schema acceptance as semantic approval.

Source: https://github.com/remotion-dev/skills/blob/7ba4dcf8ebe1626b00baa41e1f2478113719b60b/skills/remotion-interactivity/SKILL.md
