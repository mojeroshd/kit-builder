// FROZEN FORMAT v1 — the eight shot templates.
//
// Every component renders EXACTLY the element boxes that layout.mjs
// computes (the same code path the manifest builder runs). Components hold
// no layout decisions of their own: no free positioning, no local text
// sizing. A prop that violates a hard limit makes layoutShot() throw and
// the render fails — that is the enforcement mechanism.

import React, { useMemo } from 'react';
import {
  AbsoluteFill, Easing, Img, interpolate, staticFile, useCurrentFrame, useVideoConfig,
} from 'remotion';
import { layoutShot } from './layout.mjs';
import { FONT_CSS, GOLD, GRADE_FILTER, INK, LINE_HEIGHT, MUTED, PLATE_BG } from './theme';

export type ShotData = {
  shot_id: string;
  template: string;
  duration_s: number;
  asset?: { file: string } | null;
  credit?: string | null;
  props: any;
};

type El = {
  id: string; kind: string; role?: string; text?: string;
  fontKey?: string; fontSize?: number; plate?: boolean;
  bbox: { x: number; y: number; w: number; h: number };
  frames: { from: number; to: number };
};

const easeOut = Easing.bezier(0.22, 0.61, 0.36, 1);
const easeInOut = Easing.bezier(0.42, 0, 0.58, 1);

function elOpacity(frame: number, el: El, fadeIn = 5, fadeOut = 5) {
  const a = interpolate(frame, [el.frames.from, el.frames.from + fadeIn], [0, 1], {
    extrapolateLeft: 'clamp', extrapolateRight: 'clamp',
  });
  const b = interpolate(frame, [el.frames.to - fadeOut, el.frames.to], [1, 0], {
    extrapolateLeft: 'clamp', extrapolateRight: 'clamp',
  });
  return Math.min(a, b);
}

const box = (el: El): React.CSSProperties => ({
  position: 'absolute', left: el.bbox.x, top: el.bbox.y, width: el.bbox.w, height: el.bbox.h,
});

const TextEl: React.FC<{ el: El; color?: string; align?: string; letterSpacing?: number; shadow?: boolean }> =
  ({ el, color = INK, align = 'left', letterSpacing = 0, shadow = false }) => {
    const frame = useCurrentFrame();
    if (!el.fontKey || !el.fontSize) return null;
    return (
      <div style={{
        ...box(el), ...FONT_CSS[el.fontKey], fontSize: el.fontSize, color,
        lineHeight: `${el.fontSize * LINE_HEIGHT[el.fontKey]}px`,
        letterSpacing, textAlign: align as any, opacity: elOpacity(frame, el),
        textShadow: shadow ? '0 2px 10px rgba(0,0,0,0.85)' : undefined,
        whiteSpace: 'pre-wrap', overflow: 'hidden',
      }}>{el.text}</div>
    );
  };

const PlateEl: React.FC<{ el: El; radius?: number }> = ({ el, radius = 3 }) => {
  const frame = useCurrentFrame();
  return (
    <div style={{
      ...box(el), background: PLATE_BG, borderRadius: radius,
      boxShadow: '0 6px 30px rgba(0,0,0,0.45)', opacity: elOpacity(frame, el),
    }} />
  );
};

const PhotoBg: React.FC<{ shot: ShotData; dim?: number }> = ({ shot, dim = 1 }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const dur = Math.max(1, Math.round(shot.duration_s * fps));
  const p = interpolate(frame, [0, dur], [0, 1], { easing: easeInOut, extrapolateRight: 'clamp' });
  const seed = [...shot.shot_id].reduce((a, c) => a + c.charCodeAt(0), 0);
  const scale = seed % 2 === 0 ? 1.05 + 0.07 * p : 1.12 - 0.07 * p;
  if (!shot.asset) return null;
  return (
    <AbsoluteFill style={{ overflow: 'hidden', background: '#0e0d0b' }}>
      <Img src={staticFile(`img/${shot.asset.file}`)} style={{
        width: '100%', height: '100%', objectFit: 'cover',
        transform: `scale(${scale})`,
        filter: GRADE_FILTER.replace('0.97', String(0.97 * dim)),
      }} />
    </AbsoluteFill>
  );
};

const MatteBg: React.FC = () => (
  <AbsoluteFill style={{
    background: 'radial-gradient(ellipse at 50% 42%, #1d1a15 0%, #12100d 62%, #0b0a09 100%)',
  }} />
);

