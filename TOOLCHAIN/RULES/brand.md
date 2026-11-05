> **LEGACY — retained in-kit role guidance, not the active Phase 1 front path.** Current creative and editorial direction: `docs/CHANNEL.md`.

> Visual refinement authorized by the owner in V27: `COMMERCIAL_MOTION.md` and `commercial-motion.json` add warm-ivory explanatory chapters, functional teal/amber and selective 2.5D. This supersedes older visual-only restrictions that would forbid this selected reference; audience, voice, evidence and cost settings are unchanged.

## Binding brand and reference precedence
Read `BRAND_STYLE.md`, `BRAND_DIRECTION.json` and `CHANNEL_CONCEPT_EN.txt` together with VISUAL_DIRECTION.md and SILENT_COMPREHENSION.md before any visual planning. The mandatory base is **modern, premium, minimalist dark-and-gold**: dark graphite, muted gold #D6B56C and warm-white neutrals. The owner-selected V27 profile additionally permits warm-ivory explanatory chapters and restrained functional teal/amber, as defined in commercial-motion.json; no arbitrary category rainbow. Minimal means deliberate focus, not empty slides or timid craft. Ambitious motion and silent visual explanation must both fit this brand. Hard evidence, safety, timing and authorization gates remain higher priority.
Inspect the actual BRAND/Logo.jpg and BRAND/Banner.jpg as identity/material references, not literal shot templates. STYLE_REFERENCE is **motion-craft-only-not-palette-or-permission**. The externally retained source is Twilio: CEP; adopt its clarity, illustrated action and purposeful dimensionality, not its brand palette, character designs, UI, logos or soundtrack. Earlier local studies remain historical only in the previous kit archive. Selecting a reference does not repeal faceless/sensitive-history rules or grant new episode/renderer/provider authority. If a desired technique is unsupported, report the specific gap; never quietly substitute slides or bypass a gate.
No extra sample, approval round or new render is introduced: use the existing frame-zero sample <=60s and one native1920×1080 candidate. During the existing whole-source and actual-media reviews, inspect brand consistency AND meaningful motion AND muted comprehension; source/build checks cannot establish artistic quality.


# BRAND_STYLE — Modern, Premium, Minimalist Dark & Gold

**v13.6 visual routing:** `MOTION_SYSTEM.md` and explanatory-motion supersede conflicting legacy 3D-first/drift guidance. Hard data, safety, sync and executable gates remain.

## Authority and scope

This is the current Time And Ledger brand profile: `ledger-time-minimal-dark-gold-v1`, introduced in toolchain v13.5. It supersedes older orange accents and trailer-heavy finishing defaults in visual examples. `CHANNEL_IDENTITY.md`, data/sync contracts and hard gate rules still win. Under those constraints this file governs look; skills/examples must adapt to it. Keep `pipeline_version: Pipeline v4.2` for schema compatibility; `brand_profile` records the new look separately.

The channel is still a faceless programmatic motion-graphics documentary. This is not a change to research, script, TTS voice or the episode's financial claims. Preserve existing locked narration and hashes unless a genuine editorial correction requires the normal restamp workflow.

## Palette and meaning

- Canvas `#080A0C`; graphite surfaces `#171A1D`, raised neutrals `#24282C`.
- Warm-white text `#F2EEE6`; secondary text `#B7B3AA`; minor text `#96938B`.
- The one fixed accent is muted gold `#D6B56C`, set in `src/data/meta.json.accent` and matched by `src/data/brand.json`. No per-episode hue rotation.
- Gold follows the currently explained object, payer, fund, route, decision or datum. It is a focus cue, not proof that something is valuable, profitable or a literal gold payment. Money flows may use a narrow gold stroke; label their actual currency, category and direction.
- Inactive comparisons stay graphite/silver with clear labels. Do not use color alone for categories; distinguish by names, position, material, outline/shape and units. Do not add red/green/blue status colors.
- Use warm-white for most typography. A headline, paragraph, all chart bars and all props must not all become gold at once. Avoid shiny gold everywhere, orange casts, neon streaks or luxury-ad clichés.

## Modern means contemporary clarity, not a preset effect
Use contemporary sans-serif typography, clear hierarchy, intentional negative space, precise diagrams and purposeful transformations. Restrained depth/material separation is available when it improves understanding; neither 3D nor isometric props are mandatory. Modern does not mean futuristic HUDs, neon, glassmorphism, constant camera drift or fashionable effects. Historical subjects can use modern explanation without fabricating modern artifacts in the historical scene.

`BRAND/STYLEBOARD.png` is the current still-direction reference, read alongside the canonical palette in BRAND_DIRECTION.json. Its three moments illustrate contrast, mechanism and quantity, not fixed layouts or a document/coin/isometric asset checklist. The 80/20 quantities are illustrative, not episode facts. The owner's approval of still examples is not approval of unseen motion, viewer comprehension or production. The unchanged moving study remains motion-craft-only; neither reference replaces the other or this contract.

