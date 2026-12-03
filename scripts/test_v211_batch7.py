#!/usr/bin/env python3
"""v2.11 Batch 7 fixtures — Class H (checker world) + singleton 31.

Brief BUILD-BRIEF-v3.md §1 row 11 (H) and row 16 (31), the
Batch 7 section, and ERRATA-1 E-2 (the exit re-run lives in
RegistrationCoverageRerun below, driving Batch 5's own R-1).

H-1  section D's analytic camera reconstruction is gone;
     the pixel oracle is the only band measurement.
H-2  clearance asserted over the registered painted bounds
     WITH semantic role (legal text-on-plate passes,
     callout-on-axis-label fails), at 1080p AND 540p.
H-3  marker geometry is ONE shared definition (chart.mjs)
     consumed by layout and renderer; Batch 5's
     chart-marker R3 residual closes here.
H-4  the E10_37 fade pair measures the true band (oracle),
     not the phantom; pan-v plants fail pre-fix and pass
     through the oracle; the 0.6-opacity fade probe
     yields the true scaled delta.
H-5  a drawable drawn without registration fails the
     build under the DEFAULT configuration.
31   DualLineChart placement is a JOINT re-search over
     names + callouts: the crash/recover repro builds
     identically in both declaration orders at both
     resolutions; a planted unplaceable configuration
     refuses identically at both.

Run:  python3 scripts/test_v211_batch7.py
"""
import importlib.util
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FROZEN = os.path.join(ROOT, 'TOOLCHAIN', 'FROZEN_FORMAT_V1')
SRC = os.path.join(FROZEN, 'src')
TOOLS = os.path.join(FROZEN, 'tools')
CHECK_RENDER = os.path.join(TOOLS, 'check_render.py')
LIMITS = os.path.join(SRC, 'limits.json')
BUILD_MANIFEST = os.path.join(TOOLS, 'build_manifest.mjs')
ORACLE_PATH = os.path.join(TOOLS, 'pixel_oracle.py')
# Corpus/deps root (v2.11 Batch 13, PM-B9-3): the
# runtime tree lives in the studio-work tree, NOT
# beside whichever checkout runs this file.
# TAL_CORPUS_ROOT overrides; the standing location
# is the default. (The dirname(ROOT) derivation is
# deleted — it silently bound the suite to one
# machine's sibling layout.)
CORPUS_ROOT = (os.environ.get('TAL_CORPUS_ROOT')
               or os.path.join(os.path.expanduser('~'),
                               'workspace', 'studio-work'))
RUNTIME = os.path.join(CORPUS_ROOT, 'runtime')

sys.path.insert(0, TOOLS)


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


ORACLE = load_module('pixel_oracle_b7', ORACLE_PATH)

PAGE_BG = (236, 231, 222)
INK = (43, 40, 36)
GOLD = (201, 170, 115)
FPS = 30


def spring(u):
    """The checker's analytic draw spring (frozen formula)."""
    if u <= 0:
        return 0.0
    if u >= 1:
        return 1.0
    return (1 - (1 + 6 * u) * math.exp(-6 * u)) / (1 - 7 * math.exp(-6))


def make_page(w, h, region=None, band=None):
    """A document page: warm paper with glyph-like ink rows.

    v2.11 Batch 15 (PM-B15-11): the band's passage is
    drawn as whole ink lines inside the band (inset
    clear of the containment margin), and grid rows the
    band would graze are skipped — as on a real page,
    where the band is derived FROM whole lines' ink,
    padded. Rows outside the span keep the full doc
    width. Without this the texture rows run wider than
    the band they pass under and the H7 containment leg
    can never pass on a multi-line page."""
    from PIL import Image, ImageDraw
    img = Image.new('RGB', (w, h), (14, 13, 11))
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = region or (0, 0, w, h)
    d.rectangle([x0, y0, x1 - 1, y1 - 1], fill=PAGE_BG)
    y = y0 + 26
    rng = 7
    while y < y1 - 20:
        if band is not None:
            bx, by, bw, bh = band
            if y + 7 > by and y < by + bh:
                # A grid row the band would graze is not
                # drawn: the band's passage is drawn below
                # as whole lines inside the band.
                y += 24
                rng += 3
                continue
        x = x0 + 30
        while x < x1 - 60:
            seg = 40 + ((x * 31 + y * 17 + rng) % 90)
            d.rectangle([x, y, min(x + seg, x1 - 30), y + 7], fill=INK)
            x += seg + 16
        y += 24
        rng += 3
    if band is not None:
        # The band's passage: whole ink lines inside the
        # band, inset 14 px vertically (clear of the
        # containment margin + mask quantisation) and
        # 8 px horizontally.
        bx, by, bw, bh = band
        ry = by + 14
        while ry + 7 <= by + bh - 14:
            x = max(x0 + 30, bx + 8)
            hi = min(x1 - 30, bx + bw - 8)
            while x < hi - 30:
                seg = 40 + ((x * 31 + ry * 17 + rng) % 90)
                d.rectangle([x, ry, min(x + seg, hi), ry + 7],
                            fill=INK)
                x += seg + 16
            ry += 24
            rng += 3
    return img


def paint_band(img, rect, opacity=1.0, sweep=1.0):
    """The renderer's band, as the renderer composites it:
    a 0.30-alpha gold fill + 0.95-alpha border over the
    page, clip-swept from the left, the whole element then
    faded by `opacity` (elOpacity)."""
    from PIL import Image, ImageDraw
    x, y, w, h = rect
    sw = max(1, int(round(w * sweep)))
    base = img.crop((x, y, x + sw, y + h))
    layer = Image.blend(base, Image.new('RGB', base.size, GOLD), 0.30)
    d = ImageDraw.Draw(layer)
    bw = max(2, int(round(h * 0.014)))
    d.rectangle([0, 0, sw - 1, h - 1], outline=(232, 199, 143), width=bw)
    img.paste(Image.blend(base, layer, opacity), (x, y))
    return img


