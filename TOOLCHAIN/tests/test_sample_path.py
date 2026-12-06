"""Programme items (e)+(m): the one sample path.

sample_windows.py is the ONE window implementation the
builder cuts by and the D12 seal recomputes from;
build_samples.py publishes the sample set atomically
(temp build, manifest last) with the samples cut from
the episode's FULL MIX (measured, never declared) and
an input identity verified at consumption. The builder
tests run on synthetic lavfi/numpy media; the E14
window case runs the real episode's recorded numbers
(its sealed excerpts vs the shared implementation's
recomputation from cue boundaries in that neighbourhood).
"""
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
import wave
from pathlib import Path
from unittest import mock

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'tests'),
                str(ROOT / 'SYSTEM/scripts/python')]
import build_samples as B  # noqa: E402
import sample_windows as W  # noqa: E402

SR = 48000
EPISODE_S = 90.0
SPANS = [{'span_start': 0.0, 'span_end': 30.0},
         {'span_start': 30.0, 'span_end': 50.0},
         {'span_start': 50.0, 'span_end': 90.0}]


def _write_wav(path, samples):
    pcm = (np.clip(samples, -1.0, 1.0) * 32767).astype('<i2')
    with wave.open(str(path), 'wb') as fh:
        fh.setnchannels(1)
        fh.setsampwidth(2)
        fh.setframerate(SR)
        fh.writeframes(pcm.tobytes())


def _media(work):
    """The synthetic episode kit: a 90 s narration (silent
    40-60 s), the full mix (narration + a -37 dBFS bed
    throughout), the cues file and three 20 s window
    videos matching the shared windows for SPANS."""
    t = np.arange(int(EPISODE_S * SR)) / SR
    narration = 0.3 * np.sin(2 * np.pi * 440 * t)
    narration[int(40 * SR):int(60 * SR)] = 0.0
    mix = narration + 0.02 * np.sin(2 * np.pi * 220 * t)
    narr_p = work / 'narration.wav'
    mix_p = work / 'mix.wav'
    _write_wav(narr_p, narration)
    _write_wav(mix_p, mix)
    cues_p = work / 'cues.json'
    cues_p.write_text(json.dumps({'spans': SPANS}),
                      encoding='utf-8')
    videos = {}
    for label in ('beginning', 'middle', 'end'):
        vp = work / f'window-{label}.mp4'
        subprocess.run(
            ['ffmpeg', '-y', '-v', 'error', '-f', 'lavfi',
             '-i', 'color=c=black:s=320x180:r=30:d=20',
             '-c:v', 'libx264', '-preset', 'ultrafast',
             '-crf', '51', '-pix_fmt', 'yuv420p', str(vp)],
            check=True)
        videos[label] = vp
    return mix_p, narr_p, cues_p, videos


def _req(work, out_dir, mix_p, narr_p, cues_p, videos,
         **over):
    req = {'mix': str(mix_p),
           'mix_sha256': W.sha256_file(mix_p),
           'narration': str(narr_p),
           'narration_sha256': W.sha256_file(narr_p),
           'cues': str(cues_p),
           'out_dir': str(out_dir),
           'window_videos': {k: str(v) for k, v
                             in videos.items()}}
    req.update(over)
    return req


def _live(mix_p, narr_p, cues_p, videos):
    return {'mix': str(mix_p), 'narration': str(narr_p),
            'cues': str(cues_p),
            'window_videos': {k: str(v) for k, v
                              in videos.items()}}


