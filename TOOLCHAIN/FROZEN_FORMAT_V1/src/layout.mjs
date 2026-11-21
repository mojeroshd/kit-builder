// FROZEN FORMAT v1 — deterministic layout engine.
//
// This module is the ONLY place where element geometry is decided. The
// Remotion templates (templates.tsx) render exactly what layoutShot()
// returns, and tools/build_manifest.mjs runs the same functions to produce
// the render-log manifest. If the two ever disagree, the manifest check
// fails — by construction they cannot, because there is one code path.
//
// Hard limits live in limits.json (mirrored in limits.mjs). A prop that
// violates a limit THROWS here: the render fails, nothing silently
// overflows, clips or overlaps.

import { LIMITS } from './limits.mjs';
import { FONT_METRICS } from './font-metrics.mjs';

export class LimitError extends Error {}

const G = LIMITS.global;

export function measureText(text, fontKey, fontSize, letterSpacing = 0) {
  const m = FONT_METRICS[fontKey];
  if (!m) throw new LimitError(`unknown font key ${fontKey}`);
  let w = 0;
  for (const ch of text) {
    const cw = m.widths[ch];
    if (cw === undefined) throw new LimitError(`unmeasured char ${JSON.stringify(ch)} in ${fontKey}`);
    w += (cw / 1000) * fontSize;
  }
  if (text.length > 1) w += letterSpacing * (text.length - 1);
  return w * G.width_safety_factor;
}

export function wrapText(text, fontKey, fontSize, maxWidth, letterSpacing = 0) {
  const words = text.split(/\s+/).filter(Boolean);
  const lines = [];
  let line = '';
  for (const word of words) {
    const trial = line ? `${line} ${word}` : word;
    if (measureText(trial, fontKey, fontSize, letterSpacing) <= maxWidth || !line) {
      line = trial;
    } else {
      lines.push(line);
      line = word;
    }
  }
  if (line) lines.push(line);
  // A single word wider than maxWidth can never fit.
  for (const l of lines) {
    if (measureText(l, fontKey, fontSize, letterSpacing) > maxWidth) return null;
  }
  // Rebalance (pilot iteration -03): a multi-line wrap may not strand a
  // single word on the last line when a word can be pulled down from
  // the line above — orphan lines read as broken typography, and in
  // word-by-word reveal a stranded word sits alone on screen.
  while (lines.length > 1) {
    const lastWords = lines[lines.length - 1].split(/\s+/).filter(Boolean);
    if (lastWords.length !== 1) break;
    const prevWords = lines[lines.length - 2].split(/\s+/).filter(Boolean);
    if (prevWords.length < 2) break;
    const moved = prevWords[prevWords.length - 1];
    const trialLast = `${moved} ${lines[lines.length - 1]}`;
    if (measureText(trialLast, fontKey, fontSize, letterSpacing) > maxWidth) break;
    lines[lines.length - 2] = prevWords.slice(0, -1).join(' ');
    lines[lines.length - 1] = trialLast;
  }
  return lines;
}

// Shrink from startSize to minSize until the text wraps within maxLines.
// Throws LimitError when it cannot fit — a hard-limit failure, by design.
export function fitText(text, { fontKey, startSize, minSize, maxWidth, maxLines, letterSpacing = 0 }) {
  const lh = FONT_METRICS[fontKey].line_height;
  for (let size = startSize; size >= minSize; size -= 1) {
    const lines = wrapText(text, fontKey, size, maxWidth, letterSpacing);
    if (lines && lines.length <= maxLines) {
      const width = Math.max(...lines.map((l) => measureText(l, fontKey, size, letterSpacing)));
      return { size, lines, width, height: lines.length * size * lh, lineHeight: size * lh };
    }
  }
  throw new LimitError(
    `text does not fit: ${JSON.stringify(text.slice(0, 40))}… font=${fontKey} maxWidth=${Math.round(maxWidth)} maxLines=${maxLines} minSize=${minSize}`,
  );
}

function wordCount(text) {
  // A "word" for reading-time purposes is a token containing a letter or
  // a digit — a standalone dash or bullet is punctuation, not reading.
  return text.split(/\s+/).filter((t) => /[\p{L}\p{N}]/u.test(t)).length;
}

// Every text prop carries {text, reveal:[startS,endS], out:outS} in
// shot-local seconds. The hold rule (STAGE_RULES D6) is enforced here.
function textWindow(shot, prop, label) {
  if (!prop || typeof prop.text !== 'string' || !prop.text.trim()) {
    throw new LimitError(`${shot.shot_id}: ${label} missing text`);
  }
  const [rs, re] = prop.reveal ?? [];
  const out = prop.out;
  if (!(rs >= 0 && re > rs && out > re && out <= shot.duration_s + 1e-6)) {
    throw new LimitError(`${shot.shot_id}: ${label} bad window reveal=${prop.reveal} out=${out} dur=${shot.duration_s}`);
  }
  const need = Math.max(G.min_hold_s, wordCount(prop.text) / G.hold_words_per_second);
  if (out - re < need - 1e-6) {
    throw new LimitError(`${shot.shot_id}: ${label} hold ${round2(out - re)}s < required ${round2(need)}s (D6)`);
  }
  return { rs, re, out };
}

const round2 = (x) => Math.round(x * 100) / 100;

function frames(fps, rs, out) {
  return { from: Math.round(rs * fps), to: Math.round(out * fps) };
}

