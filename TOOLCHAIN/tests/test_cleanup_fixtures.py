"""Additional cleanup regression checks; original 13-suite selection is unchanged."""
from pathlib import Path
import copy
import hashlib
import json
import shutil
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT/'SYSTEM/scripts/python'), str(ROOT/'tests')]
from fixture_support import FIXTURES, copy_project, project_fixture, frozen_ep2_research
import front_handoff_v2 as handoff
from handoff_history import compare


class CleanupFixtures(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.temp.cleanup)
        cls.base = Path(cls.temp.name)
        project = project_fixture('ep2')
        # v2.12 item 2: EP2 predates the episode-state
        # record system; the disposable fixture copy
        # declares that through the stage gate's own
        # legacy path before the handoff is assembled.
        (project/'legacy-no-record.json').write_text(json.dumps({'episode':'EP2','reason':'Historical fixture episode; predates the episode-state record system.'}))
        cls.ledger = json.loads((project/'PROJECT.json').read_text())['front_handoff_ledger']['file']
        with frozen_ep2_research(project):
            _, cls.payload, _ = handoff.assemble(project, cls.ledger)
        cls.current = cls.base/'current.zip'
        handoff.write_zip(cls.current, cls.payload)
        cls.old = FIXTURES/'handoffs/EP2_HANDOFF_K25.zip'

    def test_one_stored_copy_per_master(self):
        wavs = sorted(FIXTURES.rglob('*.wav'))
        self.assertEqual(len(wavs), 2)
        self.assertEqual(len({hashlib.sha256(p.read_bytes()).hexdigest() for p in wavs}), 2)
        for path in wavs:
            self.assertEqual(path.parts[-3:], ('audio', 'owner', 'narration_master.wav'))

    def test_aliases_only_in_disposable_copy(self):
        with tempfile.TemporaryDirectory() as td:
            for name in ('ep2', 'kreuger'):
                source = FIXTURES/name
                alias = '04_REMOTION_EPISODE/public/audio/narration.wav'
                self.assertFalse((source/alias).exists())
                project = copy_project(name, Path(td)/name)
                self.assertEqual((project/alias).read_bytes(), (source/'audio/owner/narration_master.wav').read_bytes())
                self.assertFalse((source/alias).exists())

    def test_current_baseline_and_all_entries(self):
        from acceptance_rebuild import EXPECTED_SHA256, EXPECTED_SIZE
        self.assertEqual(hashlib.sha256(self.current.read_bytes()).hexdigest(), EXPECTED_SHA256)
        self.assertEqual(self.current.stat().st_size, EXPECTED_SIZE)
        result = compare(self.old, self.current, self.ledger)
        self.assertEqual(sum(r['byte_identical'] for r in result['entries']), 34)
        self.assertTrue(result['fingerprint_matches'])

    def altered(self, filename, transform):
        payload = copy.deepcopy(self.payload)
        transform(payload)
        path = self.base/filename
        handoff.write_zip(path, payload)
        return path

    def test_non_document_change_is_rejected(self):
        changed = self.altered('script.zip', lambda p: p.update({'script/locked-script.md': b'changed'}))
        with self.assertRaisesRegex(ValueError, 'Undocumented entry'):
            compare(self.old, changed, self.ledger)

    def test_other_manifest_field_is_rejected(self):
        def change(payload):
            manifest = json.loads(payload['manifest.json'])
            manifest['producer']['source_sha256'] = '0'*64
            payload['manifest.json'] = handoff.canonical(manifest)
        changed = self.altered('producer.zip', change)
        with self.assertRaisesRegex(ValueError, 'Undocumented manifest'):
            compare(self.old, changed, self.ledger)

    def test_wrong_fingerprint_is_rejected(self):
        def change(payload):
            manifest = json.loads(payload['manifest.json'])
            manifest['input_fingerprint'] = '0'*64
            payload['manifest.json'] = handoff.canonical(manifest)
        changed = self.altered('fingerprint.zip', change)
        with self.assertRaisesRegex(ValueError, 'fingerprint does not match'):
            compare(self.old, changed, self.ledger)


if __name__ == '__main__':
    unittest.main(verbosity=2)
