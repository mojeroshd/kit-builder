import importlib.util
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location('publication_step', Path(__file__).with_name('publication_step.py'))
pub = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pub)

class SubtitleTests(unittest.TestCase):
    good = '1\n00:00:00,000 --> 00:00:01,250\nSilver rose\n\n2\n00:00:01,250 --> 00:00:02,500\nthen fell.\n'
    def test_green(self):
        self.assertEqual(2, pub.validate_srt(self.good.encode(), 'Silver rose then fell.'))
    def test_changed_word(self):
        with self.assertRaisesRegex(ValueError, 'narration'):
            pub.validate_srt(self.good.replace('rose', 'soared').encode(), 'Silver rose then fell.')
    def test_overlap_within_tolerance_passes_with_note(self):
        notes = []
        count = pub.validate_srt(self.good.replace('00:00:01,250 -->', '00:00:01,249 -->').encode(), 'Silver rose then fell.', notes)
        self.assertEqual(2, count)
        self.assertEqual(1, len(notes))
        self.assertIn('1 ms', notes[0])
    def test_overlap_just_below_tolerance_passes(self):
        notes = []
        count = pub.validate_srt(self.good.replace('00:00:01,250 -->', '00:00:00,918 -->').encode(), 'Silver rose then fell.', notes)
        self.assertEqual(2, count)
        self.assertEqual(1, len(notes))
        self.assertIn('332 ms', notes[0])
    def test_overlap_at_tolerance_passes_with_note(self):
        # v2.7 (harvest-5 F24): 333 ms is strictly under the
        # one-third second the owner decision (2026-11-18)
        # accepts — it passes with the note; the old test pinned
        # the comparison bug (>= 333) the decision contradicts.
        notes = []
        count = pub.validate_srt(self.good.replace('00:00:01,250 -->', '00:00:00,917 -->').encode(), 'Silver rose then fell.', notes)
        self.assertEqual(2, count)
        self.assertEqual(1, len(notes))
        self.assertIn('333 ms', notes[0])
    def test_overlap_one_ms_past_tolerance_rejected(self):
        with self.assertRaisesRegex(ValueError, 'overlap'):
            pub.validate_srt(self.good.replace('00:00:01,250 -->', '00:00:00,916 -->').encode(), 'Silver rose then fell.')
    def test_overlap_above_tolerance_rejected(self):
        with self.assertRaisesRegex(ValueError, 'overlap'):
            pub.validate_srt(self.good.replace('00:00:01,250 -->', '00:00:00,850 -->').encode(), 'Silver rose then fell.')
    def test_changed_word_with_tolerated_overlap_still_rejected(self):
        with self.assertRaisesRegex(ValueError, 'narration'):
            pub.validate_srt(self.good.replace('rose', 'soared').replace('00:00:01,250 -->', '00:00:01,249 -->').encode(), 'Silver rose then fell.')
    def test_bad_timestamp(self):
        with self.assertRaisesRegex(ValueError, 'timestamp'):
            pub.validate_srt(self.good.replace('00:00:01,250 -->', '00:00:61,250 -->').encode(), 'Silver rose then fell.')
    def test_more_than_two_lines(self):
        with self.assertRaisesRegex(ValueError, 'lines'):
            pub.validate_srt(self.good.replace('Silver rose', 'Silver\nrose\nagain').encode(), 'Silver rose again then fell.')
    def test_invalid_utf8(self):
        with self.assertRaisesRegex(ValueError, 'UTF-8'):
            pub.validate_srt(b'\xff', 'anything')
    def test_one_cue_episode_dump_rejected(self):
        # Red-team B1 fixture (v2.6): the whole narration in a
        # single 100 ms cue passed every pre-fix check.
        narration = ('This is a test narration with several words in it '
                     'describing the episode for the viewer to read and '
                     'understand clearly over time.')
        bad = '1\n00:00:00,000 --> 00:00:00,100\n' + narration + '\n'
        with self.assertRaisesRegex(ValueError, 'reading-speed'):
            pub.validate_srt(bad.encode(), narration)
    def test_real_episode_shape_passes(self):
        # Phrase cues at delivered-episode pace (E7-E9 corpus:
        # median 2.7 wps, fastest cue 5.4 wps, shortest 0.98 s).
        narration = ('The treasury was empty by March, and the banks '
                     'that had lent against the old debt were failing '
                     'in silence.')
        srt = ('1\n00:00:00,000 --> 00:00:02,200\nThe treasury was empty by March,\n\n'
               '2\n00:00:02,200 --> 00:00:06,100\nand the banks that had lent against the old debt\n\n'
               '3\n00:00:06,100 --> 00:00:08,300\nwere failing in silence.\n')
        self.assertEqual(3, pub.validate_srt(srt.encode(), narration))
    def test_marginal_shortfall_within_tolerance_noted(self):
        # 2 words in 1.10 s: 100 ms under the 1.2 s floor — inside
        # the standing 333 ms timing tolerance, so a note, no fail.
        notes = []
        srt = ('1\n00:00:00,000 --> 00:00:01,100\nSilver rose\n\n'
               '2\n00:00:01,100 --> 00:00:02,350\nthen fell.\n')
        self.assertEqual(2, pub.validate_srt(srt.encode(), 'Silver rose then fell.', notes))
        self.assertEqual(1, len(notes))
        self.assertIn('reading-time floor', notes[0])

    def test_overlapping_spoken_spans_clamp(self):
        # E18 (2026-12-11): alignment token times overlap the
        # next sentence by 500 ms — more than overlap
        # tolerance + construction bound, so no cue end
        # satisfied both. End clamped to next start + 333.
        srt = ('1\n00:00:00,000 --> 00:00:01,833\nSilver rose\n\n'
               '2\n00:00:01,500 --> 00:00:03,000\nthen fell.\n')
        word_times = [(0, 1000), (1000, 2000),
                      (1500, 2200), (2200, 3000)]
        self.assertEqual(2, pub.validate_srt(
            srt.encode(), 'Silver rose then fell.',
            word_times=word_times))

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
        self.claims = {f'C{i}': {'evidence_status': 'SUPPORTED'} for i in range(1, 4)}
        self.shots = [{'shot_id': 'A', 'start_frame': 0, 'end_frame': 300}, {'shot_id': 'B', 'start_frame': 300, 'end_frame': 600}, {'shot_id': 'C', 'start_frame': 600, 'end_frame': 900}]
        self.draft = {'recommendation': 1, 'angles': [{'angle': str(i), 'title': f'Title {i}', 'prompt': f'Image {i}; 16:9, no photoreal identifiable real people, no fake documents', 'claim_ids': [f'C{i+1}']} for i in range(3)], 'description_parts': [{'text': 'Supported hook and summary', 'claim_ids': ['C1']}], 'sources': ['https://example.org/source'], 'image_credits': ['example private credit'], 'chapters': [{'shot_id': x, 'title': x, 'claim_ids': ['C1']} for x in 'ABC'], 'tags': ['one tag', 'two'], 'pinned_question': {'text': 'What happened?', 'claim_ids': ['C1']}}
    def test_green(self):
        self.assertIn('PRIVATE TEST DRAFT', pub.validate_metadata(self.draft, self.claims, self.shots, 30))
    def test_distinct_primary_claims_accepted(self):
        self.claims.update({'C2': {'evidence_status': 'SUPPORTED'}, 'C3': {'evidence_status': 'SUPPORTED'}})
        for angle, claim in zip(self.draft['angles'], ('C1', 'C2', 'C3')):
            angle['claim_ids'] = [claim, 'C1'] if claim != 'C1' else ['C1']
        self.assertIn('PRIVATE TEST DRAFT', pub.validate_metadata(self.draft, self.claims, self.shots, 30))
    def test_duplicate_primary_claims_rejected(self):
        self.claims.update({'C2': {'evidence_status': 'SUPPORTED'}, 'C3': {'evidence_status': 'SUPPORTED'}})
        self.draft['angles'][0]['claim_ids'] = ['C1', 'C2']
        self.draft['angles'][1]['claim_ids'] = ['C1', 'C3']
        self.draft['angles'][2]['claim_ids'] = ['C3']
        with self.assertRaisesRegex(ValueError, 'distinct primary'):
            pub.validate_metadata(self.draft, self.claims, self.shots, 30)
    def test_unsupported_hook(self):
        self.claims['C2']['evidence_status'] = 'UNSUPPORTED'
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