def encode_segment(frames_dir, out_path, n_frames):
    subprocess.run(
        ['ffmpeg', '-y', '-v', 'error', '-framerate', '30',
         '-start_number', '0', '-i', os.path.join(frames_dir, 'f%03d.png'),
         '-frames:v', str(n_frames), '-c:v', 'libx264', '-crf', '10',
         '-pix_fmt', 'yuv420p', out_path],
        check=True)


def read_frame(video, index):
    """One frame as a BGR numpy array (the checker's
    convention), via ffmpeg + PIL — no cv2 in this env."""
    import numpy as np
    from PIL import Image
    with tempfile.NamedTemporaryFile(suffix='.png',
                                     delete=False) as fh:
        path = fh.name
    try:
        subprocess.run(
            ['ffmpeg', '-y', '-v', 'error', '-i', video, '-vf',
             f'select=eq(n\\,{index})', '-vsync', '0',
             '-frames:v', '1', path],
            check=True, stdin=subprocess.DEVNULL)
        rgb = np.asarray(Image.open(path).convert('RGB'))
        return rgb[:, :, ::-1].copy()
    finally:
        os.unlink(path)


def save_frame(video, index, path):
    subprocess.run(
        ['ffmpeg', '-y', '-v', 'error', '-i', video, '-vf',
         f'select=eq(n\\,{index})', '-vsync', '0',
         '-frames:v', '1', path],
        check=True, stdin=subprocess.DEVNULL)


DRIVER = r"""
import { join } from 'node:path';
const SRC = process.argv[2];
const mode = process.argv[3];
const layout = await import(join(SRC, 'layout.mjs'));
const out = { mode };
try {
  if (mode === 'clearance') {
    if (typeof layout.assertRegistrationClearance !== 'function') {
      out.result = 'MISSING';
    } else {
      const records = JSON.parse(process.argv[4]);
      layout.assertRegistrationClearance('T', records);
      out.result = 'OK';
    }
  } else if (mode === 'registration-plants') {
    if (typeof layout.registrationFor !== 'function'
        || typeof layout.chartRegistration !== 'function'
        || typeof layout.assertRegistrationComplete !== 'function') {
      out.result = 'MISSING';
      console.log(JSON.stringify(out));
      process.exit(0);
    }
    out.plants = {};
    // (a) an element kind with no registered role
    try {
      layout.registrationFor({ shot_id: 'T' },
        [{ id: 'T:x', kind: 'mystery-kind',
           frames: { from: 0, to: 10 } }]);
      out.plants.unknownKind = 'NO-THROW';
    } catch (e) { out.plants.unknownKind = 'THROW: ' + e.message; }
    // (b) a real built shot with one registration record deleted
    const shot = {
      shot_id: 'T1', start: 0, end: 5, duration_s: 5,
      template: 'LineChart', narration: { cue_id: 'C1' },
      asset_id: 'A1', asset: { file: 'wide.jpg' },
      props: { chart: { reveal: [0.4, 2.0], out: 5,
        points: [{ label: 'A', value: 3, valueText: '$3' },
                 { label: 'B', value: 5, valueText: '$5' }] },
        source: 'T' },
    };
    const built = layout.layoutShot(shot, { width: 960, height: 540, fps: 30 });
    out.builtRecords = built.registration.length;
    const cut = built.registration.slice(1);
    try {
      layout.assertRegistrationComplete('T1', built.elements, cut,
        built.registration_residuals);
      out.plants.deletedRecord = 'NO-THROW';
    } catch (e) { out.plants.deletedRecord = 'THROW: ' + e.message; }
    // (c) an unknown chart kind inside chartRegistration
    try {
      layout.chartRegistration({ shot_id: 'T' }, { id: 'T:c', kind: 'chart',
        chart: 'PieChart', bbox: { x: 0, y: 0, w: 10, h: 10 },
        frames: { from: 0, to: 10 } });
      out.plants.unknownChart = 'NO-THROW';
    } catch (e) { out.plants.unknownChart = 'THROW: ' + e.message; }
    out.result = 'DONE';
  } else if (mode === 'marker-geometry') {
    const chart = await import(join(SRC, 'chart.mjs'));
    out.geometry = chart.MARKER_GEOMETRY || null;
    out.result = out.geometry ? 'OK' : 'MISSING';
  }
} catch (e) {
  out.result = 'ERROR: ' + e.message;
}
console.log(JSON.stringify(out));
"""


def run_driver(mode, arg=None):
    with tempfile.NamedTemporaryFile(
            'w', suffix='.mjs', delete=False) as fh:
        fh.write(DRIVER)
        path = fh.name
    try:
        cmd = ['node', path, SRC, mode]
        if arg is not None:
            cmd.append(arg)
        proc = subprocess.run(cmd, capture_output=True, text=True,
                              timeout=120)
        lines = [ln for ln in proc.stdout.splitlines() if ln.strip()]
        if not lines:
            raise AssertionError(
                f'driver {mode} produced no output: {proc.stderr[-400:]}')
        return json.loads(lines[-1])
    finally:
        os.unlink(path)


def build_manifest(shotlist, env, workdir):
    sl = os.path.join(workdir, 'shotlist.json')
    with open(sl, 'w') as fh:
        json.dump({'shots': shotlist}, fh)
    man = os.path.join(workdir, 'manifest.json')
    proc = subprocess.run(
        ['node', BUILD_MANIFEST, sl, man,
         env.get('KIT_W', '1920'), env.get('KIT_H', '1080'), '30'],
        capture_output=True, text=True)
    return proc, man


