#!/usr/bin/env python3
"""Episode state record + hard transition gates (owner decision, 2026-11-19).

Covers: record order enforcement, seal tampering, per-transition
blocked-when-missing / blocked-when-changed / passes-when-valid,
and the live wiring at Text Lock (script_locks.text_lock) and at
the final package step (scripts/publication_step.py).
"""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NATIVE = ROOT / 'TOOLCHAIN/SYSTEM/scripts/python'
sys.path.insert(0, str(NATIVE))
import episode_state as E  # the native core module, not scripts/episode_state.py (CLI)


class EpisodeStateFixture(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name)
        self.state = self.dir / 'episode-state.json'
        for name in ('plan.md', 'comparison.md', 'lock.json', 'voice.mp3',
                     'sample.mp4', 'full.mp4', 'package.zip'):
            (self.dir / name).write_bytes((name + '-bytes').encode())

    def record_all(self):
        E.record_stage(self.state, 'topic', 'plan.md', 'test', '2026-11-19')
        E.record_stage(self.state, 'comparison', 'comparison.md', 'test', '2026-11-19')


class RecordAndVerify(EpisodeStateFixture):
    def test_record_order_enforced(self):
        with self.assertRaisesRegex(ValueError, "previous stage 'topic'"):
            E.record_stage(self.state, 'comparison', 'comparison.md', 'test')
        self.record_all()
        rec = E.load(self.state)
        self.assertEqual(rec['stages']['topic']['recorded_by'], 'test')
        self.assertEqual(rec['stages']['comparison']['date'], '2026-11-19')

    def test_verify_missing_stage_blocks(self):
        E.record_stage(self.state, 'topic', 'plan.md', 'test')
        with self.assertRaisesRegex(ValueError, "'comparison' is not recorded"):
            E.verify_previous(self.state, 'text_lock')

    def test_verify_changed_artifact_blocks(self):
        self.record_all()
        (self.dir / 'comparison.md').write_bytes(b'tampered')
        with self.assertRaisesRegex(ValueError, 'SHA-256 mismatch'):
            E.verify_previous(self.state, 'text_lock')

    def test_verify_missing_artifact_blocks(self):
        self.record_all()
        (self.dir / 'comparison.md').unlink()
        with self.assertRaisesRegex(ValueError, 'artifact is missing'):
            E.verify_previous(self.state, 'text_lock')

    def test_verify_valid_passes(self):
        self.record_all()
        self.assertEqual(E.verify_previous(self.state, 'text_lock'), 'comparison')

    def test_tampered_record_blocks(self):
        self.record_all()
        text = self.state.read_text()
        self.state.write_text(text.replace('plan.md', 'forged.md'))
        with self.assertRaisesRegex(ValueError, 'altered since it was sealed'):
            E.load(self.state)

    def test_status_reports_stale(self):
        self.record_all()
        (self.dir / 'plan.md').write_bytes(b'changed')
        st = E.status(self.state)
        self.assertEqual(st['topic'], 'STALE')
        self.assertEqual(st['comparison'], 'recorded')
        self.assertEqual(st['voice'], 'missing')

    def test_enforce_near_legacy_is_inactive(self):
        self.assertIsNone(E.enforce_near([self.dir], 'voice'))


class TextLockWiring(EpisodeStateFixture):
    def test_text_lock_blocked_without_comparison(self):
        from script_locks import text_lock
        script = self.dir / 'script.md'
        script.write_text('Narration words here.\n')
        E.record_stage(self.state, 'topic', 'plan.md', 'test')
        with self.assertRaisesRegex(ValueError, "'comparison' is not recorded"):
            text_lock(script, 'a' * 64)

    def test_text_lock_blocked_on_changed_comparison(self):
        from script_locks import text_lock
        script = self.dir / 'script.md'
        script.write_text('Narration words here.\n')
        self.record_all()
        (self.dir / 'comparison.md').write_bytes(b'tampered')
        with self.assertRaisesRegex(ValueError, 'SHA-256 mismatch'):
            text_lock(script, 'a' * 64)

    def test_text_lock_gate_passes_with_valid_comparison(self):
        from script_locks import text_lock
        script = self.dir / 'script.md'
        script.write_text('Narration words here.\n')
        self.record_all()
        # The gate passes; the lock itself then fails for its own reasons
        # (no front lock/audit fixtures here) with a non-stage-gate error.
        with self.assertRaises(Exception) as ctx:
            text_lock(script, 'a' * 64)
        self.assertNotIn('Stage gate', str(ctx.exception))


class VoiceWiring(unittest.TestCase):
    def test_audioflow_run_enforces_voice_gate(self):
        source = (NATIVE / 'audioflow/workflow.py').read_text()
        self.assertIn("enforce_near([project['root']],'voice')", source)


class PublicationWiring(EpisodeStateFixture):
    def run_step(self):
        return subprocess.run(
            [sys.executable, '-B', str(ROOT / 'scripts/publication_step.py'),
             '--handoff', str(self.dir / 'handoff.json'), '--ledger', str(self.dir / 'ledger.json'),
             '--authored-json', str(self.dir / 'authored.json'), '--srt', str(self.dir / 'captions.srt'),
             '--srt-sha256', 'a' * 64, '--studio-release', 'fixture',
             '--studio-checksums', str(self.dir / 'SHA256SUMS'), '--checksums-sha256', 'b' * 64,
             '--fixture', '--out', str(self.dir / 'out')],
            capture_output=True, text=True)

    def test_publication_blocked_without_full_render(self):
        self.record_all()
        result = self.run_step()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("'full_render' is not recorded", result.stderr + result.stdout)

    def test_publication_gate_inactive_without_record(self):
        result = self.run_step()
        self.assertNotEqual(result.returncode, 0)
        self.assertNotIn('Stage gate', result.stderr + result.stdout)


if __name__ == '__main__':
    unittest.main()
