"""Documentation invariants and the generated journal index."""
from pathlib import Path
import json
import re
import subprocess
import sys
import tempfile
import shutil
import unittest

ROOT = Path(__file__).resolve().parents[2]
JOURNAL = ROOT / 'TOOLCHAIN/RULES/experience-journal.jsonl'
INDEX = ROOT / 'LESSONS.md'


def index_text():
    rows = [json.loads(line) for line in JOURNAL.read_text(encoding='utf-8').splitlines() if line.strip()]
    ids = [row['id'] for row in rows]
    if len(ids) != len(set(ids)):
        raise ValueError('Duplicate lesson IDs')
    head = ('# Lessons index\n\nGenerated, not a source. Rules: `docs/RULES.md`; lessons: '
            '`TOOLCHAIN/RULES/experience-journal.jsonl`.\n\n'
            'Regenerate: `python3 -B TOOLCHAIN/tests/test_rules_docs.py --write-index`\n\n')
    return head + ''.join(f"- {row['id']} ({row['stage']}): {' '.join(row['symptom'].split())}\n" for row in rows)


class RulesDocumentation(unittest.TestCase):
    def test_tracked_markdown_has_no_obsolete_labels(self):
        names = subprocess.check_output(['git', 'ls-files', '-z', '--', '*.md'], cwd=ROOT).decode().split('\0')
        bad = []
        for name in filter(None, names):
            if name == 'docs/RULES.md':
                continue
            text = (ROOT / name).read_text(encoding='utf-8')
            if 'Permanent rule' in text or re.search(r'^\s*#{1,6}\s+.*\(permanent\)\s*#*\s*$', text, re.M | re.I):
                bad.append(name)
        self.assertEqual([], bad, 'Obsolete labels in tracked Markdown')

    def test_agent_entry_points_to_both_sources(self):
        text = (ROOT / 'AGENTS.md').read_text(encoding='utf-8')
        self.assertIn('docs/RULES.md', text)
        self.assertIn('TOOLCHAIN/RULES/experience-journal.jsonl', text)

    def test_lessons_index_matches_journal(self):
        self.assertEqual(index_text(), INDEX.read_text(encoding='utf-8'))

    def test_recorded_lesson_commits(self):
        script = ROOT / 'scripts/append_lesson.py'
        result = subprocess.run([sys.executable, '-B', str(script), 'verify-history'],
                                cwd=ROOT, text=True, capture_output=True)
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertIn('append-only history: PASS', result.stdout)

    def test_lesson_append_transaction_and_proof(self):
        script = ROOT / 'scripts/append_lesson.py'
        self.assertTrue(script.is_file(), 'Standalone lesson append/proof script is missing')
        paths = ['TOOLCHAIN/RULES/experience-journal.jsonl', 'LESSONS.md',
                 'TOOLCHAIN/SYSTEM/config/shared/RUNTIME_INPUT_PINS.json',
                 'TOOLCHAIN/SYSTEM/modules.json', 'TOOLCHAIN/tests/role-byte-locks.json']
        with tempfile.TemporaryDirectory(prefix='lesson-guard-test-') as td:
            base = Path(td); repo = base / 'repo'; repo.mkdir()
            for name in paths:
                target = repo / name; target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(ROOT / name, target)
            target = repo / 'scripts/append_lesson.py'
            target.parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(script, target)
            def git(*args):
                return subprocess.run(['git', *args], cwd=repo, text=True, capture_output=True, check=True)
            git('init', '-q'); git('config', 'user.name', 'Fixture'); git('config', 'user.email', 'fixture@example.test')
            git('add', '.'); git('commit', '-qm', 'baseline')
            item = {'stage':'maintenance', 'symptom':'Unique fixture lesson.', 'root_cause':'Fixture cause.',
                    'tested_remedy':'Fixture remedy.', 'evidence':['fixture:source'],
                    'applicability_conditions':'Fixture only.', 'resolution_status':'FIXTURE',
                    'evidence_availability':'Fixture.', 'record_kind':'REUSABLE_LESSON_NOT_OPERATIONAL_AUTHORITY'}
            source = base / 'input.json'; source.write_text(json.dumps([item]), encoding='utf-8')
            def call(*args):
                return subprocess.run([sys.executable, '-B', str(target), *args], cwd=repo, text=True, capture_output=True)
            result = call('append', '--input', str(source))
            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
            self.assertIn('append-only proof: PASS', result.stdout)
            self.assertEqual(set(paths), set(git('diff', '--cached', '--name-only').stdout.splitlines()))
            git('commit', '-qm', 'valid append')
            good = call('verify', '--commit', 'HEAD')
            self.assertEqual(0, good.returncode, good.stdout + good.stderr)
            self.assertIn('append-only proof: PASS', good.stdout)
            history = call('verify-history')
            self.assertEqual(0, history.returncode, history.stdout + history.stderr)
            self.assertIn('append_commits=1', history.stdout)
            # A tampered previous byte is rejected even when every derived file is consistent.
            item['symptom'] = 'Another unique fixture lesson.'
            source.write_text(json.dumps([item]), encoding='utf-8')
            result = call('append', '--input', str(source))
            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
            import importlib.util
            spec = importlib.util.spec_from_file_location('fixture_append', target)
            module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
            old = {name: subprocess.check_output(['git', 'show', 'HEAD:' + name], cwd=repo) for name in paths}
            journal = repo / paths[0]
            raw = journal.read_bytes(); marker = b'"id": "L01"'; self.assertIn(marker, raw)
            tampered = raw.replace(marker, b'"id":  "L01"', 1)
            for name, raw in module.new_metadata(old, tampered).items():
                (repo / name).write_bytes(raw)
            git('add', *paths); git('commit', '-qm', 'tamper previous entry')
            bad = call('verify', '--commit', 'HEAD')
            self.assertNotEqual(0, bad.returncode, 'Earlier-entry tampering was accepted')
            self.assertIn('Prior journal bytes changed', bad.stderr)
            self.assertNotEqual(0, call('verify-history').returncode, 'History accepted a bad commit')
            git('reset', '--hard', '-q', 'HEAD^')
            # A journal-only commit cannot separate the pin from its append.
            result = call('append', '--input', str(source))
            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
            git('commit', '-qm', 'split pin', '--only', paths[0])
            bad = call('verify', '--commit', 'HEAD')
            self.assertNotEqual(0, bad.returncode)
            self.assertIn('all and only', bad.stderr)
            git('reset', '--hard', '-q', 'HEAD^')
            # An unrelated untracked file must also prevent the append transaction.
            untracked = repo / 'untracked.txt'; untracked.write_text('unrelated', encoding='utf-8')
            before = journal.read_bytes(); blocked = call('append', '--input', str(source))
            self.assertNotEqual(0, blocked.returncode, 'Unrelated untracked file was accepted')
            self.assertEqual(before, journal.read_bytes())
            untracked.unlink()
            # An unrelated tracked edit must prevent a fresh append without modifying the journal.
            (repo / 'unrelated.txt').write_text('baseline', encoding='utf-8')
            git('add', 'unrelated.txt'); git('commit', '-qm', 'tracked fixture')
            (repo / 'unrelated.txt').write_text('changed', encoding='utf-8')
            before = journal.read_bytes(); blocked = call('append', '--input', str(source))
            self.assertNotEqual(0, blocked.returncode, 'Unrelated tracked changes were accepted')
            self.assertEqual(before, journal.read_bytes())


if __name__ == '__main__':
    if sys.argv[1:] == ['--write-index']:
        INDEX.write_text(index_text(), encoding='utf-8')
    else:
        unittest.main()