def chart_shot(shot_id, template, chart_props, caption=None):
    props = {'chart': chart_props, 'source': 'FIXTURE'}
    if caption:
        props['caption'] = caption
    return {'shot_id': shot_id, 'start': 0.0, 'end': 6.0,
            'duration_s': 6.0, 'template': template,
            'asset_id': 'A1', 'asset': {'file': 'wide.jpg'},
            'narration': {'cue_id': 'C1'}, 'props': props}


ENV1080 = {'KIT_W': '1920', 'KIT_H': '1080'}
ENV540 = {'KIT_W': '960', 'KIT_H': '540'}


# ---------------------------------------------------------------- D fixtures

D_BAND_FRAMES = {'from': 30, 'to': 200}
D_DRAW = {'from': 1.0, 'to': 6.4}
D_NFRAMES = 210


def band_opacity(f):
    """elOpacity(frame, band, 8, 5) for the D plants."""
    fi = min(1.0, max(0.0, (f - 30) / 8))
    fo = min(1.0, max(0.0, (200 - f) / 5))
    return min(fi, fo)


def build_d_case(workdir, name, band_rect, doc_bbox, band_bbox, zoom,
                 pop_in=False, strength=1.0):
    """Paint a DocPage segment whose band sits at band_rect
    (screen px) while the manifest's camera record is
    `zoom`; run check_render; return (outcomes, lines, video)."""
    from PIL import Image
    sid = name
    frames_dir = os.path.join(workdir, name + '_frames')
    os.makedirs(frames_dir, exist_ok=True)
    page = make_page(1920, 1080, region=(
        int(doc_bbox['x']), int(doc_bbox['y']),
        int(doc_bbox['x'] + doc_bbox['w']),
        int(doc_bbox['y'] + doc_bbox['h'])), band=band_rect)
    for f in range(D_NFRAMES):
        img = page.copy()
        if D_BAND_FRAMES['from'] <= f < D_BAND_FRAMES['to']:
            op = band_opacity(f) * strength
            if op > 0:
                if pop_in:
                    sweep = 1.0
                else:
                    sweep = spring((f / FPS - D_DRAW['from'])
                                   / (D_DRAW['to'] - D_DRAW['from']))
                paint_band(img, band_rect, opacity=op, sweep=sweep)
        img.save(os.path.join(frames_dir, f'f{f:03d}.png'))
    video = os.path.join(workdir, name + '.mp4')
    encode_segment(frames_dir, video, D_NFRAMES)
    manifest = {
        'env': {'width': 1920, 'height': 1080, 'fps': 30},
        'title': {'text': 'T', 'width': 10},
        'shots': [{'shot_id': sid, 'template': 'DocPage', 'elements': [
            {'id': f'{sid}:doc', 'kind': 'doc', 'bbox': doc_bbox,
             'frames': {'from': 0, 'to': D_NFRAMES - 1}, 'zoom': zoom},
            {'id': f'{sid}:band', 'kind': 'band', 'bbox': band_bbox,
             'frames': dict(D_BAND_FRAMES), 'draw': dict(D_DRAW)},
        ]}],
    }
    man_path = os.path.join(workdir, name + '_manifest.json')
    with open(man_path, 'w') as fh:
        json.dump(manifest, fh)
    bx0 = (band_bbox['x'] - doc_bbox['x']) / doc_bbox['w']
    by0 = (band_bbox['y'] - doc_bbox['y']) / doc_bbox['h']
    shotlist = [{'shot_id': sid, 'template': 'DocPage',
                 'duration_s': 7.0, 'asset_id': 'A1',
                 'asset': {'file': 'page.jpg'},
                 'narration': {'cue_id': 'C1'},
                 'props': {'band': {
                     'x0': bx0, 'y0': by0,
                     'x1': bx0 + band_bbox['w'] / doc_bbox['w'],
                     'y1': by0 + band_bbox['h'] / doc_bbox['h']}}}]
    sl_path = os.path.join(workdir, name + '_shotlist.json')
    with open(sl_path, 'w') as fh:
        json.dump({'shots': shotlist}, fh)
    seg_path = os.path.join(workdir, name + '_segments.json')
    with open(seg_path, 'w') as fh:
        json.dump([{'video': video, 'fps': 30, 'shots': [
            {'shot_id': sid, 'start_frame': 0}]}], fh)
    # v2.12 item 6 (remainder): the highlight oracle
    # measures a band only against a band-off render of
    # the same shot/frame — this fixture's frames 200+
    # are that reference (the band's frames end at 200
    # and its opacity is 0 from there), so the band-off
    # index names this video with first_frame shifted:
    # the reference index for the with-frame
    # (band_to - 5 = 195) lands on frame 205.
    bo_path = os.path.join(workdir, name + '_band_off.json')
    with open(bo_path, 'w') as fh:
        json.dump({'segments': [
            {'video': video, 'fps': 30, 'first_frame': -10,
             'shots': [{'shot_id': sid, 'start_frame': 0}]}]}, fh)
    out_path = os.path.join(workdir, name + '_outcomes.json')
    proc = subprocess.run(
        [sys.executable, CHECK_RENDER, '--manifest', man_path,
         '--shotlist', sl_path, '--segments', seg_path,
         '--band-off-segments', bo_path,
         '--limits', LIMITS, '--outcomes-out', out_path],
        capture_output=True, text=True)
    outcomes = json.load(open(out_path)) if os.path.exists(out_path) else {}
    return outcomes, proc.stdout, video


def d_section(outcomes):
    return outcomes.get('sections', {}).get('D', {})