class StudioCompatibilityTests(unittest.TestCase):
    def test_committed_studio_style05(self):
        import hashlib
        data = (Path(__file__).parent / 'fixtures/publication/studio-style-05.srt').read_bytes()
        self.assertEqual(hashlib.sha256(data).hexdigest(), '9d1115eef1c8b3780f4159d538367d485d9f3c6c2b84a4b47e926226d0e94f1c')
        text = ('This was not a final accounting of his losses, but an urgent demand for additional funds. '
                'Follow the rule, the margin call and the bank credit to see what the record actually establishes. '
                'The rules distinguished contract types and existing positions, so that figure did not describe every account. '
                'The COMEX spot future closed at $20.20 on March 25 and $15.80 on March 26.')
        self.assertEqual(4, pub.validate_srt(data, text))

class OwnerImageTests(unittest.TestCase):
    def setUp(self):
        import tempfile
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
    def make(self, size=(1280,720), fmt='PNG', exif=None, pad=0):
        from PIL import Image
        path = self.root / ('test.jpg' if fmt == 'JPEG' else 'test.png')
        Image.new('RGB', size, 'red').save(path, format=fmt, **({'exif':exif} if exif else {}))
        if pad:
            with path.open('ab') as f: f.write(b'0' * pad)
        return path
    def test_green_png_and_jpg_and_ratio_tolerance(self):
        for fmt, size in [('PNG',(1280,720)), ('JPEG',(1920,1080)), ('PNG',(1290,720))]:
            self.assertIn(pub.validate_owner_image(self.make(size,fmt))['format'], ('PNG','JPEG'))
    def test_reject_small(self):
        with self.assertRaises(ValueError): pub.validate_owner_image(self.make((640,360)))
    def test_reject_bad_ratio(self):
        with self.assertRaises(ValueError): pub.validate_owner_image(self.make((1400,720)))
    def test_reject_other_format(self):
        from PIL import Image
        path = self.root / 'test.gif'
        Image.new('RGB', (1280,720), 'red').save(path, format='GIF')
        with self.assertRaises(ValueError): pub.validate_owner_image(path)
    def test_exact_size_limit(self):
        path = self.make()
        with path.open('ab') as f: f.write(b'0' * (2_000_000 - path.stat().st_size))
        self.assertEqual(2_000_000, pub.validate_owner_image(path)['bytes'])
    def test_reject_over_size(self):
        with self.assertRaises(ValueError): pub.validate_owner_image(self.make(pad=2_000_001))
    def test_reject_exif_detected_enlargement(self):
        from PIL import Image
        exif=Image.Exif(); exif[40962]=640; exif[40963]=360
        with self.assertRaises(ValueError): pub.validate_owner_image(self.make((1280,720),'JPEG',exif))
    def test_missing_provenance_is_not_a_native_pass(self):
        result=pub.validate_owner_image(self.make())
        self.assertIn('unverified', result['native_not_upscaled'])

