"""Offline rc10 findings: logical replay barriers and strict single-part adapter.
Synthetic PCM/transport only; no live API, acoustic completeness or adopted B approval.
"""
import importlib.util,json,os,shutil,sys,tempfile,unittest,base64
from pathlib import Path
R=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('rc10_audio_base',R/'tests/phase1_audio_helpers.py');B=importlib.util.module_from_spec(spec);spec.loader.exec_module(B)
C,W,P=B.c,B.w,B.p

def response(*parts):return C.canonical({'steps':[{'type':'model_output','content':[{'type':'audio','data':base64.b64encode(b).decode()} for b in parts]}]})
class LogicalReplay(unittest.TestCase):
 def setUp(self):
  self.f=B.AudioFlow();self.f.setUp();self.addCleanup(self.f.doCleanups)
  a=self.f;a.rows.append({'shot_id':'second','narration':'Water.'});a.words.append({'word':'Water.','start':4,'end':4.5});a.cfg['tts']['turn_groups']=[['seed'],['second']]
  self.pr,self.env,self.calls,self.send,self.plan,_=a.cloud(True)
  os.environ.update({'GEMINI_API_KEY':'SYNTHETIC','OTHER_KEY':'SYNTHETIC'})
 def run_now(self,project=None,send=None):
  pr=project or self.f.project();plan=W.make_plan(pr)
  return W.run(pr,confirm=plan['consent_sha256'],send=send or self.send)
 def fail_second_write(self):
  original=W.atomic_bytes
  def fail(path,*args,**kw):
   if Path(path).name=='000001.wav':raise OSError('SYNTHETIC_AFTER_SEND')
   return original(path,*args,**kw)
  with B.patch.object(W,'atomic_bytes',side_effect=fail),self.assertRaises(OSError):self.run_now()
  self.assertEqual(len(self.calls),2)
 def ambiguous(self):
  return next(p for p in (self.pr['workspace']/'request-attempts').glob('*.json') if C.read_json(p)['status']=='RECONCILIATION_REQUIRED')
 def blocked(self,project=None):
  before=len(self.calls)
  with self.assertRaisesRegex(C.Blocked,'RECONCILIATION_REQUIRED|Incomplete'):self.run_now(project)
  self.assertEqual(len(self.calls),before)
 def test_alias_cannot_replay_whole_acquisition(self):
  self.fail_second_write();original=self.ambiguous().read_bytes();self.f.cfg['tts']['api_key_env']='OTHER_KEY';self.blocked();self.assertEqual(original,self.ambiguous().read_bytes())
 def test_same_dispatch_still_blocks(self):self.fail_second_write();self.blocked()
 def test_config_filename_cannot_replay(self):
  self.fail_second_write();self.f.write();path=self.f.root/'renamed.json';shutil.copyfile(self.f.root/'audio.project.json',path);self.blocked(C.load_project(path))
 def test_session_change_and_new_plan_cannot_replay(self):
  self.fail_second_write();self.f.cfg['run_key']='different-session';self.blocked()
 def test_regrouping_same_stream_cannot_replay(self):
  self.fail_second_write();self.f.cfg['tts']['turn_groups']=[['seed','second']];self.blocked()
 def test_voice_change_does_not_erase_ambiguity(self):
  self.fail_second_write();self.f.cfg['tts']['voice']='other-voice';self.blocked()
 def test_copied_workspace_keeps_barrier(self):
  self.fail_second_write()
  with tempfile.TemporaryDirectory() as td:
   dst=Path(td)/'copy';shutil.copytree(self.f.root,dst);pr=C.load_project(dst/'audio.project.json');self.blocked(pr)
 def test_restore_marker_still_blocks(self):
  self.fail_second_write();C.atomic_json(self.pr['workspace']/'resume-required.json',{'synthetic':True});self.blocked()
 def test_alias_reuses_completed_first_cache_after_exact_reconciliation(self):
  self.fail_second_write();p=self.ambiguous();original=C.read_json(p);first=next((self.pr['workspace']/'tts-cache').glob('*/000000.wav')).read_bytes()
  self.f.cfg['tts']['api_key_env']='OTHER_KEY';pr=self.f.project()
  W.reconcile_request(pr,p.relative_to(pr['workspace']).as_posix(),C.file_sha(p),'CHARGED_RETRY_AUTHORIZED','synthetic explicit decision')
  out=self.run_now();self.assertEqual(out['status'],'REVIEW_PROPOSAL_ONLY');self.assertEqual(len(self.calls),3)
  after=C.read_json(p);self.assertEqual(after['status'],'CACHED');self.assertEqual(after['binding'],original['binding']);self.assertEqual(len(after['attempts']),2);self.assertNotEqual(after['attempts'][0]['dispatch_binding'],after['attempts'][1]['dispatch_binding']);self.assertEqual(next((self.pr['workspace']/'tts-cache').glob('*/000000.wav')).read_bytes(),first)
 def test_complete_cache_reusable_directly_across_alias_without_send(self):
  W.synthesize(self.pr,{'GEMINI_API_KEY':'SYNTHETIC'},self.send);self.f.cfg['tts']['api_key_env']='OTHER_KEY';pr=self.f.project()
  got,_=W.synthesize(pr,{'OTHER_KEY':'SYNTHETIC'},self.send);self.assertTrue(got);self.assertEqual(len(self.calls),2)
 def test_completed_run_reuses_master_without_new_send(self):
  self.run_now();self.run_now();self.assertEqual(len(self.calls),2)
 def test_completed_journal_missing_cache_cannot_resend(self):
  W.synthesize(self.pr,{'GEMINI_API_KEY':'SYNTHETIC'},self.send)
  for p in (self.pr['workspace']/'tts-cache').glob('*/*'):p.unlink()
  self.blocked()
 def test_corrupt_semantic_cache_not_replaced_under_alias(self):
  W.synthesize(self.pr,{'GEMINI_API_KEY':'SYNTHETIC'},self.send);next((self.pr['workspace']/'tts-cache').glob('*/000000.wav')).write_bytes(b'CORRUPT');self.f.cfg['tts']['api_key_env']='OTHER_KEY'
  with self.assertRaisesRegex(C.Blocked,'corrupt'):self.run_now()
  self.assertEqual(len(self.calls),2)
 def test_journal_write_failure_no_request(self):
  original=W.atomic_json
  def fail(path,*a,**kw):
   if 'request-attempts' in str(path):raise OSError('SYNTHETIC_JOURNAL_WRITE')
   return original(path,*a,**kw)
  with B.patch.object(W,'atomic_json',side_effect=fail),self.assertRaises(OSError):self.run_now()
  self.assertEqual(self.calls,[])
 def test_metadata_write_failure_remains_ambiguous_under_alias(self):
  original=W.atomic_json
  def fail(path,*a,**kw):
   if 'tts-cache' in str(path):raise OSError('SYNTHETIC_META_WRITE')
   return original(path,*a,**kw)
  with B.patch.object(W,'atomic_json',side_effect=fail),self.assertRaises(OSError):self.run_now()
  self.f.cfg['tts']['api_key_env']='OTHER_KEY';self.blocked();self.assertEqual(len(self.calls),1)
 def test_commit_failure_remains_ambiguous_even_with_complete_cache(self):
  original=W.atomic_json
  def fail(path,row,*a,**kw):
   if 'request-attempts' in str(path) and row.get('status')=='CACHED':raise OSError('SYNTHETIC_COMMIT')
   return original(path,row,*a,**kw)
  with B.patch.object(W,'atomic_json',side_effect=fail),self.assertRaises(OSError):self.run_now()
  self.f.cfg['tts']['api_key_env']='OTHER_KEY';self.blocked();self.assertEqual(len(self.calls),1)
 def test_wrong_reconciliation_hash_cannot_retry(self):
  self.fail_second_write();p=self.ambiguous()
  with self.assertRaises(C.Blocked):W.reconcile_request(self.pr,p.relative_to(self.pr['workspace']).as_posix(),'0'*64,'CHARGED_RETRY_AUTHORIZED','synthetic')
  self.blocked()
 def test_legacy_ambiguous_journal_not_silently_migrated(self):
  self.fail_second_write();p=self.ambiguous();row=C.read_json(p);row.pop('logical_identity');C.atomic_json(p,row);before=p.read_bytes();self.f.cfg['tts']['api_key_env']='OTHER_KEY';self.blocked();self.assertEqual(p.read_bytes(),before)
 def test_legacy_hash_authorized_exact_retry_remains_supported(self):
  self.fail_second_write();p=self.ambiguous();row=C.read_json(p);row.pop('logical_identity');C.atomic_json(p,row)
  W.reconcile_request(self.pr,p.relative_to(self.pr['workspace']).as_posix(),C.file_sha(p),'NOT_CHARGED_RETRY','synthetic explicit decision')
  self.run_now();self.assertEqual(len(self.calls),3);self.assertEqual(C.read_json(p)['status'],'CACHED')
 def test_legacy_authorized_alias_cannot_create_new_journal(self):
  self.fail_second_write();p=self.ambiguous();row=C.read_json(p);row.pop('logical_identity');C.atomic_json(p,row)
  W.reconcile_request(self.pr,p.relative_to(self.pr['workspace']).as_posix(),C.file_sha(p),'NOT_CHARGED_RETRY','synthetic explicit decision')
  self.f.cfg['tts']['api_key_env']='OTHER_KEY';self.blocked()
 def test_different_narration_not_workspace_wide_block(self):
  self.fail_second_write();self.f.rows=[{'shot_id':'new','narration':'A genuinely different narration.'}];self.f.cfg['tts']['turn_groups']=[['new']];pr=self.f.project();W.synthesize(pr,{'GEMINI_API_KEY':'SYNTHETIC'},self.send);self.assertEqual(len(self.calls),3)
 def test_journal_symlink_not_followed_during_logical_scan(self):
  folder=self.pr['workspace']/'request-attempts';folder.mkdir(parents=True);outside=self.f.root/'outside.json';outside.write_text('{}');(folder/'link.json').symlink_to(outside)
  with self.assertRaises(C.Blocked):self.run_now()
  self.assertEqual(self.calls,[])
 def test_semantic_cache_symlink_not_followed(self):
  folder=self.pr['workspace']/'tts-cache';folder.mkdir(parents=True);outside=self.f.root/'outside';outside.mkdir();(outside/'000000.json').write_text('{}');(folder/'link').symlink_to(outside)
  with self.assertRaises(C.Blocked):self.run_now()
  self.assertEqual(self.calls,[])
 def test_plan_still_binds_alias_and_logical_identity_does_not(self):
  identity=W.synthesis_identity(self.pr);self.f.cfg['tts']['api_key_env']='OTHER_KEY';pr=self.f.project();plan=W.make_plan(pr)
  self.assertEqual(identity,W.synthesis_identity(pr));self.assertNotEqual(plan['consent_sha256'],self.plan['consent_sha256'])

