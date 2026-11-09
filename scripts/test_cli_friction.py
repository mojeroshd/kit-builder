"""Regression tests for the read-only friction search command."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
RUN = ROOT / 'TOOLCHAIN/run.py'
LOG = ROOT / 'docs/FRICTION_LOG.md'

class FrictionCli(unittest.TestCase):
 def call(self,*args):
  with tempfile.TemporaryDirectory() as d:
   env = dict(os.environ, LEDGER_FRONT_FAILURE_LOG=str(Path(d)/'failures.jsonl'))
   return subprocess.run([sys.executable,'-B',str(RUN),*args],capture_output=True,text=True,env=env,cwd=ROOT)
 def test_friction_84_normalized_and_read_only(self):
  before=hashlib.sha256(LOG.read_bytes()).digest()
  r=self.call('friction','Invalid ASR  word timestamps;\nno retry or estimated fallback')
  row=next(x for x in LOG.read_text().splitlines() if x.startswith('| 84 |'))
  self.assertEqual(r.returncode,0,r.stderr);self.assertIn('84 | '+row.split('|')[6].strip(),r.stdout)
  self.assertEqual(r.stderr,'');self.assertEqual(before,hashlib.sha256(LOG.read_bytes()).digest())
 def test_no_match(self):
  r=self.call('friction','synthetic UNKNOWN 74839')
  self.assertEqual(r.returncode,0);self.assertEqual(r.stdout,'no prior friction match\n');self.assertEqual(r.stderr,'')
 def test_empty_query_is_rejected(self):
  r=self.call('friction','  \n  ')
  self.assertEqual(r.returncode,2);self.assertIn('text must not be empty',r.stderr)
 def test_handoff_failure_stderr_stays_json(self):
  r=self.call('handoff','verify','/no/such/handoff.zip')
  self.assertEqual(r.returncode,2);self.assertEqual(json.loads(r.stderr)['exit_code'],2);self.assertEqual(r.stdout,'')
 def test_blocked_front_stdout_stays_json(self):
  script="""import runpy,sys
from pathlib import Path
p=Path(sys.argv[1]);sys.path.insert(0,str(p.parent/'SYSTEM/scripts/python'))
import front_cli
front_cli.dispatch=lambda _: {'status':'BLOCKED','reason':'synthetic'}
sys.argv=[str(p),'front','setup','--verify'];runpy.run_path(str(p),run_name='__main__')
"""
  with tempfile.TemporaryDirectory() as d:
   env=dict(os.environ,LEDGER_FRONT_FAILURE_LOG=str(Path(d)/'failure.jsonl'))
   r=subprocess.run([sys.executable,'-B','-c',script,str(RUN)],env=env,capture_output=True,text=True)
  self.assertEqual(r.returncode,2);self.assertEqual(json.loads(r.stdout)['status'],'BLOCKED');self.assertEqual(r.stderr,'')

if __name__=='__main__':unittest.main()
