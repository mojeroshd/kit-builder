# Task ledger — p2-packaging (Phase 2, sections 3 CTR & packaging + 4 Shorts)

Historical task record (C12). Active rules: docs/RULES.md.

- Channel: Time And Ledger (unchanged; no channel renamed).
- Base: main e8ccb48b0a4df4fa3e5170469a0b5e85694b2d74. Local branch only (no push in this task).
- Step: PROJECT.md stage 5 (routine production) — packaging/distribution levers (RULES C01).
- Reuse: thumbnail_contract.py (proof producer), youtube_upload.py (upload/shorts lane), yt_revival.analytics_entry + distribution_record.py (48h row), make_short.py + short_probe.py (one producer, one probe), shorts_registry.py (one writer); brand fonts already shipped in TOOLCHAIN/FROZEN_FORMAT_V1/assets/fonts (RULES S26); Pillow/fontTools already CI dependencies. Nothing new built beside an existing mechanism.

## Goal
One title rule (K24 story-first) across STAGE_RULES/PRODUCTION-LINE and code; real mobile previews and thumbnail-text limits in the thumbnail proof; mobile-composed Flow template (1 prompt x4); 48h CTR verdict fed into the next episode's packaging; Shorts producer/registry fixes.

## Done
- Title: STAGE_RULES P4 + PRODUCTION-LINE now state the story-first rule (anchor/name in first ~40 chars + twist, <= 60 chars, no "Explained"/"What Was"). thumbnail_contract proof refuses > 60 chars / banned frames; youtube_upload prints an advisory (RULES C03: non-core checks never block a consumer). episode_state packaging check now requires the query SUBJECT words, not the question frame (the old all-terms check forced "What Was" titles).
- Thumbnail proof: real 320x180 + 160x90 PNG previews beside the proof, bound by SHA-256 and re-verified at the seal; <= 3 words of thumbnail text, < 50% shared with the title.
- channel-taste skill: Flow prompt template with the mobile-composition clauses; "1 prompt x x4".
- CTR -> packaging: analytics_checkpoint day-2/day-30 output carries `packaging_recommendation` (repackage/tighten/keep/measure_first vs 2.3% baseline and 4% target); distribution_record recomputes and carries it; the topic seal requires packaging.md `CTR verdict: <action>` when the previous row carries one.
- Shorts: channel-handle overlay deleted; caption MarginR 170; hook <= 10 words, faded out 3.5-4.0 s (probe judges hook ink inside the hook window); 2-4 word beats; Playfair Display / EB Garamond via fontTools with documented DejaVu fallback; straddling-cue words before --start dropped.
- Registry: episode_id, related_video_set: true and 48h views/viewed_vs_swiped required; "pending" only through upload date + 2 days; the 14 legacy entries carry "unrecorded" statuses (episode_id derived from the series catalogue); `shorts_registry.py record` fills pending fields; Shorts descriptions start with "Full episode: <url>".

## Open
- Not recorded in docs/DECISIONS.md: this task did not receive the owner's verbatim words (C43); the coordinator records the owner order and its `active wording replaced:` line ('query-first title').
- RULES.md K24 itself was not edited (C35); the operational numbers live in STAGE_RULES P4.
