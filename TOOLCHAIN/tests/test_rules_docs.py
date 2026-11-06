"""Documentation invariants and the generated journal index."""
from pathlib import Path
import json
import re
import subprocess
import sys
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


if __name__ == '__main__':
    if sys.argv[1:] == ['--write-index']:
        INDEX.write_text(index_text(), encoding='utf-8')
    else:
        unittest.main()
