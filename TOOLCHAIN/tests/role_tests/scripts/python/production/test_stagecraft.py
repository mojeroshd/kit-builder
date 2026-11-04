import copy,json,tempfile,unittest
from pathlib import Path
from check_stagecraft import inspect_stagecraft
from check_motion_profile import inspect_profile,PROFILE
ROOT=Path(__file__).parent
class StagecraftTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name)
  self.w=copy.deepcopy(json.loads((ROOT/'SKILLS/explanatory-motion/stagecraft-window.example.json').read_text())['window_extension'])
  self.meta={'run_key':'RUN-20261013-stagecraft-test','motion_profile':PROFILE,'motion_direction_version':'0.2.0','motion_stagecraft_version':'0.1.0','fps':30}
  self.plan={'schema_version':'motion-plan-0.1','profile':PROFILE,'direction_version':'0.2.0','stagecraft_version':'0.1.0','run_key':self.meta['run_key'],'status':'READY_FOR_SAMPLE','sample_approval':{'status':'PENDING'},'windows':{'Study':self.w}}
  self.put('timing.estimated.json',{'estimated':True,'fps':30,'audio':{'duration_seconds':6},'spans':[{'shot_id':'STUDY.1','start_seconds':0,'end_seconds':6}]});self.put('cinema.json',{'windows':{'Study':{'transition_in':'cut'}}});self.put('spans.json',{'spans':[{'shot_id':'STUDY.1','composition_key':'Study'}]})
 def tearDown(self):self.tmp.cleanup()
 def put(self,name,obj):
  p=self.root/'src/data'/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(obj))
 def save(self):self.put('meta.json',self.meta);self.put('motion-plan.json',self.plan)
 def gate(self):self.save();return inspect_stagecraft(self.root)
 def bad(self):self.assertTrue(self.gate()['errors'])
 def selection(self):
  self.w['relation']='selection';self.w['verb']['id']='choose';g=self.w['scene_grammar'];g['id']='one-of-many';g['chooser']={'status':'unspecified'};g['answer_scope']='outcome'
 def test_valid_is_intent_only(self):
  r=self.gate();self.assertEqual(r['errors'],[]);self.assertFalse(r['publish_ready']);self.assertEqual(r['human_comprehension'],'UNVERIFIED')
 def test_integrated_profile(self):self.save();self.assertEqual(inspect_profile(self.root)['errors'],[])
 def test_unknown_grammar(self):self.w['scene_grammar']['id']='magic';self.bad()
 def test_relation_mismatch(self):self.w['scene_grammar']['id']='one-of-many';self.bad()
 def test_layout_placeholder(self):self.w['scene_grammar']['layout']='REPLACE_LAYOUT';self.bad()
 def test_missing_stable_anchor(self):self.w['scene_grammar'].pop('stable_anchor');self.bad()
 def test_invalid_scope(self):self.w['scene_grammar']['answer_scope']='all';self.bad()
 def test_outcome_can_have_unknown_chooser(self):self.selection();self.assertEqual(self.gate()['errors'],[])
 def test_mechanism_requires_chooser(self):self.selection();self.w['scene_grammar']['answer_scope']='mechanism';self.bad()
 def test_sourced_chooser(self):
  self.selection();g=self.w['scene_grammar'];g['answer_scope']='mechanism';g['chooser']={'status':'specified','entity_id':'treasury','claim_refs':['FIC-TRANSFER-1']};self.assertEqual(self.gate()['errors'],[])
 def test_invented_chooser_ref(self):self.w['scene_grammar']['chooser']={'status':'specified','entity_id':'spark','claim_refs':['FIC-TRANSFER-1']};self.bad()
 def test_unbound_chooser_claim(self):self.w['scene_grammar']['chooser']={'status':'specified','entity_id':'treasury','claim_refs':['OTHER']};self.bad()
 def test_unknown_chooser_cannot_invent_entity(self):self.w['scene_grammar']['chooser']={'status':'unspecified','entity_id':'treasury'};self.bad()
 def test_transform_requires_correspondence(self):self.w['relation']='transformation';self.w['scene_grammar']['id']='identity-transform';self.bad()
 def test_valid_transform_map(self):
  self.w['relation']='transformation';g=self.w['scene_grammar'];g['id']='identity-transform';g['provenance_map']=[{'from':'receipt','to':'treasury','what_changes':'Structure.','what_stays':'Same content identity.','claim_refs':['FIC-TRANSFER-1']}];self.assertEqual(self.gate()['errors'],[])
 def test_unknown_provenance_entity(self):self.w['scene_grammar']['provenance_map']=[{'from':'ghost','to':'treasury','what_changes':'Shape','what_stays':'ID','claim_refs':['FIC-TRANSFER-1']}];self.bad()
 def test_duplicate_reveal(self):self.w['reveal_plan'].append(self.w['reveal_plan'][0]);self.bad()
 def test_missing_reveal(self):self.w['reveal_plan'].pop();self.bad()
 def test_reveal_boolean_frame(self):self.w['reveal_plan'][0]['first_visible_frame']=True;self.bad()
 def test_reveal_order(self):self.w['reveal_plan'][0]['fully_visible_frame']=-1;self.bad()
 def test_reveal_outside_window(self):self.w['reveal_plan'][0]['fully_visible_frame']=180;self.bad()
 def test_unbound_span(self):self.w['reveal_plan'][0]['span_ids']=['OTHER'];self.bad()
 def test_unbound_source(self):self.w['reveal_plan'][0]['source_refs']=['OTHER'];self.bad()
 def test_empty_reveal_meaning(self):self.w['reveal_plan'][0]['must_not_imply']=[];self.bad()
 def test_protection_known_future_only(self):self.w['reveal_plan'][1]['protected_entities']=['receipt'];self.bad()
 def test_unknown_protection(self):self.w['reveal_plan'][0]['protected_entities']=['ghost'];self.bad()
 def test_event_unknown_origin(self):self.w['presentation_events'][0]['origin_id']='ghost';self.bad()
 def test_event_unknown_target(self):self.w['presentation_events'][0]['target_id']='ghost';self.bad()
 def test_event_end_outside(self):self.w['presentation_events'][0]['end']=181;self.bad()
 def test_event_inference_required(self):self.w['presentation_events'][0]['must_not_imply']=[];self.bad()
 def test_camera_allows_empty_claims(self):e=self.w['presentation_events'][0];e['operation']='camera';e['origin_id']='viewport';e['target_id']='viewport';e['claim_refs']=[];self.assertEqual(self.gate()['errors'],[])
 def test_non_camera_needs_claims(self):self.w['presentation_events'][0]['claim_refs']=[];self.bad()
 def test_malformed_types_block(self):self.w['scene_grammar']['id']={};self.w['presentation_events'][0]['operation']=[];self.w['reveal_plan'][0]['visibility_semantics']={};self.bad()
 def test_one_sided_adoption_blocks(self):self.meta.pop('motion_stagecraft_version');self.save();self.assertTrue(inspect_profile(self.root)['errors'])
 def test_legacy_undeclared_unchanged(self):
  self.meta.pop('motion_stagecraft_version');self.plan.pop('stagecraft_version');self.w.pop('scene_grammar');self.w.pop('reveal_plan');self.save();self.assertEqual(inspect_profile(self.root)['errors'],[]);self.assertIsNone(inspect_profile(self.root)['stagecraft_contract'])
 def test_direction_version_required(self):self.meta['motion_direction_version']='bad';self.bad()
if __name__=='__main__':unittest.main()
