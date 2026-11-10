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

class LockedNarrationTests(unittest.TestCase):
    script = b'# 01_SCRIPT\nPipeline Version: Pipeline v4.2\nRun Key: TEST\nRevision: T1\nStatus: DRAFT\n\n## BEAT 1 - Test\n### CHUNK 1\n#### TRANSCRIPT\nSilver rose.\n'
    def test_native_parser_and_shots_match(self):
        self.assertEqual('Silver rose.', pub.locked_narration(self.script, [{'narration': 'Silver rose.'}]))
    def test_shot_text_changed(self):
        with self.assertRaisesRegex(ValueError, 'differs from locked narration'):
            pub.locked_narration(self.script, [{'narration': 'Silver fell.'}])

class MetadataTests(unittest.TestCase):
    def setUp(self):
        self.claims = {'C1': {'evidence_status': 'SUPPORTED'}}
        self.shots = [{'shot_id': 'A', 'start_frame': 0, 'end_frame': 300}, {'shot_id': 'B', 'start_frame': 300, 'end_frame': 600}, {'shot_id': 'C', 'start_frame': 600, 'end_frame': 900}]
        self.draft = {'recommendation': 1, 'angles': [{'angle': str(i), 'title': f'Title {i}', 'prompt': f'Image {i}; 16:9, no photoreal identifiable real people, no fake documents', 'claim_ids': ['C1']} for i in range(3)], 'description_parts': [{'text': 'Supported hook and summary', 'claim_ids': ['C1']}], 'sources': ['https://example.org/source'], 'image_credits': ['example private credit'], 'chapters': [{'shot_id': x, 'title': x, 'claim_ids': ['C1']} for x in 'ABC'], 'tags': ['one tag', 'two'], 'pinned_question': {'text': 'What happened?', 'claim_ids': ['C1']}}
    def test_green(self):
        self.assertIn('PRIVATE TEST DRAFT', pub.validate_metadata(self.draft, self.claims, self.shots, 30))
    def test_unsupported_hook(self):
        self.draft['angles'][0]['claim_ids'] = ['C2']
        with self.assertRaisesRegex(ValueError, 'SUPPORTED'): pub.validate_metadata(self.draft, self.claims, self.shots, 30)
    def test_duplicate_title(self):
        self.draft['angles'][1]['title'] = self.draft['angles'][0]['title']
        with self.assertRaisesRegex(ValueError, 'duplicate'): pub.validate_metadata(self.draft, self.claims, self.shots, 30)
    def test_title_limit(self):
        self.draft['angles'][0]['title'] = 'a' * 101
        with self.assertRaisesRegex(ValueError, 'title'): pub.validate_metadata(self.draft, self.claims, self.shots, 30)
    def test_description_byte_limit(self):
        self.draft['description_parts'][0]['text'] = 'é' * 2500
        with self.assertRaisesRegex(ValueError, 'description'): pub.validate_metadata(self.draft, self.claims, self.shots, 30)
    def test_tags_with_space_quote_cost(self):
        self.draft['tags'] = ['a' * 497 + ' b']
        with self.assertRaisesRegex(ValueError, 'tags'): pub.validate_metadata(self.draft, self.claims, self.shots, 30)
    def test_unsafe_prompt(self):
        self.draft['angles'][0]['prompt'] = '16:9 dramatic photo'
        with self.assertRaisesRegex(ValueError, 'prompt'): pub.validate_metadata(self.draft, self.claims, self.shots, 30)
    def test_more_than_three_thumbnail_words(self):
        self.draft['angles'][0]['thumbnail_text'] = 'one two three four'
        with self.assertRaisesRegex(ValueError, 'three words'): pub.validate_metadata(self.draft, self.claims, self.shots, 30)
    def test_missing_chapter_shot(self):
        self.draft['chapters'][1]['shot_id'] = 'missing'
        with self.assertRaisesRegex(ValueError, 'shot'): pub.validate_metadata(self.draft, self.claims, self.shots, 30)

if __name__ == '__main__':
    unittest.main()
