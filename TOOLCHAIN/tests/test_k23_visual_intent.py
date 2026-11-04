"""K23: word-exact recipe alignment, explicit gaps and bounded dry-run consent."""
from pathlib import Path
import json,sys,tempfile,unittest
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'SYSTEM/scripts/python'),str(ROOT)]
from fixture_support import project_fixture
import front_handoff_v2 as H
import front_safety as S
from handoff_contract import validate

class VisualIntent(unittest.TestCase):
 def setUp(self):
  self.sentences=[{'sentence_id':'S1','text':'First sentence.'},{'sentence_id':'S2','text':'Second sentence.'}]
  self.draft=b'# Draft\n\nFirst sentence. [amount_reveal]\n\nSecond sentence.\n'
 def test_each_span_has_visual_intent(self):
  spans=[{'shot_id':'A','narration':'First sentence.'},{'shot_id':'B','narration':'Second sentence.'}]
  shots=[{'shot_id':'A','visual_intent':'amount_reveal'},{'shot_id':'B','visual_intent':'none'}]
  self.assertEqual(len(shots),len(spans));self.assertTrue(H.validate_visual_intents(self.sentences,shots,self.draft))
  self.assertEqual(H.visual_intents(self.sentences,self.draft),['amount_reveal','none'])
  self.assertEqual(H.visual_intents(self.sentences,None),['none','none'])
 def test_missing_field_is_rejected(self):
  with self.assertRaisesRegex(ValueError,'missing or changed'):
   H.validate_visual_intents(self.sentences,[{'visual_intent':'amount_reveal'},{}],self.draft)
 def test_recipe_marker_not_reaching_handoff_is_rejected(self):
  with self.assertRaisesRegex(ValueError,'missing or changed'):
   H.validate_visual_intents(self.sentences,[{'visual_intent':'none'},{'visual_intent':'none'}],self.draft)
 def test_unmatched_or_changed_draft_fails_closed(self):
  with self.assertRaises(ValueError):H.visual_intents(self.sentences,self.draft+b'Unknown sentence. [cause_chain]\n')
  with self.assertRaises(ValueError):H.visual_intents(self.sentences,self.draft.replace(b'First sentence.',b'Different sentence.'))
 def test_shot_schema_requires_intent(self):
  schema=json.loads((H.CONTRACT/'shots.schema.json').read_text())['properties']['shots']['items']
  shot={'shot_id':'A','start_frame':0,'end_frame':1,'start_seconds':0,'end_seconds':1,'narration':'First sentence.','claim_ids':[],'visual_intent':'amount_reveal'}
  self.assertTrue(validate(shot,schema));shot.pop('visual_intent')
  with self.assertRaises(ValueError):validate(shot,schema)
 def test_ep2_exact_match_uses_real_recipe_labels(self):
  import front_text
  ep=project_fixture('ep2');project=json.loads((ep/'PROJECT.json').read_text());spec=json.loads((ep/project['front_draft']['directory']/'spec.json').read_text());raw,rows,_=front_text.render(spec,project['run_key']);self.assertEqual(raw,(ep/project['authoritative']['script']['file']).read_bytes())
  result=H.visual_intents(rows,(ep/'DRAFT_SCRIPT_v2.md').read_bytes());self.assertEqual(len(result),81);self.assertEqual(result[0],'amount_reveal');self.assertTrue(all(r!='none' for r in result))
 def test_dry_run_grant_does_not_authorize_operations(self):
  with tempfile.TemporaryDirectory() as td:
   p=Path(td);(p/'PROJECT.json').write_text(json.dumps({'front_policy':S.POLICY,'authorization_origin':{'project_id':'synthetic-test'}}))
   S.new_epoch(p);S.dry_run_check_consent(p,'SYNTHETIC TEST ONLY','TEST:dry-run')
   self.assertEqual(S.require_consent(p,'doctor')['scope'],'dry-run-only')
   with self.assertRaisesRegex(ValueError,'does not authorize operations'):S.require_consent(p)
   with self.assertRaisesRegex(ValueError,'must not be replaced'):S.dry_run_check_consent(p,'SYNTHETIC','TEST')
