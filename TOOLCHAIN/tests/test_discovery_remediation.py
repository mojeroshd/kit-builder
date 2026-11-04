"""Synthetic offline regressions for F01-F05. No genuine approvals or model inference."""
import sys,json,tempfile,unittest,zipfile,types,copy,importlib.util,socket
from pathlib import Path
from unittest.mock import patch,Mock
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'SYSTEM/scripts/python'),str(R)]
import project_workflow as W
from audioflow import core as C,workflow as A,providers as P,cli
import continuation_state as CS,silent_comprehension as SC

def put(p,d):p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(W.js(d))
def cfg(root):
 d={'schema_version':'audioflow.project.v1','project_id':'synthetic','run_key':'TEST','language':'en','fps':30,'spans_file':'spans.json','workspace':'.audioflow','alignment':{'provider':'faster_whisper_local','model_path':'model'},'tts':{'provider':'gemini_interactions_tts','model':'synthetic-only','voice':'synthetic-only','style':'Investigative, conversational','api_key_env':'GEMINI_API_KEY','max_characters_per_request':1000},'stitch':{'gap_ms':0}}
 put(root/'audio.project.json',d);put(root/'spans.json',{'spans':[{'shot_id':'a','narration':'Banks owe 15 pounds.'}]});(root/'model').mkdir(exist_ok=True);(root/'model/README').write_text('SYNTHETIC INVALID MODEL');return C.load_project(root/'audio.project.json')
class Offline(unittest.TestCase):
 def setUp(self):
  self.t=tempfile.TemporaryDirectory();self.addCleanup(self.t.cleanup);self.base=Path(self.t.name);self.root=self.base/'project';self.root.mkdir()
  for name in ['socket.socket.connect','socket.socket.connect_ex','socket.create_connection']:
   x=patch(name,side_effect=AssertionError('NO NETWORK IN TESTS'));x.start();self.addCleanup(x.stop)
 def project(self):
  config=W.init(self.root,'host','02_STORYBOARD.md','TEST',['01_SCRIPT.md']);pr=cfg(self.root)
  script=self.root/'01_SCRIPT.md';script.write_text('# 01_SCRIPT\n## BEAT 1 - Hook\n### CHUNK 1\n#### TRANSCRIPT\nBanks owe 15 pounds.\n')
  config['authoritative']={'script':{'file':'01_SCRIPT.md','sha256':C.file_sha(script)}};put(self.root/'PROJECT.json',config)
  from front_fixture_current import bind_duration_lock
  bind_duration_lock(script)
  return pr
 def packet(self):
  out=self.base/'checkpoint.zip';W.packet(self.root,out)
  target=self.base/'restored';target.mkdir()
  with zipfile.ZipFile(out) as z:z.extractall(target);data={n:json.loads(z.read(n)) for n in ['REVIEW/CONTINUATION.json','REVIEW/REQUEST.json','REVIEW/ACQUISITION_STATE.json']}
  return target/'PROJECT',data,out
