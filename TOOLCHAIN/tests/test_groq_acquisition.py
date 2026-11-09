"""Offline Groq acquisition, consent, chunking, and journal tests."""
import json, os, random, sys, tempfile, unittest, wave
from functools import partial
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'SYSTEM/scripts/python'))
from audioflow import asr_audio as A, groq_acquisition as G, providers as P, tolerant, workflow as W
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
 def test_silver_e1_real_rejected_word_pairs_remain_out_of_order(self):
  # Exact adjacent word pairs from the retained E1 raw response, not invented timing.
  pairs=[
   ({'word':'per','start':81.409996,'end':81.649994},{'word':'contract.','start':81.21,'end':83.09}),
   ({'word':'not','start':87.21,'end':87.35},{'word':'describe','start':87.09,'end':87.85}),
   ({'word':'tell','start':151.59999,'end':151.79999},{'word':'us','start':151.31999,'end':152.04}),
   ({'word':'the','start':201.54,'end':201.64},{'word':'paying','start':201.5,'end':201.92}),
   ({'word':'the','start':218.95,'end':219.13},{'word':'original','start':218.75,'end':219.53}),
   ({'word':'thing','start':235.77,'end':235.95},{'word':'as','start':235.47,'end':236.21}),
   ({'word':'mean','start':253.83,'end':254.17},{'word':'the','start':253.73,'end':254.45}),
   ({'word':'losses','start':280.33002,'end':280.79},{'word':'or','start':280.29,'end':281.23}),
  ]
  for before,current in pairs:
   with self.subTest(word=current['word'],start=current['start']):
    decisions=[];errors=[];rows=[before.copy(),current.copy()]
    tolerant.validate_words(rows,291.96,30,1,decisions,errors)
    self.assertEqual([(e['code'],e['index']) for e in errors],[('WORDS_OUT_OF_ORDER',1)])
    self.assertEqual(rows,[before,current])
  self.assertEqual(self.calls,[])
 def test_silver_e1_owner_approved_bounded_start_reversals(self):
  from audioflow import tolerant_v3
  pairs=[
   ({'word':'per','start':81.409996,'end':81.649994},{'word':'contract.','start':81.21,'end':83.09}),
   ({'word':'not','start':87.21,'end':87.35},{'word':'describe','start':87.09,'end':87.85}),
   ({'word':'tell','start':151.59999,'end':151.79999},{'word':'us','start':151.31999,'end':152.04}),
   ({'word':'the','start':201.54,'end':201.64},{'word':'paying','start':201.5,'end':201.92}),
   ({'word':'the','start':218.95,'end':219.13},{'word':'original','start':218.75,'end':219.53}),
   ({'word':'thing','start':235.77,'end':235.95},{'word':'as','start':235.47,'end':236.21}),
   ({'word':'mean','start':253.83,'end':254.17},{'word':'the','start':253.73,'end':254.45}),
   ({'word':'losses','start':280.33002,'end':280.79},{'word':'or','start':280.29,'end':281.23}),
  ]
  for before,current in pairs:
   with self.subTest(word=current['word'],start=current['start']):
    rows=[before.copy(),current.copy()];decisions=[];errors=[]
    out=tolerant_v3.validate_words(rows,291.96,30,1,decisions,errors)
    self.assertEqual(errors,[]);self.assertEqual(len(out),2);self.assertEqual(rows,[before,current])
    self.assertEqual([d['word'] for d in decisions if d['type']=='bounded_backward_start'],[current['word']])
  self.assertEqual(self.calls,[])
 def test_bounded_start_boundary_and_previous_word_semantics(self):
  from audioflow import tolerant_v3
  def check(start):
   errors=[];out=tolerant_v3.validate_words([{'word':'a','start':1,'end':1.1},{'word':'b','start':start,'end':1.2}],3,30,1,[],errors)
   return out,errors
  _,errors=check(1-tolerant_v3.MAX_BACKWARD_START_SECONDS);self.assertEqual(errors,[])
  _,errors=check(1-tolerant_v3.MAX_BACKWARD_START_SECONDS-0.000001);self.assertEqual([e['code'] for e in errors],['WORDS_OUT_OF_ORDER'])
  errors=[];rows=[{'word':'a','start':2,'end':2.1},{'word':'b','start':1.7,'end':1.8},{'word':'c','start':1.4,'end':1.5}]
  tolerant_v3.validate_words(rows,3,30,1,[],errors);self.assertEqual(errors,[])
 def test_other_word_checks_remain_unchanged(self):
  from audioflow import tolerant_v3
  for rows in ([{'word':'x','start':2.9,'end':3.04}], [{'word':'x','start':3,'end':3.1}], [{'word':'x','start':1,'end':0.8}], [{'word':'x','start':float('nan'),'end':1}]):
   old=[];new=[];tolerant.validate_words(rows,3,30,1,[],old);tolerant_v3.validate_words(rows,3,30,1,[],new)
   self.assertEqual([e['code'] for e in new],[e['code'] for e in old]);self.assertTrue(new)
 def test_free_only_must_be_selected(self):
  with self.assertRaisesRegex(Blocked,'free-only'):G.plan(self.master,{**self.cfg,'free_only':False},'en',prepare=self.prepare)
if __name__=='__main__':unittest.main()
