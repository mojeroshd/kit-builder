"""Offline importer regression tests. Synthetic PCM is never AV acceptance."""
from pathlib import Path
import json,os,subprocess,sys,tempfile,unittest,wave
ROOT=Path(__file__).resolve().parents[1]
sys.dont_write_bytecode=True
sys.path.insert(0,str(ROOT))
from SYSTEM import manager

class ImporterSafety(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.export=tempfile.TemporaryDirectory();cls.role=Path(cls.export.name)
  outputs=manager.render(ROOT)
  for rel in ('tools/align_timing.py','tools/timing_triage.py','parse.py','LIMITS.json'):
   p=cls.role/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(outputs['AI2_Pipeline_Agent/'+rel])
 @classmethod
 def tearDownClass(cls):cls.export.cleanup()
 def setUp(self):
  self.temp=tempfile.TemporaryDirectory();self.p=Path(self.temp.name)
  with wave.open(str(self.p/'test.wav'),'wb') as f:
   f.setparams((1,2,16000,0,'NONE','not compressed'));f.writeframes(b'\0\0'*16000)
  (self.p/'spans.json').write_text(json.dumps({'spans':[{'shot_id':'test','narration':'alpha beta'}]}))
  (self.p/'words.json').write_text(json.dumps([{'word':'alpha','start':.1,'end':.3},{'word':'beta','start':.4,'end':.7}]))
  # This test double never imports a real model, sends bytes or uses a network.
  (self.p/'faster_whisper.py').write_text('import json,os,pathlib\nclass WhisperModel:\n def __init__(self,*args,**kwargs):\n  pathlib.Path(os.environ["IMPORTER_TEST_LOG"]).write_text(json.dumps({"args":args,"kwargs":kwargs}))\n def transcribe(self,*args,**kwargs):\n  from types import SimpleNamespace as S\n  return ([S(words=[S(word="alpha",start=.1,end=.3),S(word="beta",start=.4,end=.7)])],None)\n')
  self.target=self.p/'timing.json';self.log=self.p/'constructor.json'
 def tearDown(self):self.temp.cleanup()
 def run_cli(self,*args,words=True):
  argv=[sys.executable,'-B',str(self.role/'tools/align_timing.py'),str(self.p/'test.wav'),str(self.p/'spans.json'),'--out',str(self.target),'--stitch-gap-ms','0']
  if words:argv+=['--words',str(self.p/'words.json')]
  return subprocess.run([*argv,*args],cwd=self.p,env={**os.environ,'PYTHONPATH':str(self.p),'IMPORTER_TEST_LOG':str(self.log),'PYTHONDONTWRITEBYTECODE':'1'},capture_output=True,text=True)
 def test_final_timing_is_preserved_before_model_load(self):
  raw=b'{"fixture":"NOT approval","estimated":false,"alignment_status":"VERIFIED"}\n';self.target.write_bytes(raw)
  r=self.run_cli(words=False)
  self.assertNotEqual(r.returncode,0);self.assertEqual(self.target.read_bytes(),raw);self.assertFalse(self.log.exists())
 def test_unrecognized_timing_is_preserved(self):
  for raw in (b'{"alignment_status":"UNVERIFIED"}',b'{"estimated":true,"alignment_status":"VERIFIED"}',b'[]',b'not-json'):
   self.target.write_bytes(raw);r=self.run_cli();self.assertNotEqual(r.returncode,0);self.assertEqual(self.target.read_bytes(),raw)
 def test_linked_output_is_preserved(self):
  saved=self.p/'sentinel.json';saved.write_bytes(b'unchanged');self.target.symlink_to(saved)
  self.assertNotEqual(self.run_cli().returncode,0);self.assertEqual(saved.read_bytes(),b'unchanged')
 def test_missing_model_does_not_select_or_load_anything(self):
  r=self.run_cli(words=False)
  self.assertNotEqual(r.returncode,0);self.assertFalse(self.log.exists());self.assertFalse(self.target.exists());self.assertIn('no model is selected or downloaded',r.stderr)
 def test_model_name_is_not_a_local_profile(self):
  r=self.run_cli('--model','small.en',words=False)
  self.assertNotEqual(r.returncode,0);self.assertFalse(self.log.exists())
 def test_explicit_local_model_is_offline_only(self):
  model=self.p/'prepared-model';model.mkdir();r=self.run_cli('--model',str(model),words=False)
  self.assertEqual(r.returncode,0,r.stderr);call=json.loads(self.log.read_text());self.assertEqual(call['args'],[str(model)]);self.assertIs(call['kwargs']['local_files_only'],True)
  d=json.loads(self.target.read_text());self.assertIs(d['estimated'],True);self.assertEqual(d['alignment_status'],'UNVERIFIED');self.assertIs(d['publish_ready'],False)
 def test_words_route_and_existing_candidate_remain_usable(self):
  for exists in (False,True):
   if exists:self.target.write_text(json.dumps({'estimated':True,'alignment_status':'UNVERIFIED'}))
   r=self.run_cli();self.assertEqual(r.returncode,0,r.stderr)
   d=json.loads(self.target.read_text());self.assertIs(d['estimated'],True);self.assertEqual(d['alignment_status'],'UNVERIFIED');self.assertFalse(self.log.exists())
 def test_actual_legacy_skeleton_placeholder_remains_usable(self):
  source=ROOT/'SYSTEM/config/production/EPISODE_SKELETON/src/data/timing.json'
  self.target.write_bytes(source.read_bytes())
  r=self.run_cli();self.assertEqual(r.returncode,0,r.stderr)
  d=json.loads(self.target.read_text());self.assertIs(d['estimated'],True);self.assertEqual(d['alignment_status'],'UNVERIFIED')

if __name__=='__main__':unittest.main(verbosity=2)