class SampleWindows(unittest.TestCase):
    """The shared window implementation."""

    def test_e14_windows_recomputed_from_cues(self):
        # E14's sealed record (2026-12-04) declares the
        # middle excerpt [315.112, 335.178] and the end
        # [631.545, 651.545] for a 651.55 s episode; the
        # cue boundaries in that neighbourhood (cue
        # E14_059 starts 315.109, E14_062 ends 335.169)
        # must recompute to the same windows.
        spans = [{'span_start': a, 'span_end': b}
                 for a, b in [(0.0, 100.0), (100.0, 200.0),
                              (200.0, 300.0), (300.0, 315.109),
                              (315.109, 320.0), (320.0, 335.169),
                              (335.169, 400.0), (400.0, 500.0),
                              (500.0, 651.55)]]
        windows = W.compute_windows(651.55, spans)
        sealed = [(0.0, 20.0), (315.112, 335.178),
                  (631.545, 651.545)]
        for got, (want_s, want_e) in zip(windows, sealed):
            self.assertAlmostEqual(got['start_s'], want_s,
                                   delta=W.TOLERANCE_S)
            self.assertAlmostEqual(got['end_s'], want_e,
                                   delta=W.TOLERANCE_S)
        self.assertEqual(
            W.validate_windows(windows, 651.55, spans=spans),
            [])

    def test_unsnapped_middle_when_no_boundary_on_a_side(self):
        spans = [{'span_start': 40.0, 'span_end': 90.0}]
        windows = W.compute_windows(90.0, spans)
        middle = windows[1]
        self.assertAlmostEqual(middle['start_s'], 35.0)
        self.assertAlmostEqual(middle['end_s'], 90.0)

    def test_too_short_episode_refused(self):
        with self.assertRaises(ValueError):
            W.compute_windows(60.0, SPANS)
        with self.assertRaises(ValueError):
            W.compute_windows(30.0, SPANS)

    def test_malformed_spans_refused(self):
        with self.assertRaises(ValueError):
            W.cue_boundaries([{'span_start': 5.0,
                               'span_end': 5.0}])
        with self.assertRaises(ValueError):
            W.cue_boundaries([[0.0, 20.0]])
        with self.assertRaises(ValueError):
            W.cue_boundaries([{'span_start': 'x',
                               'span_end': 20.0}])

    # The E15 shape (2026-12-06): one unbroken cue of
    # ~9.6 s (E15_069, 304.9559-314.5959) straddles the
    # middle window's target end, so the cue snap forces
    # the middle window long — 285.8869-314.5959, 28.71 s
    # over a 593.38 s episode. The builder's own output
    # must validate under the seal; before the fix the
    # seal demanded exactly 20 s and refused it, a
    # contradiction no episode content could satisfy.
    E15_SPANS = [{'span_start': a, 'span_end': b}
                 for a, b in [(0.0, 100.0), (100.0, 200.0),
                              (200.0, 285.8869),
                              (285.8869, 296.0),
                              (296.0, 304.9559),
                              (304.9559, 314.5959),
                              (314.5959, 450.0),
                              (450.0, 593.38)]]

    def test_long_unbroken_cue_middle_validates(self):
        windows = W.compute_windows(593.38, self.E15_SPANS)
        middle = windows[1]
        self.assertAlmostEqual(middle['start_s'], 285.8869,
                               delta=W.TOLERANCE_S)
        self.assertAlmostEqual(middle['end_s'], 314.5959,
                               delta=W.TOLERANCE_S)
        self.assertGreater(middle['end_s']
                           - middle['start_s'], 28.0)
        self.assertEqual(
            W.validate_windows(windows, 593.38,
                               spans=self.E15_SPANS), [])

    def test_long_middle_hand_cut_to_20s_refused(self):
        windows = W.compute_windows(593.38, self.E15_SPANS)
        hand = [dict(w) for w in windows]
        hand[1] = {'label': 'middle',
                   'start_s': windows[1]['start_s'],
                   'end_s': windows[1]['start_s'] + 20.0}
        errors = W.validate_windows(hand, 593.38,
                                    spans=self.E15_SPANS)
        self.assertTrue(any('one implementation' in e
                            for e in errors), errors)

    def test_long_middle_mid_cue_cut_refused(self):
        windows = W.compute_windows(593.38, self.E15_SPANS)
        cut = [dict(w) for w in windows]
        cut[1] = {'label': 'middle', 'start_s': 290.0,
                  'end_s': 310.0}
        errors = W.validate_windows(cut, 593.38,
                                    spans=self.E15_SPANS)
        self.assertTrue(any('one implementation' in e
                            for e in errors), errors)

    def test_validate_windows_rejects_hand_placed_middle(self):
        windows = W.compute_windows(EPISODE_S, SPANS)
        shifted = [dict(w) for w in windows]
        shifted[1] = {'label': 'middle', 'start_s': 32.0,
                      'end_s': 52.0}
        errors = W.validate_windows(shifted, EPISODE_S,
                                    spans=SPANS)
        self.assertTrue(any('one implementation' in e
                            for e in errors), errors)

    def test_input_identity_binds_every_input(self):
        payload = {'a': 1, 'b': [1, 2]}
        base = W.input_identity(payload)
        self.assertNotEqual(
            base, W.input_identity({'a': 2, 'b': [1, 2]}))
        self.assertEqual(base, W.input_identity(
            {'b': [1, 2], 'a': 1}))


