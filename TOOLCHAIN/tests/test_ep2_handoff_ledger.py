"""Era-rule شورا decision (2026-12-02): negative controls for the
hash-pinned sealed EP2 handoff-ledger terminator tolerance in
fixture_support.sealed_ep2_handoff_ledger.

The tolerance engages only for the one sealed artifact (SHA-256
72fcb523…); every drift shape below must stay BLOCKED. These tests
live outside test_front_milestone2 because that suite's test-name
digest is pinned in the acceptance registry.
"""
from pathlib import Path
import hashlib
import json
import os
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'tests'),
                str(ROOT / 'SYSTEM/scripts/python')]
import fixture_support
from fixture_support import (project_fixture, frozen_ep2_research,
                             sealed_ep2_handoff_ledger)
import front_common as C
import front_safety as S
import front_text as T


class Ep2HandoffLedger(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name)
        self.env = patch.dict(os.environ, {
            'LEDGER_CHANNEL_DIR': str(self.base / 'channel'),
            'LEDGER_FRONT_CHECKPOINT_DIR': str(self.base / 'checkpoints'),
            'LEDGER_FRONT_FAILURE_LOG': str(self.base / 'failures.jsonl')})
        self.env.start()
        self.addCleanup(self.env.stop)

    def moved_copy(self):
        # The milestone2 doctor test's own recipe: a disposable copy
        # of the sealed fixture at a different location (the
        # tolerance keys on the ledger hash, never on the path),
        # declaring its pre-record-system age through the stage
        # gate's legacy path; the sealed fixture is never rewritten.
        original = project_fixture('ep2')
        moved = self.base / 'different-location' / 'EPISODE_2'
        shutil.copytree(original, moved)
        (moved / 'legacy-no-record.json').write_text(json.dumps(
            {'episode': 'EP2',
             'reason': 'Historical fixture episode; predates the '
                       'episode-state record system.'}))
        S.new_epoch(moved)
        S.restore_check_consent(moved, 'SYNTHETIC TEST ONLY',
                                'TEST-ONLY:restore')
        return moved

    def ledger_path(self, project):
        ref = C.project(project)['front_handoff_ledger']
        return project / ref['file']

    def missing_errors(self, doctor_result):
        return {row['check']: row['error']
                for row in doctor_result['missing']}

    def test_sealed_fixture_doctor_passes(self):
        moved = self.moved_copy()
        self.assertEqual(S.doctor(moved)['status'], 'BLOCKED')
        with frozen_ep2_research(moved):
            self.assertEqual(S.doctor(moved)['status'],
                             'RESTORE_CHECK_PASS')
        self.assertEqual(S.doctor(moved)['status'], 'BLOCKED')

    def test_flipped_cell_blocks(self):
        moved = self.moved_copy()
        path = self.ledger_path(moved)
        raw = path.read_bytes()
        path.write_bytes(raw[:5000] + bytes([raw[5000] ^ 1])
                         + raw[5001:])
        with frozen_ep2_research(moved):
            result = S.doctor(moved)
        self.assertEqual(result['status'], 'BLOCKED')
        self.assertIn('handoff_claim_mapping',
                      self.missing_errors(result))

    def test_single_lf_terminator_blocks(self):
        moved = self.moved_copy()
        path = self.ledger_path(moved)
        raw = path.read_bytes()
        self.assertEqual(raw.count(b'\r\n'), 16)
        path.write_bytes(raw.replace(b'\r\n', b'\n', 1))
        with frozen_ep2_research(moved):
            result = S.doctor(moved)
        self.assertEqual(result['status'], 'BLOCKED')
        self.assertIn('handoff_claim_mapping',
                      self.missing_errors(result))

    def test_unpinned_project_blocks(self):
        # A self-consistent but unpinned project: its ledger is
        # LF-normalised except one CRLF terminator, and PROJECT.json
        # records the doctored bytes' own hash. The tolerance keys
        # on the pinned hash only, so the strict production
        # comparison still refuses the mixed terminators.
        moved = self.moved_copy()
        path = self.ledger_path(moved)
        raw = path.read_bytes()
        doctored = raw.replace(b'\r\n', b'\n').replace(
            b'\n', b'\r\n', 1)
        path.write_bytes(doctored)
        project_file = moved / 'PROJECT.json'
        config = json.loads(project_file.read_text())
        config['front_handoff_ledger']['sha256'] = hashlib.sha256(
            doctored).hexdigest()
        project_file.write_bytes(C.encode(config))
        with frozen_ep2_research(moved):
            result = S.doctor(moved)
        self.assertEqual(result['status'], 'BLOCKED')
        self.assertIn('handoff_claim_mapping',
                      self.missing_errors(result))

    def test_changed_sealed_bytes_block(self):
        # Appending a byte changes the sealed bytes: the recorded
        # SHA-256 no longer matches, so no normalisation is reached.
        moved = self.moved_copy()
        path = self.ledger_path(moved)
        path.write_bytes(path.read_bytes() + b'\n')
        with frozen_ep2_research(moved):
            result = S.doctor(moved)
        self.assertEqual(result['status'], 'BLOCKED')
        self.assertIn('handoff_claim_mapping',
                      self.missing_errors(result))

    def test_repinned_terminator_shape_blocks(self):
        # Re-pointing the pin at a doctored copy (the future re-pin
        # scenario the shape guards exist for): one terminator
        # turned to LF leaves the normalised bytes equal to the
        # recompute, so only the terminator count guard can block.
        moved = self.moved_copy()
        path = self.ledger_path(moved)
        doctored = path.read_bytes().replace(b'\r\n', b'\n', 1)
        path.write_bytes(doctored)
        digest = hashlib.sha256(doctored).hexdigest()
        project_file = moved / 'PROJECT.json'
        config = json.loads(project_file.read_text())
        config['front_handoff_ledger']['sha256'] = digest
        project_file.write_bytes(C.encode(config))
        with patch.object(fixture_support,
                          'EP2_HANDOFF_LEDGER_SHA256', digest):
            with frozen_ep2_research(moved):
                result = S.doctor(moved)
        self.assertEqual(result['status'], 'BLOCKED')
        self.assertIn('record terminators differ',
                      self.missing_errors(result)
                      ['handoff_claim_mapping'])

    def test_repinned_cell_drift_blocks(self):
        # Same re-pointed pin, one cell byte flipped: the terminator
        # shape is intact, so the normalised byte comparison itself
        # must catch the drift.
        moved = self.moved_copy()
        path = self.ledger_path(moved)
        raw = path.read_bytes()
        doctored = raw[:5000] + bytes([raw[5000] ^ 1]) + raw[5001:]
        path.write_bytes(doctored)
        digest = hashlib.sha256(doctored).hexdigest()
        project_file = moved / 'PROJECT.json'
        config = json.loads(project_file.read_text())
        config['front_handoff_ledger']['sha256'] = digest
        project_file.write_bytes(C.encode(config))
        with patch.object(fixture_support,
                          'EP2_HANDOFF_LEDGER_SHA256', digest):
            with frozen_ep2_research(moved):
                result = S.doctor(moved)
        self.assertEqual(result['status'], 'BLOCKED')
        self.assertIn('projection differs',
                      self.missing_errors(result)
                      ['handoff_claim_mapping'])


if __name__ == '__main__':
    unittest.main(verbosity=2)