const CreditEl: React.FC<{ el: El }> = ({ el }) => {
  const frame = useCurrentFrame();
  return (
    <div style={{
      ...box(el), background: 'rgba(10,11,13,0.72)', borderRadius: 2,
      display: 'flex', alignItems: 'center', justifyContent: 'center',
      ...FONT_CSS.garamond400, fontSize: el.fontSize, color: MUTED, letterSpacing: 0.6,
      opacity: elOpacity(frame, el, 6, 4),
    }}>{el.text}</div>
  );
};

function useLayout(shot: ShotData) {
  const { width, height, fps } = useVideoConfig();
  return useMemo(
    () => layoutShot(shot as any, { width, height, fps }) as { elements: El[] },
    [shot, width, height, fps],
  );
}

function pick(elements: El[], kind: string, role?: string) {
  return elements.find((e) => e.kind === kind && (role === undefined || e.role === role));
}
function pickAll(elements: El[], kind: string) {
  return elements.filter((e) => e.kind === kind);
}

/* ------------------------------- templates ------------------------------- */

export const PhotoFull: React.FC<{ shot: ShotData }> = ({ shot }) => {
  const { elements } = useLayout(shot);
  const caption = pick(elements, 'text', 'caption');
  const plate = elements.find((e) => e.id.endsWith(':caption-plate'));
  const credit = pick(elements, 'credit');
  return (
    <AbsoluteFill>
      <PhotoBg shot={shot} />
      {plate ? <PlateEl el={plate} radius={6} /> : null}
      {caption ? <TextEl el={caption} color={GOLD} align="center" letterSpacing={caption.fontSize ? caption.fontSize * 0.1 : 0} /> : null}
      {credit ? <CreditEl el={credit} /> : null}
    </AbsoluteFill>
  );
};

export const PhotoCard: React.FC<{ shot: ShotData }> = ({ shot }) => {
  const { elements } = useLayout(shot);
  const plate = elements.find((e) => e.id.endsWith(':card-plate'));
  const title = pick(elements, 'text', 'card-title');
  const sub = pick(elements, 'text', 'card-subline');
  const credit = pick(elements, 'credit');
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const y = title ? interpolate(frame, [title.frames.from, title.frames.from + 8], [10, 0], {
    easing: easeOut, extrapolateLeft: 'clamp', extrapolateRight: 'clamp',
  }) : 0;
  return (
    <AbsoluteFill>
      <PhotoBg shot={shot} />
      {plate ? <PlateEl el={plate} /> : null}
      <div style={{ position: 'absolute', inset: 0, transform: `translateY(${y}px)` }}>
        {title ? <TextEl el={title} shadow /> : null}
        {sub ? <TextEl el={sub} color={MUTED} shadow /> : null}
      </div>
      {credit ? <CreditEl el={credit} /> : null}
    </AbsoluteFill>
  );
};

export const DocPage: React.FC<{ shot: ShotData }> = ({ shot }) => {
  const { elements } = useLayout(shot);
  const doc = pick(elements, 'doc');
  const band = pick(elements, 'band');
  const caption = pick(elements, 'text', 'caption');
  const plate = elements.find((e) => e.id.endsWith(':caption-plate'));
  const credit = pick(elements, 'credit');
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const dur = Math.max(1, Math.round(shot.duration_s * fps));
  const p = interpolate(frame, [0, dur], [0, 1], { easing: easeInOut, extrapolateRight: 'clamp' });
  const b = shot.props.band;
  return (
    <AbsoluteFill style={{ background: '#0e0d0b' }}>
      {doc && shot.asset ? (
        <div style={{
          ...box(doc), transform: `scale(${1 + 0.05 * p})`,
          boxShadow: '0 10px 60px rgba(0,0,0,0.6)', overflow: 'hidden',
        }}>
          <Img src={staticFile(`img/${shot.asset.file}`)} style={{
            width: '100%', height: '100%', objectFit: 'fill', filter: GRADE_FILTER,
          }} />
          {band && b ? (
            <div style={{
              position: 'absolute',
              left: `${b.x0 * 100}%`, top: `${b.y0 * 100}%`,
              width: `${(b.x1 - b.x0) * 100}%`, height: `${(b.y1 - b.y0) * 100}%`,
              background: 'rgba(201,170,115,0.30)',
              border: `${Math.max(2, doc.bbox.h * 0.004)}px solid rgba(201,170,115,0.95)`,
              boxSizing: 'border-box', opacity: elOpacity(frame, band, 8, 5),
            }} />
          ) : null}
        </div>
      ) : null}
      {plate ? <PlateEl el={plate} radius={6} /> : null}
      {caption ? <TextEl el={caption} color={GOLD} align="center" letterSpacing={caption.fontSize ? caption.fontSize * 0.1 : 0} /> : null}
      {credit ? <CreditEl el={credit} /> : null}
    </AbsoluteFill>
  );
};

