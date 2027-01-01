// LocatorMap — storytelling registry (owner 2027-01-01; REVIVE of
// MapShot, docs/TEMPLATE_ARCHAEOLOGY.md).
//
// MapShot (FROZEN FORMAT v1, 1e838b45) drew a route over a RASTER map
// asset; no episode has used it since E34. Its revival keeps the
// one idea that earned it a place — a located event drawn on real
// geography with a gold route — and replaces the raster with vector
// geography from Natural Earth (world-atlas 110m, public domain), so
// the place is the real place by construction (RULES S06: never an
// AI-generated place) and every label is typeset, legible and
// title-safe. Motion: one baked-spring camera push that lands and
// holds, places pop in one at a time, the route draws on leg by leg
// as a great-circle arc. Palette, type, safe area and springs come
// from ./contract — this file defines none of its own.
import React, { useMemo } from 'react';
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from 'remotion';
import { geoMercator, geoPath, geoInterpolate } from 'd3-geo';
import { feature } from 'topojson-client';
import world from 'world-atlas/countries-110m.json';
import {
  PALETTE, TYPE, FRAME, SAFE, SAFE_BOX, MIN_TEXT_PX, CREDIT_TEXT_PX,
  SPRINGS, EASE, StorytellingEntry, StorytellingProps, baseProblems,
} from './contract';

export type Place = { name: string; lon: number; lat: number };
export type LocatorMapProps = StorytellingProps & {
  /** 1-6 real places, in story order. */
  places: Place[];
  /** Draw the route place-to-place in order (needs >= 2 places). */
  route?: boolean;
  /** Optional kicker, top-left (<= 40 chars), e.g. "DECEMBER 2022". */
  title?: string;
  /** Natural Earth country names to tint (e.g. ["Bahamas"]). */
  highlight?: string[];
};

const MAX_PLACES = 6;
const MAX_NAME = 28;
const MAX_TITLE = 40;
const CAMERA_FROM = 0.55;       // the push starts at 55% of the landed scale
const PLACE_STAGGER_S = 0.35;
const HOLD_S = 1.2;             // limits.json settled_hold_min_s

const COUNTRIES: any = feature(world as any, (world as any).objects.countries);

function timeline(p: LocatorMapProps) {
  const placesAt = p.places.map((_, i) => SPRINGS.cameraS * 0.6 + i * PLACE_STAGGER_S);
  const routeFrom = (placesAt[placesAt.length - 1] ?? 0) + SPRINGS.revealS;
  const legs = p.route ? Math.max(0, p.places.length - 1) : 0;
  const settled = routeFrom + legs * SPRINGS.drawS;
  return { placesAt, routeFrom, legs, settled: Math.max(settled, SPRINGS.cameraS) };
}

export function validateLocatorMap(p: LocatorMapProps): string[] {
  const out = baseProblems(p);
  const places = Array.isArray(p?.places) ? p.places : [];
  if (places.length < 1 || places.length > MAX_PLACES) out.push(`places: 1..${MAX_PLACES} real places`);
  places.forEach((pl, i) => {
    if (typeof pl?.name !== 'string' || !pl.name.trim() || pl.name.length > MAX_NAME) {
      out.push(`places[${i}].name must be 1..${MAX_NAME} characters`);
    }
    if (!(Number.isFinite(pl?.lon) && pl.lon >= -180 && pl.lon <= 180)) out.push(`places[${i}].lon must be -180..180`);
    if (!(Number.isFinite(pl?.lat) && pl.lat >= -80 && pl.lat <= 84)) out.push(`places[${i}].lat must be -80..84 (Mercator)`);
  });
  if (p?.route && places.length < 2) out.push('route needs at least 2 places');
  if (p?.title !== undefined && (typeof p.title !== 'string' || p.title.length > MAX_TITLE)) {
    out.push(`title must be <= ${MAX_TITLE} characters`);
  }
  if (out.length === 0) {
    const need = Math.ceil((timeline(p).settled + HOLD_S) * FRAME.fps);
    if (p.durationInFrames < need) {
      out.push(`durationInFrames ${p.durationInFrames} < ${need}: the last reveal must settle and hold ${HOLD_S} s`);
    }
  }
  return out;
}

