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

# Exact paths are deliberate: every newly introduced Markdown file requires review.
CLASSIFICATION = {
    'AGENTS.md': ('active', 'entry point'),
    'APPROVALS.md': ('history', 'decision history'),
    'CURRENT_STATE.md': ('history', 'dated project state'),
    'HANDOFF_SPEC.md': ('contract', 'consumer contract'),
    'KB_PLAYBOOK.md': ('pointer', 'old operating rules'),
    'LESSONS.md': ('generated', 'generated journal index'),
    'PROJECT.md': ('pointer', 'old project overview'),
    'README.md': ('active', 'setup and operations'),
    'START.md': ('active', 'entry pointer'),
    'START_HERE.md': ('active', 'entry pointer'),
    'START_HERE_FA.md': ('active', 'Persian entry pointer'),
    'STATUS.md': ('pointer', 'old status'),
    'docs/ADVISOR_HANDOFF.md': ('active', 'advisor status'),
    'docs/ADVISOR_QUEUE.md': ('active', 'historical prompt queue'),
    'docs/ADVISOR_SKILL.md': ('active', 'advisor pointer'),
    'docs/ADVISOR_START.md': ('active', 'advisor entry point'),
    'docs/BASELINES.md': ('active', 'baseline history and current pins'),
    'docs/CHANNEL.md': ('active', 'creative direction'),
    'docs/CLEANUP.md': ('history', 'historical cleanup evidence'),
    'docs/FRICTION_LOG.md': ('history', 'historical friction log'),
    'docs/GROQ_WHISPER_LIVE_CHECK.md': ('history', 'historical live-check evidence'),
    'docs/LEGACY_STUDIO_TESTS.md': ('history', 'historical legacy inventory'),
    'docs/PHASE1_ISOLATION_REPORT.md': ('history', 'historical investigation'),
    'docs/RULES.md': ('rules', 'canonical active rules'),
    'docs/STUDIO_TEST_DEPENDENCIES.md': ('history', 'historical investigation'),
    'docs/agent-skills/kit-builder-agent-SKILL.md': ('pointer', 'Kit Builder skill'),
    'docs/agent-skills/studio-agent-SKILL.md': ('pointer', 'Studio skill'),
    'docs/ledger/handoff-v3-contract.md': ('history', 'task ledger, historical evidence'),
    'docs/ledger/rehearsal-01-handoff-v3.md': ('history', 'task ledger, historical evidence'),
    'docs/ledger/rehearsal-teapot-dome-resume.md': ('history', 'task ledger, historical evidence'),
    'docs/ledger/task/advisor-lessons-1.md': ('history', 'task ledger, historical evidence'),
    'docs/ledger/task/agent-lesson-capture.md': ('history', 'task ledger, historical evidence'),
    'docs/ledger/task/docs-single-source.md': ('history', 'task ledger, historical evidence'),
    'docs/ledger/task/rules-doc-legibility.md': ('history', 'task ledger, historical evidence'),
    'docs/ledger/task/rules-doc-shot-bounds.md': ('history', 'task ledger, historical evidence'),
    'docs/ledger/task/rules-studio-doc.md': ('history', 'task ledger, historical evidence'),
    'docs/ledger/task/single-rule-source.md': ('history', 'task ledger, historical evidence'),
}


def review_markdown(root, classification):
    """Review the complete requested scope; historical text is not active guidance."""
    files = sorted({p.relative_to(root).as_posix() for p in root.glob('*.md') if p.is_file()}
                   | {p.relative_to(root).as_posix() for p in (root / 'docs').rglob('*.md') if p.is_file()})
    errors = []
    if not files:
        return ['No Markdown files inspected']
    errors.extend('Unclassified: ' + name for name in sorted(set(files) - set(classification)))
    errors.extend('Missing classified file: ' + name for name in sorted(set(classification) - set(files)))
    for name in files:
        if name not in classification:
            continue
        category, reason = classification[name]
        if not reason.strip() or category not in {'rules', 'generated', 'history', 'pointer', 'contract', 'active'}:
            errors.append('Invalid classification: ' + name)
            continue
        text = (root / name).read_text(encoding='utf-8')
        if not text.strip():
            errors.append('Empty Markdown: ' + name)
        if category == 'history':
            if name in {'CURRENT_STATE.md', 'docs/LEGACY_STUDIO_TESTS.md',
                        'docs/PHASE1_ISOLATION_REPORT.md', 'docs/STUDIO_TEST_DEPENDENCIES.md'} and not text.startswith('> Superseded by '):
                errors.append('Historical status requires supersession notice: ' + name)
            continue
        if category == 'contract':
            if not text.startswith('> Superseded by docs/RULES.md for the token-file prohibition'):
                errors.append('Protected contract requires scoped C13 supersession notice: ' + name)
            # The protected Consumer verification section stays byte-identical in this task.
            text = text.split('## Consumer verification', 1)[0] + text.split('## Core interchange and evidence', 1)[-1]
        if category == 'pointer' and ('docs/RULES.md' not in text or len(text) > 1000):
            errors.append('Pointer must be short and point to the rules: ' + name)
        if category in {'rules', 'generated'}:
            continue
        patterns = [r'never write it to a file', r'do not put the token in a file',
                    r'short-lived[^\n]*token', r'/vercel/sandbox/data',
                    r'^#{1,6}\s+(?:Working rules|C\. Rules)\s*$',
                    r'supply the\s+requested full English competitor transcripts',
                    r'when transcripts are missing,[^\n]*ask the owner']
        if any(re.search(pattern, text, re.I | re.M) for pattern in patterns):
            errors.append('Obsolete active guidance: ' + name)
    return errors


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
        # Negative fixtures prove empty and newly added scopes cannot silently pass.
        with tempfile.TemporaryDirectory(prefix='docs-coverage-') as td:
            root = Path(td); (root / 'docs').mkdir()
            self.assertIn('No Markdown files inspected', review_markdown(root, {}))
            (root / 'PROJECT.md').write_text('Never write it to a file', encoding='utf-8')
            self.assertIn('Unclassified: PROJECT.md', review_markdown(root, {}))
            self.assertIn('Obsolete active guidance: PROJECT.md',
                          review_markdown(root, {'PROJECT.md': ('active', 'fixture')}))
        self.assertEqual([], review_markdown(ROOT, CLASSIFICATION), 'Markdown review failed')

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
