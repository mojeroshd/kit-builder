"""Real filesystem/CLI stage stops with SYNTHETIC selected video/transcript fixtures.
No live YouTube, credentials, native collector, independent review, voice or render.
"""
from pathlib import Path
from unittest.mock import patch
import copy,json,os,subprocess,sys,tempfile,unittest
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R),str(R/'tests'),str(R/'SYSTEM/scripts/python'),str(R/'SYSTEM/scripts/python/production')]
import research_stage as S,offline_authoring as A,kit,research_bridge as B,owner_state as O
from test_offline_authoring import OfflineAuthoring
class OwnerSubtitleStop(unittest.TestCase):
 def setUp(self):
  self.fixture=OfflineAuthoring('test_no_authority_in_local_result');self.fixture.setUp();self.addCleanup(self.fixture.tearDown);self.root=self.fixture.root
  self.video_id='abcdefghijk';self.second_id='lmnopqrstuv';self.metadata=self.root/'evidence/youtube/metadata.json';self.metadata.parent.mkdir(parents=True);self.metadata.write_text('{"scope":"SYNTHETIC metadata not a live YouTube call"}')
  self.selection={'search':{'method':'owner_supplied_metadata','observed_at':'2026-01-01T00:00:00Z','queries':['Synthetic selection, not a real search'],'evidence':{'file':'evidence/youtube/metadata.json','sha256':S.H(self.metadata.read_bytes())},'limitations':'SYNTHETIC TEST ONLY; no actual demand measured'},'videos':[self.v(self.video_id)]}
  self.sel=self.root/'selection.json';self.sel.write_text(json.dumps(self.selection));A.prepare(self.root,'brief.md','outline.md')
 def v(self,id):return {'video_id':id,'title':'Synthetic selected video '+id,'url':'https://www.youtube.com/watch?v='+id,'language':'en','transcript':None}
 def select(self):self.sel.write_text(json.dumps(self.selection));return S.select(self.root,'brief.md','selection.json')
 def transcript(self,id=None,fmt='srt'):
  id=id or self.video_id;p=self.root/('evidence/transcripts/'+id+'.'+fmt);p.parent.mkdir(exist_ok=True,parents=True)
  body='This is synthetic transcript evidence about a public payment and who collected it.'
  p.write_text('1\n00:00:00,000 --> 00:00:04,000\n'+body+'\n' if fmt=='srt' else 'WEBVTT\n\n00:00.000 --> 00:04.000\n'+body+'\n' if fmt=='vtt' else body)
  return p.relative_to(self.root).as_posix()
 def imported(self):self.select();return S.import_transcript(self.root,'brief.md',self.video_id,self.transcript(),'en',True)
 def ready(self):
  self.imported();_,record=S.read_brief(self.root,'brief.md');t=record['youtube_audit']['videos'][0]['transcript']
  d={'schema':S.COMPARISON,'transcripts':{self.video_id:t['evidence']['sha256']},'videos':[{'video_id':self.video_id,'opening_promise':'Synthetic payment question','covered_topics':['Synthetic collection step'],'unanswered_or_not_established':'No real coverage or gap claim in fixture','quote':'synthetic transcript evidence about a public payment','limitations':'SYNTHETIC transcript-only fixture, no image inspection'}],'treatment_difference':'Synthetic documentary angle; not real differentiation','limitations':'No actual independent market/content review'}
  p=self.root/'evidence/youtube/comparison.json';p.write_text(json.dumps(d));return S.bind_comparison(self.root,'brief.md','evidence/youtube/comparison.json')
 def test_fresh_start_reports_research_not_only_environment(self):
  d=kit.inspect_project(self.root);self.assertEqual(d['research_stage']['status'],'WAITING_VIDEO_SELECTION');self.assertIn('YOUTUBE_RESEARCH_DEPENDENCY',{r['code']for r in d['known_future_blockers']})
 def test_selection_returns_exact_batched_owner_links_and_stops(self):
  self.selection['videos'].append(self.v(self.second_id));d=self.select();self.assertEqual(d['status'],'WAITING_OWNER_TRANSCRIPTS');self.assertEqual(len(d['owner_request']),2);self.assertIn(self.video_id,d['owner_message_fa']);self.assertIn(self.second_id,d['owner_message_fa']);self.assertFalse(d['production_authorized'])
 def test_missing_transcripts_block_audio_candidate_delivery_start(self):
  self.select()
  for stage in ('audio','candidate','delivery'):
   d=kit.inspect_project(self.root,stage);self.assertEqual(d['status'],'BLOCKED_RESEARCH_DEPENDENCY');self.assertIn(self.video_id,d['research_stage']['owner_message_fa'])
 def test_history_drafting_can_continue_but_never_completes_research(self):
  self.select();s=self.fixture.draft('OFFLINE_DRAFTS/script.md');t=self.fixture.draft('OFFLINE_DRAFTS/treatment.md');d=A.init_local(self.root,'brief.md','outline.md',s,t)
  self.assertTrue(d['local_project_ready']);self.assertFalse(d['research_ready']);self.assertFalse(d['research_complete']);self.assertFalse(d['production_stage_ready']);self.assertIn(self.video_id,d['next_action'])
 def test_zero_video_selection_refused(self):
  self.selection['videos']=[]
  with self.assertRaisesRegex(ValueError,'At least one'):self.select()
 def test_selection_cannot_remove_a_missing_video_to_bypass_stop(self):
  self.selection['videos'].append(self.v(self.second_id));self.select();self.selection['videos'].pop()
  with self.assertRaisesRegex(ValueError,'already bound'):self.select()
 def test_no_caption_fetch_network_or_provider_request_during_gate(self):
  import urllib.request
  with patch.object(urllib.request,'urlopen',side_effect=AssertionError('No network')),patch.object(subprocess,'run',side_effect=AssertionError('No native execution')):
   self.select();self.imported();S.project_status(self.root)
 def test_owner_input_required_not_automatic_acquisition(self):
  self.select()
  with self.assertRaisesRegex(ValueError,'Only actually owner'):S.import_transcript(self.root,'brief.md',self.video_id,self.transcript(),'en',False)
 def test_wrong_selected_id_refused(self):
  self.select()
  with self.assertRaisesRegex(ValueError,'not selected'):S.import_transcript(self.root,'brief.md',self.second_id,self.transcript(),'en',True)
 def test_wrong_language_refused(self):
  self.select()
  with self.assertRaisesRegex(ValueError,'language differs'):S.import_transcript(self.root,'brief.md',self.video_id,self.transcript(),'fa',True)
 def test_invalid_or_empty_subtitle_refused(self):
  self.select();p=self.root/self.transcript();p.write_text('1\n00:00:04,000 --> 00:00:01,000\nWrong times, synthetic fixture only.\n')
  with self.assertRaisesRegex(ValueError,'Reversed'):S.import_transcript(self.root,'brief.md',self.video_id,p.relative_to(self.root).as_posix(),'en',True)
 def test_txt_vtt_imports_are_supported_but_not_semantic_authentication(self):
  for fmt in ('txt','vtt'):
   p=self.root/self.transcript(fmt=fmt);d=S.subtitles(p.read_bytes(),fmt);self.assertTrue(d['text_sha256'])
 def test_import_all_does_not_automatically_complete_comparison(self):self.assertEqual(self.imported()['status'],'WAITING_CONTENT_COMPARISON')
 def test_partial_batch_requests_only_still_missing_links(self):
  self.selection['videos'].append(self.v(self.second_id));self.select();d=S.import_transcript(self.root,'brief.md',self.video_id,self.transcript(),'en',True);self.assertEqual([v['video_id']for v in d['owner_request']],[self.second_id])
 def test_reimport_same_file_idempotent_no_rewrite(self):
  self.imported();p=self.root/'brief.md';before=p.read_bytes();S.import_transcript(self.root,'brief.md',self.video_id,'evidence/transcripts/'+self.video_id+'.srt','en',True);self.assertEqual(before,p.read_bytes())
 def test_no_silent_replacement_of_imported_file(self):
  self.imported();p=self.root/self.transcript(fmt='txt')
  with self.assertRaisesRegex(ValueError,'differs'):S.import_transcript(self.root,'brief.md',self.video_id,p.relative_to(self.root).as_posix(),'en',True)
 def test_imported_bytes_changed_block_and_do_not_auto_repair(self):
  self.imported();p=self.root/'evidence/transcripts'/ (self.video_id+'.srt');p.write_text(p.read_text()+'\nchanged');d=S.project_status(self.root);self.assertEqual(d['status'],'BLOCKED_INVALID_RESEARCH_EVIDENCE');self.assertIn('Changed research evidence',d['reason'])
 def test_comparison_cannot_be_bound_before_owner_transcripts(self):
  self.select()
  with self.assertRaisesRegex(ValueError,'Import all'):S.bind_comparison(self.root,'brief.md','absent.json')
 def test_ready_requires_bound_actual_quote_and_all_selected_videos(self):
  d=self.ready();self.assertTrue(d['ready_for_research_review']);self.assertFalse(d['research_complete']);self.assertFalse(d['production_authorized']);S.require_project_ready(self.root)
 def test_comparison_mutation_invalidates_readiness(self):
  self.ready();p=self.root/'evidence/youtube/comparison.json';p.write_text(p.read_text()+' ');self.assertEqual(S.project_status(self.root)['status'],'BLOCKED_INVALID_RESEARCH_EVIDENCE')
 def test_fabricated_comparison_quote_refused(self):
  self.ready();_,r=S.read_brief(self.root,'brief.md');p=self.root/'evidence/youtube/comparison.json';d=json.loads(p.read_text());d['videos'][0]['quote']='This quote does not exist';p.write_text(json.dumps(d));r['youtube_audit']['comparison']['sha256']=S.H(p.read_bytes())
  with self.assertRaisesRegex(ValueError,'quote absent'):S.evaluate(r,self.root)
 def test_private_or_symlink_subtitle_refused(self):
  self.select();outside=self.root/'outside.txt';outside.write_text('SYNTHETIC_TEST_ONLY not actual subtitle');link=self.root/'linked.txt';link.symlink_to(outside)
  with self.assertRaisesRegex(ValueError,'Linked'):S.import_transcript(self.root,'brief.md',self.video_id,'linked.txt','en',True)
  with self.assertRaisesRegex(ValueError,'Private'):S.raw_file(self.root,'PRIVATE.env')
 def test_unknown_attempt_records_unchanged(self):
  p=self.root/'attempt.json';p.write_text('{"state":"AMBIGUOUS","usage":"UNKNOWN"}');before=p.read_bytes();self.select();S.project_status(self.root);self.assertEqual(before,p.read_bytes())
 def test_text_lock_backend_stops_before_writing_audit_or_lock(self):
  import script_locks as L
  self.select();p=self.root/'script.md';p.write_text('SYNTHETIC text, not an actual episode');before=p.read_bytes()
  with self.assertRaisesRegex(ValueError,'WAITING_OWNER_TRANSCRIPTS'):L.text_lock(p,'0'*64,audit='absent.json')
  self.assertEqual(before,p.read_bytes());self.assertFalse(p.with_suffix('.text-lock.json').exists())
 def test_audio_backend_stops_before_plan_secrets_or_provider(self):
  from audioflow import workflow as W
  self.select()
  with patch.object(W,'make_plan')as plan,patch.object(W,'read_private_env')as secrets:
   with self.assertRaisesRegex(Exception,'WAITING_OWNER_TRANSCRIPTS'):W.run({'root':self.root},confirm='not-authority')
   plan.assert_not_called();secrets.assert_not_called()
 def test_existing_source_hashes_recorded_not_forged_approval(self):
  before=(self.root/'brief.md').read_bytes();self.select();backup=self.root/'.ledger/research-stage'/('brief-'+S.H(before)+'.md');self.assertEqual(backup.read_bytes(),before);self.assertFalse((self.root/'PROJECT_CONSENT.json').exists())
 def test_actual_canonical_cli_select_wait_resume(self):
  def call(*args):return subprocess.run([sys.executable,'-B',str(R/'run.py'),'research',*args],capture_output=True,text=True)
  r=call('select',str(self.root),'--brief','brief.md','--selection','selection.json');self.assertEqual(r.returncode,2,r.stderr+r.stdout);self.assertIn(self.video_id,json.loads(r.stdout)['owner_message_fa'])
  r=call('status',str(self.root));self.assertEqual(r.returncode,2);self.assertEqual(json.loads(r.stdout)['status'],'WAITING_OWNER_TRANSCRIPTS')
  sub=self.transcript();r=call('import-transcript',str(self.root),'--brief','brief.md','--video-id',self.video_id,'--file',sub,'--language','en','--owner-supplied');self.assertEqual(r.returncode,2);self.assertEqual(json.loads(r.stdout)['status'],'WAITING_CONTENT_COMPARISON')
 def test_zero_audit_formal_pack_no_longer_passes_editorial_test(self):
  from test_research_bridge import fixture,payload
  with patch.dict(os.environ,{'LEDGER_OWNER_STATE':'SYNTHETIC_UNREAD'}),patch.object(O,'session_state',return_value={'head_sha256':'0'*64,'cumulative_api_calls':0}):
   f=fixture(include_youtube=False);fs=payload(f)
   with self.assertRaisesRegex(ValueError,'WAITING_VIDEO_SELECTION'):B.inspect_payload(fs,require_native=True)
 def formal_payload(self):
  from test_research_bridge import fixture,payload
  self.ready();f=fixture();_,local=S.read_brief(self.root,'brief.md');f['record']['youtube_audit']=copy.deepcopy(local['youtube_audit']);fs=payload(f)
  for name in S.refs(f['record']['youtube_audit']):fs[name]=(self.root/name).read_bytes()
  def manifest(fs):
   raw='Run Key: '+f['key']+'\nTranscript coverage: 1/1\nTranscript gate: COMPLETE\nResearch bridge: '+B.SCHEMA+'\nSelection policy: '+B.SELECTION_POLICY+'\n| file | role (table #) | required_at | sha256 |\n|---|---|---|---|\n'
   for n,b in fs.items():
    if n!='HANDOFF_README.md':raw+='| '+n+' | test | pack | '+B.digest(b)+' |\n'
   return (raw+'| HANDOFF_README.md | test | pack | self |\n').encode()
  fs['HANDOFF_README.md']=manifest(fs);return fs
 def test_current_formal_pack_passes_with_owner_files_comparison_and_original_native(self):
  with patch.dict(os.environ,{'LEDGER_OWNER_STATE':'SYNTHETIC_UNREAD'}),patch.object(O,'session_state',return_value={'head_sha256':'0'*64,'cumulative_api_calls':0}):
   fs=self.formal_payload();d=B.inspect_payload(fs,require_native=True);self.assertTrue(d['youtube_research']['ready_for_research_review']);self.assertFalse(d['production_authorized']);self.assertEqual(d['native_transfer']['video_ids'],[self.video_id])
 def test_ready_files_still_cannot_replace_original_native_gate(self):
  with patch.dict(os.environ,{'LEDGER_OWNER_STATE':'SYNTHETIC_UNREAD'}),patch.object(O,'session_state',return_value={'head_sha256':'0'*64,'cumulative_api_calls':0}):
   fs=self.formal_payload();del fs['native/transcript_gate.json'];del fs['native/TRANSCRIPT_PROVENANCE.json']
   with self.assertRaisesRegex(ValueError,'Native transcript gate'):B.inspect_payload(fs,require_native=True)
 def test_status_does_not_read_secret_or_include_private_value(self):
  self.select();p=self.root/'PRIVATE.env';p.write_text('YOUTUBE_API_KEY=SYNTHETIC_DO_NOT_READ')
  d=S.project_status(self.root);self.assertNotIn('SYNTHETIC_DO_NOT_READ',json.dumps(d));self.assertEqual(d['network_calls'],0)
 def test_actual_cli_ready_state_resumes_without_reimport(self):
  self.ready();p=self.root/'brief.md';before=p.read_bytes();r=subprocess.run([sys.executable,'-B',str(R/'run.py'),'research','status',str(self.root)],capture_output=True,text=True);self.assertEqual(r.returncode,0,r.stderr+r.stdout);self.assertEqual(json.loads(r.stdout)['status'],'SUBTITLES_AND_COMPARISON_READY');self.assertEqual(p.read_bytes(),before)
 def test_ready_subtitles_do_not_waive_actual_independent_text_audit(self):
  import script_locks as L
  self.ready();p=self.root/'script.md';p.write_text('Synthetic text-lock test only')
  with self.assertRaises(ValueError):L.text_lock(p,'0'*64,audit='missing-independent-review.json')
  self.assertFalse(p.with_suffix('.text-lock.json').exists())
 def test_ready_subtitles_allow_next_audio_boundary_but_not_provider_execution(self):
  from audioflow import workflow as W
  self.ready()
  with patch.object(W,'channel_project',return_value=None),patch.object(W,'make_plan',side_effect=ValueError('SYNTHETIC_NEXT_BOUNDARY_NO_REQUEST'))as plan:
   with self.assertRaisesRegex(ValueError,'NEXT_BOUNDARY'):W.run({'root':self.root},confirm='not-authority')
   plan.assert_called_once()
 def test_same_transcript_cannot_silently_cover_two_videos(self):
  self.selection['videos'].append(self.v(self.second_id));self.select();file=self.transcript();S.import_transcript(self.root,'brief.md',self.video_id,file,'en',True)
  before=(self.root/'brief.md').read_bytes()
  with self.assertRaisesRegex(ValueError,'silently cover'):S.import_transcript(self.root,'brief.md',self.second_id,file,'en',True)
  self.assertEqual((self.root/'brief.md').read_bytes(),before)
 def test_actual_standalone_role_research_status_reports_same_owner_links(self):
  import zipfile
  from SYSTEM import manager as M
  self.select()
  with tempfile.TemporaryDirectory()as td:
   for agent,role in [('ai1','AI1_Research_Agent'),('ai2','AI2_Pipeline_Agent')]:
    zpath=Path(td)/(agent+'.zip');M.export_agent(agent,zpath,R);folder=Path(td)/agent;folder.mkdir()
    with zipfile.ZipFile(zpath)as z:z.extractall(folder)
    run=subprocess.run([sys.executable,'-B',str(folder/role/'research_stage.py'),'status',str(self.root)],capture_output=True,text=True)
    self.assertEqual(run.returncode,2,run.stderr+run.stdout);self.assertEqual(json.loads(run.stdout)['owner_request'][0]['video_id'],self.video_id)
 def test_missing_gate_stops_in_both_role_exports(self):
  from SYSTEM import manager as M
  out=M.render(R)
  for role in ('AI1_Research_Agent','AI2_Pipeline_Agent'):
   self.assertEqual(out[role+'/research_stage.py'],(R/'SYSTEM/scripts/python/research_stage.py').read_bytes());self.assertIn(b'owner-transcripts-required.v1',out[role+'/runtime_env.py'])
