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
