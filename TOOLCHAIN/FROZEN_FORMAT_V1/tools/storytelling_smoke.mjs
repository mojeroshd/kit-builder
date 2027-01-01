#!/usr/bin/env node
// Storytelling registry smoke (owner 2027-01-01) — the hero_object_smoke
// pattern applied to src/templates/storytelling/.
//
// Bundles the registry's index.ts with esbuild from the provisioned
// Remotion tree (the `remotion` runtime swapped for a minimal frame/
// config mock), then for EVERY registered standalone component (none
// since the LocatorMap retirement, 2027-01-01 — the bundle, the
// contract's palette, frame and safe area are still checked):
//   * validate(sample) returns [] (the README's sample is renderable);
//   * validate({}) returns problems (validation is not a no-op);
//   * the component server-renders its sample at frames 0, 25%, 50%,
//     75% and the last frame with no throw and non-empty markup;
//   * the palette the contract re-exports is theme.ts's, unchanged.
// A test, not a gate: it judges nothing about a film.
//
// Usage:
//   node TOOLCHAIN/FROZEN_FORMAT_V1/tools/storytelling_smoke.mjs \
//     --node-modules TOOLCHAIN/FROZEN_FORMAT_V1/bootstrap/node_modules
// Exit 0 = all renders OK; 1 = a failure; 3 = cannot run (no esbuild/
// react/remotion tree) — never a pass.
import { createRequire } from 'node:module';
import { existsSync, mkdtempSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const KIT = path.resolve(HERE, '..');
const REG = path.join(KIT, 'src', 'templates', 'storytelling', 'index.ts');
const argv = process.argv.slice(2);
const nmIdx = argv.indexOf('--node-modules');
const NODE_MODULES = path.resolve(nmIdx >= 0 ? argv[nmIdx + 1]
  : path.join(KIT, 'bootstrap', 'node_modules'));

for (const dep of ['esbuild', 'react', 'react-dom', 'remotion']) {
  if (!existsSync(path.join(NODE_MODULES, dep))) {
    console.error(`CANNOT RUN: ${dep} not found under ${NODE_MODULES}`);
    process.exit(3);
  }
}
const require = createRequire(path.join(NODE_MODULES, 'noop.js'));
const esbuild = require('esbuild');

const REMOTION_MOCK = `
import React from 'react';
import { interpolate, Easing } from ${JSON.stringify(path.join(NODE_MODULES, 'remotion'))};
export { interpolate, Easing };
const ctx = () => globalThis.__STORY_SMOKE__;
export const useCurrentFrame = () => ctx().frame;
export const useVideoConfig = () => ctx().config;
export const delayRender = () => 0;
export const continueRender = () => {};
export const staticFile = (p) => '/' + String(p).replace(/^\\/+/, '');
export const AbsoluteFill = ({ style, children, ...rest }) =>
  React.createElement('div', { ...rest, style: { position: 'absolute', inset: 0, ...(style || {}) } }, children);
export const Img = (props) => React.createElement('img', props);
export const Sequence = ({ children }) => React.createElement(React.Fragment, null, children);
`;

const work = mkdtempSync(path.join(tmpdir(), 'story-smoke-'));
const outfile = path.join(work, 'bundle.cjs');
let failures = 0;
const fail = (msg) => { failures += 1; console.log('FAIL ' + msg); };
try {
  const mockPath = path.join(work, 'remotion-mock.mjs');
  writeFileSync(mockPath, REMOTION_MOCK);
  const entry = path.join(work, 'entry.tsx');
  writeFileSync(entry, `
import React from 'react';
import { renderToString } from 'react-dom/server';
import { STORYTELLING_REGISTRY, PALETTE, FRAME, SAFE } from ${JSON.stringify(REG)};
import * as theme from ${JSON.stringify(path.join(KIT, 'src', 'theme.ts'))};
export const registry = STORYTELLING_REGISTRY;
export const palette = PALETTE;
export const frame = FRAME;
export const safe = SAFE;
export const themeTokens = theme;
export function render(id, props) {
  const e = STORYTELLING_REGISTRY[id];
  return renderToString(React.createElement(e.component, props));
}
`);
  await esbuild.build({
    entryPoints: [entry], bundle: true, format: 'cjs', platform: 'node',
    outfile, jsx: 'automatic', logLevel: 'error', nodePaths: [NODE_MODULES],
    loader: { '.mjs': 'js' },
    plugins: [{
      name: 'remotion-mock',
      setup(b) {
        b.onResolve({ filter: /^remotion$/ }, (a) =>
          (a.importer === mockPath ? undefined : { path: mockPath }));
        b.onResolve({ filter: /^(react|react-dom)(\/.*)?$/ }, (a) =>
          ({ path: require.resolve(a.path) }));
      },
    }],
  });
  const mod = createRequire(outfile)(outfile);
  const t = mod.themeTokens;
  const want = { gold: t.GOLD, ink: t.INK, muted: t.MUTED, charcoal: t.CHARCOAL,
    plate: t.PLATE_BG, plateFrosted: t.PLATE_BG_FROSTED, stampRed: t.STAMP_RED };
  for (const [k, v] of Object.entries(want)) {
    if (mod.palette[k] !== v) fail(`palette.${k} ${mod.palette[k]} is not theme.ts ${v}`);
  }
  if (mod.frame.width !== 1920 || mod.frame.height !== 1080 || mod.frame.fps !== 30) fail('FRAME is not 1920x1080 @ 30');
  if (mod.safe.marginPx !== 64) fail(`SAFE.marginPx ${mod.safe.marginPx} is not limits.json 64`);
  const ids = Object.keys(mod.registry);
  // Empty since 2027-01-01 (LocatorMap retired for the registered
  // MapLocationZoom): the contract and the empty registry still bundle
  // and evaluate; every standalone entry that lands later is rendered.
  if (!ids.length) console.log('PASS the registry bundles with no standalone entry (LocatorMap retired 2027-01-01)');
  for (const id of ids) {
    const e = mod.registry[id];
    if (e.id !== id || typeof e.component !== 'function' || typeof e.validate !== 'function') {
      fail(`${id}: malformed entry`); continue;
    }
    if (e.status !== 'unregistered') fail(`${id}: status ${e.status} — admission to TEMPLATES is a separate step`);
    const probs = e.validate(e.sample);
    if (probs.length) fail(`${id}: sample does not validate: ${probs.join('; ')}`);
    else console.log(`PASS ${id} sample validates`);
    if (!e.validate({}).length) fail(`${id}: validate({}) found no problem`);
    else console.log(`PASS ${id} rejects empty props`);
    const total = e.sample.durationInFrames;
    for (const f of [0, Math.round(total * 0.25), Math.round(total * 0.5), Math.round(total * 0.75), total - 1]) {
      globalThis.__STORY_SMOKE__ = { frame: f, config: { width: 1920, height: 1080, fps: 30, durationInFrames: total, id } };
      try {
        const html = mod.render(id, e.sample);
        if (!html || html.length < 200) throw new Error(`empty render (${html.length} chars)`);
        console.log(`PASS ${id} frame ${f} — ${html.length} chars`);
      } catch (err) {
        fail(`${id} frame ${f} — ${err && err.name}: ${err && err.message}`);
      }
    }
  }
} finally {
  rmSync(work, { recursive: true, force: true });
}
if (failures) {
  console.log(`storytelling_smoke: ${failures} failure(s)`);
  process.exit(1);
}
console.log('storytelling_smoke: all storytelling components OK');
