#!/usr/bin/env python3
"""Agent-fetched competitor transcript route (owner decision, 2026-11-19).

The owner ruled the agent fetches competitor subtitles directly and records
origin agent_fetched with retrieval method, retrieval date and each file's
exact SHA-256 (research-story v16, K25); owner supply is the fallback only.
Covers: research_stage.evaluate accepting supplied_by 'agent' receipts,
the import/provenance functions, and research_bridge's
validate_agent_transcript_transfer byte/provenance checks incl. negatives.
The owner-supplied route must keep working unchanged.
"""
import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NATIVE = ROOT / 'TOOLCHAIN/SYSTEM/scripts/python'
sys.path.insert(0, str(NATIVE))
import research_bridge as B
import research_stage as S

H = lambda raw: hashlib.sha256(raw).hexdigest()

SRT_A = (b"1\n00:00:01,000 --> 00:00:04,000\n"
         b"In October nineteen oh seven the Knickerbocker Trust collapsed.\n\n"
         b"2\n00:00:05,000 --> 00:00:09,000\n"
         b"Morgan gathered the bankers in his library and locked the door.\n")
SRT_B = (b"1\n00:00:01,000 --> 00:00:04,000\n"
         b"The panic spread from the trust companies to the stock exchange.\n\n"
         b"2\n00:00:05,000 --> 00:00:09,000\n"
         b"Within two years Congress began work on a central bank.\n")
VID_A, VID_B = 'AAAAAAAAAAA', 'BBBBBBBBBBB'
QUOTE_A = 'Morgan gathered the bankers in his library and locked the door.'
QUOTE_B = 'Within two years Congress began work on a central bank.'


def receipt(vid, name, raw, by):
    p = S.subtitles(raw, 'srt')
    return {'video_id': vid, 'language': 'en', 'supplied_by': by, 'coverage': 'full',
            'format': 'srt', 'evidence': {'file': name, 'sha256': H(raw)},
            'text_sha256': p['text_sha256'], 'segments': p['segments']}


def audit(by):
    return {'schema': S.SCHEMA,
            'search': {'method': 'public_metadata', 'observed_at': '2026-11-19',
                       'queries': ['panic of 1907'],
                       'evidence': {'file': 'evidence/search.json', 'sha256': H(b'{}')},
                       'limitations': 'test fixture'},
            'videos': [
                {'video_id': VID_A, 'title': 'Video A',
                 'url': 'https://www.youtube.com/watch?v=' + VID_A, 'language': 'en',
                 'transcript': receipt(VID_A, 'evidence/transcripts/a.srt', SRT_A, by)},
                {'video_id': VID_B, 'title': 'Video B',
                 'url': 'https://www.youtube.com/watch?v=' + VID_B, 'language': 'en',
                 'transcript': receipt(VID_B, 'evidence/transcripts/b.srt', SRT_B, by)}],
            'comparison': {'file': 'evidence/transcripts/comparison.json',
                           'sha256': H(comparison_bytes())}}


def comparison_bytes():
    doc = {'schema': S.COMPARISON,
           'transcripts': {VID_A: H(SRT_A), VID_B: H(SRT_B)},
           'videos': [
               {'video_id': VID_A, 'opening_promise': 'p', 'covered_topics': ['trust collapse'],
                'unanswered_or_not_established': 'u', 'quote': QUOTE_A, 'limitations': 'l'},
               {'video_id': VID_B, 'opening_promise': 'p', 'covered_topics': ['aftermath'],
                'unanswered_or_not_established': 'u', 'quote': QUOTE_B, 'limitations': 'l'}],
           'treatment_difference': 'ours differs', 'limitations': 'fixture'}
    return (json.dumps(doc) + '\n').encode()


FILES = {'evidence/search.json': b'{}', 'evidence/transcripts/a.srt': SRT_A,
         'evidence/transcripts/b.srt': SRT_B,
         'evidence/transcripts/comparison.json': comparison_bytes()}


