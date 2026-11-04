> **LEGACY — historical Studio/production workflow.** Do not use its old commands as the active Phase 1 path; see the repository README.md. Preserved for reference.

> Current new-project refinement: read `COMMERCIAL_MOTION.md` and STYLE_BRIEF.md first. `ledger.commercial-motion.v1` additionally enforces whole-episode craft. The reference is selected in STYLE_REFERENCE/REFERENCE.json; basic finite SVG compliance alone is not commercial visual acceptance. Exact TitleReveal/FlowArrow exceptions and bounded static material effects are supported; all other fixed-plane safeguards remain.

## Brand and reference authority
Read `BRAND_STYLE.md`, `BRAND_DIRECTION.json` and `CHANNEL_CONCEPT_EN.txt` together with VISUAL_DIRECTION.md and SILENT_COMPREHENSION.md. BRAND_STYLE.md defines the modern, premium, minimalist dark-and-gold look; BRAND/STYLEBOARD.png illustrates still direction, not motion or factual proof. STYLE_REFERENCE remains **motion-craft-only-not-palette-or-permission**. Apply the brand to its craft, never inherit its colors, people or episode consent. Existing evidence, safety, timing and authorization gates retain priority; no extra render or approval is added.


## rc7 primary outcome: silent comprehension
Read SILENT_COMPREHENSION.md. The viewer must infer the core claim/mechanism from the visual sequence without narrator audio; motion, source metadata and full narration displayed as text are not enough. New project planning and existing source/opening/whole-file reviews are connected to this contract, with no extra render rounds or owner approvals.

# Story-directed motion — mandatory for new channel projects (rc6)

Make the dynamic motion graphics that shows what an incredible motion designer you are. Go all out.

## What this means, not just a slogan
Author an image-first film, not a narrated deck. A large headline beside a polished illustration can still be a slide; improve the explanatory event, not just its finish. The opening must pose an immediately visible question. Design the entire episode's visual thesis, progression, mechanisms and payoffs BEFORE audio production. For every scene, name the visible action and why it makes the claim clearer. Draw recognizable custom SVG props, purposeful animated icons, money/document transfers, mechanisms, maps, timelines and source-grounded data visualizations. Use the device that explains that particular claim; do not paste one decorative template onto every beat. Text supports the picture (labels, necessary numbers, brief emphasis), never substitutes for it. A rectangle with a paragraph plus fade is not a scene. Meaningful progression should renew attention; an arbitrary motion every N seconds is not the goal.

One primary semantic event at a time. Linked parts may co-animate. Settle numbers and reading labels in screen space; allow intentional quiet reads. No idle orbit, shake, particle wallpaper, camera tricks or invented data to satisfy a motion quota. A purposeful payoff hold can follow the preceding real action; a whole static lecture cannot claim that exception. Preserve source accuracy, units, single focus, accessibility and all existing permissions. The benchmark contains illustrative people: its style approval does NOT silently repeal faceless/sensitive-history constraints; adapt its craft to permitted objects/institutions or obtain an explicit policy decision.

## Direct the mechanism using the existing plan
Use these choices where the claim needs them, not as a per-shot checklist. Write into the existing treatment, expected_inference, story_motion and silent_story fields; no new form, registry, clock or approval.

- **Visual experiment:** let the sequence demonstrate the distinction before naming the conclusion. In treatment.opening_visual_question pose a visible, answerable question; progression develops it and anti_slide_test explains what the images establish without the headline. For a future-due claim versus cash now, show the relevant due date, holder and actual payment status. Do not imply all claims are unsellable, worthless or impossible to pledge; any attempted transaction or refusal needs evidence, otherwise mark it as an illustrative model rather than a historical event.
- **Follow a persistent entity and relationship:** story_motion.focal_entity and continuity keep track of the same object/right across shots: who holds it, what changes hands, which counterparty still owes. Match-cut or reposition when useful; never morph cash into debt or equity as if their legal identities were interchangeable. A new camera view does not reset the obligation.
- **Show the meaningful invariant:** why_motion_explains and silent_story.visible_evidence can contrast the transfer with what stays fixed. In a supported secondary share sale, ownership and buyer/seller balances change while the company's cash may remain unchanged. Distinguish that from new issuance; do not universalize the example or invent zero fees/taxes. Keep established information still while the consequential action unfolds.
- **Cut to answer the next question:** treatment.progression and story_motion.continuity link a result to its explanatory dependency: where did that payment come from, what claim remains, who carries the exposure? Carry a recognizable entity or relationship through the cut. Not every beat needs a mystery, animated transition or verbal question; a readable hold or plain cut may answer best.
- **Show operations, not just totals:** visible_action and visible_evidence distinguish a land grant from its sale, issuance from proceeds, revenue from profit, and guarantee from payment. Show supported flows, rights, timing and resulting states; do not invent missing amounts to complete a diagram or imply a dashed obligation has already been paid.
- **Change scale with purpose:** move from a documented transaction/object to its wider system and back to a supported consequence when that improves understanding. Preserve units, identity and the limits of aggregation. An anecdote is not population evidence, and an illustrative allocation is not historical data. Depth, maps and cameras are optional, subject to the active adapter's actual capabilities.
- **Let understanding set the rhythm:** vary discovery, transfer, comparison, scale and payoff rather than adding motion every few seconds. Hold after the last meaningful element settles, long enough to read before the actual cut. A callback should resolve the opening visual question, not merely repeat its artwork. Do not invent retention measurements or promise audience success.

