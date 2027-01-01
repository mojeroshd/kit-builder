// STORYTELLING REGISTRY — guardrail easing and stagger presets of the
// storytelling shot templates (owner order 2027-01-01 07:36 EST, PR
// storytelling-guardrails).
//
// SETTLE / GLIDE / EXIT / PRESS are Remotion `Easing` curves only (no
// CSS transition, no timer — tools/lint-remotion.mjs), STAGGER caps how
// far and how many elements are staggered, dwell(words) is the reading
// time a block of words needs. All five storytelling templates take
// their easing from here. The registry's baked-spring presets (SPRINGS,
// EASE.spring) stay in ./contract.ts; this file is the shot templates'
// vocabulary and imports only FRAME from the contract.
import { Easing } from 'remotion';
import { FRAME } from './contract';
import { STORY_STAGGER_MAX, storyStagger } from './story-geometry.mjs';

export type Ease = (u: number) => number;

export const EASE = Object.freeze({
  /** Ease-out that lands softly: an element arriving and settling
   * (cubic-bezier(0.33, 0, 0.2, 1), the artifact card's drift-in). */
  SETTLE: Easing.bezier(0.33, 0, 0.2, 1) as Ease,
  /** Symmetric in-out for a move between two states: edge draws,
   * map routes, marker sweeps (cubic-bezier(0.65, 0, 0.35, 1), the
   * owner files' curve — STORY_EASE in story-geometry.mjs). */
  GLIDE: Easing.bezier(0.65, 0, 0.35, 1) as Ease,
  /** Ease-in for leaving: accelerates away, no bounce
   * (cubic-bezier(0.55, 0, 1, 0.45)). */
  EXIT: Easing.bezier(0.55, 0, 1, 0.45) as Ease,
  /** A short decisive press for emphasis (marker ink, a spotlight
   * raise): fast start, firm stop (cubic-bezier(0.2, 0, 0, 1)). */
  PRESS: Easing.bezier(0.2, 0, 0, 1) as Ease,
});

/** Stagger vocabulary: `step` frames between consecutive movers by
 * default, the whole spread capped at `max` frames (element i starts
 * min(i * step, max) late — storyStagger), and at most `maxMovers`
 * elements in one staggered group on screen at once (a recipe rule,
 * docs/storytelling-recipes.md; tools/stress-matrix.test.ts asserts the
 * cap constant). */
export const STAGGER = Object.freeze({ step: 4, max: STORY_STAGGER_MAX, maxMovers: 3 });

/** Start offset (frames) of the i-th staggered element. */
export function stagger(i: number, step: number = STAGGER.step): number {
  return storyStagger(i, step);
}

/** Reading dwell in frames for `words` words: 0.5 s to find the block
 * plus 3.3 words/s (~200 wpm, a comfortable on-screen reading pace),
 * never under 18 frames (0.6 s). Used by the VO cue resolver
 * (./schemas/vo-cues.ts) to warn when a beat moves on before its words
 * can be read. */
export function dwell(words: number, fps: number = FRAME.fps): number {
  const n = Math.max(0, Math.floor(words));
  return Math.max(18, Math.ceil(fps * (0.5 + n / 3.3)));
}
