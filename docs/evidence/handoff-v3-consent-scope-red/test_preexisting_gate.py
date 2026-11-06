"""Historical red: general consent alone does not enforce scope or input hashes."""
from pathlib import Path
import tempfile, unittest
import front_safety as safety
from front_common import encode, POLICY
from front_handoff_v3_export import _record_scope, CONSENT

class PreexistingGateRed(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        (self.root / 'PROJECT.json').write_bytes(encode({'front_policy': POLICY, 'run_key': 'SYNTHETIC', 'authorization_origin': {'project_id': 'SYNTHETIC'}}))
        safety.consent(self.root, 'TEST ONLY audio approval', 'TEST-ONLY:audio', 0)
        self.bindings = {'script_sha256': '1'*64, 'master_sha256': '2'*64, 'timing_sha256': '3'*64, 'shots_sha256': '4'*64}
        _record_scope(self.root, self.bindings, 'TEST ONLY record', 'TEST-ONLY:record')
    def mutate(self, fn):
        import json
        path = self.root / CONSENT
        record = json.loads(path.read_text())
        fn(record)
        path.write_bytes(encode(record))
    def test_wrong_scope_should_be_rejected(self):
        self.mutate(lambda d: d.update(scope='audio'))
        with self.assertRaises(ValueError): safety.require_consent(self.root)
    def test_wrong_input_should_be_rejected(self):
        self.mutate(lambda d: d['bindings'].update(timing_sha256='f'*64))
        with self.assertRaises(ValueError): safety.require_consent(self.root)

if __name__ == '__main__': unittest.main()