class SampleBuilder(unittest.TestCase):
    """The atomic full-mix builder, on synthetic media."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.work = Path(self.tmp.name) / 'inputs'
        self.work.mkdir()
        self.out = Path(self.tmp.name) / 'out'
        (self.mix_p, self.narr_p, self.cues_p,
         self.videos) = _media(self.work)

    def _build(self, **over):
        return B.build(_req(self.work, self.out, self.mix_p,
                            self.narr_p, self.cues_p,
                            self.videos, **over))

    def test_happy_path_publishes_a_verifiable_set(self):
        manifest = self._build()
        self.assertEqual(manifest['schema'], W.MANIFEST_SCHEMA)
        self.assertEqual(
            [w['label'] for w in manifest['windows']],
            ['beginning', 'middle', 'end'])
        self.assertGreater(
            manifest['full_mix_measurement']
            ['bed_dbfs_over_narration_inactive'],
            B.BED_FLOOR_DBFS)
        probe = manifest['outputs']['samples']['probe']
        self.assertEqual((probe['width'], probe['height']),
                         (960, 540))
        self.assertAlmostEqual(probe['duration_s'], 60.0,
                               delta=1.5)
        self.assertEqual(B.verify_published(self.out), [])
        self.assertEqual(B.verify_published(
            self.out, live=_live(self.mix_p, self.narr_p,
                                 self.cues_p, self.videos)),
            [])

    def test_changed_input_changes_identity_and_stales(self):
        first = self._build()
        # Change one input: the middle window video.
        vp = self.videos['middle']
        subprocess.run(
            ['ffmpeg', '-y', '-v', 'error', '-f', 'lavfi',
             '-i', 'color=c=white:s=320x180:r=30:d=20',
             '-c:v', 'libx264', '-preset', 'ultrafast',
             '-crf', '51', '-pix_fmt', 'yuv420p', str(vp)],
            check=True)
        errors = B.verify_published(
            self.out, live=_live(self.mix_p, self.narr_p,
                                 self.cues_p, self.videos))
        self.assertTrue(any('STALE' in e for e in errors),
                        errors)
        second = self._build()
        self.assertNotEqual(first['input_identity'],
                            second['input_identity'])
        self.assertEqual(B.verify_published(
            self.out, live=_live(self.mix_p, self.narr_p,
                                 self.cues_p, self.videos)),
            [])

    def test_interrupted_build_publishes_nothing(self):
        first = self._build()
        samples_sha = first['outputs']['samples']['sha256']
        real_run = B._run
        calls = {'n': 0}

        def dying(cmd, **kw):
            calls['n'] += 1
            if calls['n'] == 2:
                raise RuntimeError('simulated interruption '
                                   'at the mux')
            return real_run(cmd, **kw)

        fresh_out = Path(self.tmp.name) / 'fresh-out'
        with mock.patch.object(B, '_run', dying):
            with self.assertRaises(RuntimeError):
                B.build(_req(self.work, fresh_out, self.mix_p,
                             self.narr_p, self.cues_p,
                             self.videos))
        # No consumable token in the fresh directory...
        self.assertFalse(
            (fresh_out / 'samples-manifest.json').exists())
        self.assertFalse((fresh_out / 'samples.mp4').exists())
        self.assertTrue(B.verify_published(fresh_out))
        # ...and the previously published set is untouched.
        self.assertEqual(B.verify_published(self.out), [])
        manifest = json.loads(
            (self.out / 'samples-manifest.json').read_text(
                encoding='utf-8'))
        self.assertEqual(
            manifest['outputs']['samples']['sha256'],
            samples_sha)

    def test_narration_only_mix_is_refused(self):
        req = _req(self.work, self.out, self.narr_p,
                   self.narr_p, self.cues_p, self.videos)
        with self.assertRaisesRegex(B.BuildError,
                                    'narration-only'):
            B.build(req)
        self.assertFalse(
            (self.out / 'samples-manifest.json').exists())

    def test_declared_hash_mismatch_is_refused(self):
        req = _req(self.work, self.out, self.mix_p,
                   self.narr_p, self.cues_p, self.videos)
        req['mix_sha256'] = '0' * 64
        with self.assertRaisesRegex(B.BuildError, 'SHA-256'):
            B.build(req)

    def test_stale_window_video_is_refused(self):
        # A window video whose duration does not match its
        # window (the E14 stale per-window reuse shape).
        short = self.work / 'window-short.mp4'
        subprocess.run(
            ['ffmpeg', '-y', '-v', 'error', '-f', 'lavfi',
             '-i', 'color=c=black:s=320x180:r=30:d=7',
             '-c:v', 'libx264', '-preset', 'ultrafast',
             '-crf', '51', '-pix_fmt', 'yuv420p', str(short)],
            check=True)
        videos = dict(self.videos)
        videos['middle'] = short
        req = _req(self.work, self.out, self.mix_p,
                   self.narr_p, self.cues_p, videos)
        with self.assertRaisesRegex(B.BuildError,
                                    'stale or wrong'):
            B.build(req)

    def test_free_space_guard_refuses_before_output(self):
        usage = shutil.disk_usage(self.out.parent)
        starved = type(usage)(total=usage.total, used=usage.used,
                              free=0)
        with mock.patch.object(B.shutil, 'disk_usage',
                               return_value=starved):
            with self.assertRaisesRegex(B.BuildError,
                                        'free space'):
                self._build()
        self.assertFalse(
            (self.out / 'samples-manifest.json').exists())

    def test_deliverable_block_is_generated_from_manifest(self):
        self._build()
        record = self.out / 'scene-sample-record.json'
        record.write_text('{}', encoding='utf-8')
        # The published set must sit beside the record for
        # the block writer to bind the manifest by hash.
        manifest = B.build(_req(self.work, self.out,
                                self.mix_p, self.narr_p,
                                self.cues_p, self.videos,
                                record=str(record)))
        doc = json.loads(record.read_text(encoding='utf-8'))
        block = doc['deliverable']
        self.assertEqual(block['sha256'],
                         manifest['outputs']['samples']
                         ['sha256'])
        self.assertEqual(
            block['completion_manifest']['sha256'],
            hashlib.sha256(
                (self.out / 'samples-manifest.json')
                .read_bytes()).hexdigest())
        self.assertEqual(
            [(e['start_s'], e['end_s'])
             for e in block['excerpts']],
            [(w['start_s'], w['end_s'])
             for w in manifest['windows']])


if __name__ == '__main__':
    unittest.main()
