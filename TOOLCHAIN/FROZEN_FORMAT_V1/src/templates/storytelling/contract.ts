// Storytelling registry — the shared contract (owner 2027-01-01).
//
// Every storytelling component imports its frame, safe area, palette,
// type and motion from HERE, so a new component is one standalone
// .tsx file plus one line in ./components.ts. Nothing here defines a
// palette colour, a font or a margin of its own (the one non-theme
// value, `casing`, is MapShot's existing route casing from
// templates.tsx, named once so components never retype it): the
// palette and the
// type are the channel's WARM UNIFIED tokens re-exported from
// ../../theme (unchanged), the safe margins are the library's one
// value in ../../limits.mjs (global.safe_margin_px_at_1080 and the
// fractions that mirror it), and the motion is the library's baked
// critically-damped spring (../../camera.mjs).
import {
  GOLD, INK, MUTED, CHARCOAL, PLATE_BG, PLATE_BG_FROSTED, STAMP_RED,
  POLARITY_COLOR, GRADE_FILTER, FONT_CSS, LINE_HEIGHT,
} from '../../theme';
import { LIMITS } from '../../limits.mjs';
import { springTable, springAt, springProgress, SPRING_OMEGA } from '../../camera.mjs';

/** The palette — WARM UNIFIED, exactly theme.ts (never redefined). */
export const PALETTE = Object.freeze({
  gold: GOLD, ink: INK, muted: MUTED, charcoal: CHARCOAL,
  plate: PLATE_BG, plateFrosted: PLATE_BG_FROSTED, stampRed: STAMP_RED,
  polarity: POLARITY_COLOR, gradeFilter: GRADE_FILTER,
  /** Dark route casing under a gold line (templates.tsx MapShot, format v2.0 F5). */
  casing: 'rgba(13,11,8,0.88)',
});
export const TYPE = Object.freeze({ css: FONT_CSS, lineHeight: LINE_HEIGHT });

/** 1920x1080 at 30 fps — the deliverable frame. */
export const FRAME = Object.freeze({ width: 1920, height: 1080, fps: 30 });

const G = (LIMITS as any).global;
const marginPx = G.safe_margin_px_at_1080 as number;
/**
 * The library's one safe area (owner 2026-12-14): every painted text
 * element sits >= safe_margin_px_at_1080 (64 px) from every edge at
 * 1080p; the fractions mirror it (x 3.33%, top/bottom 5.93%). It is the
 * title-safe area of this library; storytelling components use it for
 * text AND for their graphic extent (no separate action-safe value is
 * invented — the repo has one constant, and it governs).
 */
export const SAFE = Object.freeze({
  marginPx,
  x: Math.max(FRAME.width * G.safe_margin_x_frac, marginPx),
  top: Math.max(FRAME.height * G.safe_margin_top_frac, marginPx),
  bottom: Math.max(FRAME.height * G.safe_margin_bottom_frac, marginPx),
});
export const SAFE_BOX = Object.freeze({
  x: SAFE.x, y: SAFE.top,
  w: FRAME.width - 2 * SAFE.x,
  h: FRAME.height - SAFE.top - SAFE.bottom,
});
/** Essential text is never smaller than this at 1080p (limits.json). */
export const MIN_TEXT_PX = G.essential_text_min_px_at_1080 as number;
export const CREDIT_TEXT_PX = G.credit_text_min_px_at_1080 as number;

/**
 * Motion presets. `camera` is the library's baked spring (omega 6,
 * table lookup — deterministic); `reveal` and `draw` are the same
 * spring over the short windows every storytelling element uses.
 */
export const SPRINGS = Object.freeze({
  omega: SPRING_OMEGA,
  table: springTable,
  at: springAt,
  progress: springProgress,
  revealS: 0.6,   // a text/label settles in 0.6 s
  drawS: 1.2,     // a line/route draws on in 1.2 s
  cameraS: 2.0,   // a camera push lands in 2.0 s, then holds
});
export const EASE = Object.freeze({
  /** Progress 0..1 of the baked spring at local time tS over durS. */
  spring: (tS: number, durS: number) => (tS <= 0 ? 0 : tS >= durS ? 1 : springProgress(tS / durS)),
  clamp01: (x: number) => Math.min(1, Math.max(0, x)),
});

/** A source citation: every storytelling frame names where it came from. */
export type Source = {
  /** The on-screen credit line (typeset bottom-left, credit size). */
  credit: string;
  url?: string;
  date?: string;
};

/**
 * Base props of every storytelling component. `excerpt` is the
 * verbatim quoted substring when a component shows a document line
 * (RULES S23: documents are a typeset QuoteCard excerpt, never an
 * atmosphere image); `claim` binds the claim-ledger row.
 */
export type StorytellingProps = {
  durationInFrames: number;
  source: Source;
  excerpt?: { text: string };
  claim?: string;
};

/** A registry entry: one per component file. */
export type StorytellingEntry<P extends StorytellingProps = any> = {
  id: string;
  component: (props: P) => any;
  /** Problems with a props object ([] = renderable). */
  validate: (props: P) => string[];
  /** A real, sourced sample used by the smoke test and the README. */
  sample: P;
  /**
   * 'unregistered': the component renders from its own props but is
   * NOT a shotlist template — templates.tsx TEMPLATES, the validator
   * allowlists and the frozen sync do not know it, so no episode can
   * use it until it is admitted like any template (layout.mjs case,
   * contracts.json, limits, goldens, edge grid, validator).
   */
  status: 'unregistered';
};

/** Shared base-prop checks every entry's validate() starts with. */
export function baseProblems(p: StorytellingProps): string[] {
  const out: string[] = [];
  if (!Number.isInteger(p?.durationInFrames) || p.durationInFrames < FRAME.fps * 3) {
    out.push('durationInFrames must be an integer >= 90 (3 s at 30 fps)');
  }
  if (!p?.source || typeof p.source.credit !== 'string' || !p.source.credit.trim()) {
    out.push('source.credit is required: every storytelling frame cites its source');
  }
  if (p?.excerpt !== undefined && !(typeof p.excerpt?.text === 'string' && p.excerpt.text.trim())) {
    out.push('excerpt.text, when given, is the verbatim quoted substring');
  }
  return out;
}