export const LocatorMap: React.FC<LocatorMapProps> = (p) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  const tl = useMemo(() => timeline(p), [p]);
  const titleH = p.title ? MIN_TEXT_PX * 1.9 : 0;
  const extent: [[number, number], [number, number]] = [
    [SAFE_BOX.x + 140, SAFE_BOX.y + titleH + 80],
    [SAFE_BOX.x + SAFE_BOX.w - 140, SAFE_BOX.y + SAFE_BOX.h - CREDIT_TEXT_PX * 2.6 - 60],
  ];
  const landed = useMemo(() => {
    const pts = p.places.map((pl) => [pl.lon, pl.lat]);
    // A single place is framed with a regional context (+-12 deg).
    const frameGeo = pts.length === 1
      ? { type: 'MultiPoint', coordinates: [[pts[0][0] - 12, pts[0][1] - 8], [pts[0][0] + 12, pts[0][1] + 8]] }
      : { type: 'MultiPoint', coordinates: pts };
    const proj = geoMercator().fitExtent(extent, frameGeo as any);
    return { k: proj.scale(), tr: proj.translate() as [number, number] };
  }, [p.places, titleH]);
  const cx = (extent[0][0] + extent[1][0]) / 2;
  const cy = (extent[0][1] + extent[1][1]) / 2;
  const cam = EASE.spring(t, SPRINGS.cameraS);
  const proj = geoMercator().scale(landed.k).translate(landed.tr);
  const centre = proj.invert!([cx, cy])!;
  proj.scale(landed.k * (CAMERA_FROM + (1 - CAMERA_FROM) * cam));
  const pc = proj(centre)!;
  const tr = proj.translate();
  proj.translate([tr[0] + cx - pc[0], tr[1] + cy - pc[1]]);
  const path = geoPath(proj);
  const hl = new Set((p.highlight ?? []).map((s) => s.toLowerCase()));
  const landOpacity = EASE.clamp01(t / 0.5);

  const legs: React.ReactNode[] = [];
  for (let i = 0; i < tl.legs; i++) {
    const a = p.places[i];
    const b = p.places[i + 1];
    const interp = geoInterpolate([a.lon, a.lat], [b.lon, b.lat]);
    const prog = EASE.spring(t - (tl.routeFrom + i * SPRINGS.drawS), SPRINGS.drawS);
    if (prog <= 0) continue;
    const steps = 48;
    const pts: string[] = [];
    for (let k = 0; k <= Math.round(steps * prog); k++) {
      const xy = proj(interp(k / steps));
      if (xy) pts.push(`${xy[0].toFixed(2)},${xy[1].toFixed(2)}`);
    }
    if (pts.length < 2) continue;
    const d = `M${pts.join('L')}`;
    legs.push(
      <g key={`leg${i}`}>
        <path d={d} fill="none" stroke={PALETTE.casing} strokeWidth={10} strokeLinecap="round" />
        <path d={d} fill="none" stroke={PALETTE.gold} strokeWidth={4} strokeLinecap="round" />
      </g>,
    );
  }

  const labelPx = MIN_TEXT_PX;
  const marks = p.places.map((pl, i) => {
    const xy = proj([pl.lon, pl.lat]);
    if (!xy) return null;
    const pop = EASE.spring(t - tl.placesAt[i], SPRINGS.revealS);
    if (pop <= 0) return null;
    // Label right of the dot; flipped left when it would leave the safe box.
    const estW = pl.name.length * labelPx * 0.62 + 28;
    const right = xy[0] + 22 + estW <= SAFE_BOX.x + SAFE_BOX.w;
    const lx = right ? xy[0] + 22 : xy[0] - 22 - estW;
    return (
      <React.Fragment key={`pl${i}`}>
        <svg style={{ position: 'absolute', inset: 0 }} width={FRAME.width} height={FRAME.height}>
          <circle cx={xy[0]} cy={xy[1]} r={9 * pop} fill={PALETTE.gold} stroke={PALETTE.casing} strokeWidth={2.5} />
          <circle cx={xy[0]} cy={xy[1]} r={9 + 14 * pop} fill="none" stroke={PALETTE.gold} strokeOpacity={0.45 * (1 - pop)} strokeWidth={2} />
        </svg>
        <div style={{
          position: 'absolute', left: lx, top: xy[1] - labelPx * 0.82, width: estW,
          padding: '6px 14px', boxSizing: 'border-box', borderRadius: 4,
          background: PALETTE.plateFrosted, opacity: pop,
          ...TYPE.css.playfair700, fontSize: labelPx, lineHeight: `${labelPx * TYPE.lineHeight.playfair700}px`,
          color: PALETTE.ink, whiteSpace: 'nowrap', textAlign: right ? 'left' : 'right',
        }}>{pl.name}</div>
      </React.Fragment>
    );
  });

  return (
    <AbsoluteFill style={{ background: PALETTE.charcoal }}>
      <svg style={{ position: 'absolute', inset: 0 }} width={FRAME.width} height={FRAME.height}>
        <g opacity={landOpacity}>
          {(COUNTRIES.features as any[]).map((f, i) => (
            <path key={i} d={path(f) ?? ''}
              fill={hl.has(String(f.properties?.name ?? '').toLowerCase()) ? PALETTE.gold : PALETTE.ink}
              fillOpacity={hl.has(String(f.properties?.name ?? '').toLowerCase()) ? 0.22 : 0.07}
              stroke={PALETTE.muted} strokeOpacity={0.35} strokeWidth={1} />
          ))}
        </g>
        {legs}
      </svg>
      {marks}
      {p.title ? (
        <div style={{
          position: 'absolute', left: SAFE.x, top: SAFE.top,
          ...TYPE.css.garamond700, fontSize: MIN_TEXT_PX, letterSpacing: MIN_TEXT_PX * 0.1,
          color: PALETTE.gold, opacity: EASE.clamp01(t / SPRINGS.revealS), whiteSpace: 'nowrap',
        }}>{p.title}</div>
      ) : null}
      <div style={{
        position: 'absolute', left: SAFE.x, bottom: SAFE.bottom,
        ...TYPE.css.garamond400, fontSize: CREDIT_TEXT_PX, color: PALETTE.muted, whiteSpace: 'nowrap',
      }}>{p.source.credit}</div>
    </AbsoluteFill>
  );
};

export const entry: StorytellingEntry<LocatorMapProps> = {
  id: 'LocatorMap',
  component: LocatorMap,
  validate: validateLocatorMap,
  status: 'unregistered',
  sample: {
    durationInFrames: 180,
    title: 'DECEMBER 2022',
    places: [
      { name: 'Nassau, Bahamas', lon: -77.3504, lat: 25.0443 },
      { name: 'New York', lon: -74.006, lat: 40.7128 },
    ],
    route: true,
    highlight: ['Bahamas'],
    source: { credit: 'Map: Natural Earth (public domain) via world-atlas' },
  },
};