class CheckpointTests(Offline):
 def test_current_duration_plan_is_hash_bound_and_restored(self):
  self.project();p=self.root/'01_SCRIPT.duration-plan.json';original=p.read_bytes();rest,_,_=self.packet()
  self.assertEqual((rest/p.name).read_bytes(),original)
  p.write_bytes(original+b' ')
  with self.assertRaisesRegex(ValueError,'[Cc]hanged|mismatch|hash'):
   W.packet(self.root,self.base/'tampered-plan.zip')

 def test_init_only_checkpoint_has_no_fake_host(self):
  W.init(self.root,'host','02_STORYBOARD.md','TEST',[]);rest,data,_=self.packet();self.assertFalse((rest/'host').exists());self.assertFalse(data['REVIEW/CONTINUATION.json']['continuation_complete']);self.assertIn('host',data['REVIEW/CONTINUATION.json']['missing_or_pending'])
 def test_waiting_transcripts_pause_checkpoints_real_inputs(self):
  W.init(self.root,'host','02_STORYBOARD.md','TEST',['selected-videos.json']);put(self.root/'selected-videos.json',{'state':'WAITING_OWNER_TRANSCRIPTS','video_ids':['SYNTHETIC']});rest,data,_=self.packet();self.assertTrue((rest/'selected-videos.json').exists());self.assertEqual(data['REVIEW/REQUEST.json']['phase'],'checkpoint')
 def test_completed_research_pre_script_keeps_real_pack(self):
  W.init(self.root,'host','02_STORYBOARD.md','TEST',['research.zip']);(self.root/'research.zip').write_bytes(b'SYNTHETIC NOT AN APPROVAL');rest,_,_=self.packet();self.assertEqual((rest/'research.zip').read_bytes(),b'SYNTHETIC NOT AN APPROVAL')
 def test_before_first_request_preserves_configuration_without_lock(self):
  self.project();rest,_,_=self.packet();p=C.load_project(rest/'audio.project.json');self.assertFalse((p['workspace']/'resume-required.json').exists());send=Mock();transport,_=A.guarded_transport(p['workspace'],'first','synthesis',send);send.assert_not_called();self.assertTrue(callable(transport))
 def test_uncertain_attempt_and_runlock_restore_block_replay(self):
  pr=self.project();work=pr['workspace'];binding='test-binding';name=C.fingerprint({'binding':binding,'operation':'synthesis'})
  put(work/'request-attempts'/f'{name}.json',{'schema':'audioflow.attempt.v1','binding':binding,'operation':'synthesis','status':'RECONCILIATION_REQUIRED','attempts':[{'status':'RECONCILIATION_REQUIRED'}]});(work/'run.lock').write_text('SYNTHETIC FOREIGN PID NOT LIVE')
  rest,_,_=self.packet();rp=C.load_project(rest/'audio.project.json');send=Mock()
  self.assertFalse((rp['workspace']/'run.lock').exists());self.assertTrue((rp['workspace']/'resume-required.json').exists())
  with self.assertRaisesRegex(C.Blocked,'RESTORE_RECONCILIATION'):A.guarded_transport(rp['workspace'],binding,'synthesis',send)
  marker=rp['workspace']/'resume-required.json';A.restore_clearance(rp,C.file_sha(marker),'SYNTHETIC quiescence evidence; NOT real authorization')
  with self.assertRaisesRegex(C.Blocked,'RECONCILIATION_REQUIRED'):A.guarded_transport(rp['workspace'],binding,'synthesis',send)
  send.assert_not_called()
 def test_restore_clearance_cannot_clear_attempts(self):
  pr=self.project();put(pr['workspace']/'resume-required.json',{'schema':'audioflow.restore-required.v1'});put(pr['workspace']/'request-attempts/test.json',{'status':'RECONCILIATION_REQUIRED'})
  marker=pr['workspace']/'resume-required.json';before=(pr['workspace']/'request-attempts/test.json').read_bytes();A.restore_clearance(pr,C.file_sha(marker),'SYNTHETIC local quiescence record');self.assertEqual(before,(pr['workspace']/'request-attempts/test.json').read_bytes())
 def test_restore_clearance_requires_exact_hash(self):
  pr=self.project();put(pr['workspace']/'resume-required.json',{})
  with self.assertRaisesRegex(C.Blocked,'Exact current'):A.restore_clearance(pr,'0'*64,'SYNTHETIC')
 def test_restore_marker_blocks_run_lock_acquisition(self):
  pr=self.project();put(pr['workspace']/'resume-required.json',{})
  with self.assertRaisesRegex(C.Blocked,'RESTORE_RECONCILIATION'):A.assert_unlocked(pr)
 def test_completed_chunk_reused_after_restore_no_new_send(self):
  pr=self.project();turn=C.tts_turns(pr)[0];binding=C.fingerprint({'source':pr['source_sha256'],'tts':pr['config']['tts']});folder=pr['workspace']/'tts-cache'/binding
  spec=importlib.util.spec_from_file_location('wav_fixture',R/'tests/test_audioflow.py');base=importlib.util.module_from_spec(spec);spec.loader.exec_module(base);raw=base.wav(1)
  folder.mkdir(parents=True);(folder/'000000.wav').write_bytes(raw);put(folder/'000000.json',{'binding':C.fingerprint({'id':turn['turn_id'],'text':turn['text'],'tts':pr['config']['tts']}),'audio_sha256':C.sha(raw)})
  rest,_,_=self.packet();rp=C.load_project(rest/'audio.project.json');send=Mock()
  with patch.object(P,'local_readiness',side_effect=AssertionError('No new acquisition needs readiness')):result,_=A.synthesize(rp,{},send)
  self.assertEqual(result,raw);send.assert_not_called()
 def test_frozen_master_and_asr_failure_state_preserved(self):
  pr=self.project();work=pr['workspace'];work.mkdir();raw=b'SYNTHETIC FROZEN MASTER IDENTITY ONLY';(work/'master.wav').write_bytes(raw);put(work/'audio-lock.json',{'file':'master.wav','audio_sha256':C.sha(raw)});put(work/'asr-cache/test.json',{'binding':'fixture','alignment_status':'UNVERIFIED'});put(work/'proposals/failed/result.json',{'status':'UNVERIFIED'})
  rest,_,_=self.packet();self.assertEqual((rest/'.audioflow/master.wav').read_bytes(),raw);self.assertTrue((rest/'.audioflow/asr-cache/test.json').exists())
 def test_missing_frozen_master_rejected(self):
  pr=self.project();put(pr['workspace']/'audio-lock.json',{'file':'master.wav','audio_sha256':'0'*64})
  with self.assertRaisesRegex(ValueError,'Frozen master missing'):W.packet(self.root,self.base/'bad.zip')
 def test_nested_config_workspace_preserved(self):
  W.init(self.root,'host','02_STORYBOARD.md','TEST',['audio/audio.project.json']);sub=self.root/'audio';sub.mkdir();pr=cfg(sub);put(pr['workspace']/'request-attempts/a.json',{'schema':'audioflow.attempt.v1','binding':'SYNTHETIC','operation':'synthesis','status':'RECONCILIATION_REQUIRED','attempts':[]});rest,_,_=self.packet();self.assertTrue((rest/'audio/.audioflow/request-attempts/a.json').exists())
 def test_workspace_symlink_rejected(self):
  pr=self.project();pr['workspace'].mkdir();outside=self.base/'elsewhere';outside.mkdir();(pr['workspace']/'tts-cache').symlink_to(outside)
  with self.assertRaisesRegex(ValueError,'Symlink'):W.packet(self.root,self.base/'bad.zip')
 def test_private_cache_member_rejected(self):
  pr=self.project();p=pr['workspace']/'tts-cache/.env';p.parent.mkdir(parents=True);p.write_text('SYNTHETIC TEST SECRET PLACEHOLDER')
  with self.assertRaisesRegex(ValueError,'Unsafe operational'):W.packet(self.root,self.base/'bad.zip')
 def test_unknown_workspace_artifact_listed_not_called_complete(self):
  pr=self.project();pr['workspace'].mkdir();(pr['workspace']/'untracked.bin').write_bytes(b'fixture');_,data,_=self.packet();self.assertIn('.audioflow/untracked.bin',data['REVIEW/ACQUISITION_STATE.json']['workspaces'][0]['excluded_files']);self.assertFalse(data['REVIEW/CONTINUATION.json']['continuation_complete'])
 def test_operational_change_during_collection_rejects_packet(self):
  self.project();original=CS.acquisition_state;count=0
  def unstable(*args):
   nonlocal count
   d=original(*args);count+=1
   if count==2:d['source_files']['SYNTHETIC_CHANGE']='x'
   return d
  with patch.object(CS,'acquisition_state',side_effect=unstable),self.assertRaisesRegex(ValueError,'Acquisition state changed'):W.packet(self.root,self.base/'bad.zip')
 def test_two_turn_restore_keeps_first_cache_and_blocks_uncertain_second(self):
  pr=self.project();config=pr['config'];config['tts']['turn_groups']=[['a'],['b']];put(self.root/'audio.project.json',config);put(self.root/'spans.json',{'spans':[{'shot_id':'a','narration':'Banks owe 15 pounds.'},{'shot_id':'b','narration':'Banks owe 16 pounds.'}]})
  script=self.root/'01_SCRIPT.md';script.write_text('# 01_SCRIPT\n## BEAT 1 - Hook\n### CHUNK 1\n#### TRANSCRIPT\nBanks owe 15 pounds.\nBanks owe 16 pounds.\n');c=json.loads((self.root/'PROJECT.json').read_text());c['authoritative']['script']['sha256']=C.file_sha(script);put(self.root/'PROJECT.json',c);from front_fixture_current import bind_duration_lock;bind_duration_lock(script);pr=C.load_project(self.root/'audio.project.json')
  spec=importlib.util.spec_from_file_location('wav_fixture_two',R/'tests/test_audioflow.py');base=importlib.util.module_from_spec(spec);spec.loader.exec_module(base);raw=base.wav(1);turns=C.tts_turns(pr);binding=C.fingerprint({'source':pr['source_sha256'],'tts':config['tts']});folder=pr['workspace']/'tts-cache'/binding
  folder.mkdir(parents=True);(folder/'000000.wav').write_bytes(raw);expected=C.fingerprint({'id':turns[0]['turn_id'],'text':turns[0]['text'],'tts':config['tts']});put(folder/'000000.json',{'binding':expected,'audio_sha256':C.sha(raw)})
  second=C.fingerprint({'id':turns[1]['turn_id'],'text':turns[1]['text'],'tts':config['tts']});name=C.fingerprint({'binding':second,'operation':'synthesis'});put(pr['workspace']/'request-attempts'/f'{name}.json',{'schema':'audioflow.attempt.v1','binding':second,'operation':'synthesis','status':'RECONCILIATION_REQUIRED','attempts':[{'status':'RECONCILIATION_REQUIRED'}]})
  rest,_,_=self.packet();rp=C.load_project(rest/'audio.project.json');send=Mock()
  with patch.object(P,'local_readiness',return_value={'status':'SYNTHETIC_READY_NO_MODEL'}),self.assertRaisesRegex(C.Blocked,'RECONCILIATION_REQUIRED'):A.synthesize(rp,{'GEMINI_API_KEY':'SYNTHETIC-NOT-A-KEY'},send)
  send.assert_not_called();self.assertEqual((rp['workspace']/'tts-cache'/binding/'000000.wav').read_bytes(),raw)
 def test_credential_field_in_operational_json_blocks_export(self):
  pr=self.project();put(pr['workspace']/'request-attempts/bad.json',{'access_token':'SYNTHETIC-NOT-A-REAL-SECRET'})
  with self.assertRaisesRegex(ValueError,'Credential field'):W.packet(self.root,self.base/'bad.zip')
