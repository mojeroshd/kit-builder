"""P2 synthetic regression tests: no episode, renderer, installs or external access."""
from pathlib import Path
from types import SimpleNamespace as NS
from unittest.mock import patch
import contextlib,io,json,os,sys,tempfile,unittest,importlib.util
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R),str(R/'SYSTEM/scripts/python'),str(R/'tests')]
import quiet_runner as Q,workflow_state as W,checkpoint as K,kit
class Hygiene(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.base=Path(self.tmp.name);self.p=self.base/'project';self.p.mkdir();self.engine=self.base/'engine';self.engine.mkdir();(self.engine/'run.py').write_text('# synthetic')
  self.env=patch.dict(os.environ,{'LEDGER_LOG_DIR':str(self.base/'logs'),'LEDGER_CHANNEL_DIR':str(self.base/'channel'),'LEDGER_CHECKPOINT_DIR':str(self.base/'checkpoints')});self.env.start();self.addCleanup(self.env.stop)
 def run_quiet(self,code=1,change=False):
  def fake(args,**kwargs):kwargs['stdout'].write('progress\n'*10000+'ERROR: synthetic failure\n');return code
  output=io.StringIO()
  with patch.object(Q.subprocess,'call',side_effect=fake) as call,contextlib.redirect_stdout(output):
   result=Q.execute(['audio','owner-align',str(self.p)],self.engine,self.engine/'run.py',self.p)
  return result,output.getvalue(),call.call_count
 def test_long_output_to_log_one_summary(self):
  code,text,n=self.run_quiet();self.assertEqual(code,1);self.assertEqual(n,1);self.assertEqual(len(text.splitlines()),1);self.assertIn('synthetic failure',text);self.assertLess(len(text),500);self.assertGreater(next((self.base/'logs').glob('*.log')).stat().st_size,50000)
 def test_same_failure_same_inputs_stops(self):
  self.run_quiet();code,text,n=self.run_quiet();self.assertEqual(code,3);self.assertEqual(n,0);self.assertIn('no new evidence',text)
 def test_actual_input_change_allows_one_new_attempt(self):
  (self.p/'script.md').write_text('before');self.run_quiet();(self.p/'script.md').write_text('corrected');self.assertEqual(self.run_quiet()[2],1)
 def test_changed_master_counts_as_new_input(self):
  (self.p/'narration_master.wav').write_bytes(b'SYNTHETIC-not-audio');self.run_quiet();(self.p/'narration_master.wav').write_bytes(b'corrected SYNTHETIC-not-audio');self.assertEqual(self.run_quiet()[2],1)
 def test_output_report_change_is_not_new_input(self):
  (self.p/'audio').mkdir();(self.p/'audio/ALIGNMENT_REPORT.json').write_text('{}');self.run_quiet();(self.p/'audio/ALIGNMENT_REPORT.json').write_text('{"attempt":2}');self.assertEqual(self.run_quiet()[2],0)
 def test_alignment_receipt_change_is_not_corrected_input(self):
  (self.p/'audio').mkdir();(self.p/'audio/AUDIO_INTAKE_RECEIPT.json').write_text('{}');self.run_quiet();(self.p/'audio/AUDIO_INTAKE_RECEIPT.json').write_text('{"previous_master":"same"}');self.assertEqual(self.run_quiet()[2],0)
 def test_nested_quiet_refused(self):
  with self.assertRaisesRegex(ValueError,'nested quiet'):Q.execute(['quiet','--','test'],self.engine,self.engine/'run.py')
 def test_compact_excludes_bulk_context(self):
  r=kit.compact_report(kit.inspect_project(self.p));self.assertEqual(r['mode'],'production');self.assertIn('QUALITY/',r['default_read_exclusions']);self.assertIn('task_packet',r)
 def test_opening_and_candidate_acceptance_checkpoint_immediate(self):
  (self.p/'evidence.json').write_text('{"synthetic":true}')
  for state in ('OPENING_SAMPLE_ACCEPTED','CANDIDATE_COMMITTED'):
   W.transition(self.p,state,'synthetic test',['evidence.json']);r=json.loads((self.p/'CHECKPOINT_STATUS.json').read_text());self.assertTrue(Path(r['zip']).is_file());self.assertEqual(K.restore(r['zip'],self.base/state)['state'],state)
 def test_acceptance_state_requires_evidence_and_owner_message(self):
  with contextlib.redirect_stderr(io.StringIO()),contextlib.redirect_stdout(io.StringIO()):code=W.main(['mark',str(self.p),'OPENING_SAMPLE_ACCEPTED','--owner-message','SYNTHETIC yes'])
  self.assertNotEqual(code,0);self.assertFalse((self.p/'STATE.json').exists())
 def test_legacy_acceptance_hook_does_not_create_new_state(self):
  import project_workflow as P
  P.production_state_acceptance(self.p,'OPENING_SAMPLE_ACCEPTED',[]);self.assertFalse((self.p/'STATE.json').exists())
 def test_quiet_render_one_launch_and_no_progress_in_chat(self):
  spec=importlib.util.spec_from_file_location('v302_guard',R/'SYSTEM/scripts/python/production/production_guard.py');g=importlib.util.module_from_spec(spec);spec.loader.exec_module(g)
  def fake(*a):print('FRAME progress\n'*2000);return {'result':'SYNTHETIC_ONLY','execution':{'execution_id':'fake','output_file':'out/fake.mp4'},'render_output':{'encoded_duration_seconds':3},'errors':[]},0
  args=NS(root=str(self.p),frames='0-59',full=False,candidate_full=False,preview_full=False,review_1080=False,out=None)
  output=io.StringIO()
  with patch.object(g,'render',side_effect=fake) as child,contextlib.redirect_stdout(output):self.assertEqual(g.quiet_render(args),0)
  self.assertEqual(child.call_count,1);self.assertEqual(len(output.getvalue().splitlines()),1);self.assertNotIn('FRAME',output.getvalue());self.assertIn('receipt=',output.getvalue());self.assertGreater(next((self.p/'out/render-logs').glob('*.log')).stat().st_size,10000)
if __name__=='__main__':unittest.main(verbosity=2)
