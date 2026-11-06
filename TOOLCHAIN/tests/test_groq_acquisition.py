"""Offline Groq acquisition, consent, chunking, and journal tests."""
import json, os, random, sys, tempfile, unittest, wave
from functools import partial
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'SYSTEM/scripts/python'))
from audioflow import asr_audio as A, groq_acquisition as G, providers as P, workflow as W
from audioflow.core import Blocked, file_sha

class Acquisition(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name)
  self.master=self.root/'master.wav';rng=random.Random(7)
  with wave.open(str(self.master),'wb') as w:
   w.setnchannels(1);w.setsampwidth(2);w.setframerate(16000)
   w.writeframes(b''.join((0 if i%16000<6000 else rng.randint(-20000,20000)).to_bytes(2,'little',signed=True) for i in range(8*16000)))
  self.cfg={'provider':'groq_whisper','model':'whisper-large-v3','api_key_env':'GROQ_API_KEY','free_only':True}
  self.env=patch.dict(os.environ,{'GROQ_API_KEY':'FAKE_ONLY','PATH':os.environ['PATH']},clear=True);self.env.start();self.addCleanup(self.env.stop)
  self.work=self.root/'work';self.prepare=partial(A.prepare,limit=37000);self.calls=[]
 def send(self,url,headers,body):
  self.calls.append((url,headers,body));return json.dumps({'words':[{'word':'hello','start':.1,'end':.3}]}).encode()
 def make(self):return G.plan(self.master,self.cfg,'en',prepare=self.prepare)
 def run_asr(self,plan,send=None):return G.acquire(self.master,self.cfg,'en',self.work,plan['consent_sha256'],send=send or self.send,prepare=self.prepare)
 def test_chunked_requests_offsets_master_and_cache(self):
  before=file_sha(self.master);plan=self.make();self.assertGreater(len(plan['derivative']['chunks']),1)
  out=self.run_asr(plan);self.assertEqual(len(self.calls),plan['external_requests'][0]['maximum_requests'])
  for i,c in enumerate(plan['derivative']['chunks']):
   self.assertAlmostEqual(out['words'][i]['start'],.1+c['offset_seconds']);self.assertLess(c['bytes'],37000)
  self.assertEqual(file_sha(self.master),before);self.assertEqual(out['audio_sha256'],before)
  self.assertNotIn(self.master.read_bytes(),b''.join(c[2] for c in self.calls))
  again=self.run_asr(plan);self.assertEqual(out,again);self.assertEqual(len(self.calls),len(plan['derivative']['chunks']))
  for f in self.work.rglob('*'):
   if f.is_file():self.assertNotIn(b'FAKE_ONLY',f.read_bytes())
 def test_wrong_plan_fails_without_request(self):
  with self.assertRaisesRegex(Blocked,'consent hash'):G.acquire(self.master,self.cfg,'en',self.work,'bad',send=self.send,prepare=self.prepare)
  self.assertEqual(self.calls,[])
 def test_quota_failure_is_verbatim_no_retry(self):
  p=self.make();attempts=[]
  def fail(*args):attempts.append(1);raise P.ProviderHTTPFailure(429,'rate quota exact message')
  with self.assertRaisesRegex(Blocked,'rate quota exact message'):self.run_asr(p,fail)
  with self.assertRaisesRegex(Blocked,'RECONCILIATION_REQUIRED'):self.run_asr(p,fail)
  self.assertEqual(len(attempts),1)
 def test_401_is_recorded_not_processed_without_retry(self):
  p=self.make();attempts=[];message='{"error":"bad key"}'
  def fail(*args):attempts.append(1);raise P.ProviderHTTPFailure(401,message)
  with self.assertRaises(P.ProviderHTTPFailure):self.run_asr(p,fail)
  journal=next((self.work/'request-attempts').glob('*.json'));doc=json.loads(journal.read_text())
  self.assertEqual(doc['status'],'RECONCILIATION_REQUIRED')
  self.assertEqual(doc['attempts'][-1]['reconciliation'],'NOT_PROCESSED_NO_COST')
  self.assertEqual(doc['attempts'][-1]['provider_error_verbatim'],message)
  with self.assertRaisesRegex(Blocked,'RECONCILIATION_REQUIRED'):self.run_asr(p,fail)
  self.assertEqual(len(attempts),1)
 def test_authorized_second_chunk_retry_preserves_first_cache(self):
  p=self.make();attempts=[]
  def interrupted(url,headers,body):
   attempts.append(1)
   if len(attempts)==2:raise P.ProviderHTTPFailure(429,'temporary quota')
   return json.dumps({'words':[{'word':'hello','start':.1,'end':.3}]}).encode()
  with self.assertRaises(P.ProviderHTTPFailure):self.run_asr(p,interrupted)
  journal=next(j for j in (self.work/'request-attempts').glob('*.json') if json.loads(j.read_text())['status']=='RECONCILIATION_REQUIRED')
  W.reconcile_request({'workspace':self.work},journal.relative_to(self.work).as_posix(),file_sha(journal),'NOT_CHARGED_RETRY','synthetic explicit decision')
  out=self.run_asr(p,interrupted)
  self.assertEqual(len(out['words']),len(p['derivative']['chunks']))
  self.assertEqual(len(attempts),len(out['words'])+1)
 def test_uses_selected_frame_tolerance_without_changing_raw_words(self):
  p=G.plan(self.master,self.cfg,'en',fps=24)
  def send(*args):return json.dumps({'words':[{'word':'end','start':7.9,'end':8.035}]}).encode()
  out=G.acquire(self.master,self.cfg,'en',self.work,p['consent_sha256'],fps=24,send=send)
  self.assertEqual(out['words'][0]['end'],8.035)
  self.assertEqual(p['fps'],24);self.assertEqual(p['frame_tolerance'],1)
 def test_end_beyond_frame_tolerance_stops_without_retry(self):
  p=G.plan(self.master,self.cfg,'en',fps=30);calls=[]
  def send(*args):
   calls.append(1);return json.dumps({'words':[{'word':'end','start':7.9,'end':8.04}]}).encode()
  with self.assertRaisesRegex(Blocked,'Invalid ASR word timestamps'):G.acquire(self.master,self.cfg,'en',self.work,p['consent_sha256'],fps=30,send=send)
  with self.assertRaisesRegex(Blocked,'RECONCILIATION_REQUIRED'):G.acquire(self.master,self.cfg,'en',self.work,p['consent_sha256'],fps=30,send=send)
  self.assertEqual(len(calls),1)
 def test_rejected_response_and_http_status_are_saved_before_validation(self):
  p=G.plan(self.master,self.cfg,'en',fps=30); raw=b'{"words":[{"word":"end","start":7.9,"end":8.04}]}'
  def send(*args):
   P._record_http_status(200)
   return raw
  with self.assertRaisesRegex(Blocked,'Invalid ASR word timestamps'):
   G.acquire(self.master,self.cfg,'en',self.work,p['consent_sha256'],fps=30,send=send)
  bodies=list((self.work/'asr-responses').rglob('*.body')); self.assertEqual(len(bodies),1)
  self.assertEqual(bodies[0].read_bytes(),raw)
  meta=json.loads(bodies[0].with_suffix('.json').read_text())
  self.assertEqual(meta['http_status'],200); self.assertEqual(meta['response_sha256'],file_sha(bodies[0]))
  self.assertEqual(meta['attempt_number'],1)
  journal=next((self.work/'request-attempts').glob('*.json'))
  self.assertEqual(json.loads(journal.read_text())['status'],'RECONCILIATION_REQUIRED')
 def test_http_error_body_is_preserved_with_exact_status(self):
  p=G.plan(self.master,self.cfg,'en'); raw='{"error":"quota exact message"}'
  def send(*args):raise P.ProviderHTTPFailure(429,raw)
  with self.assertRaises(P.ProviderHTTPFailure):G.acquire(self.master,self.cfg,'en',self.work,p['consent_sha256'],send=send)
  body=next((self.work/'asr-responses').rglob('*.body'))
  self.assertEqual(body.read_bytes(),raw.encode());self.assertEqual(json.loads(body.with_suffix('.json').read_text())['http_status'],429)
 def test_secret_echo_is_never_persisted(self):
  p=G.plan(self.master,self.cfg,'en')
  def send(*args):
   P._record_http_status(200)
   return b'{"words":[],"echo":"FAKE_ONLY"}'
  with self.assertRaisesRegex(Blocked,'Sensitive ASR response withheld'):
   G.acquire(self.master,self.cfg,'en',self.work,p['consent_sha256'],send=send)
  for f in self.work.rglob('*'):
   if f.is_file():self.assertNotIn(b'FAKE_ONLY',f.read_bytes())
 def test_k26_acquisition_preserves_late_word_for_alignment_evidence(self):
  p=G.plan(self.master,self.cfg,'en',fps=30)
  def send(*args):return json.dumps({'words':[{'word':'hello','start':.1,'end':.3},{'word':'phantom','start':8.1,'end':8.2}]}).encode()
  out=G.acquire(self.master,self.cfg,'en',self.work,p['consent_sha256'],fps=30,send=send)
  self.assertEqual(out['words'][-1],{'word':'phantom','start':8.1,'end':8.2})
 def test_free_only_must_be_selected(self):
  with self.assertRaisesRegex(Blocked,'free-only'):G.plan(self.master,{**self.cfg,'free_only':False},'en',prepare=self.prepare)
if __name__=='__main__':unittest.main()
