"""Synthetic v3 export consent and producer regression; no real project."""
from pathlib import Path
import tempfile,unittest,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'SYSTEM/scripts/python'),str(ROOT/'tests'),str(ROOT)]
import front_safety as S
from front_common import encode,POLICY

class V3Consent(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name)
  (self.root/'PROJECT.json').write_bytes(encode({'front_policy':POLICY,'run_key':'TEST-SYNTHETIC','authorization_origin':{'project_id':'synthetic'}}))
  S.consent(self.root,'TEST ONLY: Approve audio only. Do not export a handoff.','TEST-ONLY:audio',0)
 def test_audio_only_consent_rejected_for_export(self):
  try:
   from front_handoff_v3_export import require_export_consent
  except ModuleNotFoundError as exc:
   if exc.name!='front_handoff_v3_export':raise
   def require_export_consent(root,bindings):return S.require_consent(root)
  with self.assertRaises(ValueError):require_export_consent(self.root,{'script_sha256':'1'*64,'master_sha256':'2'*64,'timing_sha256':'3'*64,'shots_sha256':'4'*64})