class EvaluateOrigins(unittest.TestCase):
    def test_agent_receipts_reach_ready(self):
        d = S.evaluate({'youtube_audit': audit('agent')}, files=dict(FILES))
        self.assertEqual(d['status'], 'SUBTITLES_AND_COMPARISON_READY')

    def test_owner_receipts_still_reach_ready(self):
        d = S.evaluate({'youtube_audit': audit('owner')}, files=dict(FILES))
        self.assertEqual(d['status'], 'SUBTITLES_AND_COMPARISON_READY')

    def test_unknown_origin_rejected(self):
        with self.assertRaises(ValueError):
            S.evaluate({'youtube_audit': audit('native')}, files=dict(FILES))


def provenance_doc(origin='agent_fetched', date='2026-11-19', sha_a=None):
    return {'schema': 'ledger.agent-transcript-provenance.v1',
            'run_key': 'RUN-20261119-test-e9', 'origin': origin,
            'transcripts': [
                {'video_id': VID_A, 'video_url': 'https://www.youtube.com/watch?v=' + VID_A,
                 'title': 'Video A', 'retrieval_method': 'yt-dlp subtitle download',
                 'retrieval_date': date, 'transcript_file': 'evidence/transcripts/a.srt',
                 'sha256': sha_a or H(SRT_A)},
                {'video_id': VID_B, 'video_url': 'https://www.youtube.com/watch?v=' + VID_B,
                 'title': 'Video B', 'retrieval_method': 'yt-dlp subtitle download',
                 'retrieval_date': date, 'transcript_file': 'evidence/transcripts/b.srt',
                 'sha256': H(SRT_B)}]}


def transfer_files(doc=None, srt_a=SRT_A):
    return {B.AGENT_TRANSCRIPT_PROVENANCE: (json.dumps(doc or provenance_doc()) + '\n').encode(),
            'evidence/transcripts/a.srt': srt_a, 'evidence/transcripts/b.srt': SRT_B}


class AgentTransfer(unittest.TestCase):
    def run_transfer(self, files, aud=None):
        return B.validate_agent_transcript_transfer(
            files, 'RUN-20261119-test-e9', '2/2', 'COMPLETE', aud or audit('agent'))

    def test_valid_transfer(self):
        d = self.run_transfer(transfer_files())
        self.assertEqual(d['status'], 'AGENT_TRANSCRIPT_BYTES_AND_HANDOFF_CONSISTENT')
        self.assertEqual(d['origin'], 'agent_fetched')

    def test_tampered_bytes_rejected(self):
        with self.assertRaises(ValueError):
            self.run_transfer(transfer_files(srt_a=SRT_A + b' '))

    def test_wrong_origin_label_rejected(self):
        with self.assertRaises(ValueError):
            self.run_transfer(transfer_files(provenance_doc(origin='owner_supplied')))

    def test_owner_receipts_rejected_on_agent_route(self):
        with self.assertRaises(ValueError):
            self.run_transfer(transfer_files(), audit('owner'))

    def test_future_retrieval_date_rejected(self):
        with self.assertRaises(ValueError):
            self.run_transfer(transfer_files(provenance_doc(date='2999-01-01')))

    def test_mixed_owner_provenance_rejected(self):
        files = transfer_files()
        files[B.OWNER_TRANSCRIPT_PROVENANCE] = b'{}'
        with self.assertRaises(ValueError):
            self.run_transfer(files)


