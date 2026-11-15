"""Offline rebind regression against independently advancing Git branches."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
FILES = ('TOOLCHAIN/RULES/experience-journal.jsonl', 'docs/LESSONS.md',
         'TOOLCHAIN/SYSTEM/config/shared/RUNTIME_INPUT_PINS.json',
         'TOOLCHAIN/SYSTEM/modules.json', 'TOOLCHAIN/tests/role-byte-locks.json',
         'scripts/append_lesson.py')

class LessonRebindTest(unittest.TestCase):
    def test_rebind_advancing_tail_and_preserve_bytes(self):
        with tempfile.TemporaryDirectory(prefix='rebind-test-') as td:
            base=Path(td); repo=base/'repo'; repo.mkdir()
            for name in FILES:
                target=repo/name; target.parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(ROOT/name,target)
            def git(*args):
                return subprocess.run(['git',*args],cwd=repo,text=True,capture_output=True,check=True).stdout.strip()
            def run(*args):
                return subprocess.run([sys.executable,'-B',str(repo/'scripts/append_lesson.py'),*args],cwd=repo,text=True,capture_output=True)
            git('init','-q'); git('config','user.name','Fixture'); git('config','user.email','fixture@example.test'); git('add','.'); git('commit','-qm','base')
            initial=git('branch','--show-current'); git('checkout','-qb','old-lessons')
            item={'stage':'fixture','symptom':'rebind fixture unique','root_cause':'fixture cause','tested_remedy':'fixture remedy', 'evidence':['fixture:evidence'], 'applicability_conditions':'fixture only', 'resolution_status':'TEST', 'evidence_availability':'fixture', 'record_kind':'REUSABLE_LESSON_NOT_OPERATIONAL_AUTHORITY'}
            source=base/'append.json'; source.write_text(json.dumps([item])); p=run('append','--input',str(source)); self.assertEqual(p.returncode,0,p.stderr); old_id=p.stdout.split('New lesson IDs: ')[1].strip(); git('commit','-qm','old append'); old=git('rev-parse','HEAD')
            git('checkout','-q',initial); item['symptom']='another concurrent fixture'; source.write_text(json.dumps([item])); p=run('append','--input',str(source)); self.assertEqual(p.returncode,0,p.stderr); git('commit','-qm','advance tail')
            journal=repo/FILES[0]; before=journal.read_bytes(); before_rows=[json.loads(x) for x in before.splitlines()]; expected='L'+str(max(int(x['id'][1:]) for x in before_rows)+1)
            spec=base/'rebind.json'; spec.write_text(json.dumps([{'source_commit':old,'id':old_id,'applicability_append':'Historical fixture only.'}]))
            p=run('rebind','--input',str(spec)); self.assertEqual(p.returncode,0,p.stderr); self.assertIn(expected,p.stdout)
            after=journal.read_bytes(); self.assertTrue(after.startswith(before)); added=json.loads(after[len(before):]); self.assertEqual(added['id'],expected); self.assertEqual(added['symptom'],'rebind fixture unique'); self.assertIn('Historical fixture only.',added['applicability_conditions'])
            self.assertEqual(set(git('diff','--cached','--name-only').splitlines()),set(FILES[:-1])); git('commit','-qm','rebind'); p=run('verify','--commit','HEAD'); self.assertEqual(p.returncode,0,p.stderr)
            before=journal.read_bytes(); p=run('rebind','--input',str(spec)); self.assertNotEqual(p.returncode,0); self.assertEqual(journal.read_bytes(),before); self.assertFalse(git('status','--porcelain'))

if __name__ == '__main__': unittest.main()
