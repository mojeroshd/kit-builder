#!/usr/bin/env python3
"""Offline synthetic boundary tests; the owner messages below are test fixtures."""
import json, os, shutil, sys, tempfile, unittest
from pathlib import Path
from unittest.mock import patch

REPO = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(REPO / 'scripts'), str(REPO / 'TOOLCHAIN'), str(REPO / 'TOOLCHAIN/SYSTEM/scripts/python')]
from SYSTEM.tests.regression_fixtures import test_state
test_state()
import current_consent as C, front_cli as CLI, front_safety as S
from project_authority import ProjectAuthority

class AuthorityTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
  self.base=Path(self.tmp.name).resolve(); self.root=self.base/'original'
  env=patch.dict(os.environ, {'LEDGER_CHANNEL_DIR':str(self.base/'channel'), 'LEDGER_FRONT_CHECKPOINT_DIR':str(self.base/'checkpoints'), 'LEDGER_FRONT_FAILURE_LOG':str(self.base/'failures.jsonl')})
  env.start(); self.addCleanup(env.stop)
  CLI.init(self.root,'fixture',1)
  master=self.root/'OWNER_AUDIO/narration_master.wav'; master.parent.mkdir(parents=True); master.write_bytes(b'TEST ONLY audio bytes')
  self.archive=Path(S.create(self.root,'manual')['zip'])
  self.decision={'owner_message':'TEST ONLY fixture grant','intent_ref':'fixture:owner-message','quota_units':0}
  S.consent(self.root,self.decision['owner_message'],self.decision['intent_ref'],0)
  _,c=C.project(self.root,True)
  self.payload={'schema':'ledger.owner-authorization.v1','run_key':c['run_key'],'scope':'final-render-consent','artifact_sha256':'a'*64,'record_sha256':'b'*64,'source_inventory_sha256':'c'*64}
  self.proof=C.make(self.payload,self.root,'current-chat:fixture-test-only')
  self.routes=['python3 -B TOOLCHAIN/run.py front v31-shots "$PROJECT"']
 def check(self,root=None,archive=None,decision=None,routes=None,proof=None,payload=None,research_db=None,stage=None):
  return ProjectAuthority(root or self.root).inspect(proof or self.proof,payload or self.payload,decision or self.decision,archive or self.archive,self.routes if routes is None else routes,research_db=research_db,**({"stage":stage} if stage else {}))
 def test_relocated_and_restored(self):
  moved=self.base/'moved';shutil.copytree(self.root,moved)
  self.assertEqual(self.check(moved)['checkpoint']['master'],'verified')
  restored=self.base/'restored';S.restore(self.archive,restored)
  with self.assertRaises((ValueError,OSError)): self.check(restored)
  S.consent(restored,self.decision['owner_message'],self.decision['intent_ref'],0)
  self.assertEqual(self.check(restored)['checkpoint']['master'],'verified')
 def test_rejects_wrong_decision_payload_and_route(self):
  for kwargs in ({'decision':{**self.decision,'quota_units':1}}, {'payload':{**self.payload,'artifact_sha256':'d'*64}}, {'routes':['python3 -B TOOLCHAIN/run.py front removed "$PROJECT"']}, {'routes':[]}):
   with self.subTest(kwargs=kwargs), self.assertRaises(ValueError): self.check(**kwargs)
 def test_rejects_foreign_checkpoint_and_unbound_master(self):
  other=self.base/'other';CLI.init(other,'foreign',2);master=other/'OWNER_AUDIO/narration_master.wav';master.parent.mkdir(parents=True);master.write_bytes(b'other')
  foreign=Path(S.create(other,'manual')['zip'])
  with self.assertRaises(ValueError):self.check(archive=foreign)
  master=self.root/'OWNER_AUDIO/narration_master.wav';master.unlink()
  no_master=Path(S.create(self.root,'manual')['zip'])
  with self.assertRaises(ValueError):self.check(archive=no_master)
 def test_pre_audio_rejects_master_lock_and_listening(self):
  with self.assertRaises(ValueError): self.check(stage='pre_audio')
  (self.root/'OWNER_AUDIO/narration_master.wav').unlink()
  with self.assertRaises(ValueError): self.check(stage='pre_audio')  # archived master, live master removed
  clean=Path(S.create(self.root,'review')['zip'])
  with self.assertRaisesRegex(ValueError,'Checkpoint lacks a verified recognized embedded master'): self.check(archive=clean)
  self.assertEqual(self.check(archive=clean,stage='pre_audio')['checkpoint']['master'],'absent (pre-audio)')
  for rel in ('FRONT/draft/script.text-lock.json','FRONT/v31-text-approval-test/receipt.json','FRONT/v31-listening-receipts/test/receipt.json','audio/LISTENING_CHECKPOINTS.json','04_REMOTION_EPISODE/out/owner-listening/RECORD.json','FRONT/auto-work/audio-lock.json'):
   with self.subTest(rel=rel):
    path=self.root/rel;path.parent.mkdir(parents=True,exist_ok=True);path.write_text('{}')
    archive=Path(S.create(self.root,'review')['zip']) if 'audio-lock' not in rel else clean
    with self.assertRaises(ValueError): self.check(archive=archive,stage='pre_audio')
    path.unlink()
    if archive != clean:
     with self.assertRaises(ValueError): self.check(archive=archive,stage='pre_audio')
  with self.assertRaises(ValueError): self.check(archive=clean,stage='invalid')
  for kwargs in ({'decision':{**self.decision,'quota_units':1}}, {'payload':{**self.payload,'artifact_sha256':'d'*64}}, {'routes':['python3 -B TOOLCHAIN/run.py front removed "$PROJECT"']}):
   with self.subTest(kwargs=kwargs), self.assertRaises(ValueError): self.check(archive=clean,stage='pre_audio',**kwargs)
 def test_real_r4_pre_audio_checkpoint(self):
  config=os.environ.get('PROJECT_AUTHORITY_REAL_FIXTURE')
  if not config: self.skipTest('Set PROJECT_AUTHORITY_REAL_FIXTURE to private real R4 fixture JSON')
  data=json.loads(Path(config).read_text())
  obj=ProjectAuthority(data['root'])
  args=(data['proof'],data['payload'],data['decision'],data['archive'],data['routes'])
  with self.assertRaisesRegex(ValueError,'Checkpoint lacks a verified recognized embedded master'): obj.inspect(*args,research_db=data['research_db'])
  self.assertEqual(obj.inspect(*args,research_db=data['research_db'],stage='pre_audio')['checkpoint']['master'],'absent (pre-audio)')
  with self.assertRaises(ValueError): obj.inspect(*args,stage='pre_audio')
  with self.assertRaises(ValueError): obj.inspect(*args,research_db=self.archive,stage='pre_audio')
 def test_corrupt_checkpoint_fails_closed(self):
  broken=self.base/'broken.zip'; broken.write_bytes(self.archive.read_bytes()[:100])
  with self.assertRaises(ValueError):self.check(archive=broken)
 def test_detached_research_archive_required_and_hash_bound(self):
  (self.root/'research.db').write_bytes(b'TEST ONLY database bytes')
  result=S.create(self.root,'manual'); archive=Path(result['zip'])
  db=archive.parent/result['research_archive']['filename']
  with self.assertRaises(ValueError):self.check(archive=archive)
  wrong=self.base/'wrong-db.zip';wrong.write_bytes(b'wrong')
  with self.assertRaises(ValueError):self.check(archive=archive,research_db=wrong)
  self.assertEqual(self.check(archive=archive,research_db=db)['checkpoint']['research_db_files'],1)
 def test_scoped_grants_not_operations(self):
  S.restore_check_consent(self.root,'TEST ONLY','fixture:restore')
  with self.assertRaises(ValueError):self.check()

if __name__=='__main__':unittest.main()
