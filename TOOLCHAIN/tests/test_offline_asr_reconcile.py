"""Offline ASR reconciliation is hash-bound and never dispatches."""
import json, sys, tempfile, unittest, zipfile
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'SYSTEM/scripts/python'))
from audioflow import offline_asr_reconcile as R
from audioflow.core import Blocked, sha

class Provenance(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name)
  self.raw=b'{"words":[{"word":"hello","start":0.1,"end":0.3}]}'
  self.ident={'acquisition':'a'*64,'semantics':'b'*64}
  self.side={'schema':'audioflow.asr-response.v1','identity':self.ident,'attempt_number':1,'http_status':200,'response_sha256':sha(self.raw),'response_bytes':len(self.raw)}
  self.member='PROJECT/FRONT/auto-work/asr-responses/'+self.ident['semantics']+'/attempt-000001.body'
  self.attempt={'number':1,'status':'RECONCILIATION_REQUIRED','http_status':200}
 def checkpoint(self,raw=None,side=None,name='a.zip',date='2026-11-11T18:29:17Z'):
  p=self.root/name
  with zipfile.ZipFile(p,'w') as z:
   if raw is not None:z.writestr(self.member,raw)
   if side is not None:z.writestr(self.member[:-5]+'.json',json.dumps(side))
  return {'name':name,'created_at':date,'digest':'sha256:'+sha(p.read_bytes()),'path':p}
 def check(self,assets,attempt=None,raw=None,side=None):
  return R.verify_response(raw if raw is not None else self.raw,side if side is not None else self.side,attempt or self.attempt,self.ident,self.member,assets,'2026-11-11T18:29:02Z')
 def test_journal_hash_accepted(self):
  result=self.check([],attempt={**self.attempt,'response_sha256':sha(self.raw)})
  self.assertEqual(result['source'],'journal')
 def test_sidecar_and_checkpoint_accepted(self):
  cp=self.checkpoint(self.raw,self.side);result=self.check([cp])
  self.assertEqual(result['source'],'checkpoint');self.assertEqual(result['checkpoint']['name'],cp['name'])
 def test_sidecar_without_checkpoint_rejected(self):
  with self.assertRaises(Blocked):self.check([])
 def test_altered_body_rejected(self):
  cp=self.checkpoint(self.raw,self.side)
  with self.assertRaises(Blocked):self.check([cp],raw=self.raw+b' ')
 def test_later_different_bytes_rejected(self):
  first=self.checkpoint(self.raw,self.side);later=self.checkpoint(b'changed',self.side,'b.zip','2026-11-11T18:30:00Z')
  with self.assertRaises(Blocked):self.check([first,later])
 def test_asset_digest_mismatch_rejected(self):
  cp=self.checkpoint(self.raw,self.side);cp['digest']='sha256:'+'0'*64
  with self.assertRaises(Blocked):self.check([cp])
 def test_earliest_matching_upload_selected(self):
  one=self.checkpoint(self.raw,self.side);two=self.checkpoint(self.raw,self.side,'b.zip','2026-11-11T18:30:00Z')
  self.assertEqual(self.check([two,one])['checkpoint']['name'],'a.zip')
 def test_wrong_identity_rejected(self):
  cp=self.checkpoint(self.raw,self.side)
  with self.assertRaises(Blocked):self.check([cp],side={**self.side,'identity':{'acquisition':'c'*64,'semantics':'b'*64}})

