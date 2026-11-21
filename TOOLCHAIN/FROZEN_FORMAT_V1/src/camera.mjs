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

export function lerp(a, b, p) {
  return a + (b - a) * p;
}