class AudioPartContract(unittest.TestCase):
 cfg={'provider':'gemini_interactions_tts','model':'synthetic','voice':'Charon','api_key_env':'SYNTHETIC','max_characters_per_request':100}
 def call(self,*parts):return P.gemini_tts('Test.',self.cfg,'SYNTHETIC',lambda *a:response(*parts))
 def test_single_valid_part_exact(self):
  blob=B.wav(1);self.assertEqual(self.call(blob),blob)
 def test_zero_parts_rejected(self):
  with self.assertRaisesRegex(C.Blocked,'audio-part count: 0'):self.call()
 def test_two_valid_parts_never_silently_select_or_join(self):
  with self.assertRaisesRegex(C.Blocked,'audio-part count: 2'):self.call(B.wav(1),B.wav(2))
 def test_invalid_first_and_valid_last_also_rejected(self):
  with self.assertRaisesRegex(C.Blocked,'audio-part count: 2'):self.call(b'INVALID',B.wav(1))
 def test_invalid_single_wav_rejected(self):
  with self.assertRaises(C.Blocked):self.call(b'INVALID')
 def test_multipart_run_stays_ambiguous_no_retry(self):
  f=B.AudioFlow();f.setUp();self.addCleanup(f.doCleanups);pr,env,calls,send,plan,_=f.cloud(True)
  def multi(*args):calls.append('synthetic');return response(B.wav(1),B.wav(2))
  with self.assertRaisesRegex(C.Blocked,'audio-part count: 2'):W.run(pr,env_file=env,confirm=plan['consent_sha256'],send=multi)
  with self.assertRaisesRegex(C.Blocked,'RECONCILIATION_REQUIRED'):W.run(pr,env_file=env,confirm=plan['consent_sha256'],send=multi)
  self.assertEqual(len(calls),1);self.assertFalse(list((pr['workspace']/'tts-cache').glob('*/*.wav')))