class FixtureSelfCancellingTests(unittest.TestCase):
    """--fixture is self-cancelling (audit 2026-11-22, item S): it
    refuses real provenance, and its PRIVATE_FIXTURE output status
    has a reader that refuses it as a later input."""
    def test_fixture_with_synthetic_provenance_passes(self):
        self.assertEqual(
            'fixture',
            pub.validate_fixture_claim(True, 'SYNTHETIC', 'fixture.srt'))
    def test_fixture_with_real_release_url_refused(self):
        with self.assertRaisesRegex(ValueError, 'self-cancelling'):
            pub.validate_fixture_claim(
                True,
                'https://github.com/mojeroshd/kit-builder/releases/tag/test-x',
                'fixture.srt')
    def test_fixture_with_release_asset_name_refused(self):
        with self.assertRaisesRegex(ValueError, 'self-cancelling'):
            pub.validate_fixture_claim(True, 'fixture', 'captions.srt')
    def test_release_mode_still_requires_real_provenance(self):
        with self.assertRaisesRegex(ValueError, 'release URL'):
            pub.validate_fixture_claim(False, 'fixture', 'captions.srt')
        with self.assertRaisesRegex(ValueError, 'captions.srt'):
            pub.validate_fixture_claim(
                False,
                'https://github.com/mojeroshd/kit-builder/releases/tag/test-x',
                'other.srt')
        self.assertEqual(
            'release',
            pub.validate_fixture_claim(
                False,
                'https://github.com/mojeroshd/kit-builder/releases/tag/test-x',
                'captions.srt'))
    def test_fixture_manifest_refused_as_input(self):
        import json, tempfile
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'manifest.json').write_text(
                json.dumps({'status': 'PRIVATE_FIXTURE'}))
            (root / 'captions.srt').write_text('x')
            with self.assertRaisesRegex(ValueError, 'PRIVATE_FIXTURE'):
                pub.reject_fixture_manifest(root / 'manifest.json')
            with self.assertRaisesRegex(ValueError, 'PRIVATE_FIXTURE'):
                pub.reject_fixture_manifest(root / 'captions.srt')
            (root / 'manifest.json').write_text(
                json.dumps({'status': 'PRIVATE_DRAFT'}))
            pub.reject_fixture_manifest(root / 'captions.srt')

if __name__ == '__main__':
    unittest.main()