class ScriptTests(Offline):
 def setup_script(self,text='Banks owe 15 pounds.',rows=None):
  pr=cfg(self.root);p=self.root/'01_SCRIPT.md';p.write_text('# 01_SCRIPT\nPipeline Version: Pipeline v4.2\nRun Key: TEST\n## BEAT 1 - Hook\n### CHUNK 1\n#### TRANSCRIPT\n'+text+'\n')
  put(self.root/'PROJECT.json',{'channel_contract':'ledger.channel-brief.v1','authoritative':{'script':{'file':p.name,'sha256':C.file_sha(p)}}})
  from front_fixture_current import bind_duration_lock
  bind_duration_lock(p)
  if rows is not None:put(self.root/'spans.json',{'spans':rows})
  return C.load_project(self.root/'audio.project.json')
 def test_same_stream_and_grouping_pass(self):
  pr=self.setup_script(rows=[{'shot_id':'a','narration':'Banks owe'},{'shot_id':'b','narration':'15 pounds.'}]);identity=A.script_stream_identity(pr);self.assertEqual(identity['file'],'01_SCRIPT.md');self.assertEqual(len(identity['spoken_sha256']),64)
 def test_changed_number_blocked_at_synthesis_boundary(self):
  pr=self.setup_script('Banks owe 16 pounds.');send=Mock()
  with self.assertRaisesRegex(C.Blocked,'differs'):A.synthesize(pr,{},send)
  send.assert_not_called()
 def test_changed_negation_blocked(self):
  with self.assertRaisesRegex(C.Blocked,'differs'):A.script_stream_identity(self.setup_script('Banks do not owe 15 pounds.'))
 def test_reordered_omitted_extra_streams_block(self):
  for narration in ('15 pounds. Banks owe','Banks owe','Banks owe 15 pounds. Extra.'):
   with self.subTest(narration=narration),self.assertRaisesRegex(C.Blocked,'differs'):A.script_stream_identity(self.setup_script(rows=[{'shot_id':'a','narration':narration}]))
 def test_speech_tags_are_not_erased(self):
  with self.assertRaisesRegex(C.Blocked,'differs'):A.script_stream_identity(self.setup_script('Banks <short pause> owe 15 pounds.'))
 def test_linewrap_only_uses_existing_parser(self):self.assertIsNotNone(A.script_stream_identity(self.setup_script('Banks   owe\n15 pounds.')))
 def test_stale_authoritative_hash_blocked(self):
  pr=self.setup_script();(self.root/'01_SCRIPT.md').write_text('Changed')
  with self.assertRaisesRegex(C.Blocked,'identity changed'):A.script_stream_identity(pr)
 def test_missing_authoritative_ref_blocked(self):
  pr=self.setup_script();put(self.root/'PROJECT.json',{'channel_contract':'ledger.channel-brief.v1'})
  with self.assertRaisesRegex(C.Blocked,'binding required'):A.script_stream_identity(pr)
 def test_text_lock_identity_is_plan_material(self):
  pr=self.setup_script();before=A.script_stream_identity(pr);p=self.root/'01_SCRIPT.text-lock.json';d=json.loads(p.read_text());d['synthetic_fixture_note']='Additional fixture provenance, not new authority';put(p,d);after=A.script_stream_identity(pr);self.assertNotEqual(before,after)
 def test_wrong_stream_blocks_real_make_plan_before_profile_or_send(self):
  pr=self.setup_script('Banks owe 16 pounds.')
  with self.assertRaisesRegex(C.Blocked,'differs'):A.make_plan(pr)
