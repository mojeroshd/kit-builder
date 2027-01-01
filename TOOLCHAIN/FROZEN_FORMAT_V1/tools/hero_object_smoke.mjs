#!/usr/bin/env node
// HeroObject render smoke test (hotfix 2026-12-30).
//
// The HeroObject template (PRs #32/#33) shipped with every Python
// suite green but failed at render time with
// "ReferenceError: GOLD is not defined": the suites prove the
// validator + layout path, and nothing ever EVALUATED the React
// component. This smoke closes that gap cheaply: it bundles
// src/templates.tsx with esbuild (from the provisioned Remotion
// tree), swaps the `remotion` runtime for a minimal frame/config
// mock, and server-renders the HeroObject template for BOTH kinds
// (cross_section and ledger, the golden-props samples, plus a
// stage-2 ledger with carried rows and an "unknown" amount) at several
// frames across the shot. Any undefined identifier, missing
// import or render-time throw in the template fails this script.
//
// A test, not a gate: it judges nothing about a film.
//
// Usage:
//   node TOOLCHAIN/FROZEN_FORMAT_V1/tools/hero_object_smoke.mjs \
//     --node-modules TOOLCHAIN/FROZEN_FORMAT_V1/bootstrap/node_modules
// Exit 0 = every render produced markup; 1 = a render failed;
// 3 = cannot run (no esbuild/react/remotion tree) — never a pass.
import { createRequire } from 'node:module';
import { existsSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const KIT = path.resolve(HERE, '..');
const SRC = path.join(KIT, 'src');
const VENDOR = path.join(KIT, 'vendor');

const argv = process.argv.slice(2);
const nmIdx = argv.indexOf('--node-modules');
const NODE_MODULES = path.resolve(nmIdx >= 0 ? argv[nmIdx + 1]
  : path.join(KIT, 'bootstrap', 'node_modules'));
const srcIdx = argv.indexOf('--src');
const TEMPLATES = path.join(srcIdx >= 0 ? path.resolve(argv[srcIdx + 1]) : SRC, 'templates.tsx');

for (const dep of ['esbuild', 'react', 'react-dom', 'remotion']) {
  if (!existsSync(path.join(NODE_MODULES, dep))) {
    console.error(`CANNOT RUN: ${dep} not found under ${NODE_MODULES}`);
    process.exit(3);
  }
}
const require = createRequire(path.join(NODE_MODULES, 'noop.js'));
const esbuild = require('esbuild');

// Minimal Remotion runtime: real interpolate/Easing/spring/
// interpolateColors (pure maths — the storytelling shot templates
// bundled through templates.tsx import spring and interpolateColors),
// frame + video config from a global the harness sets per render,
// render-holding and asset helpers stubbed for SSR.
const REMOTION_MOCK = `
import React from 'react';
import { interpolate, interpolateColors, spring, Easing } from ${JSON.stringify(path.join(NODE_MODULES, 'remotion'))};
export { interpolate, interpolateColors, spring, Easing };
const ctx = () => globalThis.__HERO_SMOKE__;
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

const work = mkdtempSync(path.join(tmpdir(), 'hero-smoke-'));
const outfile = path.join(work, 'bundle.cjs');
let failures = 0;
try {
  const mockPath = path.join(work, 'remotion-mock.mjs');
  writeFileSync(mockPath, REMOTION_MOCK);
  const entry = path.join(work, 'entry.tsx');
  writeFileSync(entry, `
import React from 'react';
import { renderToString } from 'react-dom/server';
import { TEMPLATES } from ${JSON.stringify(TEMPLATES)};
export function render(name, shot) {
  const C = TEMPLATES[name];
  if (!C) throw new Error('template not registered: ' + name);
  return renderToString(React.createElement(C, { shot }));
}
`);
  await esbuild.build({
    entryPoints: [entry],
    bundle: true,
    format: 'cjs',
    platform: 'node',
    outfile,
    jsx: 'automatic',
    logLevel: 'error',
    nodePaths: [NODE_MODULES, VENDOR],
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

  const golden = JSON.parse(readFileSync(path.join(KIT, 'goldens', 'golden-props.json'), 'utf8'));
  const config = { ...golden.env, durationInFrames: 0, id: 'hero-smoke' };
  const heroes = golden.shots.filter((s) => s.template === 'HeroObject');
  const kinds = new Set(heroes.map((s) => s.props?.chart?.kind));
  for (const want of ['cross_section', 'ledger']) {
    if (!kinds.has(want)) {
      console.error(`FAIL golden-props.json has no HeroObject sample of kind ${want}`);
      failures += 1;
    }
  }
  // PR #33's staged-ledger branch: a stage-2 Living Ledger whose
  // earlier rows are carried (no beat) and whose new row's amount
  // is "unknown" — built from the golden ledger exactly as
  // hero_ledger_stages_tests.py builds its stage2() fixture.
  const ledger = heroes.find((s) => s.props?.chart?.kind === 'ledger');
  if (ledger) {
    const st = JSON.parse(JSON.stringify(ledger));
    st.shot_id = 'G-HeroObject-Ledger-stage2';
    const ch = st.props.chart;
    ch.ledger_id = 'smoke';
    ch.stage = 2;
    ch.entries = ch.entries.slice(0, 2).map((e) => {
      const { at, ...rest } = e;
      return { ...rest, carried: true };
    });
    ch.entries.push({ at: 2.0, from: 2, to: 0, label: 'LOST SAVINGS', valueText: 'unknown' });
    heroes.push(st);
  }
  for (const s of heroes) {
    const shot = s;
    const total = Math.round(s.duration_s * config.fps);
    for (const frame of [0, Math.round(total * 0.25), Math.round(total * 0.5), Math.round(total * 0.75), total - 1]) {
      globalThis.__HERO_SMOKE__ = { frame, config: { ...config, durationInFrames: total } };
      const name = `${s.shot_id} (${s.props.chart.kind}) frame ${frame}`;
      try {
        const html = mod.render(s.template, shot);
        if (!html || html.length < 200) throw new Error(`empty render (${html.length} chars)`);
        console.log(`PASS ${name} — ${html.length} chars`);
      } catch (e) {
        failures += 1;
        console.log(`FAIL ${name} — ${e && e.name}: ${e && e.message}`);
      }
    }
  }
} finally {
  rmSync(work, { recursive: true, force: true });
}
if (failures) {
  console.log(`hero_object_smoke: ${failures} failure(s)`);
  process.exit(1);
}
console.log('hero_object_smoke: all HeroObject renders OK');
