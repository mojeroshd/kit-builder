"""Offline integration of Groq selection, plans and front owner audio."""
import base64, json, os, sys, unittest
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'SYSTEM/scripts/python'),str(ROOT/'tests')]
from phase1_audio_helpers import AudioFlow as Fixture, wav
from audioflow import core as C, workflow as W, providers as P, owner_audio as O
import front_audio as F

class Integration(Fixture):
 def setup_groq(self):
  self.cfg['alignment']={'provider':'groq_whisper','model':'whisper-large-v3','api_key_env':'GROQ_API_KEY','free_only':True}
  os.environ['GROQ_API_KEY']='FAKE_ONLY';os.environ['LEDGER_CHANNEL_DIR']=str(self.root/'channel')
 def test_selected_before_synthesis_plan_has_explicit_cap(self):
  self.setup_groq();self.cfg['alignment']['max_requests']=2
  plan=W.make_plan(self.project())
  self.assertEqual(plan['alignment_provider'],'groq_whisper')
  self.assertEqual([r['maximum_requests'] for r in plan['external_requests']],[1,2])
  self.assertFalse(plan['automatic_retry'])
 def test_new_synthesis_without_cap_stops(self):
  self.setup_groq()
  with self.assertRaisesRegex(C.Blocked,'explicit ASR request cap'):W.make_plan(self.project())
 def test_existing_master_uses_groq_and_cache(self):
  self.setup_groq();p=self.project();plan=W.make_plan(p,self.audio);calls=[]
  def send(url,headers,body):
   calls.append((url,body));return json.dumps({'words':self.words}).encode()
  out=W.run(p,self.audio,confirm=plan['consent_sha256'],send=send)
  W.run(p,self.audio,confirm=plan['consent_sha256'],send=send)
  self.assertEqual(out['status'],'REVIEW_PROPOSAL_ONLY');self.assertEqual(len(calls),1)
  self.assertIn('api.groq.com',calls[0][0]);self.assertNotIn(self.audio.read_bytes(),calls[0][1])
  observed=C.read_json(next((p['workspace']/'asr-cache').glob('*.json')))
  self.assertEqual(observed['asr_derivative']['master_sha256'],C.file_sha(self.audio))
 def test_synthesis_then_bounded_groq_alignment(self):
  self.setup_groq();self.cfg['alignment']['max_requests']=2;os.environ['GEMINI_API_KEY']='FAKE_TTS_ONLY'
  p=self.project();plan=W.make_plan(p);calls=[]
  def send(url,headers,body):
   calls.append(url)
   if 'generativelanguage' in url:return json.dumps({'steps':[{'type':'model_output','content':[{'type':'audio','data':base64.b64encode(wav()).decode()}]}]}).encode()
   return json.dumps({'words':self.words}).encode()
  out=W.run(p,confirm=plan['consent_sha256'],send=send)
  self.assertEqual(out['status'],'REVIEW_PROPOSAL_ONLY');self.assertEqual(len(calls),2)
  self.assertIn('generativelanguage',calls[0]);self.assertIn('api.groq.com',calls[1])
 def test_front_plan_and_run_produces_words_without_overwrite(self):
  self.setup_groq();cfg=self.cfg['alignment'];(self.root/'OWNER_AUDIO').mkdir();(self.root/'AUDIO_HANDOFF').mkdir()
  (self.root/'OWNER_AUDIO/narration_master.wav').write_bytes(self.audio.read_bytes())
  C.atomic_json(self.root/'PROJECT.json',{'front_policy':'timeledger.front.v31','language':'en','authorization_origin':{'project_id':'SYNTHETIC-TEST'}})
  C.atomic_json(self.root/'AUDIO_HANDOFF/NARRATION_EXPORT.json',{})
  C.atomic_json(self.root/'groq.json',cfg)
  calls=[]
  def send(url,headers,body):calls.append(1);return json.dumps({'words':self.words}).encode()
  with patch.object(O,'_state_ok',return_value={}),patch.object(P,'request',side_effect=send):
   plan=F.asr_plan(self.root,'OWNER_AUDIO','groq.json')
   import front_safety as S
   S.consent(self.root,'تأیید طرح '+plan['consent_sha256'],'TEST-ONLY:exact-plan',0)
   out=F.asr_run(self.root,'OWNER_AUDIO','groq.json',plan['consent_sha256'])
   self.assertEqual(out['word_count'],len(self.words));self.assertEqual(len(calls),1)
   words=C.read_json(self.root/'OWNER_AUDIO/words.json');self.assertEqual(words['audio_sha256'],C.file_sha(self.audio))
   with self.assertRaisesRegex(ValueError,'must not be overwritten'):F.asr_run(self.root,'OWNER_AUDIO','groq.json',plan['consent_sha256'])
   self.assertEqual(len(calls),1)
if __name__=='__main__':unittest.main()
