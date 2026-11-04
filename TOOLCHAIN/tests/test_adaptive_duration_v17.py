"""Synthetic editorial and clock contracts; not live narration/semantic acceptance.
Only research prerequisite is explicitly mocked for isolated B-lock unit tests.
Actual parser, hashes, lock consumer, filesystem and CLI are otherwise used.
"""
from pathlib import Path
from unittest.mock import patch
import contextlib,copy,io,json,subprocess,sys,tempfile,unittest,wave
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R),str(R/'SYSTEM/scripts/python'),str(R/'SYSTEM/scripts/python/production')]
import adaptive_duration as D,script_locks as L
class AdaptiveDuration(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name);self.script=self.root/'01_SCRIPT.md';self.author(1300)
 def author(self,words):
  parts=['# 01_SCRIPT','Pipeline Version: Pipeline v4.2','Run Key: SYNTHETIC-NOT-A-REAL-EPISODE','Revision: 1','Status: DRAFT',''];remaining=words;beat=0
  while remaining:
   beat+=1;parts+=['## BEAT '+str(beat)+' - Synthetic mechanism'];chunk=0
   for _ in range(4):
    if not remaining:break
    n=min(100,remaining);chunk+=1;parts+=['### CHUNK '+str(chunk),'#### TRANSCRIPT',' '.join(['payment']*(n-1)+['changes.'])];remaining-=n
  self.script.write_text('\n'.join(parts)+'\n');P=D.parser();s=P.read_script(self.script);assert not s.errors,s.errors
  rows=[{'beat_id':b['id'],'spoken_words':sum(P.count_words(c['text'])for c in b['chunks']),'question':'Synthetic causal question','new_understanding':'Synthetic change of payment control','loss_if_removed':'The test causal link would be missing','nonoverlap_hold_seconds':0,'hold_purpose':''}for b in s.beats]
  mid=words/138*60;self.plan={'schema':D.SCHEMA,'policy':D.POLICY,'script_content_sha256':L.content_sha(self.script),'spoken_sha256':P.spoken_fingerprint(s),'audience_promise':'Synthetic payment mechanism, not a real story','causal_answer':'A synthetic control right changed','evidence_boundary':'Fixture only; no historical conclusion','runtime_reason':'Each included mechanism is necessary in this synthetic test','scope_split_decision':'One synthetic promise; splitting would separate cause and effect','limitations':'SYNTHETIC prose, no actual editorial quality claimed','position':'shorter'if mid<540 else 'longer'if mid>600 else 'reference','pacing':{'wpm_min':138,'wpm_max':138,'basis':'SYNTHETIC assumption, not measured voice','time_stretch':False,'padding':False},'sections':rows,'ending_seconds':0,'ending_purpose':'','editorial_checks':{'compression_loss':'No actual comprehension claim in synthetic fixture','redundancy_removed':'Repeated test words are not a production script','visual_vs_spoken':'Synthetic placeholder, not visual review'}};self.save()
 def save(self):D.plan_path(self.script).write_text(json.dumps(self.plan))
 def lock(self):
  v=D.validate(self.script);d={'scope':'checkpoint-B-text-audit','result':'PASS','producer_id':'SYNTHETIC-PRODUCER','reviewer_id':'SYNTHETIC-REVIEWER','limitations':'Unit fixture, no actual independent review','publication_authorized':False,'spoken_sha256':self.plan['spoken_sha256'],'script_content_sha256':L.content_sha(self.script),'duration_plan_sha256':v['plan_sha256']};p=self.root/'audit.json';p.write_text(json.dumps(d))
  with patch('research_stage.require_for_script',return_value={'scope':'SYNTHETIC ISOLATED UNIT ONLY'}):return L.text_lock(self.script,self.plan['spoken_sha256'],audit='audit.json')
 def review(self,seconds,sha='a'*64):
  d={'schema':'ledger.adaptive-duration-review.v1','result':'ACCEPT','plan_sha256':D.validate(self.script)['plan_sha256'],'audio_sha256':sha,'actual_narration_seconds':seconds,'producer_id':'SYNTHETIC-PRODUCER','reviewer_id':'SYNTHETIC-REVIEWER','reason':'Synthetic actual clock is editorially acceptable','comprehension':'Synthetic only, not real listening','no_padding_or_rushing':'No actual audio assessed in this unit','limitations':'Declared synthetic evidence, not authenticated people','production_authorized':False};p=self.script.with_suffix('.duration-review.json');p.write_text(json.dumps(d));return p
 def host(self):
  self.lock();(self.root/'src/data').mkdir(parents=True);(self.root/'public/audio').mkdir(parents=True);p=self.root/'public/audio/master.wav';p.write_bytes(b'SYNTHETIC bytes; caller supplies decoded clock in unit tests')
  seconds=1300/138*60;timing={'fps':30,'audio':{'duration_seconds':seconds,'file':'audio/master.wav','sha256':D.H(p),'duration_plan_sha256':D.validate(self.script)['plan_sha256']}};(self.root/'src/data/timing.json').write_text(json.dumps(timing));return seconds,p
 def test_reference_is_not_hard_floor_or_ceiling(self):
  for words,position in [(1100,'shorter'),(1300,'reference'),(1700,'longer')]:self.author(words);self.assertEqual(D.validate(self.script)['position'],position)
 def test_no_fixed_word_or_beat_quota_in_adaptive_text_check(self):
  import check as C
  self.author(100);report=C.Report();C.check_text(str(self.script),report)
  self.assertFalse(any('Total spoken words' in x or 'beats outside the controlled range' in x for x in report.errors))
 def test_reference_does_not_grant_production(self):self.assertFalse(D.validate(self.script)['production_authorized'])
 def test_missing_plan_stops(self):
  D.plan_path(self.script).unlink()
  with self.assertRaisesRegex(ValueError,'missing'):D.validate(self.script)
 def test_changed_script_invalidates_plan(self):
  self.script.write_text(self.script.read_text()+'\n')
  with self.assertRaisesRegex(ValueError,'stale'):D.validate(self.script)
 def test_actual_parser_word_counts_required(self):
  self.plan['sections'][0]['spoken_words']+=1;self.save()
  with self.assertRaisesRegex(ValueError,'actual script'):D.validate(self.script)
 def test_every_beat_in_order_exactly_once(self):
  self.plan['sections'].reverse();self.save()
  with self.assertRaisesRegex(ValueError,'order'):D.validate(self.script)
 def test_omitted_beat_rejected(self):
  self.plan['sections'].pop();self.save()
  with self.assertRaisesRegex(ValueError,'every actual beat'):D.validate(self.script)
 def test_empty_loss_if_removed_rejected(self):
  self.plan['sections'][0]['loss_if_removed']='';self.save()
  with self.assertRaisesRegex(ValueError,'loss_if_removed'):D.validate(self.script)
 def test_runtime_reason_required_even_inside_reference(self):
  self.plan['runtime_reason']='';self.save()
  with self.assertRaisesRegex(ValueError,'runtime_reason'):D.validate(self.script)
 def test_artificial_speed_or_padding_rejected(self):
  for key in ('time_stretch','padding'):
   p=copy.deepcopy(self.plan);self.plan['pacing'][key]=True;self.save()
   with self.assertRaisesRegex(ValueError,'speed manipulation'):D.validate(self.script)
   self.plan=p
 def test_nan_or_negative_budget_rejected(self):
  for value in (float('nan'),-1,True):
   self.plan['ending_seconds']=value;self.save()
   with self.assertRaisesRegex(ValueError,'ending'):D.validate(self.script)
 def test_holds_need_purpose_and_count_once(self):
  self.plan['sections'][0]['nonoverlap_hold_seconds']=10;self.save()
  with self.assertRaisesRegex(ValueError,'purpose'):D.validate(self.script)
  self.plan['sections'][0]['hold_purpose']='Read the causal diagram before advancing';self.save();self.assertAlmostEqual(D.validate(self.script)['narration_window_seconds'][0],1300/138*60+10)
 def test_ending_included_in_total_not_narration(self):
  self.plan['ending_seconds']=10;self.plan['ending_purpose']='Brief credits, implemented in final timeline';self.save();d=D.validate(self.script);self.assertAlmostEqual(d['final_window_seconds'][0]-d['narration_window_seconds'][0],10)
 def test_position_matches_budget(self):
  self.plan['position']='longer';self.save()
  with self.assertRaisesRegex(ValueError,'position'):D.validate(self.script)
 def test_unusual_pace_requires_reason_not_automatic_rejection(self):
  self.plan['pacing']['wpm_min']=100;self.plan['pacing']['wpm_max']=100;self.plan['position']='longer';self.save()
  with self.assertRaisesRegex(ValueError,'rationale'):D.validate(self.script)
  self.plan['pacing']['deviation_reason']='Complex diagram needs deliberately slow natural narration';self.save();self.assertEqual(D.validate(self.script)['position'],'longer')
 def test_template_is_incomplete_readonly_not_evidence(self):
  before=self.script.read_bytes();out=io.StringIO()
  with contextlib.redirect_stdout(out):code=D.main(['template',str(self.script)])
  d=json.loads(out.getvalue());self.assertEqual(code,2);self.assertEqual(d['template']['audience_promise'],'');self.assertEqual(self.script.read_bytes(),before)
 def test_real_new_lock_binds_plan_in_existing_B_audit(self):
  d=self.lock();self.assertEqual(d['duration_plan_sha256'],D.validate(self.script)['plan_sha256']);self.assertEqual(D.bound(self.script)['status'],'ADAPTIVE_PLAN_STRUCTURALLY_READY')
 def test_B_cannot_ignore_duration_plan(self):
  self.lock();p=self.root/'audit.json';d=json.loads(p.read_text());del d['duration_plan_sha256'];p.write_text(json.dumps(d))
  with patch('research_stage.require_for_script',return_value={}):
   with self.assertRaisesRegex(ValueError,'B must review'):L.text_lock(self.script,self.plan['spoken_sha256'],audit='audit.json')
 def test_changed_plan_invalidates_lock_without_rewriting_it(self):
  self.lock();p=self.script.with_suffix('.text-lock.json');before=p.read_bytes();self.plan['runtime_reason']='Changed planning requires actual renewed independent B review';self.save()
  with self.assertRaisesRegex(ValueError,'changed'):D.bound(self.script)
  self.assertEqual(p.read_bytes(),before)
 def test_in_budget_clock_needs_no_extra_duration_receipt(self):
  self.lock();d=D.measured(self.script,1300/138*60,'a'*64);self.assertTrue(d['within_pre_audio_budget']);self.assertFalse(d['new_synthesis_authorized'])
 def test_out_of_budget_blocks_without_resynthesis(self):
  self.lock()
  with self.assertRaisesRegex(ValueError,'missing'):D.measured(self.script,700,'a'*64)
  self.assertFalse(self.script.with_suffix('.duration-review.json').exists())
 def test_out_of_budget_actual_reassessment_can_accept_not_grant(self):
  self.lock();self.review(700);d=D.measured(self.script,700,'a'*64);self.assertFalse(d['within_pre_audio_budget']);self.assertFalse(d['production_authorized']);self.assertFalse(d['new_synthesis_authorized'])
 def test_deviation_review_bound_to_actual_audio_and_clock(self):
  self.lock();self.review(700)
  with self.assertRaisesRegex(ValueError,'stale'):D.measured(self.script,701,'a'*64)
  with self.assertRaisesRegex(ValueError,'stale'):D.measured(self.script,700,'b'*64)
 def test_cannot_self_review_deviation(self):
  self.lock();p=self.review(700);d=json.loads(p.read_text());d['reviewer_id']=d['producer_id'];p.write_text(json.dumps(d))
  with self.assertRaisesRegex(ValueError,'independent'):D.measured(self.script,700,'a'*64)
 def test_new_host_marker_and_legacy_host_not_auto_migrated(self):
  import runtime_env
  new=self.root/'new';d=runtime_env.new_host(new);self.assertEqual(d['duration_policy'],D.POLICY);self.assertTrue(D.enabled(new));old=self.root/'old';old.mkdir();(old/'runtime-selection.json').write_text('{}');before=(old/'runtime-selection.json').read_bytes();self.assertFalse(D.enabled(old));self.assertEqual(before,(old/'runtime-selection.json').read_bytes())
 def test_new_host_cannot_fall_back_to_old_runtime_window(self):
  import check as C
  (self.root/'runtime-selection.json').write_text(json.dumps({'duration_policy':D.POLICY}));D.plan_path(self.script).unlink();r=C.Report();C.check_runtime_window(950,{},r,root=self.root);self.assertTrue(r.errors)
 def test_actual_runtime_routes_adaptive_instead_of_15min_floor(self):
  import check as C
  seconds,_=self.host();r=C.Report();C.check_runtime_window(seconds,{},r,root=self.root);self.assertEqual(r.errors,[])
 def test_final_total_uses_actual_clock_and_ending(self):
  seconds,_=self.host();self.assertAlmostEqual(D.final_clock(self.root,seconds)['actual_final_seconds'],seconds)
  with self.assertRaisesRegex(ValueError,'encoded final'):D.final_clock(self.root,seconds+5)
 def test_changed_master_or_timing_rejected(self):
  seconds,p=self.host();p.write_bytes(b'changed actual bytes')
  with self.assertRaisesRegex(ValueError,'identity'):D.measured_host(self.root,seconds)
 def test_audio_import_planning_blocks_before_runtime_or_secret_access(self):
  from audioflow import workflow as W
  D.plan_path(self.script).unlink();adopted={'authoritative':{'script':{'file':'01_SCRIPT.md'}}}
  with patch.object(W,'channel_project',return_value=adopted),patch('audioflow.remotion.target_host')as runtime:
   with self.assertRaisesRegex(Exception,'missing'):W.make_plan({'root':self.root,'workspace':self.root/'audio-work'},audio='existing.wav')
   runtime.assert_not_called()
 def test_actual_canonical_cli_no_writes(self):
  before=self.script.read_bytes();r=subprocess.run([sys.executable,'-B',str(R/'run.py'),'duration','plan',str(self.script)],capture_output=True,text=True);self.assertEqual(r.returncode,0,r.stdout+r.stderr);self.assertEqual(json.loads(r.stdout)['position'],'reference');self.assertEqual(before,self.script.read_bytes())
 def test_both_exported_roles_have_same_code_and_policy(self):
  from SYSTEM import manager as M
  out=M.render(R)
  for name in ('adaptive_duration.py','ADAPTIVE_DURATION.md','parse.py'):
   self.assertEqual(out['AI1_Research_Agent/'+name],out['AI2_Pipeline_Agent/'+name])
  import zipfile
  for agent,role in [('ai1','AI1_Research_Agent'),('ai2','AI2_Pipeline_Agent')]:
   zpath=self.root/(agent+'.zip');M.export_agent(agent,zpath,R);folder=self.root/agent;folder.mkdir()
   with zipfile.ZipFile(zpath)as z:z.extractall(folder)
   r=subprocess.run([sys.executable,'-B',str(folder/role/'adaptive_duration.py'),'template',str(self.script)],capture_output=True,text=True)
   self.assertEqual(r.returncode,2,r.stdout+r.stderr);self.assertEqual(json.loads(r.stdout)['status'],'DRAFT_TEMPLATE_NOT_EVIDENCE',r.stdout)
   r=subprocess.run([sys.executable,'-B',str(folder/role/'adaptive_duration.py'),'plan',str(self.script)],capture_output=True,text=True)
   self.assertEqual(r.returncode,0,r.stdout+r.stderr);self.assertEqual(json.loads(r.stdout)['status'],'ADAPTIVE_PLAN_STRUCTURALLY_READY')
 def test_missing_duration_reported_at_common_startup(self):
  import kit
  D.plan_path(self.script).unlink();d=kit.inspect_project(self.root);self.assertIn('ADAPTIVE_DURATION_PLAN',{x.get('code')for x in d['known_future_blockers']})
 def test_original_unknown_attempts_and_audio_untouched(self):
  p=self.root/'attempt.json';p.write_text('{"usage":"UNKNOWN","state":"AMBIGUOUS"}');before=p.read_bytes();D.project_status(self.root);self.assertEqual(before,p.read_bytes());self.assertFalse((self.root/'PROJECT_CONSENT.json').exists())
 def test_symlink_plan_refused(self):
  p=D.plan_path(self.script);other=self.root/'other.json';p.rename(other);p.symlink_to(other)
  with self.assertRaisesRegex(ValueError,'linked'):D.validate(self.script)

 def test_preaudio_snapshot_is_exclusive_and_not_silently_replaced(self):
  self.lock();v=D.validate(self.script);work=self.root/'work';D.freeze_plan(self.script,work,v['plan_sha256']);p=work/'pre-audio-duration-plan.json';before=p.read_bytes();D.freeze_plan(self.script,work,v['plan_sha256']);self.assertEqual(before,p.read_bytes())
  self.plan['runtime_reason']='Changed budget after acquisition must not replace old evidence';self.save();self.lock()
  with self.assertRaisesRegex(ValueError,'original pre-audio'):D.freeze_plan(self.script,work,D.validate(self.script)['plan_sha256'])
  self.assertEqual(before,p.read_bytes())
 def test_measured_timing_cannot_adopt_a_posthoc_new_plan(self):
  seconds,_=self.host();self.plan['runtime_reason']='A new independently reviewed plan still cannot rewrite old acquisition';self.save();self.lock()
  with self.assertRaisesRegex(ValueError,'pre-acquisition'):D.measured_host(self.root,seconds)
 def test_actual_wav_cli_measures_real_synthetic_clock_readonly(self):
  self.author(100);self.plan['pacing'].update(wpm_min=150,wpm_max=150);self.save();self.lock();audio=self.root/'synthetic.wav'
  with wave.open(str(audio),'wb')as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(100);w.writeframes(b'\x00\x00'*4000)
  before=audio.read_bytes();r=subprocess.run([sys.executable,'-B',str(R/'run.py'),'duration','assess-wav',str(self.script),'--audio',str(audio)],capture_output=True,text=True);self.assertEqual(r.returncode,0,r.stdout+r.stderr);d=json.loads(r.stdout);self.assertEqual(d['actual_narration_seconds'],40);self.assertFalse(d['new_synthesis_authorized']);self.assertEqual(before,audio.read_bytes())
 def test_actual_audio_import_acquires_once_then_stops_on_duration_before_ASR(self):
  from audioflow import workflow as W
  self.lock();work=self.root/'audio-work';work.mkdir();audio=self.root/'synthetic.wav'
  with wave.open(str(audio),'wb')as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(100);w.writeframes(b'\x00\x00'*100)
  lockfile=work/'run.lock';lockfile.touch();project={'root':self.root,'workspace':work,'source_sha256':'b'*64,'config':{}}
  adopted={'authoritative':{'script':{'file':'01_SCRIPT.md'}}};plan={'consent_sha256':'SYNTHETIC-CONSENT-NOT-REAL','input_audio_sha256':D.H(audio),'duration_plan_sha256':D.validate(self.script)['plan_sha256'],'external_requests':[]}
  with patch('research_stage.require_project_ready',return_value={}),patch.object(W,'channel_project',return_value=adopted),patch.object(W,'make_plan',return_value=plan),patch('scoped_requests.context',return_value={}),patch.object(W,'read_private_env',return_value={}),patch.object(W,'assert_unlocked',return_value=lockfile),patch.object(W,'alignment_inputs')as asr,patch.object(W.providers,'request')as provider:
   with self.assertRaisesRegex(Exception,'NO automatic new synthesis'):W.run(project,audio=audio,confirm=plan['consent_sha256'])
   asr.assert_not_called();provider.assert_not_called()
  master=json.loads((work/'audio-lock.json').read_text());self.assertEqual(master['audio_sha256'],D.H(audio));self.assertEqual(master['duration_plan_sha256'],plan['duration_plan_sha256']);self.assertTrue((work/'pre-audio-duration-plan.json').is_file())
