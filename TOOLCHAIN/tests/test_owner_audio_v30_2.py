"""V30.2 owner-audio maintenance: synthetic/offline only, no episode/render/provider."""
from pathlib import Path
import copy,io,json,os,sys,tempfile,unittest,wave,zipfile
from unittest.mock import patch
R=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(R),str(R/'tests'),str(R/'SYSTEM/scripts/python'),str(R/'SYSTEM/scripts/python/production')]
import workflow_state as S,checkpoint as K,kit,reviewed_estimate as RE
from audioflow import spoken as SP,tolerant as T,owner_audio as O
from audioflow.core import Blocked
class OwnerAudio(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.base=Path(self.tmp.name);self.p=self.base/'project';self.p.mkdir();self.host=self.p/'host';(self.host/'src/data').mkdir(parents=True)
  self.env=patch.dict(os.environ,{'LEDGER_CHANNEL_DIR':str(self.base/'channel'),'LEDGER_CHECKPOINT_DIR':str(self.base/'checkpoints')});self.env.start();self.addCleanup(self.env.stop)
  self.write('host/src/data/meta.json',{'fps':30,'run_key':'SYNTHETIC-V30-2'})
 def write(self,n,d):S.write_json(self.p/n,d)
 def words(self,text):return [{'word':w,'start':i*.2,'end':i*.2+.18} for i,w in enumerate(text.split())]
 def rep(self,script,heard=None,**kw):return T.align([{'shot_id':'B1_C1','narration':script}],self.words(heard or script),max(10,len((heard or script).split())*.2+1),30,**kw)
 def fixture(self):
  text=' '.join('token'+chr(97+i) for i in range(24))
  # Mock only lock verification/chunk extraction for isolated intake tests; production parser is used by export.
  script=self.p/'script.md'
  from owner_fixture_v30_2 import locked_script
  locked_script(script,text)
  self.write('host/src/data/spans.json',{'spans':[{'shot_id':'B1_C1','narration':text,'composition_key':'Scene'}]})
  self.assertEqual(O.export(self.p,'host',script)['status'],'PASS')
  pkg=self.p/'OWNER_AUDIO';pkg.mkdir()
  with wave.open(str(pkg/'narration_master.wav'),'wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(8000);w.writeframes(b'\0\0'*80000)
  self.write('OWNER_AUDIO/words.json',{'words':self.words(text)})
  return text,pkg
 def accepted(self):
  self.fixture();self.assertEqual(O.intake(self.p,'host')['status'],'PASS');r=O.align(self.p);self.assertNotEqual(r['status'],'FAIL');return r
 def test_real_parser_export_preserves_lock_and_tags(self):
  script=self.p/'script.md';script.write_text('## BEAT 1 - synthetic\n### CHUNK 1\n#### TRANSCRIPT\n<calm> We paid $5 million in 1999.\n')
  lock=script.with_suffix('.text-lock.json');lock.write_text('synthetic lock bytes preserved')
  before=lock.read_bytes()
  with patch.object(O,'_verify_text_lock',return_value={'text_lock_sha256':S.sha_file(lock)}):
   result=O.export(self.p,'host',script)
  self.assertEqual(result['status'],'PASS');text=(self.p/'AUDIO_HANDOFF/NARRATION_SCRIPT.txt').read_text();self.assertIn('<calm>',text);self.assertIn('five million dollars',text);self.assertEqual(lock.read_bytes(),before)
 def test_wav_only_intake_is_not_content_acceptance(self):
  self.fixture();(self.p/'OWNER_AUDIO/words.json').unlink();self.assertEqual(O.intake(self.p,'host')['status'],'PASS')
  with self.assertRaisesRegex(Blocked,'words.json required'):O.align(self.p)
 def test_checkpoint_retains_receipts_excludes_media(self):
  self.fixture();self.write('host/out/render-receipts/synthetic.json',{'receipt':'synthetic'});(self.host/'out/fake.mp4').write_bytes(b'not media')
  r=K.create(self.p,'text-lock')
  with zipfile.ZipFile(r['zip']) as z:
   self.assertIn('PROJECT/host/out/render-receipts/synthetic.json',z.namelist());self.assertFalse(any(n.endswith(('.wav','.mp4')) for n in z.namelist()))
 def test_exact_delta_rejects_unrelated_mutation(self):
  from owner_audio_parent_v30_2 import DELTAS,reverse_v30_2
  for rel in DELTAS:
   with self.subTest(rel=rel),self.assertRaisesRegex(AssertionError,'outside exact authorized (?:V30.2|round2)'):reverse_v30_2(rel,(R/rel).read_text()+'\nUNAPPROVED=1\n')
 def test_corrupt_state_reported_as_mismatch(self):
  (self.p/'STATE.json').write_text('corrupt')
  r=S.summary(self.p);self.assertFalse(r['consistent']);self.assertIn('STATE_MISMATCH',r['next_safe_action'])
 def test_source_media_kept_but_master_and_renders_excluded(self):
  (self.p/'assets').mkdir();(self.p/'assets/source.mp4').write_bytes(b'SYNTHETIC-source-asset-not-real-media');(self.p/'narration_master.wav').write_bytes(b'SYNTHETIC master');(self.p/'out').mkdir();(self.p/'out/render.mp4').write_bytes(b'SYNTHETIC render')
  r=K.create(self.p,'manual')
  with zipfile.ZipFile(r['zip']) as z:
   self.assertIn('PROJECT/assets/source.mp4',z.namelist());self.assertNotIn('PROJECT/narration_master.wav',z.namelist());self.assertNotIn('PROJECT/out/render.mp4',z.namelist())
 def test_formatting_only_pass(self):
  r=self.rep("We paid $5 million in 1999, at 10%—yes.","we paid five million dollars in nineteen ninety nine at ten percent yes")
  self.assertNotEqual(r['status'],'FAIL',r);self.assertEqual(r['coverage_percent'],100)
 def test_one_midshot_misheard_pass_warning(self):
  text=' '.join('word'+chr(97+i) for i in range(24));heard=text.split();heard[12]='wrong'
  r=self.rep(text,' '.join(heard));self.assertEqual(r['status'],'PASS_WITH_WARNINGS');self.assertIn('MISHEARD',[w.get('code') for w in r['warnings']])
 def test_missing_sentence_fails_with_location(self):
  r=self.rep('first '+ ' '.join('word'+chr(97+i) for i in range(20))+' last','first last')
  self.assertEqual(r['status'],'FAIL');e=next(e for e in r['errors'] if e['code']=='MISSING_SCRIPT_RUN');self.assertEqual(e['shot_id'],'B1_C1');self.assertIn('approx_time_seconds',e)
 def test_wrong_audio_fails(self):self.assertEqual(self.rep('Here is the proper complete sentence.','totally unrelated audio file')['status'],'FAIL')
 def test_shot_anchor_is_checkpoint_not_loop(self):
  text=' '.join('word'+chr(97+i) for i in range(24));heard=text.split();heard[0]='wrong'
  r=self.rep(text,' '.join(heard));self.assertNotEqual(r['status'],'FAIL');self.assertTrue(r['anchor_warnings']);self.assertTrue(any('SHOT_START_ANCHOR_UNMATCHED' in str(c) for c in r['checkpoints']))
 def test_boundary_crossing_pass_info(self):
  shots=[{'shot_id':'A','narration':'first word'},{'shot_id':'B','narration':'next word'}];words=self.words('first word next word');words[1]['end']=.45
  r=T.align(shots,words,2,30);self.assertNotEqual(r['status'],'FAIL',r);self.assertTrue(any(n['code']=='WORD_CROSSES_SHOT_BOUNDARY' for n in r['notes']));self.assertEqual(r['shots'][1]['start_seconds'],.4)
 def test_end_10ms_past_audio_clamped_warning(self):
  d=[];e=[];w=T.validate_words([{'word':'last','start':.8,'end':1.01}],1,30,1,d,e);self.assertFalse(e);self.assertEqual(w[0]['end'],1);self.assertEqual(d[0]['severity'],'warning')
 def test_entirely_outside_audio_fails(self):
  for a,b in [(1.01,1.02),(-.02,-.01)]:
   d=[];e=[];T.validate_words([{'word':'outside','start':a,'end':b}],1,30,1,d,e);self.assertTrue(e)
 def test_k26_excludes_only_words_starting_after_audio_and_records_them(self):
  words=[{'word':'hello','start':.1,'end':.5},{'word':'phantom','start':1.01,'end':1.2}]
  from audioflow import v3_words as V3
  r=V3.align([{'shot_id':'A','narration':'hello'}],words,1,30)
  self.assertNotEqual(r['status'],'FAIL',r)
  self.assertEqual(r['excluded_after_audio'],[{'index':1,'word':'phantom','start':1.01,'end':1.2,'audio_duration_seconds':1}])
  self.assertEqual(words[-1]['word'],'phantom')
 def test_k26_never_excludes_inside_or_at_end(self):
  for start in (.99,1.0):
   words=[{'word':'hello','start':.1,'end':.5},{'word':'bad','start':start,'end':1.2}]
   from audioflow import v3_words as V3
   r=V3.align([{'shot_id':'A','narration':'hello'}],words,1,30)
   self.assertEqual(r['status'],'FAIL');self.assertEqual(r['excluded_after_audio'],[])
   self.assertTrue(any(e['code']=='WORD_OUTSIDE_AUDIO' for e in r['errors']))
 def test_k26_chunk_boundary_is_not_master_end(self):
  words=[{'word':'inside','start':5.1,'end':5.2},{'word':'after','start':8.1,'end':8.2}]
  from audioflow import v3_words as V3
  eligible,excluded=V3.exclude_after_end(words,8)
  self.assertEqual(eligible,words[:1]);self.assertEqual(excluded[0]['word'],'after')
  decisions=[];errors=[];T.validate_words(eligible,5,30,1,decisions,errors)
  self.assertTrue(any(e['code']=='WORD_OUTSIDE_AUDIO' for e in errors))
 def test_unknown_numbers_one_combined_report(self):
  script=self.p/'script.md';script.write_text('synthetic')
  with patch.object(O,'_verify_text_lock',return_value={}),patch.object(O,'_chunks',return_value=(None,[('A','Meet at 12:30 with ratio 3:2.'),('B','Read 007 and $4.5.')])):
   r=O.export(self.p,'host',script)
  self.assertEqual(r['status'],'BLOCKED');doc=json.loads((self.p/'AUDIO_HANDOFF/NUMBER_READINGS_REPORT.json').read_text());self.assertGreaterEqual(doc['count'],4);self.assertEqual({u['line'] for u in doc['unknown']},{1,2});self.assertTrue(all('suggested_reading' in u for u in doc['unknown']))
 def test_channel_alias_project_override(self):
  S.channel_file('AUDIO_ALIASES.json').write_text(json.dumps({'aliases':{'007':'double oh seven'}}));self.assertEqual(SP.convert('007',S.aliases(self.p))['spoken'],'double oh seven')
  self.write('AUDIO_ALIASES.json',{'aliases':{'007':'zero zero seven'}});self.assertEqual(SP.convert('007',S.aliases(self.p))['spoken'],'zero zero seven')
 def timing(self,sha):return {'fps':30,'duration_seconds':10,'total_frames':300,'audio_sha256':sha,'timing_source':'groq_whisper_word_timestamps','asr_model':'whisper-large-v3','listening_review_required':True,'rounding_rule':'nearest','generated_at':'synthetic','shots':[{'shot_id':'B1_C1','start_seconds':0,'end_seconds':10,'start_frame':0,'end_frame':300}]}
 def test_owner_wav_hash_mismatch_fails(self):
  self.fixture();self.write('OWNER_AUDIO/timing.json',self.timing('0'*64));self.assertEqual(O.intake(self.p,'host')['status'],'FAIL');self.assertEqual(S.read(self.p)['state'],'WAITING_OWNER_AUDIO')
 def test_estimated_requires_explicit_flag(self):
  _,pkg=self.fixture();t=self.timing(S.sha_file(pkg/'narration_master.wav'));t['timing_source']='estimated_word_ratio';self.write('OWNER_AUDIO/timing.json',t)
  self.assertEqual(O.intake(self.p,'host')['status'],'FAIL');self.assertEqual(O.intake(self.p,'host',allow_estimated=True)['status'],'PASS')
 def test_owner_receipt_invalid_after_timing_change(self):
  self.accepted();O.confirm(self.p,'SYNTHETIC: all listened and pass',all_pass=True);self.assertEqual(RE.validate(self.host)['status'],'OWNER_LISTENING_CONFIRMED_NOT_MEASURED')
  p=self.host/'src/data/timing.json';p.write_bytes(p.read_bytes()+b'\n')
  with self.assertRaisesRegex(ValueError,'timing file changed'):RE.validate(self.host)
 def test_owner_receipt_invalid_after_audio_change(self):
  self.accepted();O.confirm(self.p,'SYNTHETIC: pass',all_pass=True);p=self.host/'public/audio/narration.wav';p.write_bytes(p.read_bytes()+b'\0\0')
  with self.assertRaisesRegex(ValueError,'master audio changed'):RE.validate(self.host)
 def test_cannot_remove_render_policy(self):
  self.accepted();(self.host/'render-policy.json').unlink()
  with self.assertRaisesRegex(ValueError,'requires render-policy'):RE.validate(self.host)
 def test_restore_continues_from_next_action(self):
  self.fixture();r=K.create(self.p,'text-lock');restored=self.base/'reset-project';result=K.restore(r['zip'],restored)
  self.assertTrue(result['consistent']);self.assertEqual(result['state'],'WAITING_OWNER_AUDIO');self.assertTrue(result['next_safe_action'].startswith('WAIT.'));self.assertEqual(S.summary(restored)['next_safe_action'],S.summary(self.p)['next_safe_action'])
 def test_checkpoint_tampered_file_refused_before_write(self):
  self.fixture();r=K.create(self.p,'text-lock');bad=self.base/'bad.zip'
  with zipfile.ZipFile(r['zip']) as z,zipfile.ZipFile(bad,'w') as out:
   for n in z.namelist():out.writestr(n,z.read(n)+(b'tampered' if n=='PROJECT/STATE.json' else b''))
  into=self.base/'refused'
  with self.assertRaisesRegex(ValueError,'hash mismatch'):K.restore(bad,into)
  self.assertFalse(into.exists())
 def test_state_artifact_mismatch_in_compact(self):
  self.write('evidence.json',{'a':1});S.transition(self.p,'TEXT_LOCKED','synthetic',['evidence.json']);self.write('evidence.json',{'a':2})
  # Native compact report, not only the state helper.
  info=kit.inspect_project(self.p,'auto');r=kit.compact_report(info);self.assertFalse(r['production_state']['consistent']);self.assertIn('STATE_MISMATCH',r['next_safe_action'])
 def test_report_path_never_quality(self):
  from SYSTEM import manager
  with patch.object(manager.subprocess,'call',return_value=0) as call:
   manager.run_tests(R)
  dest=Path(call.call_args.args[0][-1]);self.assertIn('.build/test-results/',dest.as_posix());self.assertNotIn('QUALITY',dest.parts)
if __name__=='__main__':unittest.main(verbosity=2)
