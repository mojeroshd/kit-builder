"""Regression tests for read-only friction search and stop hints."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
RUN = ROOT / 'TOOLCHAIN/run.py'
HINT = 'Stopped (exit {}). Before diagnosing, run: python3 -B TOOLCHAIN/run.py friction "<verbatim error>"\n'

class FrictionCli(unittest.TestCase):
 def call(self,*args):
  with tempfile.TemporaryDirectory() as d:
   env = dict(os.environ, LEDGER_FRONT_FAILURE_LOG=str(Path(d)/'failures.jsonl'))
   return subprocess.run([sys.executable,'-B',str(RUN),*args],capture_output=True,text=True,env=env,cwd=ROOT)
 def test_friction_84_normalized(self):
  r=self.call('friction','Invalid ASR  word timestamps;\nno retry or estimated fallback')
  self.assertEqual(r.returncode,0,r.stderr);self.assertIn('84',r.stdout);self.assertIn('For Rehearsal 02, the owner authorized',r.stdout);self.assertEqual(r.stderr,'')
 def test_no_match(self):
  r=self.call('friction','synthetic UNKNOWN 74839')
  self.assertEqual(r.returncode,0);self.assertEqual(r.stdout,'no prior friction match\n');self.assertEqual(r.stderr,'')
 def test_nonzero_hint_and_exit(self):
  r=self.call('front','nonsense')
  self.assertEqual(r.returncode,2);self.assertIn('invalid choice',r.stderr);self.assertTrue(r.stderr.endswith(HINT.format(2)))
 def test_success_no_hint(self):
  r=self.call('front','--help')
  self.assertEqual(r.returncode,0);self.assertNotIn('Stopped (exit',r.stdout+r.stderr)
 def test_json_error_original_bytes_then_hint(self):
  r=self.call('handoff','verify','/no/such/handoff.zip')
  self.assertEqual(r.returncode,2);self.assertTrue(r.stderr.endswith(HINT.format(2)));self.assertEqual(json.loads(r.stderr[:-len(HINT.format(2))])['exit_code'],2)

 def test_direct_child_output_is_unchanged_and_hinted(self):
  script = """import os,runpy,sys,types
p=sys.argv[1];m=types.ModuleType('front_cli')
def main(_):
 os.write(2,b'direct child error\\n')
 return 3
m.main=main;sys.modules['front_cli']=m;sys.argv=[p,'front'];runpy.run_path(p,run_name='__main__')
"""
  r=subprocess.run([sys.executable,'-B','-c',script,str(RUN)],capture_output=True,text=True)
  self.assertEqual(r.returncode,3);self.assertEqual(r.stderr,'direct child error\n'+HINT.format(3))
 def test_uncaught_exception_prints_traceback_then_hint(self):
  script = """import runpy,sys,types
p=sys.argv[1];m=types.ModuleType('front_cli')
def main(_): raise RuntimeError('synthetic error')
m.main=main;sys.modules['front_cli']=m;sys.argv=[p,'front'];runpy.run_path(p,run_name='__main__')
"""
  r=subprocess.run([sys.executable,'-B','-c',script,str(RUN)],capture_output=True,text=True)
  self.assertEqual(r.returncode,1);self.assertIn('RuntimeError: synthetic error\n',r.stderr);self.assertTrue(r.stderr.endswith(HINT.format(1)))

if __name__=='__main__':unittest.main()
