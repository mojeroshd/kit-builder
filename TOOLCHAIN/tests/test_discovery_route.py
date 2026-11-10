"""Synthetic pre-topic discovery route checks; never contact a provider."""
import runpy, sys, unittest
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'tests'),str(ROOT/'SYSTEM/scripts/python')]
import front_common as C, front_cli as CLI, front_research as R, front_safety as S

class DiscoveryRoute(unittest.TestCase):
 def setUp(self):
  import test_front_milestone2 as F
  self.f=F.FrontM2('test_init_only_identity_empty_project');self.f.setUp();self.addCleanup(self.f.doCleanups);self.root=self.f.root
  project=C.project(self.root);project['front_gate_model']='v31';C.atomic(self.root/'PROJECT.json',C.encode(project))
  self.cfg=self.f.research_config()
  import yaml
  cfg=yaml.safe_load(self.cfg.read_text());cfg['runtime']['max_retries']=0;cfg['language']['enable_caption_language']=False;self.cfg.write_text(yaml.safe_dump(cfg))
  S.consent(self.root,'TEST ONLY metadata discovery consent','TEST-ONLY:discovery',0)
 def test_unbound_run_refused(self):
  with patch.object(R.subprocess,'run',side_effect=AssertionError('dispatch')) as send:
   with self.assertRaises(ValueError): R.run(self.root,discovery_plan='0'*64)
   send.assert_not_called()
 def test_changed_plan_refused_before_dispatch(self):
  plan=R.discovery_plan(self.root,self.cfg);p=self.root/'FRONT/DISCOVERY_PLAN.json';p.write_bytes(p.read_bytes()+b' ')
  with patch.object(R.subprocess,'run',side_effect=AssertionError('dispatch')) as send:
   with self.assertRaises(ValueError): R.run(self.root,discovery_plan=plan['discovery_plan_sha256'])
   send.assert_not_called()
 def test_exceeded_cap_refused_offline(self):
  import yaml
  cfg=yaml.safe_load(self.cfg.read_text());cfg['quota']['search_daily_limit']=101;self.cfg.write_text(yaml.safe_dump(cfg))
  with self.assertRaisesRegex(ValueError,'cap'): R.discovery_plan(self.root,self.cfg)
 def test_dispatcher_refuses_comments_and_captions(self):
  plan=R.discovery_plan(self.root,self.cfg);R.tool()
  from yt_outlier.api import YouTubeAPI
  calls=[]
  def native(*a,**k):calls.append(a[1]);return {}
  def execute(*a,**k):
   YouTubeAPI.request(None,'videos',{})
   for endpoint in ('commentThreads','comments','captions'):
    with self.assertRaises(ValueError): YouTubeAPI.request(None,endpoint,{})
  launcher=ROOT/'SYSTEM/scripts/python/v31_research_dispatch.py'
  with patch.object(YouTubeAPI,'request',side_effect=native),patch.object(runpy,'run_module',side_effect=execute),patch.object(sys,'argv',[str(launcher),str(self.root),'--discovery',plan['discovery_plan_sha256'],C.sha(C.encode(S.require_consent(self.root))),str(self.cfg)]):
   runpy.run_path(str(launcher),run_name='__test__')
  self.assertEqual(calls,['videos'])

 def test_retry_and_caption_configuration_refused(self):
  import yaml
  for field in ('retries','captions'):
   original=self.cfg.read_bytes();cfg=yaml.safe_load(original)
   if field=='retries':cfg['runtime']['max_retries']=1
   else:cfg['language']['enable_caption_language']=True
   self.cfg.write_text(yaml.safe_dump(cfg))
   with self.subTest(field=field),self.assertRaises(ValueError):R.discovery_plan(self.root,self.cfg)
   self.cfg.write_bytes(original)
 def test_bound_run_dispatches_once_and_refuses_retry(self):
  import contextlib,sqlite3,subprocess,os
  plan=R.discovery_plan(self.root,self.cfg);calls=[]
  def fake(*args,**kwargs):
   calls.append(args[0])
   with contextlib.closing(sqlite3.connect(self.root/'research.db')) as con:
    con.execute("INSERT INTO runs(created_at,updated_at,status,stage,config_json) VALUES('test','test','completed','done','{}')");con.commit()
   return subprocess.CompletedProcess(args,0,'TEST ONLY','')
  with patch.dict(os.environ,{'TEST_ONLY_YOUTUBE_KEY':'TEST_ONLY'}),patch.object(R.subprocess,'run',side_effect=fake):
   result=R.run(self.root,discovery_plan=plan['discovery_plan_sha256']);self.assertEqual(result['status'],'completed')
   with self.assertRaisesRegex(ValueError,'already attempted'):R.run(self.root,discovery_plan=plan['discovery_plan_sha256'])
  self.assertEqual(len(calls),1);self.assertIn('--discovery',calls[0])
 def test_changed_config_or_epoch_refused(self):
  plan=R.discovery_plan(self.root,self.cfg)
  for p in (self.cfg,self.root/'.front-runtime/EPOCH.json'):
   raw=p.read_bytes();p.write_bytes(raw+b' ')
   try:
    with self.subTest(path=p.name),self.assertRaises(ValueError):R.require_discovery(self.root,plan['discovery_plan_sha256'])
   finally:p.write_bytes(raw)
 def test_changed_consent_stops_next_request(self):
  plan=R.discovery_plan(self.root,self.cfg);R.tool()
  from yt_outlier.api import YouTubeAPI
  launcher=ROOT/'SYSTEM/scripts/python/v31_research_dispatch.py';grant=C.sha(C.encode(S.require_consent(self.root)));calls=[]
  def native(*a,**k):calls.append(1);return {}
  def execute(*a,**k):
   YouTubeAPI.request(None,'search',{})
   S.consent(self.root,'TEST ONLY different grant','TEST-ONLY:other',0)
   with self.assertRaisesRegex(ValueError,'consent changed'):YouTubeAPI.request(None,'search',{})
  with patch.object(YouTubeAPI,'request',side_effect=native),patch.object(runpy,'run_module',side_effect=execute),patch.object(sys,'argv',[str(launcher),str(self.root),'--discovery',plan['discovery_plan_sha256'],grant,str(self.cfg)]):runpy.run_path(str(launcher),run_name='__test__')
  self.assertEqual(calls,[1])

 def test_cli_plans_in_fresh_process(self):
  import subprocess,os
  guard=self.f.base/'network-guard';guard.mkdir();(guard/'sitecustomize.py').write_text("import socket\ndef denied(*a,**k): raise RuntimeError('Discovery tests forbid network')\nsocket.socket.connect=denied\nsocket.socket.connect_ex=denied\nsocket.create_connection=denied\nsocket.getaddrinfo=denied\n")
  env={k:v for k,v in os.environ.items() if k!='PYTHONPATH'};env['PYTHONPATH']=str(guard)
  r=subprocess.run([sys.executable,'-B',str(ROOT/'run.py'),'front','research','discovery-plan',str(self.root),'--config',str(self.cfg)],cwd=ROOT.parent,env=env,text=True,capture_output=True)
  self.assertEqual(r.returncode,0,r.stdout+r.stderr)
  self.assertTrue((self.root/'FRONT/DISCOVERY_PLAN.json').is_file())

if __name__=='__main__': unittest.main()