class SectionDTests(unittest.TestCase):
    """H-1/H-4: the oracle is section D's only measurement."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix='b7d-')
        # D-2: the E10_37 replica — the band painted at the
        # diagnosis TRUE rect; the packet's own camera record
        # reconstructs (old formula) to the phantom rect.
        cls.d2 = build_d_case(
            cls.tmp, 'D2',
            band_rect=(0, 332, 1586, 276),
            doc_bbox={'x': 185.74, 'y': 261.77, 'w': 1548.52,
                      'h': 556.46},
            band_bbox={'x': 375.59, 'y': 428.26, 'w': 1191.74,
                       'h': 137.56},
            zoom={'z': 1.5, 'cx': 942.81, 'cy': 604.44, 'land_s': 2.5})
        # D-3: pan-v — the camera record aims high; the band
        # is painted low. Phantom rect (270, 330, 1800, 210)
        # never touches the true band (500, 560, 1200, 140).
        geo = dict(
            band_rect=(500, 560, 1200, 140),
            doc_bbox={'x': 150, 'y': 60, 'w': 1620, 'h': 960},
            band_bbox={'x': 500, 'y': 560, 'w': 1200, 'h': 140},
            zoom={'z': 1.5, 'cx': 960, 'cy': 300, 'land_s': 2.5})
        cls.d3 = build_d_case(cls.tmp, 'D3', **geo)
        cls.d3weak = build_d_case(cls.tmp, 'D3W', strength=0.15, **geo)
        cls.d5pop = build_d_case(cls.tmp, 'D5P', pop_in=True, **geo)
        cls.d5ctl = build_d_case(cls.tmp, 'D5C', **geo)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def test_d1_no_analytic_reconstruction(self):
        src = open(CHECK_RENDER).read()
        self.assertNotIn('band_zoom_rect', src,
                         'the analytic reconstruction still exists')
        self.assertNotIn('band_rect_at', src,
                         'the analytic reconstruction still exists')
        block = src.split('# ---- D)')[1].split('# ---- E)')[0]
        self.assertNotIn('zoom', block,
                         'section D still reads the camera record')
        self.assertIn('measure_band', block,
                      'section D does not measure through the oracle')

    def test_d2_phantom_replica(self):
        outcomes, lines, video = self.d2
        # The plant property: at the old probe state (frame
        # 197, opacity 0.6) the phantom rect crushes the
        # warmth metric below the gate — the E10_37 defect
        # itself (the metric is the oracle's rehomed copy of
        # section D's own R-B warmth delta).
        from PIL import Image
        p197 = os.path.join(self.tmp, 'd2_197.png')
        save_frame(video, 197, p197)
        phantom = ORACLE.warmth(Image.open(p197), (66, 437, 1788, 206))
        self.assertLess(phantom, 6.0,
                        f'plant lost its phantom: {phantom:.2f}')
        # The oracle recovers the true band from pixels.
        p195 = os.path.join(self.tmp, 'd2_195.png')
        p201 = os.path.join(self.tmp, 'd2_201.png')
        save_frame(video, 195, p195)
        save_frame(video, 201, p201)
        m = ORACLE.measure_band(p195, p201)
        self.assertEqual(m['status'], 'PASS', m)
        bx, by, bw, bh = m['bounds']
        for got, want in zip((bx, by, bw, bh), (0, 332, 1586, 276)):
            self.assertLessEqual(abs(got - want), 3,
                                 f'bounds {m["bounds"]} vs true rect')
        from PIL import Image
        direct = ORACLE.warmth(Image.open(p195), (0, 332, 1586, 276))
        self.assertLessEqual(abs(m['delta'] - direct), 1.5)
        self.assertGreaterEqual(m['delta'], 6.0)
        # End to end: section D passes the shot the old
        # checker failed.
        self.assertEqual(d_section(outcomes).get('outcome'), 'PASS',
                         lines)

    def test_d3_pan_v(self):
        outcomes, lines, video = self.d3
        self.assertEqual(d_section(outcomes).get('outcome'), 'PASS',
                         lines)
        p195 = os.path.join(self.tmp, 'd3_195.png')
        p201 = os.path.join(self.tmp, 'd3_201.png')
        save_frame(video, 195, p195)
        save_frame(video, 201, p201)
        m = ORACLE.measure_band(p195, p201)
        self.assertEqual(m['status'], 'PASS', m)
        bx, by, bw, bh = m['bounds']
        for got, want in zip((bx, by, bw, bh), (500, 560, 1200, 140)):
            self.assertLessEqual(abs(got - want), 3,
                                 f'bounds {m["bounds"]} vs true rect')

    def test_d3_weak_band_refused(self):
        outcomes, lines, _ = self.d3weak
        self.assertEqual(d_section(outcomes).get('outcome'), 'FAIL',
                         lines)
        self.assertTrue(
            any('oracle' in ln for ln in lines.splitlines()),
            f'refusal carries no oracle evidence line: '
            f'{[ln for ln in lines.splitlines() if "highlight" in ln]}')

    def test_d5_pop_in_caught_by_oracle_zones(self):
        outcomes, lines, _ = self.d5pop
        self.assertEqual(d_section(outcomes).get('outcome'), 'FAIL',
                         lines)
        self.assertTrue(
            any('oracle' in ln for ln in lines.splitlines()),
            f'pop-in refusal carries no oracle evidence line: '
            f'{[ln for ln in lines.splitlines() if "highlight" in ln]}')
        ctl_outcomes, ctl_lines, _ = self.d5ctl
        self.assertEqual(d_section(ctl_outcomes).get('outcome'), 'PASS',
                         ctl_lines)

    def test_d4_shipped_master_fade_probe(self):
        master = os.path.join(RUNTIME, 'e10', 'full-render',
                              'e10-full.mp4')
        if not os.path.exists(master):
            self.skipTest('shipped E10 master not present')
        frames = {}
        sel = "select='eq(n\\,10978)+eq(n\\,10980)+eq(n\\,10982)'"
        subprocess.run(
            ['ffmpeg', '-y', '-v', 'error', '-i', master, '-vf', sel,
             '-vsync', '0', '-frames:v', '3',
             os.path.join(self.tmp, 'm%d.png')],
            check=True)
        hold = ORACLE.measure_band(os.path.join(self.tmp, 'm1.png'),
                                   os.path.join(self.tmp, 'm3.png'))
        probe = ORACLE.measure_band(os.path.join(self.tmp, 'm2.png'),
                                    os.path.join(self.tmp, 'm3.png'))
        self.assertEqual(hold['status'], 'PASS', hold)
        self.assertLessEqual(abs(hold['delta'] - 23.01), 1.5, hold)
        self.assertLessEqual(abs(probe['delta'] - 15.26), 1.5, probe)
        ratio = probe['delta'] / hold['delta']
        self.assertTrue(0.45 <= ratio <= 0.75,
                        f'fade probe ratio {ratio:.3f} — phantom?')
        bx, by, bw, bh = hold['bounds']
        for got, want in zip((bx, by, bw, bh), (66, 437, 1788, 206)):
            self.assertLessEqual(abs(got - want), 6,
                                 f'bounds {hold["bounds"]} vs landed rect')


# ------------------------------------------------------- clearance fixtures

def rec(kind, role, x, y, w, h, space='frame', f0=0, f1=100):
    return {'id': f'T:{kind}:{role}', 'elementId': 'T:e', 'kind': kind,
            'role': role, 'space': space,
            'bbox': {'x': x, 'y': y, 'w': w, 'h': h},
            'basis': 'exact', 'frames': {'from': f0, 'to': f1}}


LAB_S14 = {
    'shot_id': 'S14', 'start': 34.0, 'end': 41.6, 'duration_s': 7.6,
    'template': 'DualLineChart', 'narration': {'cue_id': 'C14'},
    'asset_id': 'A1', 'asset': {'file': 'wide.jpg'},
    'props': {
        'chart': {'reveal': [1.23, 4.63], 'out': 7.6, 'series': [
            {'name': 'SPOT', 'points': [
                {'label': 'JAN 17', 'value': 50, 'valueText': '$50.00'},
                {'label': 'JAN 22', 'value': 34, 'valueText': '$34.00'},
                {'label': 'MAR 10', 'value': 29.75,
                 'valueText': '$29.75'},
                {'label': 'MAR 25', 'value': 15.8,
                 'valueText': '$15.80'},
                {'label': 'MAR 26', 'value': 11.4,
                 'valueText': '$11.40'},
                {'label': 'MAR 27', 'value': 10.8,
                 'valueText': '$10.80'}]},
            {'name': 'FUTURES', 'points': [
                {'label': 'JAN 17', 'value': 44, 'valueText': '$44.00'},
                {'label': 'JAN 22', 'value': 33.5,
                 'valueText': '$33.50'},
                {'label': 'MAR 10', 'value': 27.9,
                 'valueText': '$27.90'},
                {'label': 'MAR 25', 'value': 15.1,
                 'valueText': '$15.10'},
                {'label': 'MAR 26', 'value': 11.6,
                 'valueText': '$11.60'},
                {'label': 'MAR 27', 'value': 10.8,
                 'valueText': '$10.80'}]}]},
        'source': 'LAB FIXTURE',
        'title': {'text': 'SILVER: SPOT AND FUTURES',
                  'reveal': [0.55, 1.15], 'out': 7.6},
        'focal': {'x': 0.42, 'y': 0.72}},
}


class ClearanceTests(unittest.TestCase):
    """H-2/H-5: role-decided clearance over the registered
    painted bounds, on by default."""

    def clearance(self, records):
        return run_driver('clearance', json.dumps(records))

    def test_c1_role_pair(self):
        plate = rec('plate', 'plate', 100, 100, 400, 200)
        text = rec('text', 'statement', 150, 150, 200, 40)
        out = self.clearance([plate, text])
        self.assertEqual(out.get('result'), 'OK',
                         f'text-on-plate refused: {out}')
        axis = rec('chart-label', 'axis-label', 100, 100, 120, 30)
        callout = rec('chart-callout', 'callout', 150, 110, 90, 26)
        out = self.clearance([axis, callout])
        self.assertNotEqual(out.get('result'), 'OK',
                            'callout-on-axis-label passed clearance')
        self.assertIn('chart-callout', out.get('result', ''))
        # Same kinds, roles swapped onto the other record
        # pair: the decision follows the ROLE pair, not the
        # geometry alone — an event label printed on its bar
        # is legal at the same overlap.
        bar = rec('chart-bar', 'bar', 100, 100, 60, 200)
        event = rec('chart-label', 'event-label', 90, 150, 80, 24)
        out = self.clearance([bar, event])
        self.assertEqual(out.get('result'), 'OK',
                         f'event-label-on-bar refused: {out}')

    def test_c2_spot_over_mar27_both_resolutions(self):
        # Item 30's geometry, two legs. (a) The lab S14 data
        # itself: pre-fix, its SPOT end callout sat 2.8 px
        # over the "MAR 27" axis label at 540p. Post-fix the
        # joint re-search (item 31) finds the legal placement
        # the sequential passes missed, so the shot BUILDS —
        # and the registered end callout must clear the
        # MAR 27 label by the 4 px convention at BOTH
        # resolutions: the overlap can no longer ship.
        # (b) A SPOT/FUTURES chart whose end geometry is
        # genuinely unplaceable (crowded top, widest legal
        # texts) refuses at BOTH resolutions — the fail-
        # closed half of the same guarantee.
        shot = json.loads(json.dumps(LAB_S14))
        shot['shot_id'] = 'C2'
        shot['props']['caption'] = {
            'text': 'BOTH CURVES AT THE FLOOR', 'reveal': [6.0, 6.6],
            'out': 7.6}
        for env, tag in ((ENV1080, '1080p'), (ENV540, '540p')):
            with tempfile.TemporaryDirectory() as td:
                proc, man = build_manifest([shot], env, td)
                self.assertEqual(proc.returncode, 0,
                                 f'S14 refused at {tag}: '
                                 f'{proc.stderr[-300:]}')
                records = json.load(open(man))['shots'][0][
                    'registration']
                axis = [r for r in records
                        if r['kind'] == 'chart-label'
                        and r['role'] == 'axis-label']
                callouts = [r for r in records
                            if r['kind'] == 'chart-callout'
                            and r['role'] == 'callout']
                mar27 = axis[-1]['bbox']
                mcx = mar27['x'] + mar27['w'] / 2
                mcy = mar27['y'] + mar27['h'] / 2
                # The two end callouts (one per series) are the
                # callout records nearest the MAR 27 label —
                # positional counters cannot identify them
                # (first == peak for SPOT, so only two callouts
                # per series exist here).
                nearest = sorted(
                    callouts,
                    key=lambda r: (r['bbox']['x'] + r['bbox']['w'] / 2
                                   - mcx) ** 2
                    + (r['bbox']['y'] + r['bbox']['h'] / 2
                       - mcy) ** 2)[:2]
                self.assertEqual(len(nearest), 2)
                for end_callout in nearest:
                    eb = end_callout['bbox']
                    gap_x = max(mar27['x'] - (eb['x'] + eb['w']),
                                eb['x'] - (mar27['x'] + mar27['w']))
                    gap_y = max(mar27['y'] - (eb['y'] + eb['h']),
                                eb['y'] - (mar27['y'] + mar27['h']))
                    gap = max(gap_x, gap_y)
                    self.assertGreaterEqual(
                        gap, 4 - 0.01,
                        f'{tag}: end callout {eb} clears MAR 27 '
                        f'by {gap:.2f}px — the item-30 overlap '
                        f'shipped')
        # (b) the unplaceable SPOT/FUTURES plant.
        vals = [99962, 99966, 99970, 99974, 99978, 99982,
                99986, 99990, 99994, 99998, 99999, 99997]
        labels = ['JAN 17', 'JAN 22', 'FEB 02', 'FEB 12',
                  'FEB 22', 'MAR 03', 'MAR 08', 'MAR 13',
                  'MAR 18', 'MAR 23', 'MAR 25', 'MAR 27']

        def ser(name):
            return {'name': name, 'points': [
                {'label': lb, 'value': v,
                 'valueText': f'${v:,}.00'}
                for lb, v in zip(labels, vals)]}
        plant = {'shot_id': 'C2B', 'start': 0.0, 'end': 6.0,
                 'duration_s': 6.0, 'template': 'DualLineChart',
                 'asset_id': 'A1', 'asset': {'file': 'wide.jpg'},
                 'narration': {'cue_id': 'C1'},
                 'props': {'chart': {'reveal': [0.4, 2.4],
                                     'out': 6.0,
                                     'series': [ser('SPOT'),
                                                ser('FUTURES')]},
                           'source': 'FIXTURE',
                           'title': {'text': 'PINNED TO THE TOP',
                                     'reveal': [0.25, 0.95],
                                     'out': 6.0},
                           'caption': {'text': 'NO ROOM TO PLACE',
                                       'reveal': [3.0, 3.6],
                                       'out': 6.0},
                           'focal': {'x': 0.5, 'y': 0.3}}}
        for env, tag in ((ENV1080, '1080p'), (ENV540, '540p')):
            with tempfile.TemporaryDirectory() as td:
                proc, _ = build_manifest([plant], env, td)
                self.assertNotEqual(
                    proc.returncode, 0,
                    f'unplaceable SPOT/MAR 27 chart built at {tag}')
                self.assertIn('jointly', proc.stderr,
                              f'{tag} refusal is not the joint '
                              f'search: {proc.stderr[-300:]}')

    def test_c3_unregistered_drawable_fails_by_default(self):
        out = run_driver('registration-plants')
        self.assertEqual(out.get('result'), 'DONE',
                         f'registration machinery missing: {out}')
        plants = out.get('plants', {})
        for name in ('unknownKind', 'deletedRecord', 'unknownChart'):
            got = str(plants.get(name, ''))
            self.assertTrue(
                got.startswith('THROW'),
                f'plant {name} did not fail the build: {plants}')

    def test_c5_one_shared_marker_definition(self):
        chart_src = open(os.path.join(SRC, 'chart.mjs')).read()
        self.assertIn('MARKER_GEOMETRY', chart_src,
                      'chart.mjs holds no shared marker definition')
        tpl_src = open(os.path.join(SRC, 'templates.tsx')).read()
        self.assertIn('MARKER_GEOMETRY', tpl_src,
                      'the renderer does not consume the shared '
                      'marker definition')
        # The chart point/ring radii exist only as the shared
        # constants now (MapShot's own r=4.5 dot is a different
        # drawable, out of H-3's scope).
        self.assertIsNone(re.search(r'r=\{5\.5\}', tpl_src),
                          'a fixed 5.5 disc radius remains')
        self.assertIsNone(re.search(r'r=\{10\}', tpl_src),
                          'a fixed 10 ring radius remains')
        self.assertEqual(
            tpl_src.count('r={MARKER_GEOMETRY.endpointDotR}'), 2,
            'the Line/Dual endpoint dots do not consume the '
            'shared definition')
        layout_src = open(os.path.join(SRC, 'layout.mjs')).read()
        self.assertIn('MARKER_GEOMETRY', layout_src,
                      'layout does not consume the shared definition')
        self.assertIsNone(
            re.search(r'\(10 \| 5\.5\) \* s|discR = 10', layout_src),
            'layout still carries a second, scaled marker copy')


class MarkerAndItem32Tests(unittest.TestCase):
    """H-3 + item 32: registered marker bounds ARE the
    painted bounds, at both resolutions."""

    @classmethod
    def setUpClass(cls):
        cls.manifests = {}
        for env, tag in ((ENV1080, '1080p'), (ENV540, '540p')):
            td = tempfile.mkdtemp(prefix=f'b7c4-{tag}-')
            proc, man = build_manifest([LAB_S14], env, td)
            if proc.returncode != 0:
                raise AssertionError(
                    f'S14 build failed at {tag}: {proc.stderr[-400:]}')
            cls.manifests[tag] = json.load(open(man))

    def test_c4_marker_records_match_shared_geometry(self):
        geo = run_driver('marker-geometry').get('geometry')
        self.assertIsNotNone(geo, 'no shared MARKER_GEOMETRY')
        reach = geo['endpointRingR'] + geo['endpointRingStroke'] / 2
        self.assertEqual(reach, 11.0)
        for tag, man in self.manifests.items():
            markers = [r for r in man['shots'][0]['registration']
                       if r['kind'] == 'chart-marker']
            self.assertTrue(markers, f'no marker records at {tag}')
            widths = []
            for m in markers:
                # Every marker is centre ± a SHARED reach:
                # 5.5 px plain points, 11 px endpoints.
                self.assertIn(m['bbox']['w'],
                              (2 * geo['pointDiscR'], 2 * reach),
                              f'{tag}: {m}')
                self.assertEqual(m['bbox']['w'], m['bbox']['h'])
                self.assertEqual(m['basis'], 'exact')
                widths.append(m['bbox']['w'])
            # Exactly one endpoint (ringed) marker per series.
            self.assertEqual(widths.count(2 * reach), 2,
                             f'{tag}: endpoint markers {widths}')

    def test_c4_labels_clear_registered_markers(self):
        for tag, man in self.manifests.items():
            records = man['shots'][0]['registration']
            markers = [r for r in records if r['kind'] == 'chart-marker']
            labels = [r for r in records
                      if r['kind'] in ('chart-callout', 'chart-label')
                      and r['role'] in ('callout', 'series-name')]
            self.assertTrue(markers, f'no marker records at {tag}')
            self.assertTrue(labels, f'no callouts/names at {tag}')
            for lab in labels:
                for mk in markers:
                    lb, mb = lab['bbox'], mk['bbox']
                    gap_x = max(mb['x'] - (lb['x'] + lb['w']),
                                lb['x'] - (mb['x'] + mb['w']))
                    gap_y = max(mb['y'] - (lb['y'] + lb['h']),
                                lb['y'] - (mb['y'] + mb['h']))
                    gap = max(gap_x, gap_y)
                    self.assertGreaterEqual(
                        gap, 4 - 0.01,
                        f'{tag}: {lab["id"]} clears marker '
                        f'{mk["id"]} by {gap:.2f}px')

    def test_c4_painted_ring_matches_registered_bounds(self):
        from PIL import Image, ImageDraw
        for tag, man in self.manifests.items():
            w, h = (1920, 1080) if tag == '1080p' else (960, 540)
            shot = man['shots'][0]
            chart_el = next(e for e in shot['elements']
                            if e['kind'] == 'chart')
            cx, cy = chart_el['geometry']['series'][0]['line'][-1]
            marker = next(
                r for r in shot['registration']
                if r['kind'] == 'chart-marker'
                and abs(r['bbox']['x'] + r['bbox']['w'] / 2 - cx) < 0.6
                and abs(r['bbox']['y'] + r['bbox']['h'] / 2 - cy) < 0.6)
            base = Image.new('RGB', (w, h), (16, 18, 24))
            with_ring = base.copy()
            d = ImageDraw.Draw(with_ring)
            d.ellipse([cx - 11, cy - 11, cx + 11, cy + 11],
                      outline=(255, 210, 130), width=2)
            d.ellipse([cx - 4.5, cy - 4.5, cx + 4.5, cy + 4.5],
                      fill=(255, 210, 130))
            td = tempfile.mkdtemp(prefix='b7ring-')
            pa, pb = os.path.join(td, 'a.png'), os.path.join(td, 'b.png')
            base.save(pa)
            with_ring.save(pb)
            pb_res = ORACLE.painted_bounds(pb, pa)
            self.assertEqual(pb_res['status'], 'PASS', pb_res)
            bounds = pb_res['bounds']
            mb = marker['bbox']
            for got, want in zip(bounds, (mb['x'], mb['y'],
                                          mb['w'], mb['h'])):
                self.assertLessEqual(
                    abs(got - want), 2,
                    f'{tag}: painted ring {bounds} vs registered '
                    f'{(mb["x"], mb["y"], mb["w"], mb["h"])}')
            shutil.rmtree(td, ignore_errors=True)


# --------------------------------------------------------- singleton 31

S31_LABELS = ['JAN', 'FEB', 'MAR']


def s31_shot(order):
    a = {'name': 'ALPHA', 'points': [
        {'label': lb, 'value': v, 'valueText': f'${v}'}
        for lb, v in zip(S31_LABELS, [100, 5, 45])]}
    b = {'name': 'BETA', 'points': [
        {'label': lb, 'value': v, 'valueText': f'${v}'}
        for lb, v in zip(S31_LABELS, [90, 5, 60])]}
    series = [a, b] if order == 'fwd' else [b, a]
    return {'shot_id': 'S31', 'start': 0.0, 'end': 6.0,
            'duration_s': 6.0, 'template': 'DualLineChart',
            'asset_id': 'A1', 'asset': {'file': 'wide.jpg'},
            'narration': {'cue_id': 'C1'},
            'props': {'chart': {'reveal': [0.4, 2.4], 'out': 6.0,
                                'series': series},
                      'source': 'FIXTURE',
                      'title': {'text': 'CRASH AND RECOVER',
                                'reveal': [0.25, 0.95], 'out': 6.0},
                      'focal': {'x': 0.5, 'y': 0.3}}}


def label_geometry(man):
    """The shot's callout/name geometry as a sorted tuple
    list — registration ids are positional counters (they
    follow assembly order), so identity across declaration
    orders is a property of the geometry SET, not the ids."""
    shot = man['shots'][0]
    out = []
    for r in shot['registration']:
        if r['kind'] in ('chart-callout', 'chart-label') \
                and r['role'] in ('callout', 'series-name'):
            out.append((r['kind'], r['role'],
                        round(r['bbox']['x'], 3),
                        round(r['bbox']['y'], 3),
                        round(r['bbox']['w'], 3),
                        round(r['bbox']['h'], 3)))
    return sorted(out)


class Singleton31Tests(unittest.TestCase):
    """31: joint re-search — order-free, resolution-stable."""

    def test_s31_must_build_identically(self):
        geos = {}
        for order in ('fwd', 'rev'):
            for env, tag in ((ENV1080, '1080p'), (ENV540, '540p')):
                with tempfile.TemporaryDirectory() as td:
                    proc, man = build_manifest(
                        [s31_shot(order)], env, td)
                    self.assertEqual(
                        proc.returncode, 0,
                        f'{order}@{tag} refused: {proc.stderr[-300:]}')
                    geos[(order, tag)] = label_geometry(
                        json.load(open(man)))
        self.assertEqual(geos[('fwd', '1080p')], geos[('rev', '1080p')],
                         'declaration order changed the geometry '
                         'at 1080p')
        self.assertEqual(geos[('fwd', '540p')], geos[('rev', '540p')],
                         'declaration order changed the geometry '
                         'at 540p')

    def test_s31_must_refuse_unplaceable(self):
        # Two identical series rising to a crowded plateau:
        # 12 points (the widest legal step density), 10-char
        # value texts (the widest legal callouts), 10-char
        # names, the peak at the second-to-last point and the
        # final point beside it — every end item contends for
        # the same top-right region and no joint assignment
        # exists, at either resolution. (Found by an
        # in-process hunt over ~30k datasets against the
        # built search; the floor-pinned shapes the brief
        # era suggested all place — the search walks the
        # names up the column — while the crowded top, where
        # the above-plot edge cuts off the escape, refuses.)
        vals = [99962, 99966, 99970, 99974, 99978, 99982,
                99986, 99990, 99994, 99998, 99999, 99997]
        labels = [f'P{i + 1}' for i in range(12)]

        def ser(name):
            return {'name': name, 'points': [
                {'label': lb, 'value': v,
                 'valueText': f'${v:,}.00'}
                for lb, v in zip(labels, vals)]}
        shot = {'shot_id': 'S31R', 'start': 0.0, 'end': 6.0,
                'duration_s': 6.0, 'template': 'DualLineChart',
                'asset_id': 'A1', 'asset': {'file': 'wide.jpg'},
                'narration': {'cue_id': 'C1'},
                'props': {'chart': {'reveal': [0.4, 2.4], 'out': 6.0,
                                    'series': [ser('ALPHA INDS'),
                                               ser('BETA HOLDS')]},
                          'source': 'FIXTURE',
                          'title': {'text': 'PINNED TO THE TOP',
                                    'reveal': [0.25, 0.95], 'out': 6.0},
                          'caption': {'text': 'NO ROOM TO PLACE',
                                      'reveal': [3.0, 3.6], 'out': 6.0},
                          'focal': {'x': 0.5, 'y': 0.3}}}
        errors = {}
        for env, tag in ((ENV1080, '1080p'), (ENV540, '540p')):
            with tempfile.TemporaryDirectory() as td:
                proc, _ = build_manifest([shot], env, td)
                self.assertNotEqual(proc.returncode, 0,
                                    f'unplaceable data built at {tag}')
                errors[tag] = proc.stderr
        for tag, err in errors.items():
            self.assertIn('jointly', err,
                          f'{tag} refusal is not the joint search: '
                          f'{err[-300:]}')


class RegistrationCoverageRerun(unittest.TestCase):
    """EXIT (ERRATA-1 E-2): Batch 5's R-1 re-runs after H +
    31 changed chart layout; chart-marker is no longer a
    named residual — the residual set is donut-only."""

    def test_e2_r1_rerun(self):
        proc = subprocess.run(
            [sys.executable, '-m', 'unittest',
             'test_v211_batch5.RegistrationCoverage', '-v'],
            cwd=os.path.join(ROOT, 'scripts'),
            capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0,
                         proc.stdout[-1500:] + proc.stderr[-1500:])
        b5 = open(os.path.join(ROOT, 'scripts',
                               'test_v211_batch5.py')).read()
        m = re.search(r'NAMED_RESIDUALS = \{([^}]*)\}', b5)
        self.assertIsNotNone(m)
        self.assertNotIn('chart-marker', m.group(1),
                         'chart-marker still a named residual')
        self.assertIn('chart-donut-segment', m.group(1),
                      'chart-donut-segment must stay a named residual')


if __name__ == '__main__':
    unittest.main(verbosity=2)
