#!/usr/bin/env node
// Build the render-log manifest for a shot list: runs the SAME layout
// engine the templates render with (src/layout.mjs) and records every
// element's visible frame range and bounding box. The appearance audit
// (tools/check_render.py) compares this manifest against the shot list
// and, for rendered samples, against the actual pixels.
//
// Usage: node tools/build_manifest.mjs <shotlist.json> <out.json> [width] [height] [fps]
import { readFileSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const here = dirname(fileURLToPath(import.meta.url));
const { layoutShotList } = await import(join(here, '..', 'src', 'layout.mjs'));

const [shotlistPath, outPath, w = '1920', h = '1080', fps = '30'] = process.argv.slice(2);
const shotlist = JSON.parse(readFileSync(shotlistPath, 'utf8'));
const env = { width: Number(w), height: Number(h), fps: Number(fps) };

let laid;
try {
  laid = layoutShotList(shotlist, env);
} catch (e) {
  console.error(`MANIFEST FAIL: ${e.message}`);
  process.exit(1);
}

let elementCount = 0;
for (const shot of laid) {
  const shotFrames = Math.round(shotlist.shots.find((s) => s.shot_id === shot.shot_id).duration_s * env.fps);
  for (const el of shot.elements) {
    elementCount += 1;
    if (el.frames.from < 0 || el.frames.to > shotFrames || el.frames.to <= el.frames.from) {
      console.error(`MANIFEST FAIL: ${el.id} frames ${el.frames.from}..${el.frames.to} outside shot (0..${shotFrames})`);
      process.exit(1);
    }
    const b = el.bbox;
    if (b.x < -0.6 || b.y < -0.6 || b.x + b.w > env.width + 0.6 || b.y + b.h > env.height + 0.6) {
      console.error(`MANIFEST FAIL: ${el.id} bbox escapes frame ${JSON.stringify(b)}`);
      process.exit(1);
    }
  }
}

writeFileSync(outPath, JSON.stringify({ env, shots: laid }, null, 1) + '\n');
console.log(`manifest OK: ${laid.length} shots, ${elementCount} elements -> ${outPath}`);
