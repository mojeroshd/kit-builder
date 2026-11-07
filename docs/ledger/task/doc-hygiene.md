# Repository hygiene — task ledger

Goal: prevent historical instructions being mistaken for active rules without deleting files or changing protected bytes. Base `83f5f2e776b45cfa56c80a574e04c42733917aed`; checkout realpath `/data/handoff-words-work/kit-sandbox/kit-builder`; `task/doc-hygiene` pushed before work.

Step: owner-requested roadmap meta step, repository hygiene. Reuse: `docs/CLEANUP.md`, `docs/ledger/task/docs-single-source.md`, `docs/ledger/task/single-rule-source.md`, `docs/ledger/task/docs-whole-repo.md`, `TOOLCHAIN/tests/test_rules_docs.py`, L37/L184/L186/L187 and `docs/FRICTION_LOG.md` row 95; Studio `docs/CATALOG.md` read. Searched repository trees and release descriptions for cleanup and documentation classification: Kit Builder 5 releases and Studio 15, no matching release title/body; retained the existing cleanup evidence and classifier. No reusable visual/tool was added or changed; Studio catalog does not need an update.

## Discovery and unresolved authorization

The existing documentation test reads `PROJECT.md` directly at `TOOLCHAIN/tests/test_rules_docs.py:245`, and its general review reads all non-fixture Markdown. The task both requires updating `PROJECT.md` and says no file used as a test input may be edited. Clarification requested: whether ordinary documents under test may be edited and the protection applies to test fixtures/inputs rather than documents checked by the test. The classifier source is also listed in the acceptance identity-hash registry; the digest is over selected test names, not its bytes. No roadmap, classifier, protected input, package member or pin was changed while awaiting that clarification.

Red reproduction without modifying the checkout: the current `inspect_markdown` did not discover an unclassified `unclassified-guidance.txt`; `RED: FAIL — unclassified guidance .txt is invisible to inspect_markdown`. No green result is claimed. `CHANNEL_CONCEPT_EN.txt` contains guidance without an opening notice but is in the source inventory, package membership, runtime pins and role byte locks; the copy under `TOOLCHAIN/RULES/` is also in the source inventory, package membership and runtime pins. Both were kept byte-identical. `docs/TEST_RUN.txt` is historical test output referenced by `docs/LEGACY_STUDIO_TESTS.md` and `docs/STUDIO_TEST_DEPENDENCIES.md`, not a candidate.

A path, basename and SHA-256 search across tracked files found no literal reference to `docs/audit/cleanup-regressions.txt` (736 bytes; last commit `3e70d5c241b213a6dc3325ebc50e54af03fb62d0`); however it is evidence for the six cleanup regressions reported in `docs/CLEANUP.md`. No removal or test without it has established that it is unreferenced in use, so it is not presented as a proven deletion candidate. No deletion candidates are proven; no files were deleted or archived.

Same-main legacy baseline: 1276 tests, 2 failures, 89 errors, no skips, 45 suites, 25 passed. On partial inventory-only commit `38c1a9644b5b12911c46e2dda29b85d3fa6683fc`, documentation: 6 PASS; EP2 rebuild PASS, SHA-256 `05b3d4266481a1e1ee9cdd79476f34033e067dd630caf672c441ea238d4e40a4`, 19,633,404 bytes, historical comparison PASS (34 identical entries), with one existing gap; acceptance 646 tests, 0 failures/errors/skips, 25 suites passed. Same-main legacy comparison: 1276 tests and 91 failure IDs on both sides, zero new or removed (2 failures, 89 errors on each). These results are only for the partial inventory, not the requested classifier/roadmap changes. Existing L184/L187 already cover structural classification and full checkout discovery; no duplicate lesson.

## Starting tracked inventory

Covers tracked `.md`, `.txt`, `.text`, `.markdown` and the journal `.jsonl`; binary fixtures, licenses, requirements and test outputs are data, not guidance. This is a starting snapshot, not a claim that textual search proves absence of dynamic consumers. Current test classification is shown, including entry/rules/generated/contract/fixture roles. `kept, protected` means the listed evidence was identified; test-subject protection remains subject to the clarification above. The source inventory and package membership are historical manifests and are reported conservatively even when a listed file may not be in every current profile. No archive move or deletion has been attempted.

Counts: active=7, contract=3, entry=2, fixture=4, generated=1, historical test output (not guidance)=1, history=267, history (location notice)=1, journal=1, non-guidance data=16, pointer=8, rules=1, unclassified guidance=1; kept protected by at least one listed reason=306; total=313.