## Composition: minimal, never empty

One dominant visual proposition per shot. Leave breathing room; keep supporting proof/source labels legible at phone playback. Prefer one short headline or no headline, sparse pinned labels, and progressive BUILD reveals. A complex mechanism can still have several objects: remove decoration, not the mechanism or evidence.

Use domain props (ledgers, documents, coins, funds, maps, roads, timelines, institutions), not generic blocks or decorative globes in every episode. The existing three coordinated layers can be world + meaningful camera motion + proof/typography; they do not require particle clutter. No fixed text-left/object-right template, slide deck, empty black frame, tiny source labels or repeating layouts.

## Motion and materials

Use image-first 2D / restrained 2.5D by default under `MOTION_SYSTEM.md`; keep procedural 3D only where it explains spatial structure. Matte graphite, restrained brushed metal, controlled glass and a softly lit gold focus. Neutral rim separation matters more than bloom. Default floor is matte (`GlossFloor` remains API-compatible; reflections are opt-in). Default grade is clean `commercial`; `trailer`/`archive` vocabulary remains available for intentional exceptions, not a mandatory look.

Prefer calm push/pull, meaningful tracking, small orbit and frontal data comparisons. Use gentle blur-dissolve, dip-to-black, controlled light-sweep, push or match-cut; observe existing transition coverage/share gates. Do not evade gate vocabulary. Whips, glitch, flash, title impacts, letterbox and strong grain are exceptions requiring a story reason, not a default per-window pattern. Keep cut/transition variety by purpose, not by adding spectacle. Light-sweep must stay narrow and soft, not wash the full frame white.

All motion must be frame-driven and deterministic. Keep quantitative geometry, scales, exact payoff values, source labels, span anchors and measured timing intact. Camera effects must not distort a comparison. Bloom and grain are restrained; no chromatic fringe by default. Never obscure text/data with haze or depth-of-field.

## Supplied branding assets

`BRAND/Logo.jpg` and `BRAND/Banner.jpg` are user-supplied visual identity references. Preserve originals; do not infer licensing or provenance. They guide dark graphite, muted gold, light paths and money-through-time continuity. They are NOT factual maps, not evidence and not permission to add generated/photo scenery to episode shots. Do not animate a still banner as a substitute for a mechanism.

The supplied logo may be used for channel identity/end card when appropriate. Do not create a prolonged branded intro before the hook. The banner is a reference/original asset, not certified as YouTube upload-ready; platform dimensions/cropping/safe area require a separate check. Do not copy its visible globe lines/particles into generic scene backgrounds: the no-grid/no-dot-backdrop ban remains.

## Mandatory AI2 process and AI1 QA

1. Read this profile with VISUAL_SIGNATURE and the visual skills before storyboarding/rendering.
2. Use the updated skeleton theme/material/lens defaults; set `brand_profile` and gold accent in episode metadata. Run `python check_brand.py 04_REMOTION_EPISODE --out GATE_BRAND.json` alongside the existing gates. This checks configuration only, not rendered quality.
3. Use ONLY the existing frame-zero opening sample, at most60 seconds, for first-adoption/material-restyle review. Do not add a separate representative excerpt or require unrelated mechanisms/comparisons in that opening. Check what this actual opening explains; source-review the rest coherently, then review the one complete native1080 candidate. No chapter samples or full540 preview. If audio is unavailable, do not approve sync.
4. Use the genuine existing opening-sample owner decision; do not create a second style-approval ceremony. Design the whole source before audio as required by VISUAL_DIRECTION.md. Record actual approval/version in DECISIONS; never fabricate it. Existing current episodes require explicit style migration, not automatic overwrite of their source.
5. AI1 reviews the sample/render by eye: gold focus only, readable neutral comparisons, sparse but explanatory composition, visible sources, restrained lens/motion and no stock/photo slideshow. Text/gate success cannot prove these. Missing preview means visual verdict UNVERIFIED, not PASS.
6. Final QA still requires actual media, audio, measured timing and the existing safety/data/cinema checks. Style does not reopen the topic or alter supported claims.

## SVG-primary / stable typography — v13.18
Prefer custom named-part SVG props and purposeful draw-on/assembly/flow rather than icon+title slides. Lucide is a local ready-made fallback only. Read svg-primary-contract.md/svg-layout-clearance.md via MOTION_SYSTEM. Keep readable text in stable screen-space overlay, fonts ready; world motion/effects must avoid its protected regions. Native target previews/decoded consecutive frames are required for suspected collisions/jitter. No palette/new status-color change or new engine.

{{shared:shot-typography-routing}}