class Adoption(Provenance):
 def setUp(self):
  super().setUp()
  from audioflow import groq_acquisition as G
  from audioflow.core import atomic_json, fingerprint, file_sha
  self.work=self.root/'work';self.master=self.root/'master.wav';self.master.write_bytes(b'synthetic master')
  self.chunk=self.root/'chunk.flac';self.chunk.write_bytes(b'synthetic derivative')
  self.rec={'master_sha256':file_sha(self.master),'derivative_sha256':file_sha(self.chunk),'samples':16000,'sample_rate':16000,
    'chunks':[{'path':str(self.chunk),'sha256':file_sha(self.chunk),'offset_seconds':0,'start_sample':0,'end_sample':16000}]}
  self.cfg={'provider':'groq_whisper','model':'whisper-large-v3','api_key_env':'GROQ_API_KEY','free_only':True}
  self.plan=G._plan(self.rec,self.cfg,'en',30,1)
  c=self.rec['chunks'][0];self.ident={'acquisition':fingerprint({'operation':'word_ASR','audio_sha256':self.rec['master_sha256']}),
    'semantics':fingerprint({'provider':'groq_whisper','model':self.cfg['model'],'language':'en','master_sha256':self.rec['master_sha256'],'derivative_sha256':self.rec['derivative_sha256'],'chunk':{k:v for k,v in c.items() if k!='path'}})}
  self.binding=fingerprint({'identity':self.ident,'api_key_env':self.cfg['api_key_env']})
  self.member='PROJECT/FRONT/auto-work/asr-responses/'+self.ident['semantics']+'/attempt-000001.body'
  self.side.update(identity=self.ident);stem=self.work/'asr-responses'/self.ident['semantics']/'attempt-000001';stem.parent.mkdir(parents=True)
  stem.with_suffix('.body').write_bytes(self.raw);atomic_json(stem.with_suffix('.json'),self.side)
  self.journal=self.work/'request-attempts'/'attempt.json';self.attempt.update(dispatch_binding=self.binding)
  atomic_json(self.journal,{'schema':'audioflow.attempt.v1','binding':self.binding,'operation':'word_ASR','status':'RECONCILIATION_REQUIRED','logical_identity':self.ident,'attempts':[self.attempt]})
  self.cp=self.checkpoint(self.raw,self.side)
 def run_adopt(self,**kw):
  from audioflow.core import file_sha
  args=dict(master=self.master,cfg=self.cfg,language='en',work=self.work,expected_master_sha256=self.rec['master_sha256'],expected_plan_sha256=self.plan['consent_sha256'],journal=self.journal,expected_journal_sha256=file_sha(self.journal),assets=[self.cp],attempt_end='2026-11-11T18:29:02Z',prepare=lambda master,out:self.rec)
  args.update(kw)
  with patch('audioflow.providers.request',side_effect=AssertionError('provider request forbidden')) as send:
   result=R.adopt(**args);self.assertEqual(send.call_count,0);return result
 def test_adopts_matching_checkpoint_without_provider(self):
  out=self.run_adopt();self.assertEqual(out['words'][0]['word'],'hello')
  row=json.loads(self.journal.read_text());self.assertEqual(row['status'],'CACHED')
  self.assertEqual(row['reconciliations'][-1]['decision'],'PRESERVED_RESPONSE')
  self.assertEqual(row['reconciliations'][-1]['provenance']['checkpoint']['name'],self.cp['name'])
 def test_adopts_journal_hash_without_checkpoint_or_sidecar(self):
  from audioflow.core import atomic_json
  row=json.loads(self.journal.read_text());row['attempts'][-1]['response_sha256']=sha(self.raw);atomic_json(self.journal,row)
  (self.work/'asr-responses'/self.ident['semantics']/'attempt-000001.json').unlink()
  out=self.run_adopt(assets=[]);self.assertEqual(out['words'][0]['word'],'hello')
  self.assertEqual(json.loads(self.journal.read_text())['reconciliations'][-1]['provenance']['source'],'journal')
 def test_altered_body_never_adopted(self):
  (self.work/'asr-responses'/self.ident['semantics']/'attempt-000001.body').write_bytes(self.raw+b' ')
  with self.assertRaises(Blocked):self.run_adopt()
  self.assertEqual(json.loads(self.journal.read_text())['status'],'RECONCILIATION_REQUIRED')
 def test_conflicting_cache_never_publishes_words(self):
  from audioflow.core import atomic_json
  cache=self.work/'asr-chunks'/(self.ident['semantics']+'.json');atomic_json(cache,{'identity':self.ident,'words':[],'words_sha256':'wrong'})
  output=self.root/'words.json'
  with self.assertRaises(Blocked):self.run_adopt(output=output)
  self.assertFalse(output.exists())
  self.assertEqual(json.loads(self.journal.read_text())['status'],'RECONCILIATION_REQUIRED')
 def test_wrong_request_binding_rejected(self):
  from audioflow.core import atomic_json
  row=json.loads(self.journal.read_text());row['attempts'][-1]['dispatch_binding']='0'*64;atomic_json(self.journal,row)
  with self.assertRaises(Blocked):self.run_adopt()
  self.assertEqual(json.loads(self.journal.read_text())['status'],'RECONCILIATION_REQUIRED')
 def test_changed_plan_or_audio_fails_closed(self):
  for kwargs in ({'expected_plan_sha256':'0'*64},{'expected_master_sha256':'0'*64}):
   with self.assertRaises(Blocked):self.run_adopt(**kwargs)
  self.assertEqual(json.loads(self.journal.read_text())['status'],'RECONCILIATION_REQUIRED')
 def test_missing_journal_hash_and_checkpoint_fails_closed(self):
  with self.assertRaises(Blocked):self.run_adopt(assets=[])
  self.assertEqual(json.loads(self.journal.read_text())['status'],'RECONCILIATION_REQUIRED')

if __name__=='__main__':unittest.main()
