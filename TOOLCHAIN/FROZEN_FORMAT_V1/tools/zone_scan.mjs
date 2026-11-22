#!/usr/bin/env node
// Zone content scan (format v1.7, pilot iteration -07): for each
// KineticStatement shot named on the command line, lay the shot out
// once per statement zone (center / left / right / lower) with the
// SAME layout engine the templates render with, and record the
// statement plate's box per zone — or the layout error that makes
// the zone illegal for this shot (orphan wrap, credit collision).
// A companion step (the caller's) measures the displayed backing's
// edge density inside each legal plate box; the data then takes the
// emptiest legal zone, so the frosted plate covers the least content
// (owner-approved plate treatment, iteration -07).
//
// Usage: node tools/zone_scan.mjs <shotlist.json> <out.json> <W> <H> <fps> <shot_id> [shot_id...]
import { readFileSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const here = dirname(fileURLToPath(import.meta.url));
const { layoutShot } = await import(join(here, '..', 'src', 'layout.mjs'));

const [shotlistPath, outPath, w, h, fps, ...ids] = process.argv.slice(2);
const shotlist = JSON.parse(readFileSync(shotlistPath, 'utf8'));
const env = { width: Number(w), height: Number(h), fps: Number(fps) };
const ZONES = ['center', 'left', 'right', 'lower'];

const out = {};
for (const id of ids) {
  const shot = shotlist.shots.find((s) => s.shot_id === id);
  if (!shot) throw new Error(`shot ${id} not in shotlist`);
  if (shot.template !== 'KineticStatement') throw new Error(`${id} is not a KineticStatement`);
  const rec = { asset_file: shot.asset ? shot.asset.file : null, current_zone: shot.props.statement.zone ?? 'center', zones: {} };
  // The backing's camera comes from the shot's own (current-zone)
  // layout — it does not depend on the statement zone.
  const base = layoutShot(JSON.parse(JSON.stringify(shot)), env);
  const photo = base.elements.find((e) => e.kind === 'photo');
  rec.camera = photo && photo.camera ? photo.camera : null;
  for (const zone of ZONES) {
    const clone = JSON.parse(JSON.stringify(shot));
    clone.props.statement.zone = zone;
    try {
      const laid = layoutShot(clone, env);
      const plate = laid.elements.find((e) => e.id.endsWith(':statement-plate'));
      rec.zones[zone] = { plate: plate.bbox };
    } catch (e) {
      rec.zones[zone] = { error: String(e.message || e).slice(0, 160) };
    }
  }
  out[id] = rec;
}
writeFileSync(outPath, JSON.stringify(out, null, 1) + '\n');
console.log(`zone scan: ${ids.length} shots -> ${outPath}`);
