// GENERATED from limits.json by tools/sync_library.py — do not edit by hand.
export const LIMITS = {
 "comment": "FROZEN FORMAT v1 hard limits. Single source of truth: src/layout.mjs enforces them at render time (throws), tools/validate_shotlist.py enforces them before render. Changing a limit is a format change: bump version, regenerate goldens, record in docs/FROZEN_FORMAT_V1.md.",
 "global": {
  "credit_bottom_frac": 0.041,
  "credit_font_px_at_1080": 26,
  "hold_words_per_second": 2.5,
  "min_hold_s": 1.2,
  "safe_margin_bottom_frac": 0.052,
  "safe_margin_top_frac": 0.044,
  "safe_margin_x_frac": 0.033,
  "width_safety_factor": 1.05
 },
 "templates": {
  "DocPage": {
   "caption_font_px_at_1080": 30,
   "caption_max_chars": 80,
   "caption_min_font_px_at_1080": 26,
   "doc_max_height_frac": 0.9,
   "doc_max_width_frac": 0.94
  },
  "EndCard": {
   "kicker_text": "NEXT",
   "subline_font_px_at_1080": 32,
   "subline_max_chars": 64,
   "title_font_px_at_1080": 54,
   "title_max_chars": 48
  },
  "KineticStatement": {
   "font_px_at_1080": 58,
   "min_font_px_at_1080": 44,
   "statement_max_chars": 64,
   "statement_max_words": 9
  },
  "MapShot": {
   "label_font_px_at_1080": 36,
   "label_max_chars": 48,
   "label_min_font_px_at_1080": 30
  },
  "NumberCard": {
   "label_font_px_at_1080": 34,
   "label_max_chars": 60,
   "value_font_px_at_1080": 150,
   "value_max_chars": 12,
   "value_min_font_px_at_1080": 84
  },
  "PhotoCard": {
   "card_width_frac": 0.44,
   "subline_font_px_at_1080": 30,
   "subline_max_chars": 70,
   "title_font_px_at_1080": 47,
   "title_max_chars": 56,
   "title_max_lines": 2,
   "title_min_font_px_at_1080": 38
  },
  "PhotoFull": {
   "caption_font_px_at_1080": 34,
   "caption_max_chars": 60,
   "caption_max_lines": 1,
   "caption_min_font_px_at_1080": 28
  },
  "QuoteCard": {
   "attribution_font_px_at_1080": 28,
   "attribution_max_chars": 48,
   "block_width_frac": 0.62,
   "quote_font_px_at_1080": 42,
   "quote_max_chars": 180,
   "quote_min_font_px_at_1080": 32
  }
 },
 "version": 1,
 "complexity": {
  "max_elements_per_shot": 7,
  "max_text_elements_per_shot": 3,
  "max_focal_text_per_shot": 2,
  "static_first_min_complete_s": 0.3,
  "_note": "diagram-design layout-budget adapted (2026-11-21 steer): split-don't-cram; focal = text elements excluding credit; static-first = every shot must have an instant where all its text is fully revealed together for >= static_first_min_complete_s (the final frame is complete with motion removed)."
 },
 "ratchets": {
  "_note": "Ratchets (owner decision, 2026-11-22; docs/DECISIONS.md): a recorded baseline a metric may not silently drift from. The recorded value changes ONLY through a gate-file commit under the STAGE_RULES gate-file rule (a commit that touches nothing else, its message carrying the five-move summary). START scope is the music REL ratio only: ASR genuine-deviation counts and golden-diff percentages are deliberately NOT ratcheted yet \u2014 their tolerances must come from measured spread across runs, and ASR counts must be normalized per minute first (deferred follow-up, docs/DECISIONS.md, 2026-11-22).",
  "music_rel_db": {
   "metric": "bed-to-narration pooled RMS ratio in dB (pooled bed RMS over narration-inactive 50 ms windows minus pooled narration RMS over active windows), measured on the delivered mix by tools/small_speaker_check.py --mix",
   "recorded_value_db": -13.83,
   "tolerance_db": 1.5,
   "source": "the owner's ear calibration: music test v3 approved 2026-11-21; the same values are enforced on the pilot branch as gates.music_approved_gap_rel_db / gates.music_ratio_tolerance_db"
  }
 }
};
