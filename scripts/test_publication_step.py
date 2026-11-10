import importlib.util
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location('publication_step', Path(__file__).with_name('publication_step.py'))
pub = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pub)

class SubtitleTests(unittest.TestCase):
    good = '1\n00:00:00,000 --> 00:00:01,250\nSilver rose\n\n2\n00:00:01,250 --> 00:00:02,000\nthen fell.\n'
    def test_green(self):
        self.assertEqual(2, pub.validate_srt(self.good.encode(), 'Silver rose then fell.'))
    def test_changed_word(self):
        with self.assertRaisesRegex(ValueError, 'narration'):
            pub.validate_srt(self.good.replace('rose', 'soared').encode(), 'Silver rose then fell.')
    def test_overlap(self):
        with self.assertRaisesRegex(ValueError, 'overlap'):
            pub.validate_srt(self.good.replace('00:00:01,250 -->', '00:00:01,249 -->').encode(), 'Silver rose then fell.')
    def test_bad_timestamp(self):
        with self.assertRaisesRegex(ValueError, 'timestamp'):
            pub.validate_srt(self.good.replace('00:00:01,250 -->', '00:00:61,250 -->').encode(), 'Silver rose then fell.')
    def test_more_than_two_lines(self):
        with self.assertRaisesRegex(ValueError, 'lines'):
            pub.validate_srt(self.good.replace('Silver rose', 'Silver\nrose\nagain').encode(), 'Silver rose again then fell.')
    def test_invalid_utf8(self):
        with self.assertRaisesRegex(ValueError, 'UTF-8'):
            pub.validate_srt(b'\xff', 'anything')

class ClaimTests(unittest.TestCase):
    def test_supported(self):
        pub.check_claims(['C1'], {'C1': {'evidence_status': 'SUPPORTED'}})
    def test_unverified_claim_rejected(self):
        with self.assertRaisesRegex(ValueError, 'SUPPORTED'):
            pub.check_claims(['C2'], {'C2': {'evidence_status': 'UNSUPPORTED'}})
    def test_missing_claim_rejected(self):
        with self.assertRaisesRegex(ValueError, 'claim'):
            pub.check_claims([], {})

if __name__ == '__main__':
    unittest.main()