function baseEnv(env) {
  const { width: W, height: H } = env;
  const s = H / 1080; // design scale: limits are stated at 1080p
  const safe = {
    x: W * G.safe_margin_x_frac,
    y: H * G.safe_margin_top_frac,
    w: W * (1 - 2 * G.safe_margin_x_frac),
    h: H * (1 - G.safe_margin_top_frac - G.safe_margin_bottom_frac),
  };
  safe.right = safe.x + safe.w;
  safe.bottom = safe.y + safe.h;
  return { W, H, s, safe };
}

// The credit sits bottom-LEFT on its own plate (owner style ruling,
// pilot iteration -02: the earlier channel style — bottom-left with a
// gold rule — beat the pilot's bottom-right strip). Pilot iteration
// -03 (owner ruling on the -02 samples): the gold rule is a VERTICAL
// bar at the LEFT edge of the credit text, inside the plate — not the
// horizontal line above the text that -02 shipped. The rule geometry
// is part of the credit element's box so the manifest and the render
// describe the same pixels.
function creditElement(shot, ctx, elements) {
  if (!shot.credit) return null;
  const { W, H, s, safe } = ctx;
  const size = LIMITS.global.credit_font_px_at_1080 * s;
  const padX = 18 * s;
  const padY = 9 * s;
  const barW = 3 * s;
  const barGap = 12 * s;
  const textH = size * FONT_METRICS.garamond400.line_height;
  const textW = measureText(shot.credit, 'garamond400', size, 0.6 * s);
  const w = padX + barW + barGap + textW + padX;
  const h = textH + 2 * padY;
  const el = {
    id: `${shot.shot_id}:credit`,
    shot_id: shot.shot_id,
    kind: 'credit',
    text: shot.credit,
    fontKey: 'garamond400',
    fontSize: round2(size),
    plate: true,
    rule: { w: round2(barW), h: round2(textH), gap: round2(barGap), padX: round2(padX), padY: round2(padY), side: 'left' },
    bbox: { x: round2(safe.x), y: round2(H - H * G.credit_bottom_frac - h), w: round2(w), h: round2(h) },
    frames: frames(ctx.fps, 0.15, shot.duration_s - 0.1),
  };
  elements.push(el);
  return el;
}

// A bottom-centre caption plate (PhotoFull / DocPage). When a credit chip
// exists, the caption width is capped so the two can never touch; when a
// long credit leaves no room beside it, the caption stacks ABOVE the
// credit strip instead (still inside the safe area, never overlapping).
function captionPlate(shot, ctx, elements, prop, label, lim) {
  const { W, H, s } = ctx;
  const credit = elements.find((e) => e.kind === 'credit');
  const win = textWindow(shot, prop, label);
  const fitArgs = (maxWidth) => ({
    fontKey: 'garamond700',
    startSize: lim.caption_font_px_at_1080 * s,
    minSize: lim.caption_min_font_px_at_1080 * s,
    maxWidth,
    maxLines: 1,
    letterSpacing: 0.1 * lim.caption_font_px_at_1080 * s,
  });
  let maxW = ctx.safe.w * 0.8;
  let stacked = false;
  if (credit) {
    // credit is bottom-left: the centred caption's left edge must clear
    // the credit's right edge by 16px@scale
    const allowedLeft = credit.bbox.x + credit.bbox.w + 16 * s;
    maxW = Math.min(maxW, 2 * (W / 2 - allowedLeft));
  }
  let fit = null;
  try {
    fit = fitText(prop.text, fitArgs(maxW));
  } catch {
    fit = null;
  }
  if (!fit) {
    if (!credit) throw new LimitError(`${shot.shot_id}: caption does not fit the safe width`);
    stacked = true;
    fit = fitText(prop.text, fitArgs(ctx.safe.w * 0.8)); // throws if it truly cannot fit
  }
  const padX = 24 * s;
  const padY = 13 * s;
  const plateW = fit.width + 2 * padX;
  const plateH = fit.height + 2 * padY;
  const plateX = (W - plateW) / 2;
  const plateY = stacked
    ? credit.bbox.y - 10 * s - plateH
    : H - H * G.safe_margin_bottom_frac - plateH;
  const plate = {
    id: `${shot.shot_id}:${label}-plate`, shot_id: shot.shot_id, kind: 'plate', plate: true,
    bbox: { x: round2(plateX), y: round2(plateY), w: round2(plateW), h: round2(plateH) },
    frames: frames(ctx.fps, Math.max(0, win.rs - 0.15), win.out),
  };
  const text = {
    id: `${shot.shot_id}:${label}`, shot_id: shot.shot_id, kind: 'text', role: label,
    text: prop.text, fontKey: 'garamond700', fontSize: round2(fit.size), plate: true,
    bbox: { x: round2(plateX + padX), y: round2(plateY + padY), w: round2(fit.width), h: round2(fit.height) },
    frames: frames(ctx.fps, win.rs, win.out),
  };
  elements.push(plate, text);
  return text;
}

function requireAsset(shot, templates) {
  if (!shot.asset || !shot.asset.file) throw new LimitError(`${shot.shot_id}: ${templates} requires an asset`);
}