| Path | Existing category | Bytes | Kept, protected: reason |
| --- | --- | ---: | --- |
| `AGENTS.md` | entry | 370 | documentation test reads this file |
| `APPROVALS.md` | history | 2672 | documentation test reads this file |
| `CHANNEL_CONCEPT_EN.txt` | unclassified guidance | 2761 | source inventory, package membership: runtime, runtime pin, role byte lock |
| `CURRENT_STATE.md` | history | 5161 | runtime pin, role byte lock, documentation test reads this file |
| `HANDOFF_SPEC.md` | active | 26708 | documentation test reads this file |
| `KB_PLAYBOOK.md` | pointer | 253 | documentation test reads this file |
| `LESSONS.md` | generated | 32525 | documentation test reads this file |
| `PROJECT.md` | active | 5572 | documentation test reads this file |
| `README.md` | active | 14049 | runtime pin, role byte lock, documentation test reads this file |
| `START.md` | pointer | 28 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `START_HERE.md` | pointer | 28 | documentation test reads this file |
| `START_HERE_FA.md` | pointer | 58 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `STATUS.md` | pointer | 196 | documentation test reads this file |
| `TOOLCHAIN/PROJECT_MEMORY/CURRENT_STATE.md` | history | 3138 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/README.md` | history | 992 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/README.md` | history | 523 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/adaptive-duration.md` | history | 8107 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/agent-practice-license.txt` | non-guidance data | 2050 | source inventory, package membership: runtime, runtime pin |
| `TOOLCHAIN/RULES/ai1-autonomy.md` | history | 18206 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/alignment-pilot.md` | history | 15856 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/animation.md` | history | 10370 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/audience-selection.md` | history | 18019 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/audio-sync.md` | history | 6673 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/audio-workflow.md` | history | 54208 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/bounded-execution.md` | history | 765 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/brand.md` | history | 10502 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/channel-concept-en.txt` | history (location notice) | 2761 | source inventory, package membership: runtime, runtime pin |
| `TOOLCHAIN/RULES/channel-execution.md` | history | 32445 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/client-profiles.md` | history | 9484 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/commercial-motion.md` | history | 6534 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/current-consent.md` | history | 6061 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/delivery.md` | history | 25576 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/execution-hygiene.md` | history | 6104 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/execution-readiness.md` | history | 2324 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/experience-journal.jsonl` | journal | 216700 | source inventory, package membership: runtime, runtime pin |
| `TOOLCHAIN/RULES/identity.md` | history | 14867 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/limited-timing-source-transition.md` | history | 2545 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/maintenance-closeout.md` | history | 8916 | source inventory, package membership: maintenance, documentation test reads this file |
| `TOOLCHAIN/RULES/maintenance-memory.md` | history | 5208 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/maintenance-release.md` | history | 6417 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/manual-chat.md` | history | 11459 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/motion-routing.md` | history | 10152 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/offline-authoring.md` | history | 10663 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/owner-audio.md` | history | 12633 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/owner-operation/START_FA.md` | history | 534 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/owner-operation/TECHNICAL_CONTRACT.md` | history | 534 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/policies.md` | history | 33120 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/production-profiles.md` | history | 9562 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/production-readiness.md` | history | 24650 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/production.md` | history | 18784 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/production/AI2_VISUAL_EVIDENCE.template.md` | history | 954 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/production/CHANNEL_PROFILE.md` | history | 3345 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/production/EPISODE_SKELETON/README.md` | history | 7502 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/production/EPISODE_SKELETON/STYLE_KIT.md` | history | 6595 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/production/EPISODE_SKELETON/public/fonts/README.md` | history | 211 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/production/EPISODE_SKELETON/public/sfx/README.md` | history | 562 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/production/EPISODE_SKELETON/src/data/timing.json.README.md` | history | 769 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/production/GITHUB_ACTIONS_PERSIAN.md` | history | 8286 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/production/START_PROMPT.md` | history | 5331 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/production/VISUAL_SIGNATURE.md` | history | 7900 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/production/semantic/README.md` | history | 2515 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/production/skills/SKILL.md` | history | 955 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/production/skills/emil-motion/animate.SKILL.md` | history | 11677 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/production/skills/emil-motion/animation-vocabulary.SKILL.md` | history | 13425 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/production/skills/emil-motion/emil-design-eng.SKILL.md` | history | 27495 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/production/skills/emil-motion/review-animations.SKILL.md` | history | 8368 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/production/skills/premium-dark-3d/SKILL.md` | history | 4464 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/SKILL.md` | history | 4850 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-captions/REFERENCE.md` | history | 1152 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-captions/display-captions.md` | history | 5886 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-captions/import-srt-captions.md` | history | 2231 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-captions/transcribe-captions.md` | history | 5533 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-create/REFERENCE.md` | history | 3286 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-create/tailwind.md` | history | 386 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-create/video-layout.md` | history | 498 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-docs/REFERENCE.md` | history | 1355 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-interactivity/REFERENCE.md` | history | 18774 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-interactivity/inline-effects.md` | history | 993 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-maps/REFERENCE.md` | history | 1030 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-maps/techniques/cesium/TECHNIQUE.md` | history | 3909 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-maps/techniques/cesium/references/3d-data-sources.md` | history | 1451 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-maps/techniques/cesium/references/3d-flyover-architecture.md` | history | 7887 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-maps/techniques/cesium/references/3d-troubleshooting.md` | history | 6739 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-maps/techniques/mapbox/TECHNIQUE.md` | history | 13128 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-maps/techniques/mapbox/references/render-stability.md` | history | 3639 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-maps/techniques/maplibre/TECHNIQUE.md` | history | 13843 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-maps/techniques/maplibre/references/render-stability.md` | history | 3639 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-maps/techniques/maptiler/TECHNIQUE.md` | history | 4518 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-maps/techniques/maptiler/references/map-data-sources.md` | history | 4798 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-maps/techniques/maptiler/references/map-explainer-architecture.md` | history | 6879 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-maps/techniques/maptiler/references/map-geo-prep.md` | history | 4098 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-maps/techniques/maptiler/references/render-stability.md` | history | 3639 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-maps/techniques/static-map/TECHNIQUE.md` | history | 1151 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-markup/3d.md` | history | 2292 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-markup/REFERENCE.md` | history | 18066 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-markup/audio-visualization.md` | history | 4892 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-markup/audio.md` | history | 4410 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-markup/calculate-metadata.md` | history | 3498 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-markup/compositions.md` | history | 4968 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-markup/connected-compositions.md` | history | 5076 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-markup/cropping.md` | history | 1312 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-markup/effects.md` | history | 10701 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-markup/embedding-videos.md` | history | 3725 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-markup/ffmpeg.md` | history | 1112 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-markup/gifs.md` | history | 3783 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-markup/google-fonts.md` | history | 1714 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-markup/html-in-canvas.md` | history | 2976 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-markup/images.md` | history | 1568 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-markup/light-leaks.md` | history | 3148 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-markup/local-fonts.md` | history | 1533 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-markup/lottie.md` | history | 1806 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-markup/measuring-dom-nodes.md` | history | 995 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-markup/measuring-text.md` | history | 2801 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-markup/motion-blur.md` | history | 2039 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-markup/multi-scene-video.md` | history | 3213 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-markup/parameters.md` | history | 2403 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-markup/sequencing.md` | history | 2808 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-markup/sfx.md` | history | 1823 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-markup/silence-detection.md` | history | 2593 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-markup/text-highlights.md` | history | 1851 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-markup/timing-props.md` | history | 3632 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-markup/timing.md` | history | 3315 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-markup/transitions.md` | history | 7600 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-markup/video-editing.md` | history | 6692 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-markup/voiceover.md` | history | 3642 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-multimedia/REFERENCE.md` | history | 705 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-multimedia/get-audio-duration.md` | history | 1507 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-multimedia/get-video-dimensions.md` | history | 1797 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-multimedia/get-video-duration.md` | history | 1469 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-render/REFERENCE.md` | history | 711 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-render/transparent-videos.md` | history | 2267 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-saas/REFERENCE.md` | history | 1053 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-saas/framework.md` | history | 908 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-saas/player.md` | history | 942 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-saas/rendering.md` | history | 3343 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-studio/REFERENCE.md` | history | 1924 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-upgrade/REFERENCE.md` | history | 1930 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/production/tools/vendor/typescript/README.md` | history | 315 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/research/AI1_VISUAL_REVIEW.template.md` | history | 1889 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/research/AUTOMATIC_SPOKEN_QA.md` | history | 8682 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/research/CHANNEL_PROFILE.md` | history | 3325 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/research/Deep_Research.md` | history | 29495 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/research/EPISODE_PACK_CONTRACT.md` | history | 17426 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/research/PROJECT_MEMORY/ARTIFACT_INDEX.md` | history | 781 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/research/PROJECT_MEMORY/UPDATE_PROTOCOL.md` | history | 653 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/research/QUERY_ARCHITECT_PROMPT.md` | history | 2896 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/research/START_PROMPT.md` | history | 5331 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/research/TOOLS/Universal_System-v1.3.2/Outlier-to-Audit-Handoff-v1.1.2.md` | history | 4994 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/research/TOOLS/Universal_System-v1.3.2/README_WORKFLOW.md` | history | 8932 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/research/TOOLS/Universal_System-v1.3.2/YouTube-Claim-Library-Controller-v1.1.md` | history | 2027 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/research/TOOLS/Universal_System-v1.3.2/YouTube-Delta-Episode-Research-Runner-v1.2.2.md` | history | 12082 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/research/TOOLS/Universal_System-v1.3.2/YouTube-Gap-Deep-Research-v1.1.3.md` | history | 32376 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/research/TOOLS/Universal_System-v1.3.2/YouTube-Pilot-Fast-Track-v1.0.2.md` | history | 10801 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/research/TOOLS/Universal_System-v1.3.2/YouTube-Post-Publish-Evaluator-v1.0.md` | history | 7091 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/research/TOOLS/Universal_System-v1.3.2/YouTube-Research-to-Series-Architect-v1.2.2.md` | history | 19124 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/research/TOOLS/youtube-content-audit-collector-v1.3.1/CAPABILITY_MATRIX.md` | history | 8559 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/research/TOOLS/youtube-content-audit-collector-v1.3.1/README.md` | history | 15379 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/research/TOOLS/youtube-content-audit-collector-v1.3.1/THIRD_PARTY_NOTICES.md` | history | 937 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/research/TOOLS/youtube-outlier-research-v1.10.1/MIGRATIONS.md` | history | 4034 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/research/TOOLS/youtube-outlier-research-v1.10.1/README.md` | history | 32131 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/research/VISUAL_SIGNATURE.md` | history | 8595 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/research/skills/premium-dark-3d/SKILL.md` | history | 4498 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/shared/BRAND/README.md` | history | 1047 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/shared/CONTINUE_HERE.template.md` | history | 366 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/shared/EVIDENCE_TOOLS.md` | history | 9584 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/shared/OWNER_ASSIST.template.md` | history | 366 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/shared/PIPELINE_GRAPHICS_RULES.md` | history | 5338 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/shared/RED_LINES_CHECKLIST.md` | history | 6900 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/shared/YOUTUBE_ACCESS_POLICY.md` | history | 3248 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/shared/evidence/semantic-studies/README.md` | history | 2593 | source inventory, package membership: history, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/shared/skills/CHANNEL_CONSTRAINTS.md` | history | 2630 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/shared/skills/cinematic-motion/SKILL.md` | history | 11270 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion-examples/filetype-sort/README.md` | history | 2167 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion-examples/shape-sort/README.md` | history | 2083 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion-examples/svg-reflow/README.md` | history | 1867 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion-kit/README.md` | history | 3570 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/SKILL.md` | history | 7208 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/audit-binding-contract.md` | history | 4884 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/camera-purpose.md` | history | 1610 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/capture-path-provenance.md` | history | 4006 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/connected-scenes.md` | history | 1488 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/constrained-revisions.md` | history | 1424 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/data-geometry-contract.md` | history | 2510 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/decision-log.md` | history | 5589 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/diagnostics.md` | history | 3587 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/diagram-pattern-adoption.md` | history | 2260 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/editable-presentation.md` | history | 1408 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/entry-connection-readable-tail.md` | history | 5622 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/examples.md` | history | 1316 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/icon-roles.md` | history | 2211 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/image-evidence-workbench.md` | history | 2466 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/map-integrity.md` | history | 2115 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/misreading-tests.md` | history | 4425 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/module-routing.md` | history | 5009 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/native-api-adoption-v1318.md` | history | 4466 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/native-compatibility.md` | history | 1989 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/native-remotion-craft.md` | history | 1701 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/native-svg-effects.md` | history | 2879 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/patterns.md` | history | 5362 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/pre-render-review.prompt.md` | history | 2844 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/qa.md` | history | 8521 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/readiness-and-zoom.md` | history | 2010 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/renderer-fixture-spec.md` | history | 4247 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/research-adoption-v1310.md` | history | 1809 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/research-adoption-v1316.md` | history | 4469 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/research-adoption-v1319.md` | history | 6528 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/research-adoption-v139.md` | history | 1669 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/research-adoption.md` | history | 1802 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/reusable-explanation-workflow.md` | history | 7646 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/runtime-resolution-contract.md` | history | 3118 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/runtime.md` | history | 3598 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/scene-contract.template.md` | history | 983 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/scene-grammar.md` | history | 1664 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/semantic-asset-provider.md` | history | 2488 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/semantic-pattern-contract.md` | history | 8189 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/source-input-boundary.md` | history | 3606 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/svg-assets.md` | history | 2450 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/tool-adoption-contract.md` | history | 3705 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/visual-verbs.md` | history | 1395 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/shared/skills/svg-flow-kit/README.md` | history | 2785 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/reference/shared/skills/typography-kit/README.md` | history | 1702 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/render-output.md` | history | 2954 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/research-story.md` | history | 27773 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/review/final-qa.md` | history | 15266 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/review/visual-review.md` | history | 11691 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/routine-consent.md` | history | 2780 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/scene-templates.md` | history | 6690 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/scoped-review.md` | history | 10765 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/shared-routing.md` | history | 3175 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/short-runtime-compatibility.md` | history | 4671 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/shots.md` | history | 3746 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/silent-comprehension.md` | history | 9484 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/single-chat-operator.md` | history | 758 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/story_craft.md` | history | 5346 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/style-brief.md` | history | 5219 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/svg-layout.md` | history | 10689 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/synthetic-local-test.md` | history | 3185 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/thumbnail-policy.md` | history | 5387 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/typography.md` | history | 5033 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/visual-direction.md` | history | 11012 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/workflow.md` | history | 4483 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/RULES/working-recipe.md` | history | 5128 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/START.md` | history | 505 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/SYSTEM/assets/research/TOOLS/youtube-outlier-research-v1.10.1/requirements.txt` | non-guidance data | 164 | source inventory, package membership: runtime, runtime pin |
| `TOOLCHAIN/SYSTEM/assets/shared/STYLE_REFERENCE/CRAFT_GUIDE.md` | history | 164 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/SYSTEM/assets/shared/STYLE_REFERENCE/README.md` | history | 164 | source inventory, package membership: runtime, runtime pin, documentation test reads this file |
| `TOOLCHAIN/SYSTEM/assets/shared/skills/explanatory-motion-examples/filetype-sort/LICENSE-LUCIDE.txt` | non-guidance data | 880 | source inventory, package membership: runtime, runtime pin |
| `TOOLCHAIN/SYSTEM/assets/shared/skills/typography-kit/public/fonts/manrope-OFL.txt` | non-guidance data | 4387 | source inventory, package membership: maintenance |
| `TOOLCHAIN/SYSTEM/assets/shared/skills/typography-kit/public/fonts/spacegrotesk-OFL.txt` | non-guidance data | 4495 | source inventory, package membership: maintenance |
| `TOOLCHAIN/SYSTEM/contracts/VERSIONS.md` | active | 594 | documentation test reads this file |
| `TOOLCHAIN/SYSTEM/contracts/handoff-v1/README.md` | contract | 9099 | documentation test reads this file |
| `TOOLCHAIN/SYSTEM/contracts/handoff-v2/README.md` | contract | 6514 | documentation test reads this file |
| `TOOLCHAIN/SYSTEM/contracts/handoff-v3/README.md` | contract | 2828 | documentation test reads this file |
| `TOOLCHAIN/requirements-publication.txt` | non-guidance data | 15 | source inventory, package membership: runtime, runtime pin |
| `TOOLCHAIN/tests/GUIDE.md` | history | 1627 | source inventory, package membership: maintenance, documentation test reads this file |
| `TOOLCHAIN/tests/SUITE_OWNERSHIP.md` | history | 3457 | source inventory, package membership: maintenance, documentation test reads this file |
| `TOOLCHAIN/tests/probe/README.md` | history | 1128 | source inventory, package membership: maintenance, documentation test reads this file |
| `TOOLCHAIN/tests/probe/READ_ME_FA.md` | history | 2165 | source inventory, package membership: maintenance, documentation test reads this file |
| `docs/ADVISOR_HANDOFF.md` | active | 4291 | documentation test reads this file |
| `docs/ADVISOR_QUEUE.md` | history | 4323 | documentation test reads this file |
| `docs/ADVISOR_SKILL.md` | pointer | 172 | documentation test reads this file |
| `docs/ADVISOR_START.md` | entry | 266 | documentation test reads this file |
| `docs/BASELINES.md` | active | 7136 | documentation test reads this file |
| `docs/CHANNEL.md` | active | 5252 | documentation test reads this file |
| `docs/CLEANUP.md` | history | 50486 | documentation test reads this file |
| `docs/FRICTION_LOG.md` | history | 60327 | documentation test reads this file |
| `docs/GROQ_WHISPER_LIVE_CHECK.md` | history | 5118 | documentation test reads this file |
| `docs/LEGACY_STUDIO_TESTS.md` | history | 3798 | documentation test reads this file |
| `docs/PHASE1_ISOLATION_REPORT.md` | history | 9194 | documentation test reads this file |
| `docs/RULES.md` | rules | 30640 | documentation test reads this file |
| `docs/STUDIO_TEST_DEPENDENCIES.md` | history | 239581 | documentation test reads this file |
| `docs/TEST_RUN.txt` | historical test output (not guidance) | 274463 | not established |
| `docs/TOOLCHAIN_HISTORY.md` | history | 444 | documentation test reads this file |
| `docs/agent-skills/kit-builder-agent-SKILL.md` | pointer | 301 | documentation test reads this file |
| `docs/agent-skills/studio-agent-SKILL.md` | pointer | 415 | documentation test reads this file |
| `docs/audit/cleanup-regressions.txt` | non-guidance data | 736 | not established |
| `docs/evidence/handoff-v3-consent-red/output.txt` | non-guidance data | 922 | not established |
| `docs/evidence/handoff-v3-consent-scope-red/output.txt` | non-guidance data | 1309 | not established |
| `docs/evidence/handoff-v3-coverage-red/output.txt` | non-guidance data | 975 | not established |
| `docs/evidence/handoff-v3-minimal-red/output.txt` | non-guidance data | 1437 | not established |
| `docs/evidence/handoff-v3-red/output.txt` | non-guidance data | 1036 | not established |
| `docs/ledger/handoff-v3-contract.md` | history | 17920 | documentation test reads this file |
| `docs/ledger/rehearsal-01-handoff-v3.md` | history | 7771 | documentation test reads this file |
| `docs/ledger/rehearsal-teapot-dome-resume.md` | history | 7015 | documentation test reads this file |
| `docs/ledger/task/advisor-lessons-1.md` | history | 1686 | documentation test reads this file |
| `docs/ledger/task/advisor-photo-lock.md` | history | 3223 | documentation test reads this file |
| `docs/ledger/task/agent-lesson-capture.md` | history | 10541 | documentation test reads this file |
| `docs/ledger/task/docs-entry-path.md` | history | 3918 | documentation test reads this file |
| `docs/ledger/task/docs-single-source.md` | history | 11831 | documentation test reads this file |
| `docs/ledger/task/docs-whole-repo.md` | history | 4363 | documentation test reads this file |
| `docs/ledger/task/handoff-words-evidence.md` | history | 13614 | documentation test reads this file |
| `docs/ledger/task/lessons-content-approvals.md` | history | 1783 | documentation test reads this file |
| `docs/ledger/task/owner-stops.md` | history | 5535 | documentation test reads this file |
| `docs/ledger/task/rehearsal-02.md` | history | 43193 | documentation test reads this file |
| `docs/ledger/task/roadmap.md` | history | 3044 | documentation test reads this file |
| `docs/ledger/task/rules-doc-legibility.md` | history | 2914 | documentation test reads this file |
| `docs/ledger/task/rules-doc-shot-bounds.md` | history | 2825 | documentation test reads this file |
| `docs/ledger/task/rules-highlight-c37.md` | history | 3028 | documentation test reads this file |
| `docs/ledger/task/rules-lean-handoff.md` | history | 5642 | documentation test reads this file |
| `docs/ledger/task/rules-reuse-first.md` | history | 3311 | documentation test reads this file |
| `docs/ledger/task/rules-standing-duties.md` | history | 2737 | documentation test reads this file |
| `docs/ledger/task/rules-studio-doc.md` | history | 2099 | documentation test reads this file |
| `docs/ledger/task/sandbox-bootstrap.md` | history | 9295 | documentation test reads this file |
| `docs/ledger/task/scene-reuse-inventory.md` | history | 17439 | documentation test reads this file |
| `docs/ledger/task/single-rule-source.md` | history | 32960 | documentation test reads this file |
| `tests/fixtures/README.md` | fixture | 2431 | fixture |
| `tests/fixtures/ep2/AUDIO_HANDOFF/NARRATION_SCRIPT.txt` | non-guidance data | 6952 | fixture |
| `tests/fixtures/ep2/DRAFT_SCRIPT_v2.md` | fixture | 9451 | fixture |
| `tests/fixtures/ep2/FRONT/draft-EP2_R2a/script.md` | fixture | 7288 | fixture |
| `tests/fixtures/ep2/K25_OWNER_REQUEST.txt` | non-guidance data | 2764 | fixture |
| `tests/fixtures/ep2/PLATE_CATALOG.txt` | non-guidance data | 3498 | fixture |
| `tests/fixtures/kreuger/01_SCRIPT.md` | fixture | 11592 | fixture |
| `tests/fixtures/kreuger/AUDIO_HANDOFF/NARRATION_SCRIPT.txt` | non-guidance data | 8915 | fixture |

## Continuation: owner clarification and final classification

The owner clarified that test protection means fixtures, test data, pins, hash lists, package membership and EP2 fingerprint inputs, not ordinary documents inspected by the documentation test. `PROJECT.md` and the classifier code/test may be edited. Every protected file remains byte-identical. The previous inventory's broad `documentation test reads this file` label is historical and is not by itself a protection under this clarification.

RED: the existing classifier ignored `unclassified.txt` (`Ran 6 tests`, `FAILED (failures=1)`). GREEN: the extended documentation suite `Ran 6 tests`, `OK`, including `.txt`, case variants, `.markdown`, `.text`, `.rst`, `.adoc`, `.asciidoc`, `.org`, `.jsonl`, text-history opening notices, exact-path protected history notices and missing/invalid-notice rejection. The scanner uses explicit data classes for existing licenses, dependency lists and historical test output; fixtures and the independently checked journal are not rule documents. Unknown eligible paths fail classification. The existing location notice for old Toolchain material is reused and extended to cover the pinned root concept file, while `AGENTS.md` points readers to it. Protected files have not been relabelled in place; a reader who bypasses entry instructions and opens one directly may still miss the external notice.

`PROJECT.md` records the meta step as DONE; stage 2d remains the single next active step. `AGENTS.md`, `PROJECT.md`, `TOOLCHAIN/tests/test_rules_docs.py`, the external notice and this ledger are outside the source/package/byte pin lists; `front_acceptance.py` hashes test identities, not test file bytes, and those identities are unchanged. No deletion or archive move; no proven deletion candidate. `docs/audit/cleanup-regressions.txt` has no literal path/basename/hash match but is historical evidence, so not claimed as safely removable. The reusable .txt scanner blind spot and protected-file external notice are recorded here; the journal is protected and cannot be appended under this task's byte-identical instruction (L184/L186/L187 cover the broader test and notice patterns).

Final tracked categories: active=7, contract=3, data=13, entry=2, fixture=8, generated=1, history=270, journal=1, pointer=8, rules=1; total=314; kept protected=258 (overlaps categories). Six additional local generated/cache text documents are classified as generated; these are not tracked source. No unclassified eligible files.

### Kept, protected: final starting-source list

The following files are conservatively protected by the reason shown. Package/source lists are historical profiles; inclusion is not a claim of use by every current profile.

| Path | Reason |
| --- | --- |
| `CHANNEL_CONCEPT_EN.txt` | source inventory, package member: runtime, runtime pin, role-byte lock, module hash list |
| `CURRENT_STATE.md` | runtime pin, role-byte lock, module hash list |
| `LESSONS.md` | module hash list |
| `README.md` | runtime pin, role-byte lock, module hash list |
| `START.md` | source inventory, package member: runtime, runtime pin |
| `START_HERE_FA.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/PROJECT_MEMORY/CURRENT_STATE.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/README.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/README.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/adaptive-duration.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/agent-practice-license.txt` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/ai1-autonomy.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/alignment-pilot.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/animation.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/audience-selection.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/audio-sync.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/audio-workflow.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/bounded-execution.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/brand.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/channel-concept-en.txt` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/channel-execution.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/client-profiles.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/commercial-motion.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/current-consent.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/delivery.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/execution-hygiene.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/execution-readiness.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/experience-journal.jsonl` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/identity.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/limited-timing-source-transition.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/maintenance-closeout.md` | source inventory, package member: maintenance |
| `TOOLCHAIN/RULES/maintenance-memory.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/maintenance-release.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/manual-chat.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/motion-routing.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/offline-authoring.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/owner-audio.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/owner-operation/START_FA.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/owner-operation/TECHNICAL_CONTRACT.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/policies.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/production-profiles.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/production-readiness.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/production.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/production/AI2_VISUAL_EVIDENCE.template.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/production/CHANNEL_PROFILE.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/production/EPISODE_SKELETON/README.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/production/EPISODE_SKELETON/STYLE_KIT.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/production/EPISODE_SKELETON/public/fonts/README.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/production/EPISODE_SKELETON/public/sfx/README.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/production/EPISODE_SKELETON/src/data/timing.json.README.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/production/GITHUB_ACTIONS_PERSIAN.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/production/START_PROMPT.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/production/VISUAL_SIGNATURE.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/production/semantic/README.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/production/skills/SKILL.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/production/skills/emil-motion/animate.SKILL.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/production/skills/emil-motion/animation-vocabulary.SKILL.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/production/skills/emil-motion/emil-design-eng.SKILL.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/production/skills/emil-motion/review-animations.SKILL.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/production/skills/premium-dark-3d/SKILL.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/SKILL.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-captions/REFERENCE.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-captions/display-captions.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-captions/import-srt-captions.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-captions/transcribe-captions.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-create/REFERENCE.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-create/tailwind.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-create/video-layout.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-docs/REFERENCE.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-interactivity/REFERENCE.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-interactivity/inline-effects.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-maps/REFERENCE.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-maps/techniques/cesium/TECHNIQUE.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-maps/techniques/cesium/references/3d-data-sources.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-maps/techniques/cesium/references/3d-flyover-architecture.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-maps/techniques/cesium/references/3d-troubleshooting.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-maps/techniques/mapbox/TECHNIQUE.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-maps/techniques/mapbox/references/render-stability.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-maps/techniques/maplibre/TECHNIQUE.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-maps/techniques/maplibre/references/render-stability.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-maps/techniques/maptiler/TECHNIQUE.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-maps/techniques/maptiler/references/map-data-sources.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-maps/techniques/maptiler/references/map-explainer-architecture.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-maps/techniques/maptiler/references/map-geo-prep.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-maps/techniques/maptiler/references/render-stability.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-maps/techniques/static-map/TECHNIQUE.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-markup/3d.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-markup/REFERENCE.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-markup/audio-visualization.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-markup/audio.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-markup/calculate-metadata.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-markup/compositions.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-markup/connected-compositions.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-markup/cropping.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-markup/effects.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-markup/embedding-videos.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-markup/ffmpeg.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-markup/gifs.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-markup/google-fonts.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-markup/html-in-canvas.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-markup/images.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-markup/light-leaks.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-markup/local-fonts.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-markup/lottie.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-markup/measuring-dom-nodes.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-markup/measuring-text.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-markup/motion-blur.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-markup/multi-scene-video.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-markup/parameters.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-markup/sequencing.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-markup/sfx.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-markup/silence-detection.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-markup/text-highlights.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-markup/timing-props.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-markup/timing.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-markup/transitions.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-markup/video-editing.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-markup/voiceover.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-multimedia/REFERENCE.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-multimedia/get-audio-duration.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-multimedia/get-video-dimensions.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-multimedia/get-video-duration.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-render/REFERENCE.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-render/transparent-videos.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-saas/REFERENCE.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-saas/framework.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-saas/player.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-saas/rendering.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-studio/REFERENCE.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/production/skills/remotion-best-practices/remotion-upgrade/REFERENCE.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/production/tools/vendor/typescript/README.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/research/AI1_VISUAL_REVIEW.template.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/research/AUTOMATIC_SPOKEN_QA.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/research/CHANNEL_PROFILE.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/research/Deep_Research.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/research/EPISODE_PACK_CONTRACT.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/research/PROJECT_MEMORY/ARTIFACT_INDEX.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/research/PROJECT_MEMORY/UPDATE_PROTOCOL.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/research/QUERY_ARCHITECT_PROMPT.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/research/START_PROMPT.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/research/TOOLS/Universal_System-v1.3.2/Outlier-to-Audit-Handoff-v1.1.2.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/research/TOOLS/Universal_System-v1.3.2/README_WORKFLOW.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/research/TOOLS/Universal_System-v1.3.2/YouTube-Claim-Library-Controller-v1.1.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/research/TOOLS/Universal_System-v1.3.2/YouTube-Delta-Episode-Research-Runner-v1.2.2.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/research/TOOLS/Universal_System-v1.3.2/YouTube-Gap-Deep-Research-v1.1.3.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/research/TOOLS/Universal_System-v1.3.2/YouTube-Pilot-Fast-Track-v1.0.2.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/research/TOOLS/Universal_System-v1.3.2/YouTube-Post-Publish-Evaluator-v1.0.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/research/TOOLS/Universal_System-v1.3.2/YouTube-Research-to-Series-Architect-v1.2.2.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/research/TOOLS/youtube-content-audit-collector-v1.3.1/CAPABILITY_MATRIX.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/research/TOOLS/youtube-content-audit-collector-v1.3.1/README.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/research/TOOLS/youtube-content-audit-collector-v1.3.1/THIRD_PARTY_NOTICES.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/research/TOOLS/youtube-outlier-research-v1.10.1/MIGRATIONS.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/research/TOOLS/youtube-outlier-research-v1.10.1/README.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/research/VISUAL_SIGNATURE.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/research/skills/premium-dark-3d/SKILL.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/shared/BRAND/README.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/shared/CONTINUE_HERE.template.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/shared/EVIDENCE_TOOLS.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/shared/OWNER_ASSIST.template.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/shared/PIPELINE_GRAPHICS_RULES.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/shared/RED_LINES_CHECKLIST.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/shared/YOUTUBE_ACCESS_POLICY.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/shared/evidence/semantic-studies/README.md` | source inventory, package member: history |
| `TOOLCHAIN/RULES/reference/shared/skills/CHANNEL_CONSTRAINTS.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/shared/skills/cinematic-motion/SKILL.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion-examples/filetype-sort/README.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion-examples/shape-sort/README.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion-examples/svg-reflow/README.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion-kit/README.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/SKILL.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/audit-binding-contract.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/camera-purpose.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/capture-path-provenance.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/connected-scenes.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/constrained-revisions.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/data-geometry-contract.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/decision-log.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/diagnostics.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/diagram-pattern-adoption.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/editable-presentation.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/entry-connection-readable-tail.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/examples.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/icon-roles.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/image-evidence-workbench.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/map-integrity.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/misreading-tests.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/module-routing.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/native-api-adoption-v1318.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/native-compatibility.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/native-remotion-craft.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/native-svg-effects.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/patterns.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/pre-render-review.prompt.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/qa.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/readiness-and-zoom.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/renderer-fixture-spec.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/research-adoption-v1310.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/research-adoption-v1316.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/research-adoption-v1319.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/research-adoption-v139.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/research-adoption.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/reusable-explanation-workflow.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/runtime-resolution-contract.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/runtime.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/scene-contract.template.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/scene-grammar.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/semantic-asset-provider.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/semantic-pattern-contract.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/source-input-boundary.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/svg-assets.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/tool-adoption-contract.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/shared/skills/explanatory-motion/visual-verbs.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/shared/skills/svg-flow-kit/README.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/reference/shared/skills/typography-kit/README.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/render-output.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/research-story.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/review/final-qa.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/review/visual-review.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/routine-consent.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/scene-templates.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/scoped-review.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/shared-routing.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/short-runtime-compatibility.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/shots.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/silent-comprehension.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/single-chat-operator.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/story_craft.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/style-brief.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/svg-layout.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/synthetic-local-test.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/thumbnail-policy.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/typography.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/visual-direction.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/workflow.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/RULES/working-recipe.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/START.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/SYSTEM/assets/research/TOOLS/youtube-outlier-research-v1.10.1/requirements.txt` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/SYSTEM/assets/shared/STYLE_REFERENCE/CRAFT_GUIDE.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/SYSTEM/assets/shared/STYLE_REFERENCE/README.md` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/SYSTEM/assets/shared/skills/explanatory-motion-examples/filetype-sort/LICENSE-LUCIDE.txt` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/SYSTEM/assets/shared/skills/typography-kit/public/fonts/manrope-OFL.txt` | source inventory, package member: maintenance |
| `TOOLCHAIN/SYSTEM/assets/shared/skills/typography-kit/public/fonts/spacegrotesk-OFL.txt` | source inventory, package member: maintenance |
| `TOOLCHAIN/SYSTEM/contracts/handoff-v1/README.md` | versioned contract |
| `TOOLCHAIN/SYSTEM/contracts/handoff-v2/README.md` | versioned contract |
| `TOOLCHAIN/SYSTEM/contracts/handoff-v3/README.md` | versioned contract |
| `TOOLCHAIN/requirements-publication.txt` | source inventory, package member: runtime, runtime pin |
| `TOOLCHAIN/tests/GUIDE.md` | source inventory, package member: maintenance |
| `TOOLCHAIN/tests/SUITE_OWNERSHIP.md` | source inventory, package member: maintenance |
| `TOOLCHAIN/tests/probe/README.md` | source inventory, package member: maintenance |
| `TOOLCHAIN/tests/probe/READ_ME_FA.md` | source inventory, package member: maintenance |
| `tests/fixtures/README.md` | test fixture |
| `tests/fixtures/ep2/AUDIO_HANDOFF/NARRATION_SCRIPT.txt` | test fixture |
| `tests/fixtures/ep2/DRAFT_SCRIPT_v2.md` | test fixture |
| `tests/fixtures/ep2/FRONT/draft-EP2_R2a/script.md` | test fixture |
| `tests/fixtures/ep2/K25_OWNER_REQUEST.txt` | test fixture |
| `tests/fixtures/ep2/PLATE_CATALOG.txt` | test fixture |
| `tests/fixtures/kreuger/01_SCRIPT.md` | test fixture |
| `tests/fixtures/kreuger/AUDIO_HANDOFF/NARRATION_SCRIPT.txt` | test fixture |

## Final checks on implementation commit

- Implementation commit `adc6d8069761a6e446fd57943d62b4afd5307602` was pushed. Extended documentation test: 6 PASS. `PROTECTED_DIFF_PROOF: 258 protected guidance/data files checked, 0 changed`; the only source changes are `AGENTS.md`, `PROJECT.md`, `TOOLCHAIN/tests/test_rules_docs.py`, `docs/TOOLCHAIN_HISTORY.md` and this ledger. No frozen producer source, contract, fixture, package member or pin was changed.
- EP2 offline rebuild: PASS, 19,633,404 bytes, SHA-256 `05b3d4266481a1e1ee9cdd79476f34033e067dd630caf672c441ea238d4e40a4`; historical comparison PASS (34 identical entries); exported with one existing gap.
- Acceptance: 646 tests, 0 failures/errors/skips, 25 suites passed; same-main legacy comparison: 1276 tests and 91 failure IDs on each side, 0 new, 0 removed; both have 2 failures and 89 errors. Existing legacy debt remains visible.
- Only this results ledger changes after the full tests; repeat documentation and EP2 checks before merging. No protected-file modification, deletion, archive move, real project export or publication.
