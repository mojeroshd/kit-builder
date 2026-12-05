// FROZEN FORMAT v1.4 — chart geometry helpers for the templates ported
// from the vendored Remocn registry (Studio lean-render/vendor/remocn,
// MIT, see Studio docs/LICENSES.md). The port keeps each component's
// data grammar and replaces everything else: channel palette, channel
// fonts, hard limits, and — critically — ALL geometry is computed in
// the layout engine (src/layout.mjs) from these helpers, so the
// manifest and the render describe the same pixels (one code path,
// like every other template). The components' own styling, fonts,
// logos, fictional demo data and non-baked springs do not survive.
//
// Palette semantics (docs/CHANNEL.md): gold is the neutral data ink,
// teal = money in / growth, muted red = loss / risk / decline.
export const CH = {
  gold: '#c9aa73',
  // Translucent gold wash for outlined spans (TimelineChart bars):
  // ivory data ink stays high-contrast on it over the dark plate,
  // where solid gold would wash the label out.
  goldWash: 'rgba(201,170,115,0.14)',
  goldDim: 'rgba(201,170,115,0.55)',
  teal: '#5f8a7d',
  rust: '#b0563f',
  ink: '#f2ece1',
  muted: '#b8b0a0',
  faint: 'rgba(184,176,160,0.4)',
  grid: 'rgba(184,176,160,0.18)',
  // Donut / stack segment cycle: gold first, then the two functional
  // accents, then desaturated gold-family neutrals. Never a rainbow.
  segCycle: ['#c9aa73', '#5f8a7d', '#8a7f63', '#b0563f', '#7d7466', '#a8895a'],
  // MoneyFlow band cycle: teal lightness steps (all "money in"), far
  // enough apart that adjacent bands read as separate flows, with a
  // plate-coloured separator stroke drawn by the renderer.
  flowCycle: ['#5f8a7d', '#7fa398', '#527a6f', '#8faea4', '#466d61', '#74978a'],
};

export const r2 = (x) => Math.round(x * 100) / 100;

// Marker geometry (v2.11 Batch 7, Class H item 32): the ONE
// definition of how far a chart point's paint reaches, in
// frame px at EVERY resolution — the renderer paints SVG in
// frame coordinates, so these radii never scale with the
// layout scale s. Consumed by templates.tsx (the paint) and
// layout.mjs (placement obstacles + the registered painted
// bounds). A second copy anywhere makes the Batch 7 C-5
// fixture fail by construction.
export const MARKER_GEOMETRY = {
  pointDiscR: 5.5,       // plain point disc (r)
  endpointRingR: 10,     // endpoint ring (r, stroke centreline)
  endpointRingStroke: 2, // endpoint ring stroke width
  endpointDotR: 4.5,     // endpoint centre dot (r)
  slopeDotR: 5,          // SlopeChart endpoint dot (r)
};

// DualLineChart2 label reveal (fix-design v2 M5; item G
// root fix, 2026-12-05): a callout is a child of its point
// — it fades in over the 0.05 of draw progress after the
// series' draw front passes the point's length fraction
// (frontFrac). The final point's fraction is 1, so its
// natural window [1, 1.05] lies past the end of the draw
// and was never entered: the last point's callout — and
// the series name anchored at the same point, which
// carries the same dl2 stamp — painted at opacity 0 on
// every frame (accepted in E14's triage as item G). The
// window therefore completes no later than the draw
// itself: it is anchored at min(frontFrac, 0.95), so a
// front-1 label fades over the draw's last 0.05 and
// stands at full opacity exactly when the front arrives.
// Fractions up to 0.95 keep their original window
// untouched. The painter (templates.tsx) calls this one
// function; the standing tests sample the same call.
export function dl2LabelOpacity(prog, frontFrac) {
  const start = Math.min(frontFrac, 0.95);
  return Math.min(1, Math.max(0, (prog - start) / 0.05));
}

// Painted reach of a line-chart point: endpoints wear the
// ring (outer edge = ring r + half its stroke), plain
// points the disc.
export function markerReach(endpoint) {
  return endpoint
    ? MARKER_GEOMETRY.endpointRingR + MARKER_GEOMETRY.endpointRingStroke / 2
    : MARKER_GEOMETRY.pointDiscR;
}

// Sample a cubic bezier into n+1 points (deterministic).
export function cubicPoints(p0, p1, p2, p3, n = 24) {
  const pts = [];
  for (let i = 0; i <= n; i++) {
    const t = i / n;
    const u = 1 - t;
    pts.push([
      r2(u * u * u * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t * t * t * p3[0]),
      r2(u * u * u * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t * t * t * p3[1]),
    ]);
  }
  return pts;
}

// SVG path for an annular sector (donut segment), angles in radians,
// 0 = twelve o'clock, clockwise. Large-arc handled; a full circle is
// drawn as two half arcs.
export function arcPath(cx, cy, rOuter, rInner, a0, a1) {
  const pt = (r, a) => [r2(cx + r * Math.sin(a)), r2(cy - r * Math.cos(a))];
  const sweep = a1 - a0;
  if (sweep >= Math.PI * 2 - 1e-9) {
    const [ox0, oy0] = pt(rOuter, a0);
    const [ox1, oy1] = pt(rOuter, a0 + Math.PI);
    const [ix0, iy0] = pt(rInner, a0);
    const [ix1, iy1] = pt(rInner, a0 + Math.PI);
    return `M ${ox0} ${oy0} A ${r2(rOuter)} ${r2(rOuter)} 0 1 1 ${ox1} ${oy1} A ${r2(rOuter)} ${r2(rOuter)} 0 1 1 ${ox0} ${oy0} L ${ix0} ${iy0} A ${r2(rInner)} ${r2(rInner)} 0 1 0 ${ix1} ${iy1} A ${r2(rInner)} ${r2(rInner)} 0 1 0 ${ix0} ${iy0} Z`;
  }
  const large = sweep > Math.PI ? 1 : 0;
  const [x0, y0] = pt(rOuter, a0);
  const [x1, y1] = pt(rOuter, a1);
  const [x2, y2] = pt(rInner, a1);
  const [x3, y3] = pt(rInner, a0);
  return `M ${x0} ${y0} A ${r2(rOuter)} ${r2(rOuter)} 0 ${large} 1 ${x1} ${y1} L ${x2} ${y2} A ${r2(rInner)} ${r2(rInner)} 0 ${large} 0 ${x3} ${y3} Z`;
}

// "1837" -> month index 1837*12; "1837-05" -> +4. Throws on bad input.
export function monthIndex(str, label) {
  const m = /^(\d{4})(?:-(\d{2}))?$/.exec(String(str ?? ''));
  if (!m) throw new Error(`${label}: bad month ${JSON.stringify(str)} (want YYYY or YYYY-MM)`);
  const mo = m[2] ? Number(m[2]) : 1;
  if (mo < 1 || mo > 12) throw new Error(`${label}: bad month ${JSON.stringify(str)}`);
  return Number(m[1]) * 12 + (mo - 1);
}