export const MapShot: React.FC<{ shot: ShotData }> = ({ shot }) => {
  const { elements } = useLayout(shot);
  const plate = elements.find((e) => e.id.endsWith(':label-plate'));
  const label = pick(elements, 'text', 'label');
  const pathEl = pick(elements, 'path');
  const credit = pick(elements, 'credit');
  const frame = useCurrentFrame();
  const { width, height, fps } = useVideoConfig();
  const pts: [number, number][] = (shot.props.path?.points ?? []).map(
    ([x, y]: [number, number]) => [x * width, y * height] as [number, number],
  );
  let pathNode: React.ReactNode = null;
  if (pathEl && pts.length > 1) {
    const total = pts.reduce((a, pt, i) => (i === 0 ? 0 : a + Math.hypot(pt[0] - pts[i - 1][0], pt[1] - pts[i - 1][1])), 0);
    const prog = interpolate(frame, [pathEl.frames.from, pathEl.frames.to], [0, 1], {
      easing: easeInOut, extrapolateLeft: 'clamp', extrapolateRight: 'clamp',
    });
    let walked = 0;
    let dot = pts[pts.length - 1];
    for (let i = 1; i < pts.length; i++) {
      const seg = Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]);
      if (walked + seg >= prog * total) {
        const t = seg === 0 ? 0 : (prog * total - walked) / seg;
        dot = [pts[i - 1][0] + (pts[i][0] - pts[i - 1][0]) * t, pts[i - 1][1] + (pts[i][1] - pts[i - 1][1]) * t];
        break;
      }
      walked += seg;
    }
    const d = `M ${pts.map((pt) => pt.join(' ')).join(' L ')}`;
    pathNode = (
      <svg style={{ position: 'absolute', inset: 0 }} width={width} height={height}>
        <path d={d} fill="none" stroke="rgba(201,170,115,0.35)" strokeWidth={7} strokeLinecap="round"
          strokeDasharray={total} strokeDashoffset={total * (1 - prog)} />
        <path d={d} fill="none" stroke={GOLD} strokeWidth={2.6} strokeLinecap="round"
          strokeDasharray={total} strokeDashoffset={total * (1 - prog)} />
        <circle cx={dot[0]} cy={dot[1]} r={13} fill="rgba(201,170,115,0.30)" />
        <circle cx={dot[0]} cy={dot[1]} r={5.5} fill={GOLD} />
      </svg>
    );
  }
  return (
    <AbsoluteFill>
      <PhotoBg shot={shot} dim={0.92} />
      {pathNode}
      {plate ? <PlateEl el={plate} /> : null}
      {label ? <TextEl el={label} color={GOLD} letterSpacing={label.fontSize ? label.fontSize * 0.08 : 0} /> : null}
      {credit ? <CreditEl el={credit} /> : null}
    </AbsoluteFill>
  );
};

function formatCount(target: number, progress: number) {
  const v = Math.round(target * progress);
  return v.toLocaleString('en-US');
}

export const NumberCard: React.FC<{ shot: ShotData }> = ({ shot }) => {
  const { elements } = useLayout(shot);
  const value = pick(elements, 'text', 'value');
  const label = pick(elements, 'text', 'value-label');
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  let valueText = value?.text ?? '';
  const v = shot.props.value;
  if (value && v?.count) {
    const m = /^(\D*)([\d,]+(?:\.\d+)?)(.*)$/.exec(v.text);
    if (m) {
      const target = parseFloat(m[2].replace(/,/g, ''));
      const prog = interpolate(frame, [value.frames.from, value.frames.from + Math.round((v.reveal[1] - v.reveal[0]) * fps)], [0, 1], {
        easing: easeOut, extrapolateLeft: 'clamp', extrapolateRight: 'clamp',
      });
      valueText = `${m[1]}${formatCount(target, prog)}${m[3]}`;
    }
  }
  return (
    <AbsoluteFill>
      <MatteBg />
      {value ? (
        <div style={{
          ...box(value), ...FONT_CSS.playfair900, fontSize: value.fontSize, color: GOLD,
          lineHeight: `${(value.fontSize ?? 100) * LINE_HEIGHT.playfair900}px`,
          textAlign: 'center', opacity: elOpacity(frame, value),
        }}>{valueText}</div>
      ) : null}
      {label ? <TextEl el={label} color={INK} align="center" letterSpacing={label.fontSize ? label.fontSize * 0.06 : 0} /> : null}
    </AbsoluteFill>
  );
};

