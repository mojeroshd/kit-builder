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
 def test_correct_scope_and_input_accepted(self):
  from front_handoff_v3_export import _record_scope,require_export_consent
  b=self.bindings();_record_scope(self.root,b,'TEST ONLY explicit v3 export','TEST-ONLY:export');self.assertEqual(require_export_consent(self.root,b)['scope'],'handoff-export-v3')
 def bindings(self):return {'script_sha256':'1'*64,'master_sha256':'2'*64,'timing_sha256':'3'*64,'shots_sha256':'4'*64}
 def test_wrong_scope_rejected(self):
  from front_handoff_v3_export import _record_scope,require_export_consent,CONSENT
  import json
  b=self.bindings();_record_scope(self.root,b,'TEST ONLY','TEST-ONLY:export');p=self.root/CONSENT;d=json.loads(p.read_text());d['scope']='audio';p.write_bytes(encode(d))
  with self.assertRaises(ValueError):require_export_consent(self.root,b)
 def test_wrong_hash_rejected(self):
  from front_handoff_v3_export import _record_scope,require_export_consent
  b=self.bindings();_record_scope(self.root,b,'TEST ONLY','TEST-ONLY:export');b['timing_sha256']='f'*64
  with self.assertRaises(ValueError):require_export_consent(self.root,b)
 def test_generic_grant_change_invalidates_scoped_record(self):
  from front_handoff_v3_export import _record_scope,require_export_consent
  b=self.bindings();_record_scope(self.root,b,'TEST ONLY','TEST-ONLY:export');S.consent(self.root,'TEST ONLY new consent','TEST-ONLY:new',0)
  with self.assertRaises(ValueError):require_export_consent(self.root,b)
