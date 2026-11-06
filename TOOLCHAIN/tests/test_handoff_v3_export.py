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

class V3SyntheticExport(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  import test_front_milestone2
  cls.fixture=test_front_milestone2.FrontM2('runTest')
  cls.fixture.setUp()
  cls.addClassCleanup(cls.fixture.doCleanups)
  cls.fixture.complete_owner_timing()
 def setUp(self):
  import shutil
  self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
  self.base=Path(self.tmp.name);self.root=self.base/'project';shutil.copytree(self.fixture.root,self.root)
  from front_common import project
  self.ledger=project(self.root)['front_handoff_ledger']['file']
  self.out=self.base/'out'
 def grant(self):
  from front_handoff_v3_export import inspect_bindings,record_consent
  b=inspect_bindings(self.root,self.ledger)
  record_consent(self.root,b,'TEST ONLY: approve v3 export for these exact hashes','TEST-ONLY:export',self.ledger)
  return b
 def export(self):
  from front_handoff_v3_export import export
  return export(self.root,self.out,self.ledger)
 def inventory(self):
  from front_common import sha
  return {p.relative_to(self.root).as_posix():sha(p.read_bytes()) for p in self.root.rglob('*') if p.is_file()}
 def reject_without_writes(self):
  from unittest.mock import patch
  before=self.inventory()
  with patch('tempfile.TemporaryDirectory',side_effect=AssertionError('verification wrote before gate')):
   with self.assertRaises((ValueError,OSError)):self.export()
  self.assertFalse(self.out.exists());self.assertEqual(before,self.inventory())
 def test_export_verify_determinism_and_catalogue_excluded(self):
  import zipfile
  from front_handoff_v3_export import export
  from front_handoff_verify import verify_bundle
  (self.root/'PLATE_CATALOG.txt').write_text('TEST ONLY: never include this')
  self.grant();a=self.export();b=export(self.root,self.base/'out2',self.ledger)
  self.assertEqual(Path(a['archive']).read_bytes(),Path(b['archive']).read_bytes())
  self.assertEqual(verify_bundle(a['archive'])['files'],7)
  self.assertEqual((self.out/'CHECKSUMS.sha256').read_text(),a['zip_sha256']+'  HANDOFF_V3.zip\n')
  with zipfile.ZipFile(a['archive']) as z:
   self.assertNotIn('PLATE_CATALOG.txt',z.namelist());self.assertEqual(len(z.namelist()),7)
   self.assertTrue(all(i.date_time==(1980,1,1,0,0,0) for i in z.infolist()))
  self.assertEqual(self.export()['action'],'NOOP')
 def test_no_text_lock_fails_before_write(self):
  from front_common import load
  self.grant();script=load(self.root/'AUDIO_HANDOFF/NARRATION_EXPORT.json')['script_file'];(self.root/script).with_suffix('.text-lock.json').unlink();self.reject_without_writes()
 def test_timing_not_accepted_fails_before_write(self):
  import json
  self.grant();p=self.root/'STATE.json';d=json.loads(p.read_text());d['state']='LISTENING_REVIEW_PENDING';p.write_bytes(encode(d));self.reject_without_writes()
 def test_bad_timing_seal_fails_before_write(self):
  import json
  self.grant();p=self.root/'STATE.json';d=json.loads(p.read_text());d['seal']='0'*64;p.write_bytes(encode(d));self.reject_without_writes()
 def test_listening_not_confirmed_fails_before_write(self):
  import hashlib,json
  self.grant();state=self.root/'STATE.json';d=json.loads(state.read_text())
  from front_common import project,sha
  rel=project(self.root)['host']+'/out/owner-listening/RECORD.json';p=self.root/rel;r=json.loads(p.read_text());r['status']='PENDING';p.write_bytes(encode(r))
  if rel in d['evidence']:d['evidence'][rel]=sha(p.read_bytes())
  unsigned={k:v for k,v in d.items() if k!='seal'};d['seal']=hashlib.sha256(json.dumps(unsigned,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest();state.write_bytes(encode(d))
  self.reject_without_writes()
 def test_no_general_consent_fails_before_write(self):
  self.grant();(self.root/'.front-runtime/CONSENT.json').unlink();self.reject_without_writes()
 def test_no_scoped_consent_fails_before_write(self):self.reject_without_writes()
 def test_wrong_scope_fails_before_write(self):
  import json
  from front_handoff_v3_export import CONSENT
  self.grant();p=self.root/CONSENT;d=json.loads(p.read_text());d['scope']='audio';p.write_bytes(encode(d));self.reject_without_writes()
 def test_every_wrong_input_hash_fails_before_write(self):
  import json
  from front_handoff_v3_export import CONSENT
  self.grant();p=self.root/CONSENT;original=json.loads(p.read_text())
  for key in original['bindings']:
   with self.subTest(key=key):
    d=json.loads(json.dumps(original));d['bindings'][key]='f'*64;p.write_bytes(encode(d));self.reject_without_writes()
 def test_record_rejects_unapproved_hashes(self):
  from front_handoff_v3_export import inspect_bindings,record_consent,CONSENT
  b=inspect_bindings(self.root,self.ledger);b['timing_sha256']='f'*64
  with self.assertRaisesRegex(ValueError,'Approved hashes'):record_consent(self.root,b,'TEST ONLY','TEST-ONLY:bad',self.ledger)
  self.assertFalse((self.root/CONSENT).exists())

if __name__=='__main__':unittest.main()
