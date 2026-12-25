// Frozen Format v1 — baked critically-damped spring camera.
// Pattern: Barty-Bart/motion-graphics "explainer-engaging" (steered into this
// build 2026-11-21): camera motion follows a critically damped spring step
// response (omega ~= 6), with the motion history BAKED at fine steps
// (240 steps/second) so every frame is a table lookup — deterministic,
// no per-frame integration, no state. The camera moves BACKGROUND layers
// only (photo / map); text layers are never transformed (the E1 shaking-card
// failure class is excluded by construction).
export const SPRING_OMEGA = 6;
export const BAKE_HZ = 240;

const rawSpring = (u) => {
  const w = SPRING_OMEGA;
  return 1 - (1 + w * u) * Math.exp(-w * u);
};
const RAW_END = rawSpring(1);

// Normalized step response: 0 at u=0, exactly 1 at u=1, zero start velocity,
// near-zero end velocity (critically damped character).
export function springProgress(u) {
  const c = Math.min(1, Math.max(0, u));
  return rawSpring(c) / RAW_END;
}

// Bake the motion history for a shot of durationS seconds at BAKE_HZ.
// Returns a Float64Array of progress values, one per bake step.
export function springTable(durationS) {
  const steps = Math.max(2, Math.round(durationS * BAKE_HZ) + 1);
  const table = new Float64Array(steps);
  for (let i = 0; i < steps; i++) {
    table[i] = springProgress(i / (steps - 1));
  }
  return table;
}

// Progress at local time tS (seconds) from a baked table.
export function springAt(table, tS, durationS) {
  if (!table || table.length < 2 || durationS <= 0) return 1;
  const idx = Math.min(
    table.length - 1,
    Math.max(0, Math.round((tS / durationS) * (table.length - 1))),
  );
  return table[idx];
}

// Backdrop drift curve (2026-12-25, E27 "frozen last seconds" fix):
// photo / map backdrops ride a 50/50 blend of the spring step response
// and linear time, so the move keeps a visible velocity through the
// final 2-3 seconds instead of settling to a standstill. Still 0 at
// u=0, exactly 1 at u=1 and monotonic. The pure SPRING_OMEGA = 6 curve
// stays the DocPage zoom / band-draw / diagram curve (springTable).
// Python mirrors: face_overlap.drift_progress, check_render section I.
export const DRIFT_SPRING_WEIGHT = 0.5;

export function driftProgress(u) {
  const c = Math.min(1, Math.max(0, u));
  return DRIFT_SPRING_WEIGHT * springProgress(c) + (1 - DRIFT_SPRING_WEIGHT) * c;
}

export function driftTable(durationS) {
  const steps = Math.max(2, Math.round(durationS * BAKE_HZ) + 1);
  const table = new Float64Array(steps);
  for (let i = 0; i < steps; i++) {
    table[i] = driftProgress(i / (steps - 1));
  }
  return table;
}

// 8-direction default drift (2026-12-25): a photo / map with no
// props.camera picks one of eight pan directions (E, NE, N, NW, W, SW,
// S, SE) by its shot-id char sum, pushing in on even sums and pulling
// out on odd ones. Every entry travels 0.16 in scale (path >= 0.184),
// above the photo-motion floor (0.14 / 0.10), and its pan stays inside
// the 2% overscan of scale 1.04 on both axes. Mirrored in
// validate_shotlist.py (_default_drift).
export const DRIFT_DIRECTIONS = [
  [1, 0], [0.7071, -0.7071], [0, -1], [-0.7071, -0.7071],
  [-1, 0], [-0.7071, 0.7071], [0, 1], [0.7071, 0.7071],
];
export const DRIFT_PAN = 1.2;

export function defaultDrift(shotId) {
  const seed = [...shotId].reduce((a, ch) => a + ch.charCodeAt(0), 0);
  const [dx, dy] = DRIFT_DIRECTIONS[Math.floor(seed / 2) % 8];
  const r4 = (x) => Math.round(x * 10000) / 10000;
  const tx = r4(dx * DRIFT_PAN);
  const ty = r4(dy * DRIFT_PAN);
  const pushIn = seed % 2 === 0;
  return pushIn
    ? { scaleFrom: 1.04, scaleTo: 1.20, txFrom: r4(-tx) || 0, txTo: tx || 0, tyFrom: r4(-ty) || 0, tyTo: ty || 0 }
    : { scaleFrom: 1.20, scaleTo: 1.04, txFrom: tx || 0, txTo: r4(-tx) || 0, tyFrom: ty || 0, tyTo: r4(-ty) || 0 };
}

export function lerp(a, b, p) {
  return a + (b - a) * p;
}
