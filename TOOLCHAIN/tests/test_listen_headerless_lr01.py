"""LR01 source-only synthetic receipt routing; never actual hearing or media acceptance."""
import contextlib,copy,hashlib,io,json,socket,subprocess,sys,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
R=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(R/'tests'),str(R/'SYSTEM/scripts/python'),str(R/'SYSTEM/scripts/python/production'),str(R)]
import script_locks as L, adaptive_duration as D
import test_adaptive_duration_v17 as adaptive_fixtures  # helper module, not a discovered TestCase

class HeaderlessListen(unittest.TestCase):
 def setUp(self):
  self.f=adaptive_fixtures.AdaptiveDuration('runTest');self.f.setUp();self.addCleanup(self.f.doCleanups);self.f.author(100)
  self.root=self.f.root;self.script=self.f.script
  raw=self.script.read_text().replace('Run Key: SYNTHETIC-NOT-A-REAL-EPISODE','Run Key: RUN-20261028-synthetic-e1').replace('Status: DRAFT','Status: DRAFT\nSpoken SHA-256: PENDING')
  raw=raw[:raw.index('#### TRANSCRIPT\n')+len('#### TRANSCRIPT\n')]+' '.join(['Payment changes control under these synthetic rules for testing only.']*10)+'\n'
  self.script.write_text(raw);self.rebind_fixture();self.make_receipt()
 def rebind_fixture(self):
  self.spoken=D.parser().spoken_fingerprint(D.parser().read_script(self.script))
  self.script.write_text(self.script.read_text().replace('Spoken SHA-256: PENDING','Spoken SHA-256: '+self.spoken))
  self.f.plan['script_content_sha256']=L.content_sha(self.script);self.f.plan['spoken_sha256']=self.spoken;self.f.save();self.f.lock()
 def make_receipt(self):
  self.folder=self.root/'reviews/listen';self.folder.mkdir(parents=True,exist_ok=True)
  refs={}
  for name,raw in [('audio',b'SYNTHETIC audio identity fixture; not playable or actual listening'),('review_report',b'SYNTHETIC declared report, not real review'),('synthesis_settings',b'{"synthetic": true}')]:
   p=self.folder/name;p.write_bytes(raw);refs[name]={'path':name,'sha256':L.sha(p)}
  self.doc={'schema':'time-and-ledger.prelisten.v1','method':'AI-mediated audio review','script_sha256':L.sha(self.script),'scope':'full_script','coverage_complete':True,'human_listening_claimed':False,'reviewer':'SYNTHETIC','audio_capable_tool':'SYNTHETIC','model_id':'SYNTHETIC','english_result':'Synthetic test only, no actual audio reviewed','owner_summary_fa':'فقط آزمون مصنوعی؛ نه شنود واقعی','review_round':'primary','findings':[],**refs}
  for k in ['structural_checks_passed','factual_checks_passed','narrative_review_completed','actual_audio_reviewed','owner_acceptance']:self.doc[k]=True
  self.receipt=self.folder/'receipt.json';self.save();self.relative='reviews/listen/receipt.json'
 def save(self):self.receipt.write_text(json.dumps(self.doc))
 def create(self):return L.listen_lock(self.script,self.spoken,self.relative)
 def verify(self,**kwargs):return L.listen_lock(self.script,self.spoken,**kwargs)
 def snapshot(self):return {p.name:p.read_bytes() for p in [self.script,self.script.with_suffix('.text-lock.json'),D.plan_path(self.script)]}
 def marked(self,line=None):
  self.script.write_text(self.script.read_text().replace('Status: DRAFT','Status: DRAFT\n'+(line if line is not None else 'Listen-pass done: '+self.relative)))
  self.rebind_fixture();self.doc['script_sha256']=L.sha(self.script);self.save()
 def test_headerless_roundtrip_preserves_source_B_and_plan(self):
  before=self.snapshot();self.create();self.verify(audio_sha256=self.doc['audio']['sha256']);self.assertEqual(before,self.snapshot());self.assertEqual(json.loads(self.script.with_suffix('.listen-lock.json').read_text())['evidence_binding'],'explicit-receipt@1')
 def test_without_explicit_receipt_and_lock_no_creation(self):
  with self.assertRaises((ValueError,OSError)):self.verify()
  self.assertFalse(self.script.with_suffix('.listen-lock.json').exists())
 def test_forged_locator_does_not_replace_full_validation(self):
  target=self.script.with_suffix('.listen-lock.json');target.write_text(json.dumps({'evidence_binding':'explicit-receipt@1','receipt':{'file':self.relative}}));self.doc['owner_acceptance']=False;self.save()
  with self.assertRaisesRegex(ValueError,'owner_acceptance'):self.verify()
 def test_invalid_or_unversioned_state_rejected(self):
  self.create();target=self.script.with_suffix('.listen-lock.json');good=target.read_text()
  for value in [[],{}, {'receipt':{'file':self.relative}}, {'evidence_binding':'unknown','receipt':{'file':self.relative}}, {'evidence_binding':'explicit-receipt@1','receipt':None}]:
   with self.subTest(value=value):
    target.write_text(json.dumps(value))
    with self.assertRaises(ValueError):self.verify()
  target.write_text(good)
 def test_corrupt_state_rejected(self):
  self.create();self.script.with_suffix('.listen-lock.json').write_text('{')
  with self.assertRaises(ValueError):self.verify()
 def test_missing_or_changed_artifacts_rejected(self):
  self.create()
  for key in ['audio','review_report','synthesis_settings']:
   p=self.folder/key;before=p.read_bytes()
   with self.subTest(key=key):
    p.write_bytes(before+b'changed')
    with self.assertRaises(ValueError):self.verify()
    p.unlink()
    with self.assertRaises(ValueError):self.verify()
    p.write_bytes(before)
 def test_receipt_changes_invalidate_existing_lock_even_if_still_valid(self):
  self.create();self.doc['english_result']+=' changed';self.save()
  with self.assertRaisesRegex(ValueError,'stale'):self.verify()
 def test_wrong_consumed_audio_refused_without_lock_write(self):
  with self.assertRaisesRegex(ValueError,'consumed master'):L.listen_lock(self.script,self.spoken,self.relative,audio_sha256='0'*64)
  self.assertFalse(self.script.with_suffix('.listen-lock.json').exists())
 def test_missing_required_declarations_never_pass(self):
  for key in ['owner_acceptance','actual_audio_reviewed','coverage_complete','model_id','human_listening_claimed']:
   old=self.doc[key];self.doc[key]=None;self.save()
   with self.subTest(key=key):
    with self.assertRaises(ValueError):self.create()
    self.assertFalse(self.script.with_suffix('.listen-lock.json').exists())
   self.doc[key]=old;self.save()
 def test_material_findings_unresolved_block(self):
  for severity in ['BLOCKING','REQUIRED']:
   self.doc['findings']=[{'severity':severity,'resolved':False}];self.save()
   with self.assertRaisesRegex(ValueError,'unresolved'):self.create()
 def test_text_change_invalidates_all(self):
  self.create();self.script.write_text(self.script.read_text().replace('Payment','Changed',1))
  with self.assertRaises(ValueError):self.verify()
 def test_plan_change_invalidates_B(self):
  self.create();self.f.plan['runtime_reason']='Changed synthetic decision';self.f.save()
  with self.assertRaises(ValueError):self.verify()
 def test_B_mutation_rejected(self):
  self.create();(self.root/'audit.json').write_text('{}')
  with self.assertRaises(ValueError):self.verify()
 def test_unsafe_explicit_receipt_paths_rejected(self):
  for name in ['../receipt.json',str(self.receipt),'reviews\\listen\\receipt.json','',None]:
   with self.subTest(name=name):
    with self.assertRaises((ValueError,OSError)):L.listen_lock(self.script,self.spoken,name)
 def test_symlink_receipt_and_artifact_rejected(self):
  alias=self.folder/'link.json';alias.symlink_to(self.receipt)
  with self.assertRaises(ValueError):L.listen_lock(self.script,self.spoken,'reviews/listen/link.json')
  artifact=self.folder/'audio';b=artifact.read_bytes();artifact.unlink();other=self.folder/'original';other.write_bytes(b);artifact.symlink_to(other)
  with self.assertRaises(ValueError):self.create()
 def test_symlink_lock_rejected(self):
  other=self.root/'other.json';other.write_text('{}');self.script.with_suffix('.listen-lock.json').symlink_to(other)
  with self.assertRaisesRegex(ValueError,'symlink'):self.create()
 def test_traversal_in_saved_locator_rejected(self):
  self.create();target=self.script.with_suffix('.listen-lock.json');d=json.loads(target.read_text());d['receipt']['file']='../out.json';target.write_text(json.dumps(d))
  with self.assertRaises(ValueError):self.verify()
 def test_marked_legacy_state_shape_unchanged(self):
  self.marked();before=self.snapshot();self.create();self.verify();self.assertEqual(before,self.snapshot());self.assertNotIn('evidence_binding',json.loads(self.script.with_suffix('.listen-lock.json').read_text()))
 def test_empty_whitespace_duplicate_and_bad_markers_do_not_fallback(self):
  original=self.script.read_text()
  for line in ['Listen-pass done:','Listen-pass done:   ','Listen-pass done: missing.json','Listen-pass done: '+self.relative+'\nListen-pass done: '+self.relative]:
   self.script.write_text(original);self.marked(line)
   with self.subTest(line=line):
    with self.assertRaises(ValueError):self.create()
 def test_marked_mismatching_receipt_rejected(self):
  self.marked();other=self.folder/'other.json';other.write_bytes(self.receipt.read_bytes())
  with self.assertRaisesRegex(ValueError,'differ'):L.listen_lock(self.script,self.spoken,'reviews/listen/other.json')
 def test_human_route_keeps_original_full_evidence_requirements(self):
  self.doc={'schema':'time-and-ledger.listen.v1','method':'HUMAN','scope':'full_script','result':'PASS','coverage_complete':True,'reviewer_id':'SYNTHETIC only','limitations':'Synthetic, not real hearing','script_sha256':L.sha(self.script),'findings':[],'audio':self.doc['audio']};self.save();self.create();self.verify();self.doc['coverage_complete']=False;self.save()
  with self.assertRaises(ValueError):self.verify()
 def test_atomic_failure_leaves_no_lock_and_no_source_change(self):
  before=self.snapshot()
  with patch('project_workflow.atomic',side_effect=OSError('SYNTHETIC write failure')):
   with self.assertRaises(OSError):self.create()
  self.assertFalse(self.script.with_suffix('.listen-lock.json').exists());self.assertEqual(before,self.snapshot())
 def test_native_text_stamp_headerless_in_process(self):
  # The split canonical check.py expects its generated adjacent config. Supply
  # the real unchanged canonical LIMITS; no fixture thresholds are relaxed.
  import parse as P
  original_limits=P.limits
  with patch.object(P,'limits',side_effect=lambda path=None:original_limits(path or str(R/'SYSTEM/config/shared/LIMITS.json'))):
   import check as C
  (self.root/'00_PLAN.md').write_text('## DECISIONS\nAI-mediated PRELISTEN\n')
  before=self.snapshot()
  with patch.object(sys,'argv',['check.py','text',str(self.script),'--stamp','--listen-review',self.relative,'--report-dir',str(self.root/'reports')]),contextlib.redirect_stdout(io.StringIO()):
   try:C.main()
   except SystemExit as e:self.assertEqual(e.code,0)
  self.assertTrue(self.script.with_suffix('.listen-lock.json').is_file());self.assertEqual(before,self.snapshot());self.verify()

if __name__=='__main__':unittest.main()