export const QuoteCard: React.FC<{ shot: ShotData }> = ({ shot }) => {
  const { elements } = useLayout(shot);
  const plate = elements.find((e) => e.id.endsWith(':quote-plate'));
  const quote = pick(elements, 'text', 'quote');
  const attr = pick(elements, 'text', 'attribution');
  const credit = pick(elements, 'credit');
  return (
    <AbsoluteFill>
      {shot.asset ? <PhotoBg shot={shot} dim={0.8} /> : <MatteBg />}
      {plate ? <PlateEl el={plate} radius={8} /> : null}
      {quote ? <TextEl el={quote} color={INK} /> : null}
      {attr ? <TextEl el={attr} color={GOLD} align="right" letterSpacing={attr.fontSize ? attr.fontSize * 0.08 : 0} /> : null}
      {credit ? <CreditEl el={credit} /> : null}
    </AbsoluteFill>
  );
};

export const KineticStatement: React.FC<{ shot: ShotData }> = ({ shot }) => {
  const { elements } = useLayout(shot);
  const plate = elements.find((e) => e.id.endsWith(':statement-plate'));
  const st = pick(elements, 'text', 'statement');
  const credit = pick(elements, 'credit');
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const groups: { text: string; at: number }[] = shot.props.statement?.groups ?? [];
  const words = (st?.text ?? '').split(/\s+/).filter(Boolean);
  const groupOf: number[] = [];
  if (groups.length) {
    let gi = 0;
    let acc = '';
    for (const w of words) {
      acc = acc ? `${acc} ${w}` : w;
      groupOf.push(gi);
      if (acc === groups[gi]?.text) { gi = Math.min(gi + 1, groups.length - 1); acc = ''; }
    }
  }
  return (
    <AbsoluteFill>
      {shot.asset ? <PhotoBg shot={shot} dim={0.8} /> : <MatteBg />}
      {plate ? <PlateEl el={plate} radius={8} /> : null}
      {st ? (
        <div style={{
          ...box(st), display: 'flex', flexWrap: 'wrap', justifyContent: 'center',
          alignContent: 'center', columnGap: '0.32em',
          ...FONT_CSS.playfair700, fontSize: st.fontSize, color: INK,
          lineHeight: `${(st.fontSize ?? 50) * LINE_HEIGHT.playfair700}px`,
          textShadow: '0 2px 12px rgba(0,0,0,0.8)', textAlign: 'center',
        }}>
          {words.map((w, i) => {
            const g = groups.length ? groups[groupOf[i]] : null;
            const at = g ? Math.round(g.at * fps) : st.frames.from + Math.round((st.frames.to - st.frames.from) * (words.length <= 1 ? 0 : i / (words.length - 1)));
            const o = interpolate(frame, [at, at + 7], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
            const outO = interpolate(frame, [st.frames.to - 5, st.frames.to], [1, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
            return <span key={i} style={{ opacity: o * outO }}>{w}</span>;
          })}
        </div>
      ) : null}
      {credit ? <CreditEl el={credit} /> : null}
    </AbsoluteFill>
  );
};

export const EndCard: React.FC<{ shot: ShotData }> = ({ shot }) => {
  const { elements } = useLayout(shot);
  const kicker = pick(elements, 'text', 'kicker');
  const title = pick(elements, 'text', 'endcard-title');
  const sub = pick(elements, 'text', 'endcard-subline');
  return (
    <AbsoluteFill>
      <MatteBg />
      {kicker ? <TextEl el={kicker} color={GOLD} align="center" letterSpacing={6} /> : null}
      {title ? <TextEl el={title} align="center" /> : null}
      {sub ? <TextEl el={sub} color={MUTED} align="center" /> : null}
    </AbsoluteFill>
  );
};

export const TEMPLATES: Record<string, React.FC<{ shot: ShotData }>> = {
  PhotoFull, PhotoCard, DocPage, MapShot, NumberCard, QuoteCard, KineticStatement, EndCard,
};

export const FrozenShot: React.FC<{ shot: ShotData }> = ({ shot }) => {
  const C = TEMPLATES[shot.template];
  if (!C) throw new Error(`unknown template ${shot.template}`);
  return <C shot={shot} />;
};