Translate these intentions into the active finite adapter described below; they do not add support for arbitrary morphing, cameras or 3D. If a needed explanation cannot be expressed in that profile, report the concrete incompatibility early. Do not bypass the gate, invent an implementation or downgrade it to text slides.

## The executable path
New project init and CHANNEL_BRIEF select `ledger.story-motion.v1`. Fill all `visuals.treatment` fields; blank treatment blocks before audio. Copy `profiles/authored-svg/Visual.motion.tsx` to the host `src/scenes/Visual.tsx`. This is an exact, finite adapter, not permission for arbitrary JSX or hooks. It supports smoothstep translate (x and cross-axis y), rotate, scale and normalized unfilled path draw. Every actual Motion needs literal start/frames/from/to, kind, entity and action. Scene-owned literal SVG artwork only: text, opaque components and quantitative rectangles must remain outside moving groups. No-op Motion is rejected. If the desired technique is unsupported, stop with the exact incompatibility; do not silently replace the episode with slides or disable the gate.

Put policy in BOTH `src/data/meta.json` (`visual_direction_policy`) and `src/data/motion-plan.json` (same key). Extend each existing plan window with `story_motion`: focal_entity (existing entity id), visible_action (exact existing verb.action), why_motion_explains, text_role, continuity. Bind actual Motion entity to that focal entity and action to verb.id. Existing motion_intervals, holds and attention remain the only clocks. Do not create a parallel timing table. A window with no actual Motion must explicitly use hold_from = immediately preceding moving window key and why_hold. No opening/all-static or chained hold exemption.

Example (artwork must be episode-specific):
```tsx
import {Motion} from './Visual';
// Stable labels/quantitative marks are siblings outside this group.
<Motion start={0} frames={24} kind="translate" from={0} to={320}
        entity="receipt" action="transfer">
  <g><path d="M20 20 L100 20 L100 100 L20 100 Z" fill="#F2EEE6"/>
     <path d="M30 40 L85 40 M30 55 L75 55" stroke="#171A1D"/></g>
</Motion>
```

## Review without multiplying renders
Review the WHOLE scene source and treatment coherently, not chapter video tests. The existing source-bound independent risky_visual_review receipt additionally needs:
`visual_direction_review = {policy:"ledger.story-motion.v1", scope:"all-scene-source-and-treatment", not_slide_deck:true, window_ids:[actual plan keys in order], notes:"specific observed reasoning"}`.
Never manufacture a reviewer identity, PASS or observation. This declaration supplements actual source inspection; code cannot authenticate an artistic judgment.

Only ONE frame-zero opening sample <=60s. Compare its actual moving video to STYLE_REFERENCE (not contact sheets alone). Record genuine owner feedback in the EXISTING source/render-bound opening_sample_acceptance receipt, additionally:
`visual_direction_review = {reference_sha256:"1315e1af52bb116e28db18b5412c7ce30a78eb43e7d8c1d70a224eb4afa1f747", verdict:"ACCEPT", sample_scope_only:true, notes:"actual owner feedback and inspected visual scope"}`.
Reuse the same real decision, not an extra ritual approval. Then one gated native 1920x1080 candidate, real whole-file independent/owner review, exact same accepted bytes delivered. Do not render a complete 540p first or re-encode for packaging. A specific defect may require a declared revision, not endless sampling.

## Honest boundary and portability
Read STYLE_BRIEF.md for attributed motion craft and its original-video hash. The original and derived frames are intentionally absent from both packages; never claim playback. Old accepted projects are not silently restamped. Source scans do not prove artistic quality; actual episode/source/opening/whole-candidate review remains required.

## Reference identity and historical receipts
The active story-motion default and the commercial route both use the current reference selected by this kit. Story-motion-only opening checks are not a retired-reference compatibility branch. Historical receipts remain byte-for-byte unchanged and are not automatically rebound; continue their projects with the original pinned kit. An explicit upgrade must satisfy the existing current-reference review route, never rewrite an old receipt or treat a prior acceptance as a new grant.