class PacketReplay(unittest.TestCase):
 def fixture(self):
  sys.path.insert(0,str(R/'tests'))
  spec=importlib.util.spec_from_file_location('rc10_packet_base',R/'tests/test_discovery_remediation.py');D=importlib.util.module_from_spec(spec);spec.loader.exec_module(D)
  f=D.CheckpointTests('test_init_only_checkpoint_has_no_fake_host');f.setUp();self.addCleanup(f.doCleanups);pr=f.project()
  # Replay still uses a channel project: provide the current actual structural
  # duration/B-lock/voice inputs instead of bypassing those production checks.
  from SYSTEM.tests.regression_fixtures import text_locked
  script=f.root/'01_SCRIPT.md';script.write_text('# 01_SCRIPT\nPipeline Version: Pipeline v4.2\nRun Key: TEST\nRevision: 1\nStatus: DRAFT\n## BEAT 1 - Hook\n### CHUNK 1\n#### TRANSCRIPT\nBanks owe 15 pounds.\n')
  text_locked(script)
  config=json.loads((f.root/'PROJECT.json').read_text());config['authoritative']['script']['sha256']=C.file_sha(script)
  config['inputs']+=['01_SCRIPT.duration-plan.json','01_SCRIPT.text-lock.json','test-only-text-audit.json'];D.put(f.root/'PROJECT.json',config)
  pr['config']['tts']['voice']='Charon';D.put(f.root/'audio.project.json',pr['config']);pr=C.load_project(f.root/'audio.project.json')
  return f,pr
 def test_real_packet_retains_new_journal_and_alias_barrier(self):
  f,pr=self.fixture();send=B.Mock(side_effect=TimeoutError('SYNTHETIC_AMBIGUOUS'))
  with B.patch.object(P,'local_readiness',return_value={'synthetic':True}),self.assertRaises(TimeoutError):W.synthesize(pr,{'GEMINI_API_KEY':'SYNTHETIC'},send)
  p=next((pr['workspace']/'request-attempts').glob('*.json'));original=p.read_bytes();rest,_,_=f.packet();rp=C.load_project(rest/'audio.project.json')
  self.assertEqual((rp['workspace']/'request-attempts'/p.name).read_bytes(),original)
  cfg=rp['config'];cfg['tts']['api_key_env']='OTHER_KEY';C.atomic_json(rest/'audio.project.json',cfg);rp=C.load_project(rest/'audio.project.json');blocked=B.Mock()
  with self.assertRaisesRegex(C.Blocked,'RECONCILIATION_REQUIRED'):W.synthesize(rp,{'OTHER_KEY':'SYNTHETIC'},blocked)
  blocked.assert_not_called()
 def test_real_packet_retains_semantic_cache_for_alias_reuse(self):
  f,pr=self.fixture();send=B.Mock(return_value=response(B.wav(1)))
  with B.patch.object(P,'local_readiness',return_value={'synthetic':True}):raw,_=W.synthesize(pr,{'GEMINI_API_KEY':'SYNTHETIC'},send)
  cache=next((pr['workspace']/'tts-cache').glob('*/*.json'));before=cache.read_bytes();rest,_,_=f.packet();rp=C.load_project(rest/'audio.project.json')
  self.assertEqual((rp['workspace']/'tts-cache'/cache.parent.name/cache.name).read_bytes(),before)
  cfg=rp['config'];cfg['tts']['api_key_env']='OTHER_KEY';C.atomic_json(rest/'audio.project.json',cfg);rp=C.load_project(rest/'audio.project.json');blocked=B.Mock()
  with B.patch.object(P,'local_readiness',side_effect=AssertionError('No new request needed')):got,_=W.synthesize(rp,{},blocked)
  self.assertEqual(got,raw);blocked.assert_not_called()

if __name__=='__main__':unittest.main(verbosity=2)
