"""CLI regressions for the three-file workflow (synthetic data, not an episode)."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import parse as P

ROOT = Path(__file__).resolve().parent
NAMES = ['01_SCRIPT.md', '02_STORYBOARD.md', '03_PUBLISHING.md']


class AutonomousWorkflowTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.folder = Path(self.temp.name)
        # 175 sentences × 12 words = 2100 words (within 2070–2760)
        self.sentences = [
            f'The sealed folder holds evidence for this specific claim number {n:03d} today.'
            for n in range(1, 176)
        ]
        def header(title, script=False):
            return (f'# {title}\nPipeline Version: {P.VERSION}\n'
                    'Run Key: RUN-20261004-cli-test-e1\nRevision: 1\n'
                    + ('Spoken SHA-256: PENDING\n' if script else '')
                    + 'Status: DRAFT\n\n')
        script = header('01_SCRIPT', True)
        board = header('02_STORYBOARD')
        # 5 beats × 35 sentences (420 words per beat ≤ beat_words_max 450)
        per = 35
        for beat in range(1, 6):
            script += f'## BEAT {beat} - Evidence turn\n'
            items = self.sentences[(beat - 1) * per: beat * per]
            # chunk into groups of 7 sentences (7×12=84 ≤ chunk_words_max 100)
            for chunk, start in enumerate(range(0, len(items), 7), 1):
                piece = items[start:start+7]
                if not piece:
                    continue
                script += (f'### CHUNK {chunk}\n#### TRANSCRIPT\n'
                           + ' '.join(piece) + '\n\n')
            for shot, sentence in enumerate(items, 1):
                hold = shot % 2 == 0
                board += (f'### SHOT {beat}.{shot} [OBJECT]\n'
                          f'Visual Route: {"HOLD" if hold else "SCENE"}\n'
                          f'Narration Span: {sentence}\n'
                          'Continuity Link: '
                          + (f'Hold Composition {beat}.{shot-1}\n' if hold else 'New Composition\n'))
                if not hold:
                    board += f'Spec: A sealed folder icon (Lucide Folder) rests beside balance-scale diagram marker {beat}.{shot}.\n'
                board += '\n'
        # Five beats use all 175 prepared sentences.
        pack = (header('03_PUBLISHING')
                + '## Titles\nTitle: The sealed evidence\nTitle: Following the Evidence Trail\nTitle: What the Records Reveal\n\n'
                '## Description\nDescription: A synthetic validation fixture. Source: https://example.org/primary-report. Not financial advice. Narration is AI-generated.\n\n'
                '## Tags\nvalidation, evidence\n\n'
                'Thumbnail Spec: A sealed folder beside a balance scale with the word "Evidence" above.\n'
                'Thumbnail Spec: A cracked wax seal splits open over a stack of files marked "Opened".\n'
                'Thumbnail Spec: A magnifying-glass graphic highlights one line marked "Proof".\n\n'
                f'Spoken support: "{self.sentences[0]}"\n')
        for name, body in zip(NAMES, [script, board, pack]):
            (self.folder / name).write_text(body, encoding='utf-8')

    def gate(self, stage, code=0, stamp=False):
        names = {'text': NAMES[:1], 'visual': [NAMES[1], NAMES[0]],
                 'pack': [NAMES[2], NAMES[0]], 'all': NAMES}[stage]
        args = [sys.executable, str(ROOT / 'check.py'), stage, *names]
        if stamp:
            args.append('--stamp')
        args += ['--report-dir', str(self.folder / 'reports')]
        run = subprocess.run(args, cwd=self.folder, capture_output=True, text=True,
                             timeout=30)
        self.assertEqual(run.returncode, code, run.stdout + run.stderr)
        result = json.loads(run.stdout)
        if code != 2:
            saved = json.loads((self.folder / 'reports' / f'GATE_{stage.upper()}.json').read_text())
            self.assertEqual(result, saved)
        return result

    def edit(self, name, old, new):
        path = self.folder / name
        body = path.read_text(encoding='utf-8')
        self.assertIn(old, body)
        path.write_text(body.replace(old, new, 1), encoding='utf-8')

    def test_real_cli_chain_finishes_without_tts_and_hashes_match(self):
        text = self.gate('text', stamp=True)
        self.assertTrue(text['checks']['text']['stamped'])
        total = text['checks']['text']['total_words']
        self.assertGreaterEqual(total, 2070)
        self.assertLessEqual(total, 2760)
        self.assertEqual(text['next_command'],
                         'python check.py visual 02_STORYBOARD.md 01_SCRIPT.md')
        self.assertFalse(text['markdown_complete'])
        self.gate('visual')
        self.gate('pack')
        all_report = self.gate('all')
        self.assertEqual(all_report['result'], 'OK')
        self.assertEqual(all_report['errors'], [])
        self.assertTrue(all_report['markdown_complete'])
        self.assertTrue(
            all_report['next_command'] is None
            or 'markdown set complete' in str(all_report['next_command']).lower()
            or str(all_report['next_command']).strip() == ''
        )
        self.assertEqual(all_report['file_sha256'],
                         {n: P.file_sha256(str(self.folder / n)) for n in NAMES})
        self.assertFalse((self.folder / 'tts').exists())
        self.assertIsInstance(all_report['warnings'], list)

    def test_all_refuses_pending_stamp_and_does_not_modify_files(self):
        before = {n: (self.folder / n).read_bytes() for n in NAMES}
        result = self.gate('all', 1)
        self.assertFalse(result['markdown_complete'])
        self.assertTrue(any('PENDING' in error for error in result['errors']))
        self.assertEqual(before, {n: (self.folder / n).read_bytes() for n in NAMES})

    def test_failed_text_cannot_stamp(self):
        self.edit(NAMES[0], self.sentences[0], self.sentences[0] + ' <music>')
        result = self.gate('text', 1, stamp=True)
        self.assertFalse(result['checks']['text']['stamped'])
        self.assertIn('Spoken SHA-256: PENDING', (self.folder / NAMES[0]).read_text())

    def test_narration_edit_after_stamp_is_blocked(self):
        self.gate('text', stamp=True)
        self.edit(NAMES[0], 'sealed folder', 'open folder')
        result = self.gate('all', 1)
        self.assertTrue(any('does not match' in error for error in result['errors']))
        self.assertFalse(result['markdown_complete'])

    def test_board_error_can_be_repaired_then_all_passes_again(self):
        self.gate('text', stamp=True)
        self.edit(NAMES[1], self.sentences[0], self.sentences[0].replace('sealed', 'open'))
        self.gate('all', 1)
        self.edit(NAMES[1], self.sentences[0].replace('sealed', 'open'), self.sentences[0])
        self.edit(NAMES[1], 'Revision: 1', 'Revision: 2')
        self.assertTrue(self.gate('all')['markdown_complete'])

    def test_nonverbatim_pack_support_is_blocked(self):
        self.gate('text', stamp=True)
        self.edit(NAMES[2], self.sentences[0], self.sentences[0].lower())
        result = self.gate('all', 1)
        self.assertTrue(any('not verbatim' in error for error in result['errors']))

    def test_missing_file_is_exit_two_not_pass(self):
        (self.folder / NAMES[1]).unlink()
        self.assertIn('fatal', self.gate('all', 2))

    def test_mismatched_run_key_or_old_package_version_is_blocked(self):
        self.gate('text', stamp=True)
        self.edit(NAMES[2], 'RUN-20261004-cli-test-e1', 'RUN-20261004-other-e1')
        self.edit(NAMES[2], P.VERSION, 'Pipeline v3.6')
        result = self.gate('all', 1)
        self.assertTrue(any('Run Key differs' in error for error in result['errors']))
        self.assertTrue(any('Pipeline Version must be' in error for error in result['errors']))


if __name__ == '__main__':
    unittest.main()
