"""Offline Groq Whisper protocol tests; no provider calls."""
import base64, io, json, sys, tempfile, unittest, urllib.error, wave
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'SYSTEM/scripts/python'))
from audioflow import providers as P
from audioflow.core import Blocked, file_sha

class Provider(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
  self.audio=Path(self.tmp.name)/'derivative.flac';self.audio.write_bytes(b'fLaC synthetic data')
  self.cfg={'model':'whisper-large-v3'};self.calls=[]
  self.bind={'master_sha256':'0'*64,'derivative_sha256':file_sha(self.audio)}
 def send(self,url,headers,body):
  self.calls.append((url,headers,body));return b'{"words":[{"word":"hello","start":0.1,"end":0.4}]}'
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
if __name__=='__main__':unittest.main()
