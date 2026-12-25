#!/usr/bin/env node
// E28 probe stills via one bundle (render_stills.py CLI route rebundles
// per still). Same frames: start+12, mid, final-13 per shot.
import { bundle } from '@remotion/bundler';
import { renderStill, selectComposition } from '@remotion/renderer';
import { existsSync, mkdirSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
const HOME = process.env.HOME;
const PILOT = join(HOME, 'workspace/studio-work/front-projects/e28-1913-income-tax/06_FROZEN_PILOT');
const OUT = join(HOME, 'workspace/studio-work/kit-wt-e28/runtime/e28/scenes/stills');
mkdirSync(OUT, { recursive: true });
const data = JSON.parse(readFileSync(join(PILOT, 'src/data.json'), 'utf8'));
const jobs = [];
for (const seg of data.segments) {
  for (const w of seg.shots) {
    const sid = w.shot.shot_id, dur = w.durFrames;
    for (const [label, frame] of [['start', w.from + 12], ['mid', w.from + Math.floor(dur / 2)], ['final', w.from + dur - 13]]) {
      const dst = join(OUT, `${sid}__${label}.jpg`);
      if (!existsSync(dst)) jobs.push({ seg: seg.id, frame, dst });
    }
  }
}
console.log(jobs.length, 'stills to render');
const serveUrl = await bundle({ entryPoint: join(PILOT, 'src/index.tsx'), publicDir: join(PILOT, 'public') });
const comps = {};
for (const seg of data.segments) {
  comps[seg.id] = await selectComposition({ serveUrl, id: seg.id });
}
let done = 0, fails = 0;
const queue = [...jobs];
async function worker() {
  while (queue.length) {
    const job = queue.shift();
    try {
      await renderStill({ composition: comps[job.seg], serveUrl, output: job.dst, frame: job.frame, imageFormat: 'jpeg', jpegQuality: 85 });
    } catch (e) { fails++; console.log('FAIL', job.dst, String(e).slice(0, 300)); }
    done++;
    if (done % 25 === 0) console.log(done, '/', jobs.length);
  }
}
await Promise.all([worker(), worker()]);
console.log('done', done, 'fails', fails);
process.exit(fails ? 1 : 0);