class ReadinessTests(Offline):
 def test_missing_package_blocks_before_transport(self):
  pr=cfg(self.root);send=Mock()
  with patch.dict(sys.modules,{'faster_whisper':None}),self.assertRaisesRegex(C.Blocked,'not installed'):A.synthesize(pr,{},send)
  send.assert_not_called()
 def test_corrupt_nonempty_model_blocks_before_transport(self):
  pr=cfg(self.root);send=Mock();fake=types.SimpleNamespace(WhisperModel=Mock(side_effect=RuntimeError('SYNTHETIC BAD MODEL')))
  with patch.dict(sys.modules,{'faster_whisper':fake}),self.assertRaisesRegex(C.Blocked,'cannot load'):A.synthesize(pr,{},send)
  send.assert_not_called()
 def test_incompatible_device_checked_with_configured_settings(self):
  pr=cfg(self.root);fake=types.SimpleNamespace(WhisperModel=Mock(side_effect=RuntimeError('SYNTHETIC DEVICE FAILURE')));d={**pr['config']['alignment'],'device':'cuda','compute_type':'float16'}
  with patch.dict(sys.modules,{'faster_whisper':fake}),self.assertRaises(C.Blocked):P.local_readiness(d,self.root)
  self.assertEqual(fake.WhisperModel.call_args.kwargs,{'device':'cuda','compute_type':'float16','local_files_only':True})
 def test_prepared_route_model_load_without_audio(self):
  pr=cfg(self.root);fake=types.SimpleNamespace(WhisperModel=Mock(return_value=object()))
  with patch.dict(sys.modules,{'faster_whisper':fake}):result=P.local_readiness(pr['config']['alignment'],self.root)
  self.assertEqual(result['status'],'LOCAL_MODEL_LOAD_READY');self.assertFalse(result['audio_transcribed']);self.assertFalse(result['network_used'])
 def test_model_mutation_during_load_rejected(self):
  pr=cfg(self.root)
  def mutate(*a,**kw):(self.root/'model/README').write_text('CHANGED SYNTHETIC');return object()
  with patch.dict(sys.modules,{'faster_whisper':types.SimpleNamespace(WhisperModel=mutate)}),self.assertRaisesRegex(C.Blocked,'changed during'):P.local_readiness(pr['config']['alignment'],self.root)
 def test_inert_generic_plan_does_not_load_model(self):
  pr=cfg(self.root)
  with patch.object(P,'local_readiness',side_effect=AssertionError('Inert plan must not load model')):plan=A.make_plan(pr)
  self.assertFalse(plan['automatic_retry'])
