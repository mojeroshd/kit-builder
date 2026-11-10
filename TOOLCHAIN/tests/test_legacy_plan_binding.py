"""Synthetic legacy-provider receipt regression; no network calls."""
import sys, unittest
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'tests'),str(ROOT/'SYSTEM/scripts/python')]
import test_auto_audio_route as F
import front_audio as A, front_cli as CLI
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
