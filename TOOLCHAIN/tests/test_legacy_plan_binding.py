"""Synthetic legacy-provider receipt regression; no network calls."""
import sys, unittest
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'tests'),str(ROOT/'SYSTEM/scripts/python')]
import test_auto_audio_route as F
import front_audio as A, front_cli as CLI, front_safety as S
from audioflow import providers

class LegacyPlanBinding(unittest.TestCase):
 def setUp(self):
  self.f=F.AutomaticRoute('test_invalid_consent_sends_nothing'); self.f.setUp()
  self.addCleanup(self.f.doCleanups); self.f.ready()
 def test_generic_grant_never_dispatches_automatic_audio(self):
  plan=A.auto_plan(self.f.root,1)
  args=CLI.parser().parse_args(['audio',str(self.f.root),'auto-run','--asr-max-requests','1','--confirm-plan',plan['consent_sha256']])
  with patch.object(providers,'request',side_effect=AssertionError('SYNTHETIC PROVIDER REACHED')) as transport:
   with self.assertRaisesRegex(ValueError,'owner.*plan|plan.*owner'):
    CLI.dispatch(args)
   transport.assert_not_called()

 def test_wrong_plan_receipt_never_dispatches_direct_audio(self):
  plan=A.auto_plan(self.f.root,1);S.consent(self.f.root,'تأیید طرح '+'0'*64,'TEST-ONLY:wrong',0)
  with patch.object(providers,'request',side_effect=AssertionError('SYNTHETIC PROVIDER REACHED')) as transport:
   with self.assertRaisesRegex(ValueError,'owner.*plan|plan.*owner'):A.auto_run(self.f.root,plan['consent_sha256'],1)
   transport.assert_not_called()
 def test_receipt_change_stops_before_second_provider(self):
  plan=A.auto_plan(self.f.root,1);S.consent(self.f.root,'تأیید طرح '+plan['consent_sha256'],'TEST-ONLY:exact',0);self.f.calls=[]
  def send(url,headers,body):
   result=self.f.transport(url,headers,body)
   S.consent(self.f.root,'SYNTHETIC TEST unrelated','TEST-ONLY:changed',0)
   return result
  with self.assertRaisesRegex(ValueError,'owner.*plan|plan.*owner|consent.*changed'):A.auto_run(self.f.root,plan['consent_sha256'],1,send=send)
  self.assertEqual(len(self.f.calls),1)
 def test_generic_grant_never_dispatches_manual_asr(self):
  from audioflow import groq_acquisition as GA
  root=self.f.root;(root/'OWNER_AUDIO').mkdir();(root/'OWNER_AUDIO/narration_master.wav').write_bytes(b'synthetic');(root/'groq.json').write_text('{}')
  expected={'consent_sha256':'1'*64,'fps':30,'frame_tolerance':1}
  with patch.object(A,'asr_plan',return_value=expected),patch.object(GA,'acquire',side_effect=AssertionError('SYNTHETIC ASR REACHED')) as acquire:
   with self.assertRaisesRegex(ValueError,'owner.*plan|plan.*owner'):A.asr_run(root,'OWNER_AUDIO','groq.json',expected['consent_sha256'])
   acquire.assert_not_called()

class LegacyPartialWitness(unittest.TestCase):
 def test_manual_asr_rejects_witnessed_v31_packet_without_receipt(self):
  import front_common as C
  from audioflow import groq_acquisition as GA
  f=F.AutomaticRoute('runTest');f.setUp();self.addCleanup(f.doCleanups);f.ready();root=f.root
  c=C.project(root);packet=root/c['front_draft']['directory']/'OWNER_REVIEW_PACKET.json';doc=C.load(packet);doc['v31_shots']={};C.atomic(packet,C.encode(doc))
  (root/'OWNER_AUDIO').mkdir();(root/'OWNER_AUDIO/narration_master.wav').write_bytes(b'synthetic');(root/'groq.json').write_text('{}')
  expected={'consent_sha256':'1'*64,'fps':30,'frame_tolerance':1};S.consent(root,'تأیید طرح '+expected['consent_sha256'],'TEST-ONLY:exact',0)
  with patch.object(A,'asr_plan',return_value=expected),patch.object(GA,'acquire',side_effect=AssertionError('SYNTHETIC PARTIAL WITNESS REACHED')) as acquire:
   with self.assertRaisesRegex(ValueError,'v31-run'):A.asr_run(root,'OWNER_AUDIO','groq.json',expected['consent_sha256'])
   acquire.assert_not_called()

class LegacyResearchBinding(unittest.TestCase):
 def test_unrelated_quota_grant_never_dispatches_research(self):
  import os,front_research as R,test_front_milestone2 as FM
  f=FM.FrontM2('test_native_round_records_actual_qualification_and_spent_grant');f.setUp();self.addCleanup(f.doCleanups)
  plan=R.plan(f.root,f.research_config())
  S.consent(f.root,'SYNTHETIC unrelated approval','TEST-ONLY:unrelated',plan['reservation_units'])
  with patch.dict(os.environ,{'TEST_ONLY_YOUTUBE_KEY':'FAKE_ONLY'}),patch.object(R.subprocess,'run',side_effect=AssertionError('SYNTHETIC RESEARCH DISPATCH REACHED')) as dispatch:
   with self.assertRaisesRegex(ValueError,'owner.*plan|plan.*owner'):R.run(f.root)
   dispatch.assert_not_called()

 def test_launcher_rechecks_grant_and_plan_before_each_request(self):
  import os,runpy,front_common as C,front_research as R,test_front_milestone2 as FM
  f=FM.FrontM2('test_native_round_records_actual_qualification_and_spent_grant');f.setUp();self.addCleanup(f.doCleanups)
  config=f.research_config();plan=R.plan(f.root,config);file=f.root/'FRONT/RESEARCH_PLAN.json';digest=C.sha(file.read_bytes())
  S.consent(f.root,'تأیید طرح '+digest,'TEST-ONLY:research',plan['reservation_units']);grant=C.sha(C.encode(S.require_consent(f.root)))
  from yt_outlier.api import YouTubeAPI
  launcher=ROOT/'SYSTEM/scripts/python/v31_research_dispatch.py';calls=[]
  def native(*a,**kw):calls.append(1);return {}
  def execute(*a,**kw):
   YouTubeAPI.request(None,'videos',{})
   S.consent(f.root,'SYNTHETIC unrelated','TEST-ONLY:changed',plan['reservation_units'])
   with self.assertRaises(ValueError):YouTubeAPI.request(None,'videos',{})
  with patch.object(YouTubeAPI,'request',side_effect=native),patch.object(__import__('runpy'),'run_module',side_effect=execute),patch.object(sys,'argv',[str(launcher),str(f.root),'--legacy',digest,grant,str(config)]):
   runpy.run_path(str(launcher),run_name='__test__')
  self.assertEqual(calls,[1])