class ReviewTests(Offline):
 def test_source_requirements_are_prediction_not_playback(self):
  data,text=CS.review_request('source',['A','B'],'source',{},True);self.assertEqual(data['silent_requirements']['mode'],'source-prediction');self.assertEqual(data['silent_requirements']['window_ids'],['A','B']);self.assertIn('NOT RUN',text)
 def test_opening_only_actual_window_keys(self):
  data,_=CS.review_request('opening',['A'],'opening-sample',{},True);self.assertEqual(data['silent_requirements']['observation_window_ids'],['A']);self.assertFalse(data['silent_requirements']['whole_candidate_observer_equals_reviewer'])
 def test_candidate_matches_real_silent_validator_contract(self):
  data,_=CS.review_request('whole-candidate',['A','B'],'whole-candidate',{},True);req=data['silent_requirements'];receipt={'reviewer_id':'SYNTHETIC-INDEPENDENT-NOT-REAL','silent_comprehension_review':{k:req[k] for k in ('policy','mode','scope','audio_disabled','not_replaced_by_caption_reading')}};receipt['silent_comprehension_review'].update(observer_id=receipt['reviewer_id'],observer_kind='human-reviewer',observations=[{'window_id':k,'observed_takeaway':'SYNTHETIC TEST TAKEAWAY ONLY NOT ACTUAL VIEWING','unresolved_confusions':[]} for k in req['observation_window_ids']]);self.assertEqual(SC.media_review(receipt,['A','B'],'whole-candidate')['scope'],'whole-candidate')
 def test_existing_file_rubric_has_no_legacy_render_ladder(self):
  data,text=CS.review_request('whole-candidate',['A'],'whole-candidate',{},True);self.assertNotIn('Request local corrective renders first',text);self.assertNotIn('Review the full preview once',text);self.assertIn('NO full540 preview',text);self.assertFalse(data['render_authorized'])
 def test_checkpoint_packet_requests_no_fabricated_viewing(self):
  W.init(self.root,'host','02_STORYBOARD.md','TEST',[]);_,data,_=self.packet();self.assertIsNone(data['REVIEW/REQUEST.json']['silent_requirements']);self.assertEqual(data['REVIEW/REQUEST.json']['review_status'],'NOT_RUN')
