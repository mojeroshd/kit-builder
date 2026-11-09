"""Synthetic tests for a v3.1 pre-lock shot witness; no provider calls."""
import unittest
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'tests'),str(ROOT/'SYSTEM/scripts/python')]
import front_common as C

class TextShotReview(unittest.TestCase):
 def setUp(self):
  import test_front_milestone2 as F, front_text as T
  self.f=F.FrontM2('test_init_only_identity_empty_project');self.f.setUp();self.addCleanup(self.f.doCleanups)
  self.root=self.f.root;self.spec=F.draft_spec();self.f.ledger()
  rows=[q for b in self.spec['beats'] for chunk in b['chunks'] for q in chunk]
  for i,row in enumerate(rows): row['text']=row['text'].replace('authority','authority'+str(i))
  self.visual=self.root/'DRAFT_SCRIPT_v2.md';self.visual.write_text('\n'.join(r['text']+' [cause_chain]' for r in rows)+'\n')
  T.draft(self.root,self.f.file('draft-shots.json',self.spec))
 def prepare(self):
  import front_cli as CLI
  return CLI.dispatch(CLI.parser().parse_args(['v31-shots',str(self.root)]))
 def locked(self):
  import front_text as T,front_research as R
  from unittest.mock import patch
  self.prepare();T.record_review(self.root,self.f.answer())
  with patch.object(R,'require_research',return_value={'TEST_ONLY':True}):T.lock(self.root)
 def test_packet_shows_and_binds_shots(self):
  import v31_gate_receipts as V
  self.locked();c=C.project(self.root);packet=C.load(self.root/c['front_draft']['directory']/'OWNER_REVIEW_PACKET.json')
  import front_research as R
  from unittest.mock import patch
  with patch.object(R,'require_research',return_value={'TEST_ONLY':True}):receipt=V.verify_shot_review(self.root)
  self.assertEqual(len(packet['v31_shots']['shots']),14)
  self.assertEqual(receipt['shots_sha256'],C.sha(C.encode(packet['v31_shots'])))
  self.assertEqual(receipt['owner_message'],C.load(self.root/c['front_review']['file'])['answer']['owner_message'])
 def test_changed_shot_after_lock_is_refused(self):
  import v31_gate_receipts as V
  self.locked();self.visual.write_text(self.visual.read_text().replace('[cause_chain]','[changed]',1))
  with self.assertRaises(ValueError):V.verify_shot_review(self.root)
 def test_cli_text_lock_writes_shot_receipt(self):
  import front_cli as CLI,front_text as T,front_research as R
  from unittest.mock import patch
  self.prepare();T.record_review(self.root,self.f.answer())
  with patch.object(R,'require_research',return_value={'TEST_ONLY':True}):
   result=CLI.dispatch(CLI.parser().parse_args(['text-lock',str(self.root)]))
   receipt=C.load(self.root/result['v31_shot_receipt']['file'])
  self.assertEqual(receipt['shots_sha256'],result['v31_shot_receipt']['shots_sha256'])
 def test_returned_text_lock_checkpoint_contains_shot_receipt(self):
  import front_cli as CLI,front_text as T,front_research as R,zipfile
  from unittest.mock import patch
  self.prepare();T.record_review(self.root,self.f.answer())
  with patch.object(R,'require_research',return_value={'TEST_ONLY':True}):
   result=CLI.dispatch(CLI.parser().parse_args(['text-lock',str(self.root)]))
  with zipfile.ZipFile(result['checkpoint']['zip']) as archive:
   self.assertEqual(archive.read('PROJECT/'+result['v31_shot_receipt']['file']), (self.root/result['v31_shot_receipt']['file']).read_bytes())
 def test_receipt_cannot_be_created_inside_git_checkout(self):
  (self.root/'.git').mkdir()
  with self.assertRaisesRegex(ValueError,'outside Git checkouts'):self.prepare()
 def test_missing_visual_intent_refused(self):
  self.visual.write_text(self.visual.read_text().replace('[cause_chain]','[none]',1))
  with self.assertRaises(ValueError):self.prepare()
 def test_cannot_attach_shots_after_owner_review(self):
  import front_text as T
  T.record_review(self.root,self.f.answer())
  with self.assertRaises(ValueError):self.prepare()

 def test_changed_shot_before_lock_is_refused_without_lock(self):
  import front_cli as CLI,front_text as T,front_research as R
  from unittest.mock import patch
  self.prepare();T.record_review(self.root,self.f.answer())
  self.visual.write_text(self.visual.read_text().replace('[cause_chain]','[changed]',1))
  with patch.object(R,'require_research',return_value={'TEST_ONLY':True}):
   with self.assertRaises(ValueError):CLI.dispatch(CLI.parser().parse_args(['text-lock',str(self.root)]))
  c=C.project(self.root)
  self.assertFalse((self.root/c['front_draft']['directory']/'script.text-lock.json').exists())

if __name__ == '__main__': unittest.main()