export function layoutShot(shot, env) {
  const ctx = { ...baseEnv(env), fps: env.fps };
  const { W, H, s, safe } = ctx;
  const L = LIMITS.templates[shot.template];
  if (!L) throw new LimitError(`${shot.shot_id}: unknown template ${shot.template}`);
  const elements = [];
  const full = { x: 0, y: 0, w: W, h: H };
  const allFrames = frames(env.fps, 0, shot.duration_s);
  // Credit first: caption/card geometry depends on where the credit sits.
  const credit = creditElement(shot, ctx, elements);

  switch (shot.template) {
    case 'PhotoFull': {
      requireAsset(shot, 'PhotoFull');
      elements.push({ id: `${shot.shot_id}:photo`, shot_id: shot.shot_id, kind: 'photo', bbox: full, frames: allFrames, plate: false });
      if (shot.props.caption) captionPlate(shot, ctx, elements, shot.props.caption, 'caption', L);
      break;
    }
    case 'PhotoCard': {
      requireAsset(shot, 'PhotoCard');
      elements.push({ id: `${shot.shot_id}:photo`, shot_id: shot.shot_id, kind: 'photo', bbox: full, frames: allFrames, plate: false });
      const card = shot.props.card;
      if (!card) throw new LimitError(`${shot.shot_id}: PhotoCard requires props.card`);
      const side = card.side ?? (credit ? 'right' : 'left');
      if (side === 'left' && credit) {
        throw new LimitError(`${shot.shot_id}: card side=left collides with the bottom-left credit zone; use right`);
      }
      const win = textWindow(shot, { text: card.title, reveal: card.reveal, out: card.out }, 'card');
      const cardW = Math.min(W * L.card_width_frac, safe.w);
      const pad = 20 * s;
      const titleFit = fitText(card.title, {
        fontKey: 'playfair700', startSize: L.title_font_px_at_1080 * s, minSize: L.title_min_font_px_at_1080 * s,
        maxWidth: cardW - 2 * pad, maxLines: L.title_max_lines,
      });
      let subFit = null;
      if (card.subline) {
        textWindow(shot, { text: card.subline, reveal: card.reveal, out: card.out }, 'card-subline');
        subFit = fitText(card.subline, {
          fontKey: 'garamond400i', startSize: L.subline_font_px_at_1080 * s, minSize: 26 * s,
          maxWidth: cardW - 2 * pad, maxLines: 1,
        });
      }
      const ruleH = 3 * s;
      const gap1 = 10 * s;
      const gap2 = 6 * s;
      const cardH = pad * 2 + ruleH + gap1 + titleFit.height + (subFit ? gap2 + subFit.height : 0);
      const cardX = side === 'left' ? safe.x : W - safe.x - cardW;
      let cardY = H - H * G.safe_margin_bottom_frac - cardH;
      // A long credit can reach under a bottom-anchored card (pilot
      // -02: B6_C4's 84-char credit overlapped the card subline).
      // Construction fix: when the credit's box would intersect the
      // card's, the card stacks above the credit zone.
      if (credit) {
        const cb = credit.bbox;
        const xOverlap = cb.x + cb.w > cardX && cb.x < cardX + cardW;
        const yOverlap = cb.y < cardY + cardH && cb.y + cb.h > cardY;
        if (xOverlap && yOverlap) {
          cardY = cb.y - 16 * s - cardH;
          if (cardY < safe.y) {
            throw new LimitError(`${shot.shot_id}: card cannot clear the credit zone inside the safe area`);
          }
        }
      }
      elements.push({
        id: `${shot.shot_id}:card-plate`, shot_id: shot.shot_id, kind: 'plate', plate: true,
        bbox: { x: round2(cardX), y: round2(cardY), w: round2(cardW), h: round2(cardH) },
        frames: frames(env.fps, Math.max(0, win.rs - 0.15), win.out),
      });
      elements.push({
        id: `${shot.shot_id}:card-title`, shot_id: shot.shot_id, kind: 'text', role: 'card-title',
        text: card.title, fontKey: 'playfair700', fontSize: round2(titleFit.size), plate: true,
        bbox: { x: round2(cardX + pad), y: round2(cardY + pad + ruleH + gap1), w: round2(titleFit.width), h: round2(titleFit.height) },
        frames: frames(env.fps, win.rs, win.out),
      });
      if (subFit) {
        elements.push({
          id: `${shot.shot_id}:card-subline`, shot_id: shot.shot_id, kind: 'text', role: 'card-subline',
          text: card.subline, fontKey: 'garamond400i', fontSize: round2(subFit.size), plate: true,
          bbox: {
            x: round2(cardX + pad),
            y: round2(cardY + pad + ruleH + gap1 + titleFit.height + gap2),
            w: round2(subFit.width), h: round2(subFit.height),
          },
          frames: frames(env.fps, win.rs, win.out),
        });
      }
      break;
    }
    case 'DocPage': {
      requireAsset(shot, 'DocPage');
      const aspect = shot.props.docAspect;
      if (!(aspect > 0)) throw new LimitError(`${shot.shot_id}: DocPage requires props.docAspect (w/h)`);
      const hasCaption = !!shot.props.caption;
      // Optional excerpt crop (pilot iteration -04): a normalized rect
      // of the source page that IS the presented document view. The
      // owner's rule: the push-in zoom lands on the document's CENTER
      // — never re-aimed at an off-center focus rect — so where the
      // spoken lines are not at the page centre, the DATA crops the
      // page to an excerpt whose centre is those lines, and focus /
      // band coordinates are read in the cropped view's coordinates.
      let crop = null;
      if (shot.props.crop) {
        const c = shot.props.crop;
        for (const k of ['x0', 'y0', 'x1', 'y1']) {
          if (!(c[k] >= 0 && c[k] <= 1)) throw new LimitError(`${shot.shot_id}: crop ${k} out of [0,1]`);
        }
        if (!(c.x1 > c.x0 && c.y1 > c.y0)) throw new LimitError(`${shot.shot_id}: degenerate crop`);
        crop = { x0: c.x0, y0: c.y0, x1: c.x1, y1: c.y1 };
      }
      const viewAspect = crop ? aspect * ((crop.x1 - crop.x0) / (crop.y1 - crop.y0)) : aspect;
      // Optional push-in focus (pilot iteration -02): a normalized
      // rect of the VIEW (crop coordinates when a crop is set) naming
      // the lines the shot is about, so they are legible at
      // full-screen (the -01 Senate page rendered too small to read).
      // Since iteration -04 the focus no longer AIMS the zoom — the
      // zoom is centred on the document (below) — it only SIZES it:
      // the push-in is as deep as the focus rect needs, capped by the
      // credit zone.
      let focus = null;
      if (shot.props.focus) {
        const f = shot.props.focus;
        for (const k of ['x0', 'y0', 'x1', 'y1']) {
          if (!(f[k] >= 0 && f[k] <= 1)) throw new LimitError(`${shot.shot_id}: focus ${k} out of [0,1]`);
        }
        if (!(f.x1 > f.x0 && f.y1 > f.y0)) throw new LimitError(`${shot.shot_id}: degenerate focus`);
        focus = { x0: f.x0, y0: f.y0, x1: f.x1, y1: f.y1 };
      }
      // Credit-zone reservation (pilot iterations -03/-04): the
      // credit rect is inviolable. In -02 the B6_C2 push-in scaled
      // the page UNDER the credit plate and the translucent plate
      // washed out over the bright page — the credit read as
      // obscured. Neither the page's base box nor its push-in end
      // state may enter the credit rect (inflated by a margin).
      // Iteration -03 cleared the zone by shifting the zoom centre
      // RIGHT (cx ~1400 on B6_C2/B2_C9/B8_C1); the owner rejected
      // that outright — in the pre-pilot videos the zoom went to the
      // document's centre, and his screenshots showed the page slid
      // right with black at the left and the credit squeezed.
      // Iteration -04: the push-in scales about the VIEW CENTRE and
      // the centre never moves — `zoom` records the view centre
      // itself as (cx, cy). If the centred document would collide
      // with the zone, the zoom steps down; if the view cannot clear
      // it at any zoom, the document view scales down and placement
      // retries — it never shifts right.
      const creditRect = credit
        ? { x: credit.bbox.x - 8 * s, y: credit.bbox.y - 8 * s, w: credit.bbox.w + 16 * s, h: credit.bbox.h + 16 * s }
        : null;
      const rectsHit = (a, b) => a.x < b.x + b.w && a.x + a.w > b.x && a.y < b.y + b.h && a.y + a.h > b.y;
      const maxW = W * L.doc_max_width_frac;
      const maxH = H * (hasCaption ? 0.8 : L.doc_max_height_frac);
      let dw = 0, dh = 0, dx = 0, dy = 0, zoom = null;
      let viewScale = 1;
      while (true) {
        dw = maxW * viewScale;
        dh = dw / viewAspect;
        if (dh > maxH * viewScale) { dh = maxH * viewScale; dw = dh * viewAspect; }
        dx = (W - dw) / 2;
        dy = (hasCaption ? H * 0.46 : H / 2) - dh / 2;
        let clear = true;
        if (creditRect && rectsHit({ x: dx, y: dy, w: dw, h: dh }, creditRect)) {
          dy = creditRect.y - dh;
          if (dy < -dh * 0.5) clear = false;
        }
        zoom = null;
        if (clear && focus) {
          const fw = (focus.x1 - focus.x0) * dw;
          const fh = (focus.y1 - focus.y0) * dh;
          const zMax = Math.max(1, Math.min((W * 0.94) / fw, (H * 0.86) / fh, 3));
          const vcx = dx + dw / 2;
          const vcy = dy + dh / 2;
          let z = null;
          // Step down from zMax in 0.02 steps; z = 1.0 is ALWAYS a
          // candidate (a fixed 0.02 grid can step over it — parity).
          for (let zz = Math.floor(zMax * 100) / 100; ; zz = Math.round((zz - 0.02) * 100) / 100) {
            if (zz < 1) zz = 1;
            const foot = { x: vcx - (dw * zz) / 2, y: vcy - (dh * zz) / 2, w: dw * zz, h: dh * zz };
            if (!creditRect || !rectsHit(foot, creditRect)) { z = zz; break; }
            if (zz <= 1) break;
          }
          if (z === null) clear = false;
          else zoom = { z: round2(z), cx: round2(vcx), cy: round2(vcy) };
        }
        if (clear) break;
        if (viewScale <= 0.4) {
          throw new LimitError(`${shot.shot_id}: doc page cannot clear the credit zone at any view scale`);
        }
        viewScale = Math.round(viewScale * 0.95 * 1000) / 1000;
      }
      const docEl = {
        id: `${shot.shot_id}:doc`, shot_id: shot.shot_id, kind: 'doc', plate: false,
        bbox: { x: round2(dx), y: round2(dy), w: round2(dw), h: round2(dh) }, frames: allFrames,
        ...(crop ? { crop } : {}),
        ...(focus ? { focus } : {}),
        ...(zoom ? { zoom } : {}),
      };
      elements.push(docEl);
      if (shot.props.band) {
        const b = shot.props.band;
        for (const k of ['x0', 'y0', 'x1', 'y1']) {
          if (!(b[k] >= 0 && b[k] <= 1)) throw new LimitError(`${shot.shot_id}: band ${k} out of [0,1]`);
        }
        if (!(b.x1 > b.x0 && b.y1 > b.y0)) throw new LimitError(`${shot.shot_id}: degenerate band`);
        const bw = shot.props.bandWindow ?? { reveal: [0, 0.3], out: shot.duration_s };
        elements.push({
          id: `${shot.shot_id}:band`, shot_id: shot.shot_id, kind: 'band', plate: false,
          bbox: {
            x: round2(dx + b.x0 * dw), y: round2(dy + b.y0 * dh),
            w: round2((b.x1 - b.x0) * dw), h: round2((b.y1 - b.y0) * dh),
          },
          frames: frames(env.fps, bw.reveal[0], bw.out),
        });
      }
      if (hasCaption) captionPlate(shot, ctx, elements, shot.props.caption, 'caption', L);
      break;
    }
    case 'MapShot': {
      requireAsset(shot, 'MapShot');
      elements.push({ id: `${shot.shot_id}:map`, shot_id: shot.shot_id, kind: 'map', bbox: full, frames: allFrames, plate: false });
      const label = shot.props.label;
      if (label) {
      const win = textWindow(shot, label, 'label');
      const fit = fitText(label.text, {
        fontKey: 'garamond700', startSize: L.label_font_px_at_1080 * s, minSize: L.label_min_font_px_at_1080 * s,
        maxWidth: W * 0.5, maxLines: 1, letterSpacing: 0.08 * L.label_font_px_at_1080 * s,
      });
      const padX = 20 * s;
      const padY = 11 * s;
      elements.push({
        id: `${shot.shot_id}:label-plate`, shot_id: shot.shot_id, kind: 'plate', plate: true,
        bbox: { x: round2(safe.x), y: round2(safe.y), w: round2(fit.width + 2 * padX), h: round2(fit.height + 2 * padY) },
        frames: frames(env.fps, Math.max(0, win.rs - 0.15), win.out),
      });
      elements.push({
        id: `${shot.shot_id}:label`, shot_id: shot.shot_id, kind: 'text', role: 'label',
        text: label.text, fontKey: 'garamond700', fontSize: round2(fit.size), plate: true,
        bbox: { x: round2(safe.x + padX), y: round2(safe.y + padY), w: round2(fit.width), h: round2(fit.height) },
        frames: frames(env.fps, win.rs, win.out),
      });
      }
      if (shot.props.path) {
        const pw = shot.props.pathWindow ?? { reveal: [0, 1], out: shot.duration_s };
        elements.push({
          id: `${shot.shot_id}:path`, shot_id: shot.shot_id, kind: 'path', plate: false,
          bbox: full, frames: frames(env.fps, pw.reveal[0], pw.out),
        });
      }
      break;
    }
    case 'NumberCard': {
      // Pilot iteration -02 (owner ruling): a NumberCard carries a REAL
      // photo backing like every other shot — the -01 card floated on a
      // near-black matte and read as a black screen, and its empty 3.4 s
      // lead-in defeated blackdetect. Value + label sit on one plate.
      requireAsset(shot, 'NumberCard');
      elements.push({ id: `${shot.shot_id}:photo`, shot_id: shot.shot_id, kind: 'photo', bbox: full, frames: allFrames, plate: false });
      const v = shot.props.value;
      if (!v) throw new LimitError(`${shot.shot_id}: NumberCard requires props.value`);
      if (v.text.length > L.value_max_chars) throw new LimitError(`${shot.shot_id}: value over ${L.value_max_chars} chars`);
      const GATE = LIMITS.gates;
      let win;
      let anchors = null;
      if (v.steps) {
        // Pilot iteration -03: stepped values are REMOVED. The -02
        // Oakland card swapped $3,587 -> $4,906 -> $5,000 as discrete
        // cards at 0.6 s holds and the owner read it as a broken
        // counter ('the counter doesn't work'). Multi-value cards now
        // count CONTINUOUSLY through value.anchors.
        throw new LimitError(`${shot.shot_id}: value.steps was removed in format v1.2 — use value.anchors (continuous count)`);
      }
      if (v.anchors) {
        // Anchored count: the number rolls continuously and passes
        // each anchor value at its recorded time — the anchors are
        // the narration beats the count is synced to (set from ASR).
        if (!Array.isArray(v.anchors) || v.anchors.length < 2) {
          throw new LimitError(`${shot.shot_id}: value.anchors needs at least 2 anchors`);
        }
        anchors = v.anchors;
        let prevAt = -Infinity;
        for (let i = 0; i < anchors.length; i++) {
          const a = anchors[i];
          if (!(typeof a.value === 'number' && Number.isFinite(a.value))) {
            throw new LimitError(`${shot.shot_id}: anchor ${i} value is not a finite number`);
          }
          if (!(a.at >= 0 && a.at <= shot.duration_s)) {
            throw new LimitError(`${shot.shot_id}: anchor ${i} at=${a.at} outside the shot`);
          }
          if (a.at < prevAt) throw new LimitError(`${shot.shot_id}: anchor times not non-decreasing`);
          prevAt = a.at;
        }
        const m = /^(\D*)([\d,]+(?:\.\d+)?)(.*)$/.exec(v.text);
        if (!m) throw new LimitError(`${shot.shot_id}: cannot parse value text ${JSON.stringify(v.text)} for anchors`);
        const lastA = anchors[anchors.length - 1];
        const formatted = `${m[1]}${Math.round(lastA.value).toLocaleString('en-US')}${m[3]}`;
        if (formatted !== v.text) {
          throw new LimitError(`${shot.shot_id}: last anchor formats to ${formatted}, not props.value.text ${v.text}`);
        }
        if (!(v.out > lastA.at && v.out <= shot.duration_s + 1e-6)) {
          throw new LimitError(`${shot.shot_id}: value out must follow the last anchor`);
        }
        if (lastA.at - anchors[0].at < GATE.count_min_window_s - 1e-6) {
          throw new LimitError(`${shot.shot_id}: anchored count span ${round2(lastA.at - anchors[0].at)}s < ${GATE.count_min_window_s}s minimum (counter flicker rule)`);
        }
        // D6 for an anchored card: the card is on screen, counting,
        // from the first anchor; the whole span must satisfy the hold
        // and the final value must rest >= the static-first minimum.
        const need = Math.max(G.min_hold_s, wordCount(v.text) / G.hold_words_per_second);
        if (v.out - anchors[0].at < need - 1e-6) {
          throw new LimitError(`${shot.shot_id}: anchored value span ${round2(v.out - anchors[0].at)}s < required ${round2(need)}s (D6)`);
        }
        if (v.out - lastA.at < LIMITS.complexity.static_first_min_complete_s - 1e-6) {
          throw new LimitError(`${shot.shot_id}: final anchored value rests < ${LIMITS.complexity.static_first_min_complete_s}s (static-first)`);
        }
        win = { rs: anchors[0].at, re: anchors[0].at + 0.3, out: v.out };
      } else {
        win = textWindow(shot, v, 'value');
        if (v.count && win.re - win.rs < GATE.count_min_window_s - 1e-6) {
          throw new LimitError(`${shot.shot_id}: count window ${round2(win.re - win.rs)}s < ${GATE.count_min_window_s}s minimum (counter flicker rule)`);
        }
      }
      const fit = fitText(v.text, {
        fontKey: 'playfair900', startSize: L.value_font_px_at_1080 * s, minSize: L.value_min_font_px_at_1080 * s,
        maxWidth: safe.w * 0.92, maxLines: 1,
      });
      const vx = (W - fit.width) / 2;
      const vy = H * 0.44 - fit.height / 2;
      let labelFit = null;
      let labelWin = null;
      if (shot.props.label) {
        labelWin = textWindow(shot, shot.props.label, 'value-label');
        labelFit = fitText(shot.props.label.text, {
          fontKey: 'garamond400', startSize: L.label_font_px_at_1080 * s, minSize: 28 * s,
          maxWidth: safe.w * 0.8, maxLines: 1, letterSpacing: 0.06 * L.label_font_px_at_1080 * s,
        });
      }
      const padX = 34 * s;
      const padY = 22 * s;
      const labelGap = labelFit ? 20 * s : 0;
      const blockW = Math.max(fit.width, labelFit ? labelFit.width : 0);
      const blockH = fit.height + labelGap + (labelFit ? labelFit.height : 0);
      const plateFrom = Math.min(win.rs, labelWin ? labelWin.rs : win.rs);
      elements.push({
        id: `${shot.shot_id}:value-plate`, shot_id: shot.shot_id, kind: 'plate', plate: true,
        bbox: {
          x: round2((W - blockW) / 2 - padX), y: round2(vy - padY),
          w: round2(blockW + 2 * padX), h: round2(blockH + 2 * padY),
        },
        frames: frames(env.fps, Math.max(0, plateFrom - 0.15), win.out),
      });
      elements.push({
        id: `${shot.shot_id}:value`, shot_id: shot.shot_id, kind: 'text', role: 'value',
        text: v.text, fontKey: 'playfair900', fontSize: round2(fit.size), plate: true,
        bbox: { x: round2(vx), y: round2(vy), w: round2(fit.width), h: round2(fit.height) },
        frames: frames(env.fps, win.rs, win.out),
        ...(anchors ? { anchors: anchors.map((a) => ({ value: a.value, at: a.at })) } : {}),
      });
      if (labelFit && labelWin) {
        elements.push({
          id: `${shot.shot_id}:value-label`, shot_id: shot.shot_id, kind: 'text', role: 'value-label',
          text: shot.props.label.text, fontKey: 'garamond400', fontSize: round2(labelFit.size), plate: true,
          bbox: { x: round2((W - labelFit.width) / 2), y: round2(vy + fit.height + labelGap), w: round2(labelFit.width), h: round2(labelFit.height) },
          frames: frames(env.fps, labelWin.rs, labelWin.out),
        });
      }
      break;
    }
    case 'QuoteCard': {
      if (shot.asset) {
        elements.push({ id: `${shot.shot_id}:photo`, shot_id: shot.shot_id, kind: 'photo', bbox: full, frames: allFrames, plate: false });
      } else {
        elements.push({ id: `${shot.shot_id}:matte`, shot_id: shot.shot_id, kind: 'matte', bbox: full, frames: allFrames, plate: false });
      }
      const q = shot.props.quote;
      if (!q) throw new LimitError(`${shot.shot_id}: QuoteCard requires props.quote`);
      if (q.text.length > L.quote_max_chars) throw new LimitError(`${shot.shot_id}: quote over ${L.quote_max_chars} chars`);
      const win = textWindow(shot, q, 'quote');
      const blockW = W * L.block_width_frac;
      const fit = fitText(q.text, {
        fontKey: 'garamond400i', startSize: L.quote_font_px_at_1080 * s, minSize: L.quote_min_font_px_at_1080 * s,
        maxWidth: blockW, maxLines: 6,
      });
      let attrFit = null;
      let attrH = 0;
      if (shot.props.attribution) {
        const a = shot.props.attribution;
        if (a.text.length > L.attribution_max_chars) throw new LimitError(`${shot.shot_id}: attribution over limit`);
        attrFit = fitText(a.text, {
          fontKey: 'garamond700', startSize: L.attribution_font_px_at_1080 * s, minSize: 24 * s,
          maxWidth: blockW, maxLines: 1, letterSpacing: 0.08 * L.attribution_font_px_at_1080 * s,
        });
        attrH = 14 * s + attrFit.height;
      }
      const totalH = fit.height + attrH;
      const by = H * 0.47 - totalH / 2;
      if (shot.asset) {
        elements.push({
          id: `${shot.shot_id}:quote-plate`, shot_id: shot.shot_id, kind: 'plate', plate: true,
          bbox: { x: round2((W - blockW) / 2 - 26 * s), y: round2(by - 22 * s), w: round2(blockW + 52 * s), h: round2(totalH + 44 * s) },
          frames: frames(env.fps, Math.max(0, win.rs - 0.15), win.out),
        });
      }
      elements.push({
        id: `${shot.shot_id}:quote`, shot_id: shot.shot_id, kind: 'text', role: 'quote',
        text: q.text, fontKey: 'garamond400i', fontSize: round2(fit.size), plate: !!shot.asset,
        bbox: { x: round2((W - blockW) / 2), y: round2(by), w: round2(blockW), h: round2(fit.height) },
        frames: frames(env.fps, win.rs, win.out),
      });
      if (attrFit) {
        elements.push({
          id: `${shot.shot_id}:attribution`, shot_id: shot.shot_id, kind: 'text', role: 'attribution',
          text: shot.props.attribution.text, fontKey: 'garamond700', fontSize: round2(attrFit.size), plate: !!shot.asset,
          bbox: { x: round2((W + blockW) / 2 - attrFit.width), y: round2(by + fit.height + 14 * s), w: round2(attrFit.width), h: round2(attrFit.height) },
          frames: frames(env.fps, win.rs, win.out),
        });
      }
      break;
    }
    case 'KineticStatement': {
      // Pilot iteration -02 (owner ruling): a KineticStatement carries a
      // REAL photo backing — text-only shots on the near-black matte
      // read as black screens. The validator additionally rejects
      // generated-matte backings for this template.
      requireAsset(shot, 'KineticStatement');
      elements.push({ id: `${shot.shot_id}:photo`, shot_id: shot.shot_id, kind: 'photo', bbox: full, frames: allFrames, plate: false });
      const st = shot.props.statement;
      if (!st) throw new LimitError(`${shot.shot_id}: KineticStatement requires props.statement`);
      if (wordCount(st.text) > L.statement_max_words) {
        throw new LimitError(`${shot.shot_id}: statement over ${L.statement_max_words} words`);
      }
      if (st.text.length > L.statement_max_chars) {
        throw new LimitError(`${shot.shot_id}: statement over ${L.statement_max_chars} chars`);
      }
      let win;
      let wordTimes = null;
      if (st.words) {
        // Word-by-word mode (owner style ruling, iteration -02): the
        // statement is the narration sentence itself, each word
        // revealing at its ASR spoken time. D6's post-reveal hold does
        // not apply — the reading happens WITH the voice, word by word;
        // what is enforced instead: the words concatenate exactly to
        // the statement, times are non-decreasing inside the shot, and
        // the completed statement rests fully visible for at least the
        // static-first minimum before out.
        if (!Array.isArray(st.words) || !st.words.length) {
          throw new LimitError(`${shot.shot_id}: statement.words must be a non-empty array`);
        }
        const joined = st.words.map((w) => w.text).join(' ');
        if (joined !== st.text) {
          throw new LimitError(`${shot.shot_id}: statement words do not concatenate to the statement text`);
        }
        // Token integrity (pilot iteration -03): the renderer maps
        // data words to rendered tokens BY INDEX after splitting the
        // statement on whitespace. A data entry containing a space
        // (B6_C3 in -02: 'certificates" —' as one entry) silently
        // shifted every later word by one slot and left the LAST
        // token with no entry — it fell back to at=0 and was on
        // screen from the first frame ('not.' visible ~6.9 s before
        // it was spoken). Fail closed: exactly one entry per
        // rendered token, identical text, in order.
        const tokens = st.text.split(/\s+/).filter(Boolean);
        if (st.words.length !== tokens.length) {
          throw new LimitError(`${shot.shot_id}: statement.words has ${st.words.length} entries for ${tokens.length} rendered tokens — one entry per token, no multi-token entries`);
        }
        for (let i = 0; i < tokens.length; i++) {
          if (st.words[i].text !== tokens[i]) {
            throw new LimitError(`${shot.shot_id}: statement.words[${i}] ${JSON.stringify(st.words[i].text)} != rendered token ${JSON.stringify(tokens[i])}`);
          }
        }
        let prev = -Infinity;
        for (const w of st.words) {
          if (!(w.at >= 0 && w.at <= shot.duration_s)) {
            throw new LimitError(`${shot.shot_id}: word ${JSON.stringify(w.text)} at=${w.at} outside the shot`);
          }
          if (w.at < prev) throw new LimitError(`${shot.shot_id}: word times not non-decreasing`);
          prev = w.at;
        }
        const lastAt = st.words[st.words.length - 1].at;
        if (!(st.out > lastAt && st.out <= shot.duration_s + 1e-6)) {
          throw new LimitError(`${shot.shot_id}: statement out must follow the last word`);
        }
        if (st.out - (lastAt + 0.25) < LIMITS.complexity.static_first_min_complete_s - 1e-6) {
          throw new LimitError(`${shot.shot_id}: completed statement rests ${round2(st.out - lastAt - 0.25)}s < static-first minimum (word-by-word tail rule)`);
        }
        win = { rs: st.words[0].at, re: lastAt + 0.25, out: st.out };
        wordTimes = st.words.map((w) => ({ text: w.text, at: w.at }));
      } else {
        win = textWindow(shot, st, 'statement');
      }
      // Fit with the orphan rule (pilot iteration -03): no wrapped
      // line of a multi-line statement may hold a single word. Take
      // the largest fitting size whose wrap is clean; fail closed if
      // none is (the statement must be reworded).
      const hasOrphan = (f) => f.lines.length > 1
        && f.lines.some((ln) => ln.split(/\s+/).filter(Boolean).length === 1);
      let fit = fitText(st.text, {
        fontKey: 'playfair700', startSize: L.font_px_at_1080 * s, minSize: L.min_font_px_at_1080 * s,
        maxWidth: safe.w * 0.88, maxLines: 3,
      });
      while (fit && hasOrphan(fit) && fit.size > L.min_font_px_at_1080 * s) {
        try {
          fit = fitText(st.text, {
            fontKey: 'playfair700', startSize: fit.size - 1, minSize: L.min_font_px_at_1080 * s,
            maxWidth: safe.w * 0.88, maxLines: 3,
          });
        } catch { fit = null; }
      }
      if (!fit || hasOrphan(fit)) {
        throw new LimitError(`${shot.shot_id}: statement cannot be wrapped without an orphan line within the font floor`);
      }
      const by = H * 0.46 - fit.height / 2;
      elements.push({
        id: `${shot.shot_id}:statement-plate`, shot_id: shot.shot_id, kind: 'plate', plate: true,
        bbox: { x: round2((W - fit.width) / 2 - 28 * s), y: round2(by - 20 * s), w: round2(fit.width + 56 * s), h: round2(fit.height + 40 * s) },
        frames: frames(env.fps, Math.max(0, win.rs - 0.15), win.out),
      });
      elements.push({
        id: `${shot.shot_id}:statement`, shot_id: shot.shot_id, kind: 'text', role: 'statement',
        text: st.text, fontKey: 'playfair700', fontSize: round2(fit.size), plate: true,
        bbox: { x: round2((W - fit.width) / 2), y: round2(by), w: round2(fit.width), h: round2(fit.height) },
        frames: frames(env.fps, win.rs, win.out),
        lines: fit.lines,
        ...(wordTimes ? { wordTimes } : {}),
      });
      break;
    }
    case 'EndCard': {
      elements.push({ id: `${shot.shot_id}:matte`, shot_id: shot.shot_id, kind: 'matte', bbox: full, frames: allFrames, plate: false });
      const c = shot.props.card;
      if (!c) throw new LimitError(`${shot.shot_id}: EndCard requires props.card`);
      const win = textWindow(shot, { text: c.title, reveal: c.reveal, out: c.out }, 'endcard');
      const kicker = L.kicker_text;
      const kSize = 30 * s;
      const kW = measureText(kicker, 'garamond700', kSize, 6 * s);
      const kH = kSize * FONT_METRICS.garamond700.line_height;
      const tFit = fitText(c.title, {
        fontKey: 'playfair700', startSize: L.title_font_px_at_1080 * s, minSize: 40 * s,
        maxWidth: safe.w * 0.9, maxLines: 2,
      });
      let sFit = null;
      if (c.subline) {
        sFit = fitText(c.subline, {
          fontKey: 'garamond400i', startSize: L.subline_font_px_at_1080 * s, minSize: 27 * s,
          maxWidth: safe.w * 0.85, maxLines: 1,
        });
      }
      const gapK = 16 * s;
      const gapS = 14 * s;
      const totalH = kH + gapK + tFit.height + (sFit ? gapS + sFit.height : 0);
      let y = H * 0.47 - totalH / 2;
      elements.push({
        id: `${shot.shot_id}:kicker`, shot_id: shot.shot_id, kind: 'text', role: 'kicker',
        text: kicker, fontKey: 'garamond700', fontSize: round2(kSize), plate: false,
        bbox: { x: round2((W - kW) / 2), y: round2(y), w: round2(kW), h: round2(kH) },
        frames: frames(env.fps, win.rs, win.out),
      });
      y += kH + gapK;
      elements.push({
        id: `${shot.shot_id}:endcard-title`, shot_id: shot.shot_id, kind: 'text', role: 'endcard-title',
        text: c.title, fontKey: 'playfair700', fontSize: round2(tFit.size), plate: false,
        bbox: { x: round2((W - tFit.width) / 2), y: round2(y), w: round2(tFit.width), h: round2(tFit.height) },
        frames: frames(env.fps, win.rs, win.out),
      });
      if (sFit) {
        y += tFit.height + gapS;
        elements.push({
          id: `${shot.shot_id}:endcard-subline`, shot_id: shot.shot_id, kind: 'text', role: 'endcard-subline',
          text: c.subline, fontKey: 'garamond400i', fontSize: round2(sFit.size), plate: false,
          bbox: { x: round2((W - sFit.width) / 2), y: round2(y), w: round2(sFit.width), h: round2(sFit.height) },
          frames: frames(env.fps, win.rs, win.out),
        });
      }
      break;
    }
    default:
      throw new LimitError(`${shot.shot_id}: unhandled template ${shot.template}`);
  }
  return { shot_id: shot.shot_id, template: shot.template, elements };
}

export function layoutShotList(shotlist, env) {
  return shotlist.shots.map((shot) => layoutShot(shot, env));
}