class PacketIntegrationTests(Offline):
 def fixture(self):
  spec=importlib.util.spec_from_file_location('rc9_candidate_fixture',R/'tests/test_single_candidate.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
  f=m.SingleCandidate('test_review_packet_carries_candidate_and_opening_terminal_evidence');f.setUp();self.addCleanup(f.doCleanups)
  f.c['silent_comprehension_policy']=SC.POLICY;f.f.put('PROJECT.json',f.c)
  f.f.put(f.c['host']+'/src/data/motion-plan.json',{'windows':{'A':{},'B':{}}});f.f.receipt('engineering_preflight','final-route-feasibility');f.f.receipt('risky_visual_review','source-quantity-visual-plan');f.save()
  return m,f
 def request(self,m,f,media=None):
  out=Path(f.f.tmp.name)/'rc9-packet.zip'
  # Synthetic fixture has no real scene geometry; unrelated source checks are explicitly stubbed.
  # Immutable terminal validation, packet collection and phase/coverage logic are REAL.
  with patch.object(m.W,'checks',return_value=([],{})):m.W.packet(f.r,out,media)
  with zipfile.ZipFile(out) as z:return json.loads(z.read('REVIEW/REQUEST.json'))
 def test_actual_source_packet_is_prediction_all_windows(self):
  m,f=self.fixture();d=self.request(m,f);self.assertEqual(d['phase'],'source');self.assertEqual(d['silent_requirements']['window_ids'],['A','B']);self.assertEqual(d['silent_requirements']['mode'],'source-prediction')
 def test_actual_candidate_packet_binds_existing_bytes_and_all_windows(self):
  m,f=self.fixture();a,media=f.candidate();d=self.request(m,f,media);self.assertEqual(d['phase'],'whole-candidate');self.assertEqual(d['silent_requirements']['observation_window_ids'],['A','B']);self.assertEqual(d['input_identity']['media_sha256'],m.C.sha(f.r/media));self.assertEqual(d['input_identity']['execution_receipt']['file'],a);self.assertEqual(d['review_status'],'NOT_RUN')
 def test_actual_opening_packet_uses_immutable_covered_prefix_only(self):
  m,f=self.fixture();original=m.synthetic_terminal_receipts
  def terminal(host,gate,alias):
   gate['production_profile']={'coverage':{'checked_windows':['A']}}
   return original(host,gate,alias)
  with patch.object(m,'synthetic_terminal_receipts',side_effect=terminal):a,media=f.terminal('guarded-diagnostic.mp4','b','preview','DIAGNOSTIC_ONLY','0-119')
  d=self.request(m,f,media);self.assertEqual(d['phase'],'opening');self.assertEqual(d['silent_requirements']['observation_window_ids'],['A']);self.assertEqual(d['input_identity']['execution_receipt']['file'],a)
 def test_actual_opening_packet_refuses_invented_future_coverage(self):
  m,f=self.fixture();a,media=f.terminal('guarded-diagnostic.mp4','b','preview','DIAGNOSTIC_ONLY','0-119')
  with self.assertRaisesRegex(ValueError,'Actual opening checked-window'):self.request(m,f,media)
if __name__=='__main__':unittest.main(verbosity=2)
