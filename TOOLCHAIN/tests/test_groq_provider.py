"""Offline Groq Whisper protocol tests; no provider calls."""
import base64, io, json, sys, tempfile, unittest, urllib.error, wave
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'SYSTEM/scripts/python'))
from audioflow import providers as P
from audioflow import workflow as W
from audioflow.core import Blocked, file_sha

class Provider(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
  self.audio=Path(self.tmp.name)/'derivative.flac';self.audio.write_bytes(b'fLaC synthetic data')
  self.cfg={'model':'whisper-large-v3'};self.calls=[]
  self.bind={'master_sha256':'0'*64,'derivative_sha256':file_sha(self.audio)}
 def send(self,url,headers,body):
  self.calls.append((url,headers,body));return b'{"words":[{"word":"hello","start":0.1,"end":0.4}]}'
 def test_models_list_uses_shared_get_transport_and_honest_agent(self):
  class Response:
   status=200
   def __enter__(self):return self
   def __exit__(self,*args):pass
   def read(self,n):return b'{"data":[]}'
  for provider,endpoint,header in (
   ('groq','https://api.groq.com/openai/v1/models','Authorization'),
   ('gemini','https://generativelanguage.googleapis.com/v1beta/models','X-goog-api-key')):
   with self.subTest(provider=provider), patch.object(P.urllib.request,'build_opener') as op:
    op.return_value.open.return_value=Response()
    status=[]
    with P.capture_http_status(status.append):
     self.assertEqual(P.models_list(provider,'FAKE'),b'{"data":[]}')
    req=op.return_value.open.call_args.args[0]
    self.assertEqual(req.full_url,endpoint);self.assertEqual(req.get_method(),'GET')
    self.assertEqual(req.get_header('User-agent'),P.product_user_agent())
    self.assertIsNotNone(req.get_header(header));self.assertEqual(status,[200])
    op.return_value.open.assert_called_once()
 def test_models_list_preserves_http_error_and_safe_identifying_headers_without_retry(self):
  url='https://api.groq.com/openai/v1/models'
  error=urllib.error.HTTPError(url,403,'Forbidden',{'Server':'cloudflare','CF-Ray':'fixture-ray','Set-Cookie':'private'},io.BytesIO(b'error code: 1010\n'))
  with patch.object(P.urllib.request,'build_opener') as op:
   op.return_value.open.side_effect=error
   status=[]
   with P.capture_http_status(status.append), self.assertRaises(P.ProviderHTTPFailure) as failure:
    P.models_list('groq','FAKE')
   self.assertEqual(failure.exception.provider_message,'error code: 1010\n')
   self.assertEqual(failure.exception.response_headers,{'Server':'cloudflare','CF-Ray':'fixture-ray'})
   self.assertEqual(status,[403]);op.return_value.open.assert_called_once()
 def test_request_and_parse(self):
  words=P.groq_words(self.audio,self.cfg,'en','FAKE',self.send,**self.bind)
  self.assertEqual(words,[{'word':'hello','start':0.1,'end':0.4}]);self.assertEqual(len(self.calls),1)
  url,headers,body=self.calls[0];self.assertEqual(url,'https://api.groq.com/openai/v1/audio/transcriptions')
  self.assertEqual(headers['Authorization'],'Bearer FAKE')
  for part in (b'whisper-large-v3',b'verbose_json',b'timestamp_granularities[]',b'word',b'language',b'en',b'fLaC synthetic data'):
   self.assertIn(part,body)
 def test_no_word_fallback(self):
  with self.assertRaisesRegex(Blocked,'no valid word'):P.groq_words(self.audio,self.cfg,'en','FAKE',lambda *a:b'{"text":"hello"}',**self.bind)
 def test_model_and_format_fail_before_transport(self):
  with self.assertRaises(Blocked):P.groq_words(self.audio,{'model':'other'},'en','FAKE',self.send,**self.bind)
  wav=self.audio.with_suffix('.wav');wav.write_bytes(b'not an ASR derivative')
  with self.assertRaises(Blocked):P.groq_words(wav,self.cfg,'en','FAKE',self.send,**self.bind)
  self.assertEqual(self.calls,[])
 def test_master_identity_rejected_before_transport(self):
  same=file_sha(self.audio)
  with self.assertRaisesRegex(Blocked,'master upload refused'):
   P.groq_words(self.audio,self.cfg,'en','FAKE',self.send,master_sha256=same,derivative_sha256=same)
  self.assertEqual(self.calls,[])
 def test_verbatim_http_error_no_retry(self):
  for code in (401,403,429):
   message='{"error":{"message":"quota / rate limit: exact provider text"}}'
   error=urllib.error.HTTPError('https://api.groq.com/openai/v1/audio/transcriptions',code,'error',{},io.BytesIO(message.encode()))
   with patch.object(P.urllib.request,'build_opener') as op:
    op.return_value.open.side_effect=error
    with self.assertRaises(P.ProviderHTTPFailure) as failure:P.request(error.url,{'Authorization':'Bearer FAKE'},b'body')
    self.assertEqual(failure.exception.code,code);self.assertEqual(failure.exception.provider_message,message)
    op.return_value.open.assert_called_once()
 def test_gemini_verbatim_quota_and_no_secret_leak(self):
  url='https://generativelanguage.googleapis.com/v1beta/interactions'
  for code in (429,402,403):
   message='{"error":{"message":"exact quota, billing or rate limit"}}'
   error=urllib.error.HTTPError(url,code,'error',{},io.BytesIO(message.encode()))
   with patch.object(P.urllib.request,'build_opener') as op:
    op.return_value.open.side_effect=error
    with self.assertRaises(P.ProviderHTTPFailure) as failure:P.request(url,{'x-goog-api-key':'FAKE_SECRET'},b'body')
    self.assertEqual(failure.exception.provider_message,message);op.return_value.open.assert_called_once()
  error=urllib.error.HTTPError(url,429,'error',{},io.BytesIO(b'error FAKE_SECRET'))
  with patch.object(P.urllib.request,'build_opener') as op:
   op.return_value.open.side_effect=error
   with self.assertRaises(Blocked) as failure:P.request(url,{'x-goog-api-key':'FAKE_SECRET'},b'body')
   self.assertNotIn('FAKE_SECRET',str(failure.exception))
 def test_openai_sends_derivative_not_master(self):
  master=self.audio.with_suffix('.wav')
  with wave.open(str(master),'wb') as w:
   w.setnchannels(1);w.setsampwidth(2);w.setframerate(16000);w.writeframes(b'\x00\x00'*16000)
  P.openai_words(master,{'model':'whisper-1'},'en','FAKE',self.send)
  self.assertEqual(len(self.calls),1);self.assertIn(b'fLaC',self.calls[0][2]);self.assertNotIn(master.read_bytes(),self.calls[0][2])
 def test_all_provider_requests_send_honest_product_user_agent(self):
  master=self.audio.with_suffix('.wav')
  with wave.open(str(master),'wb') as w:
   w.setnchannels(1);w.setsampwidth(2);w.setframerate(16000);w.writeframes(b'\x00\x00'*16000)
  words=b'{"words":[{"word":"hello","start":0.1,"end":0.4}]}'
  gemini=json.dumps({'steps':[{'type':'model_output','content':[{'type':'audio','data':base64.b64encode(master.read_bytes()).decode()}]}]}).encode()
  sent=[]
  def open_request(req,timeout):
   sent.append(req)
   response=io.BytesIO(gemini if 'googleapis' in req.full_url else words)
   return response
  with patch.object(P.urllib.request,'build_opener') as opener:
   opener.return_value.open.side_effect=open_request
   P.groq_words(self.audio,self.cfg,'en','FAKE',P.request,**self.bind)
   P.openai_words(master,{'model':'whisper-1'},'en','FAKE',P.request)
   P.gemini_tts('hello',{'provider':'gemini_interactions_tts','model':'test','voice':'test','api_key_env':'FAKE','max_characters_per_request':100},'FAKE',P.request)
  self.assertEqual(len(sent),3)
  release=json.loads((Path(__file__).resolve().parents[1]/'RELEASE.json').read_text())['release']
  for req in sent:
   self.assertEqual(req.get_header('User-agent'),'kit-builder/'+release)
   self.assertNotIn('Python-urllib',req.get_header('User-agent'))
 def test_http_error_never_leaks_key(self):
  error=urllib.error.HTTPError('https://api.groq.com/openai/v1/audio/transcriptions',429,'error',{},io.BytesIO(b'FAKE'))
  with patch.object(P.urllib.request,'build_opener') as op:
   op.return_value.open.side_effect=error
   with self.assertRaises(Blocked) as failure:P.request(error.url,{'Authorization':'Bearer FAKE'},b'body')
   self.assertNotIn('FAKE',str(failure.exception))
 def test_journal_records_exact_success_for_both_providers(self):
  cases=[('synthesis','https://generativelanguage.googleapis.com/v1beta/interactions',201),
         ('word_ASR','https://api.groq.com/openai/v1/audio/transcriptions',206)]
  for operation,url,status in cases:
   with self.subTest(operation=operation):
    work=Path(self.tmp.name)/operation
    transport,commit=W.guarded_transport(work,'binding',operation,P.request)
    response=io.BytesIO(b'body');response.status=status
    with patch.object(P.urllib.request,'build_opener') as op:
     op.return_value.open.return_value=response
     self.assertEqual(transport(url,{'Authorization':'Bearer FAKE'},b'payload'),b'body')
    journal=next((work/'request-attempts').glob('*.json'))
    self.assertEqual(json.loads(journal.read_text())['attempts'][-1]['http_status'],status)
    commit();row=json.loads(journal.read_text())
    self.assertEqual(row['status'],'CACHED');self.assertEqual(row['attempts'][-1]['http_status'],status)
    self.assertNotIn('FAKE',journal.read_text())
 def test_journal_records_http_errors_without_retry_or_secrets(self):
  url='https://api.groq.com/openai/v1/audio/transcriptions'
  for status,body in [(429,b'exact quota error'),(403,b'FAKE_SECRET')]:
   with self.subTest(status=status):
    work=Path(self.tmp.name)/str(status)
    transport,_=W.guarded_transport(work,'binding','word_ASR',P.request)
    error=urllib.error.HTTPError(url,status,'error',{},io.BytesIO(body))
    with patch.object(P.urllib.request,'build_opener') as op:
     op.return_value.open.side_effect=error
     with self.assertRaises(Blocked) as caught:transport(url,{'Authorization':'Bearer FAKE_SECRET'},b'payload')
     if status==429:self.assertEqual(caught.exception.provider_message,'exact quota error')
     op.return_value.open.assert_called_once()
    journal=next((work/'request-attempts').glob('*.json'));row=json.loads(journal.read_text())
    self.assertEqual(row['attempts'][-1]['http_status'],status)
    self.assertEqual(row['status'],'RECONCILIATION_REQUIRED');self.assertNotIn('FAKE_SECRET',journal.read_text())
    with self.assertRaisesRegex(Blocked,'RECONCILIATION_REQUIRED'):W.guarded_transport(work,'binding','word_ASR',P.request)
 def test_journal_keeps_received_status_if_response_body_fails(self):
  class BrokenBody(io.BytesIO):
   status=202
   def read(self,*args):raise OSError('synthetic body failure')
  work=Path(self.tmp.name)/'body-failure';url='https://api.groq.com/openai/v1/audio/transcriptions'
  transport,_=W.guarded_transport(work,'binding','word_ASR',P.request)
  with patch.object(P.urllib.request,'build_opener') as op:
   op.return_value.open.return_value=BrokenBody()
   with self.assertRaises(Blocked):transport(url,{},b'payload')
  row=json.loads(next((work/'request-attempts').glob('*.json')).read_text())
  self.assertEqual(row['attempts'][-1]['http_status'],202);self.assertEqual(row['status'],'RECONCILIATION_REQUIRED')
 def test_journal_unknown_without_http_response_and_records_redirect(self):
  url='https://api.groq.com/openai/v1/audio/transcriptions'
  for case,status in [('connection',None),('redirect',307)]:
   with self.subTest(case=case):
    work=Path(self.tmp.name)/case;transport,_=W.guarded_transport(work,'binding','word_ASR',P.request)
    with patch.object(P.urllib.request,'build_opener') as op:
     if case=='connection':op.return_value.open.side_effect=urllib.error.URLError('offline')
     else:op.return_value.open.side_effect=lambda *a,**k:P.NoRedirect().redirect_request(None,None,307,'',{},'https://elsewhere.invalid')
     with self.assertRaises(Blocked):transport(url,{},b'payload')
    row=json.loads(next((work/'request-attempts').glob('*.json')).read_text())
    self.assertEqual(row['attempts'][-1]['http_status'],status);self.assertEqual(row['status'],'RECONCILIATION_REQUIRED')
if __name__=='__main__':unittest.main()
