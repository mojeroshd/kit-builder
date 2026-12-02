"""Project-neutral, offline AudioFlow contracts. Fake audio/transport, no live providers."""
import base64, copy, io, json, os, socket, subprocess, sys, tempfile, unittest, wave
from pathlib import Path
from unittest.mock import patch, Mock
ROOT=Path(__file__).resolve().parents[1]
sys.dont_write_bytecode=True
sys.path.insert(0,str(ROOT/'SYSTEM/scripts/python'));sys.path.insert(0,str(ROOT))
from audioflow import core as c, providers as p, workflow as w, cli

def wav(seconds=10,rate=8000,channels=1):
 b=io.BytesIO()
 with wave.open(b,'wb') as a:a.setnchannels(channels);a.setsampwidth(2);a.setframerate(rate);a.writeframes(b'\x00\x00'*(int(seconds*rate)*channels))
 return b.getvalue()

def fixture_tts_audio(blobs):
 # Keep PCM/stitch tests offline while exercising the real attempt/transport boundary.
 items=iter(blobs) if isinstance(blobs,list) else None
 def adapter(text,cfg,key,send):
  send('https://synthetic.invalid',{},b'SYNTHETIC NO NETWORK')
  return next(items) if items is not None else blobs
 return adapter

class AudioFlow(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name)
  # v2.12 item 2 (acceptance fixtures): since the 2026-11-22
  # fail-closed stage gate (audit finding 2), a record-less
  # project must declare itself through the gate's own legacy
  # path — a legacy-no-record.json marker naming the episode
  # and the reason no record exists. This synthetic audioflow
  # project is exactly that case.
  (self.root/'legacy-no-record.json').write_text(json.dumps({'episode':'botany-demo','reason':'Synthetic audioflow test fixture; no episode-state record exists by design.'}))
  self.env=patch.dict(os.environ,{'PATH':os.environ.get('PATH','')},clear=True);self.env.start();self.addCleanup(self.env.stop)
  for target in ['socket.socket.connect','socket.socket.connect_ex','socket.create_connection']:
   guard=patch(target,side_effect=AssertionError('Offline AudioFlow tests must not contact providers'));guard.start();self.addCleanup(guard.stop)
  self.cfg={'schema_version':'audioflow.project.v1','project_id':'botany-demo','run_key':'demo-1','language':'en','fps':30,'spans_file':'spans.json','workspace':'.audioflow',
   'alignment':{'provider':'words_import','words_file':'words.bound.json'},'comparison_aliases':{},'cues':[],'stitch':{'gap_ms':0},'motion':{'entry_frames':6,'min_read_frames':15},
   'tts':{'provider':'gemini_interactions_tts','model':'explicit-test-model','voice':'explicit-test-voice','api_key_env':'GEMINI_API_KEY','style':'Calm','max_characters_per_request':1000}}
  self.rows=[{'shot_id':'seed','narration':'Plants need 1.5 liters.'}]
  self.words=[{'word':a,'start':b,'end':e} for a,b,e in [('Plants',.8,1.1),('need',1.2,1.6),('1.5',2,2.6),('liters.',2.8,3.1)]]
  self.audio=self.root/'input.wav';self.audio.write_bytes(wav())
  self.write();self.bind()
 def write(self):
  c.atomic_json(self.root/'audio.project.json',self.cfg);c.atomic_json(self.root/'spans.json',{'spans':self.rows})
 def project(self):self.write();return c.load_project(self.root/'audio.project.json')
 def bind(self):c.atomic_json(self.root/'words.bound.json',{'audio_sha256':c.file_sha(self.audio),'words':self.words})
 def run_import(self):
  pr=self.project();plan=w.make_plan(pr,self.audio);return w.run(pr,self.audio,confirm=plan['consent_sha256'])
 def proposal(self):
  return self.root/self.run_import()['proposal']
 def cloud(self,tts=False):
  self.cfg['alignment']={'provider':'openai_whisper','model':'whisper-1','api_key_env':'OPENAI_API_KEY'};pr=self.project()
  env=self.root/'PRIVATE.env';env.write_text('OPENAI_API_KEY=FAKE_TEST_ONLY\nGEMINI_API_KEY=FAKE_TTS_ONLY\n')
  calls=[]
  def send(url,headers,body):
   calls.append((url,headers,body))
   if 'generativelanguage' in url:return c.canonical({'steps':[{'type':'model_output','content':[{'type':'audio','data':base64.b64encode(wav()).decode()}]}]})
   return c.canonical({'words':self.words})
  if tts:
   self.cfg['alignment']={'provider':'faster_whisper_local','model_path':'models/synthetic'}
   model=self.root/'models/synthetic';model.mkdir(parents=True,exist_ok=True);(model/'fixture.bin').write_bytes(b'SYNTHETIC NOT REAL MODEL')
   pr=self.project()
   adapter=patch.object(p,'local_words',return_value=self.words);adapter.start();self.addCleanup(adapter.stop)
   # This PCM/consent fixture has no real model. Dedicated rc9 tests exercise actual readiness failures.
   ready=patch.object(p,'local_readiness',return_value={'status':'SYNTHETIC_READY_NO_MODEL'});ready.start();self.addCleanup(ready.stop)
  audio=None if tts else self.audio;plan=w.make_plan(pr,audio)
  return pr,env,calls,send,plan,audio
 def host(self):
  host=self.root/'host';base=host/'src/data';base.mkdir(parents=True)
  c.atomic_json(base/'meta.json',{'production_guard_version':'1.0','fps':30,'run_key':'demo-1'})
  c.atomic_json(base/'spans.json',{'spans':[s|{'composition_key':'Plants'} for s in self.rows]})
  c.atomic_json(base/'motion-plan.json',{'run_key':'demo-1','sample_approval':None,'windows':{'Plants':{'local_duration_frames':300,'attention':[{'unchanged':True}]}}})
  c.atomic_json(base/'cinema.json',{'windows':{'Plants':{'transition_in':'cut','transition_frames':0}}})
  return host