class CliFlow(unittest.TestCase):
    def test_import_bind_provenance_end_to_end(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / 'evidence/transcripts').mkdir(parents=True)
            (root / 'evidence/search.json').write_bytes(b'{}')
            (root / 'evidence/transcripts/a.srt').write_bytes(SRT_A)
            (root / 'evidence/transcripts/b.srt').write_bytes(SRT_B)
            (root / 'evidence/transcripts/comparison.json').write_bytes(comparison_bytes())
            record = {'schema': 'ledger.research-story.v1', 'run_key': 'RUN-20261119-test-e9'}
            brief = '# Brief\n\n## RESEARCH TO STORY\n```json\n' + json.dumps(record) + '\n```\n'
            (root / 'Episode_Research_Brief_test_E9.md').write_text(brief)
            a = audit('agent')
            selection = {'search': a['search'],
                         'videos': [{**v, 'transcript': None} for v in a['videos']]}
            (root / 'selection.json').write_text(json.dumps(selection))
            name = 'Episode_Research_Brief_test_E9.md'
            S.select(root, name, 'selection.json')
            S.import_agent_transcript(root, name, VID_A, 'evidence/transcripts/a.srt', 'en')
            d = S.import_agent_transcript(root, name, VID_B, 'evidence/transcripts/b.srt', 'en')
            self.assertEqual(d['status'], 'WAITING_CONTENT_COMPARISON')
            d = S.bind_comparison(root, name, 'evidence/transcripts/comparison.json')
            self.assertEqual(d['status'], 'SUBTITLES_AND_COMPARISON_READY')
            d = S.agent_provenance(root, name, '2026-11-19', 'yt-dlp subtitle download')
            self.assertEqual(d['status'], 'RECORDED')
            prov = root / B.AGENT_TRANSCRIPT_PROVENANCE
            self.assertTrue(prov.is_file())
            doc = json.loads(prov.read_bytes())
            self.assertEqual(doc['origin'], 'agent_fetched')
            self.assertEqual(doc['run_key'], 'RUN-20261119-test-e9')


class PackCsvSeparator(unittest.TestCase):
    """The pack claim CSV is the front ledger export (';'-joined refs, the
    format front bind compares against) plus story columns; validate_story
    must accept both separators or no multi-source claim can ever bind."""

    def story(self, refs):
        src = [{'id': 'S1', 'kind': 'primary', 'reference': 'https://example.org/s1',
                'locator': 'S1 passage', 'accessed': 'metadata', 'excerpt': None,
                'limitations': 'metadata only'},
               {'id': 'S2', 'kind': 'secondary', 'reference': 'https://example.org/s2',
                'locator': 'S2 passage', 'accessed': 'metadata', 'excerpt': None,
                'limitations': 'metadata only'}]
        # SUPPORTED needs an accessed non-competitor source; use full+excerpt.
        for row in src:
            row.update({'accessed': 'full', 'evidence_file': 'evidence.txt',
                        'sha256': H(b'evidence body'), 'excerpt': 'evidence'})
        rev = {'status': 'UNTESTED', 'method': 'NOT_REVIEWED', 'limitations': 'pending'}
        record = {'schema': 'ledger.research-story.v1', 'run_key': 'RUN-20261119-test-e9',
                  'sources': src,
                  'questions': [{'id': 'Q1', 'question': 'q?', 'proposed_answer': 'a',
                                 'payoff': 'p', 'placement': 'close', 'limitations': 'l',
                                 'claim_refs': ['C1'],
                                 'origin': {'kind': 'creator_hypothesis', 'reference': 'brief'},
                                 'review': rev}],
                  'concepts': [{'id': 'T%d' % i, 'title': 't%d' % i,
                                'visual_concept': 'v%d' % i, 'angle': 'a%d' % i,
                                'curiosity_gap': 'g', 'audience_promise': 'p',
                                'payoff_placement': 'close', 'risk': 'r',
                                'thumbnail_text': '', 'claim_refs': ['C1'],
                                'question_refs': ['Q1'], 'review': rev} for i in (1, 2, 3)],
                  'comments': [], 'review': rev}
        ledger = ('claim_id,run_key,claim,source_refs,evidence_status,scope_basis,limitations,contradictions\n'
                  'C1,RUN-20261119-test-e9,Test claim.,' + refs + ',SUPPORTED,scope,limits,none observed\n')
        return record, ledger.encode(), {'evidence.txt': b'evidence body'}

    def test_semicolon_refs_accepted(self):
        record, ledger, files = self.story('S1;S2')
        d = B.validate_story(record, ledger, files)
        self.assertEqual(d['claims'], 1)

    def test_pipe_refs_still_accepted(self):
        record, ledger, files = self.story('S1|S2')
        d = B.validate_story(record, ledger, files)
        self.assertEqual(d['claims'], 1)

    def test_unknown_ref_still_rejected(self):
        record, ledger, files = self.story('S1;S9')
        with self.assertRaises(ValueError):
            B.validate_story(record, ledger, files)


if __name__ == '__main__':
    unittest.main(verbosity=2)
