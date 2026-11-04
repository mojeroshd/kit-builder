"""P3 code-owned telemetry, synthetic/offline. No account costs or host token usage inferred."""
from pathlib import Path
from unittest.mock import patch
import concurrent.futures,json,os,sys,tempfile,unittest,zipfile
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R),str(R/'SYSTEM/scripts/python')]
import runlog as L,workflow_state as W,checkpoint as K
class Runlog(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.base=Path(self.tmp.name);self.p=self.base/'project';self.p.mkdir()
  self.env=patch.dict(os.environ,{'LEDGER_CHANNEL_DIR':str(self.base/'channel'),'LEDGER_CHECKPOINT_DIR':str(self.base/'checkpoints')});self.env.start();self.addCleanup(self.env.stop)
  for name in ['LEDGER_RUNLOG_STEP_ID','LEDGER_EXTERNAL_COST_USD','LEDGER_TOKEN_USAGE_JSON','LEDGER_TOKENS_USED','LEDGER_RETRY_REASON']:self.env_values(name)
 def env_values(self,name):
  old=os.environ.pop(name,None)
  if old is not None:self.addCleanup(os.environ.__setitem__,name,old)
 def test_nested_existing_dispatch_logs_once(self):
  def outer():return L.frontdoor(lambda:0,['setup','--project',str(self.p)])
  L.frontdoor(outer,['setup','--project',str(self.p),'--quiet']);self.assertEqual(len(L.rows(self.p)),1)
 def test_publish_pack_binds_actual_project_root(self):
  (self.p/'PROJECT.json').write_text('{}');host=self.p/'host';host.mkdir()
  self.assertEqual(L.infer_project(['publish','pack',str(host)]),self.p)
 def test_legacy_read_only_resume_stays_read_only(self):
  self.assertTrue(L.read_only(['project','resume-local',str(self.p)]));self.assertTrue(L.read_only(['audio','audit-clock','--host',str(self.p)]))
 def test_recipe_check_remains_read_only(self):
  L.frontdoor(lambda:0,['recipe','check','--project',str(self.p)]);self.assertEqual(list(self.p.iterdir()),[])
 def test_unknown_usage_never_inferred(self):
  d=L.append_step(self.p,'alignment','accepted');self.assertEqual(d['external_cost_usd'],'unknown');self.assertEqual(d['tokens'],'unknown');self.assertEqual(d['attempt'],1)
 def test_attempt_and_retry_reason_code_appended(self):
  L.append_step(self.p,'alignment','rejected');d=L.append_step(self.p,'alignment','accepted',retry_reason='owner corrected words');self.assertEqual(d['attempt'],2);self.assertEqual(d['retry_reason'],'owner corrected words');self.assertEqual(len(L.rows(self.p)),2)
 def test_host_usage_recorded_only_when_reported(self):
  with patch.dict(os.environ,{'LEDGER_EXTERNAL_COST_USD':'0.025','LEDGER_TOKEN_USAGE_JSON':'{"input_tokens":120,"output_tokens":30}'}):d=L.append_step(self.p,'step','accepted')
  self.assertEqual(d['external_cost_usd'],.025);self.assertEqual(d['tokens'],{'input_tokens':120,'output_tokens':30})
 def test_bad_usage_is_unknown(self):
  with patch.dict(os.environ,{'LEDGER_EXTERNAL_COST_USD':'nan','LEDGER_TOKEN_USAGE_JSON':'{"api_key":"not usage"}'}):d=L.append_step(self.p,'step','accepted')
  self.assertEqual(d['external_cost_usd'],'unknown');self.assertEqual(d['tokens'],'unknown')
 def test_read_only_status_never_writes(self):
  before=list(self.p.iterdir());self.assertEqual(L.frontdoor(lambda:0,['workflow','start',str(self.p),'--compact']),0);self.assertEqual(before,list(self.p.iterdir()))
 def test_frontdoor_failed_command_logged_rejected(self):
  self.assertEqual(L.frontdoor(lambda:2,['audio','owner-intake',str(self.p)]),2);self.assertEqual(L.rows(self.p)[0]['accepted_rejected'],'rejected')
 def test_state_event_not_duplicated_by_frontdoor(self):
  def command():W.transition(self.p,'WAITING_OWNER_AUDIO','audio owner-export');return 0
  L.frontdoor(command,['audio','owner-export',str(self.p)]);self.assertEqual(len(L.rows(self.p)),1)
 def test_acceptance_checkpoint_contains_accepted_step(self):
  (self.p/'receipt.json').write_text('{"synthetic":true}')
  W.transition(self.p,'CANDIDATE_COMMITTED','synthetic delivery',['receipt.json'])
  cp=json.loads((self.p/'CHECKPOINT_STATUS.json').read_text())
  with zipfile.ZipFile(cp['zip']) as z:
   self.assertIn('PROJECT/runlog.jsonl',z.namelist());rows=[json.loads(l) for l in z.read('PROJECT/runlog.jsonl').decode().splitlines()];self.assertEqual(rows[-1]['detail']['state'],'CANDIDATE_COMMITTED');self.assertEqual(rows[-1]['accepted_rejected'],'accepted')
 def test_corrupt_log_stops_before_action(self):
  (self.p/'runlog.jsonl').write_text('corrupt original\n');called=[]
  with self.assertRaisesRegex(ValueError,'RUNLOG_CORRUPT'):L.frontdoor(lambda:called.append(1),['audio','owner-intake',str(self.p)])
  self.assertEqual(called,[]);self.assertEqual((self.p/'runlog.jsonl').read_text(),'corrupt original\n')
 def test_interrupted_command_is_unknown_and_no_retry(self):
  called=[]
  def interrupted():called.append(1);raise KeyboardInterrupt()
  with self.assertRaises(KeyboardInterrupt):L.frontdoor(interrupted,['audio','owner-intake',str(self.p)])
  self.assertEqual(len(called),1);self.assertEqual(L.rows(self.p)[0]['accepted_rejected'],'unknown');self.assertNotIn('LEDGER_RUNLOG_STEP_ID',os.environ)
 def test_concurrent_append_attempts_unique(self):
  with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:list(pool.map(lambda _:L.append_step(self.p,'scene','accepted'),range(12)))
  self.assertEqual(sorted(r['attempt'] for r in L.rows(self.p)),list(range(1,13)))
 def test_maintenance_commands_do_not_contaminate_source(self):
  self.assertEqual(L.frontdoor(lambda:0,['build']),0);self.assertFalse((self.p/'runlog.jsonl').exists())
if __name__=='__main__':unittest.main(verbosity=2)
