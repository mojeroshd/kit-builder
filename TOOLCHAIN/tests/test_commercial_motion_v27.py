"""Offline structural regressions. No claim of live rendering or artistic acceptance."""
from pathlib import Path
import copy,hashlib,importlib.util,json,subprocess,sys,tempfile,unittest
ROOT=Path(__file__).resolve().parents[1];sys.dont_write_bytecode=True;sys.path[:0]=[str(ROOT/'SYSTEM/scripts/python'),str(ROOT),str(ROOT/'tests')]
import commercial_motion as CM,visual_direction as VD,project_workflow as W,channel_contract as C
from visual_parent_v27 import PATCHES,assert_visual_parent
NOTE='A concrete object changes custody to explain this narrative relationship.'
def craft():
 return {'policy':CM.POLICY,'beat_id':'deal','before':'The invoice remains with the railroad before the transaction.','after':'The contractor holds the invoice after the transfer.',**{k:NOTE for k in ['illustration','label_safe_zone','depth_decision','transition_causality','attention_progression']},'fps':30,'local_frame_range':[0,300],'earned_hold_reason':'Read the two resulting accounting states without competing motion.','primary_action':{'start':0,'end':24,'kind':'translate','entity':'receipt','action':'transfer','what_changes':NOTE,'why_not_decorative':NOTE}}
def row():
 return {'local_duration_frames':300,'entities':[{'id':'receipt'}],'verb':{'id':'transfer','action':NOTE},'story_motion':{'focal_entity':'receipt','visible_action':NOTE,'why_motion_explains':NOTE,'text_role':NOTE,'continuity':NOTE,'craft':craft()}}
def event():return {k:v for k,v in craft()['primary_action'].items() if k not in ('what_changes','why_not_decorative')}
def setup_contract():
 c={'commercial_motion_policy':CM.POLICY};b=C.template('SYNTHETIC',commercial_motion=True);d=b['visuals']['commercial_treatment'];d['art_direction']={k:NOTE for k in CM.DIMENSIONS};d['beats']=[{'id':'deal',**{k:NOTE for k in ['narrative_question','before','visible_action','after','illustration','continuity']}}];return c,b
def review(scope,keys=['Shot_Test']):
 return {'commercial_motion_review':{'policy':CM.POLICY,'reference_sha256':CM.REFERENCE_SHA256,'scope':scope,'windows':[{'id':k,'verdict':'ACCEPT','basis':'source-only-not-playback' if scope=='source-prediction' else 'actual-bound-media-playback',**{d:NOTE for d in CM.DIMENSIONS}} for k in keys]}}
class Contract(unittest.TestCase):
 def test_new_init_adopts_without_owner_form(self):
  with tempfile.TemporaryDirectory() as td:
   c=W.init(td,'host','STORY.md','SYNTHETIC',[],research_contract=False);b=json.loads((Path(td)/'CHANNEL_BRIEF.json').read_text());self.assertTrue(CM.adopted(c,b));self.assertEqual(c['visual_quality_contract'],CM.POLICY)
 def test_missing_and_mismatched_markers_rejected(self):
  c,b=setup_contract();del b['visuals']['commercial_motion_policy']
  with self.assertRaisesRegex(ValueError,'missing/mismatched'):CM.adopted(c,b)
  c={'visual_quality_contract':CM.POLICY}
  with self.assertRaisesRegex(ValueError,'missing/mismatched'):CM.adopted(c,{})
 def test_legacy_not_auto_migrated(self):self.assertFalse(CM.adopted({},C.template('SYNTHETIC')))
 def test_blank_and_old_reference_treatments_block(self):
  c,b=setup_contract();b['visuals']['commercial_treatment']=CM.blank()
  with self.assertRaisesRegex(ValueError,'treatment'):CM.treatment(c,b)
  b['visuals']['commercial_treatment']['reference_sha256']='f16594add9d89eac92b440d2fbe298508a905b079b6e2c70cbf6f1287fc937c8'
  with self.assertRaisesRegex(ValueError,'current owner-selected'):CM.treatment(c,b)
 def test_full_episode_treatment_passes_structure_not_art(self):c,b=setup_contract();CM.treatment(c,b)
 def test_host_requires_every_beat_and_all_scene_markers(self):
  c,b=setup_contract();m={'commercial_motion_policy':CM.POLICY,'fps':30};p={'commercial_motion_policy':CM.POLICY,'windows':{'Shot_Test':row()}};CM.host(c,b,m,p)
  del p['windows']['Shot_Test']['story_motion']['craft']
  with self.assertRaisesRegex(ValueError,'planned commercial beat'):CM.host(c,b,m,p)
 def test_fake_fps_cannot_hide_static_gap(self):
  c,b=setup_contract();p={'commercial_motion_policy':CM.POLICY,'windows':{'Shot_Test':row()}};p['windows']['Shot_Test']['story_motion']['craft']['fps']=1000
  with self.assertRaisesRegex(ValueError,'native plan'):CM.host(c,b,{'commercial_motion_policy':CM.POLICY,'fps':30},p)
 def test_missing_actual_beat_cannot_pass(self):
  c,b=setup_contract();b['visuals']['commercial_treatment']['beats'].append({**b['visuals']['commercial_treatment']['beats'][0],'id':'missing'})
  with self.assertRaisesRegex(ValueError,'unimplemented'):CM.host(c,b,{'commercial_motion_policy':CM.POLICY,'fps':30},{'commercial_motion_policy':CM.POLICY,'windows':{'Shot_Test':row()}})
 def test_arrow_only_legacy_shortcut_now_rejected(self):
  r=row();r['story_motion']['craft']['primary_action']['kind']='draw'
  with self.assertRaisesRegex(ValueError,'not only a drawn connector'):VD.window('Shot_Test',r,[{**event(),'kind':'draw'}])
 def test_primary_action_cannot_invent_source_motion(self):
  with self.assertRaisesRegex(ValueError,'actual source'):VD.window('Shot_Test',row(),[{**event(),'start':1}])
 def test_real_finite_object_action_and_earned_hold(self):self.assertIn('NOT_ARTISTIC',VD.window('Shot_Test',row(),[event()]))
 def test_long_freeze_requires_comprehension_reason_not_loops(self):
  r=row();del r['story_motion']['craft']['earned_hold_reason']
  with self.assertRaisesRegex(ValueError,'sustained static'):VD.window('Shot_Test',r,[event()])
 def test_static_card_not_a_primary_action(self):
  with self.assertRaisesRegex(ValueError,'static title/card'):VD.window('Shot_Test',row(),[])
 def test_linked_payoff_hold_uses_existing_mechanism(self):
  r=row();r['story_motion'].update(hold_from='prior',why_hold=NOTE);self.assertIn('PAYOFF_HOLD',VD.window('Shot_Test',r,[],'prior'))
 def test_decorative_unchanged_state_blocked(self):
  r=row();r['story_motion']['craft']['after']=r['story_motion']['craft']['before']
  with self.assertRaisesRegex(ValueError,'decorative'):VD.window('Shot_Test',r,[event()])
 def test_existing_source_receipt_extra_findings_accept_structure(self):CM.review(review('source-prediction'),['Shot_Test'],'source-prediction')
 def test_entire_candidate_not_only_opening(self):
  with self.assertRaisesRegex(ValueError,'every actual'):CM.review(review('whole-candidate'),['Shot_Test','Shot_Two'],'whole-candidate')
 def test_prediction_not_playback(self):
  d=review('whole-candidate');d['commercial_motion_review']['windows'][0]['basis']='source-only-not-playback'
  with self.assertRaisesRegex(ValueError,'not actual playback'):CM.review(d,['Shot_Test'],'whole-candidate')
 def test_generic_pass_not_findings(self):
  d=review('whole-candidate');del d['commercial_motion_review']['windows'][0]['transitions']
  with self.assertRaisesRegex(ValueError,'seven craft'):CM.review(d,['Shot_Test'],'whole-candidate')
 def test_current_owner_opening_benchmark_without_inherited_approval(self):
  d={'visual_direction_review':{'reference_sha256':CM.REFERENCE_SHA256,'verdict':'ACCEPT','sample_scope_only':True,'notes':NOTE}};VD.opening(d,reference=CM.REFERENCE_SHA256)
  self.assertIsNone(VD.opening(d))
  retired=copy.deepcopy(d);retired['visual_direction_review']['reference_sha256']='f16594add9d89eac92b440d2fbe298508a905b079b6e2c70cbf6f1287fc937c8'
  with self.assertRaisesRegex(ValueError,'benchmark'):VD.opening(retired)
 def test_all_parent_contracts_unchanged_after_exact_insertions(self):
  for rel in PATCHES:assert_visual_parent(self,rel)
 def test_reference_real_bytes_and_both_export_consumers(self):
  p=ROOT/'../docs/archive/TOOLCHAIN-RULES/style-brief.md';self.assertIn(CM.REFERENCE_SHA256,p.read_text());self.assertEqual(hashlib.sha256(p.read_bytes()).hexdigest(),json.loads((ROOT/'SYSTEM/assets/shared/STYLE_REFERENCE/REFERENCE.json').read_text())['brief_sha256'])
  for role in ['AI1_Research_Agent','AI2_Pipeline_Agent']:
   self.assertEqual((ROOT/'.work'/role/CM.REFERENCE).read_bytes(),p.read_bytes());self.assertIn('Mandatory current visual baseline',(ROOT/'.work'/role/'START_PROMPT.md').read_text())
 def test_startup_projection_exposes_required_baseline(self):
  import kit
  with tempfile.TemporaryDirectory() as td:
   result=kit.compact_report(kit.inspect_project(td));self.assertEqual(result['mandatory_visual_baseline']['policy'],CM.POLICY);self.assertFalse(result['approval_created']);self.assertEqual(list(Path(td).iterdir()),[])
 def test_actual_enclosing_channel_blocks_missing_commercial_treatment_before_dispatch(self):
  from unittest.mock import patch
  with tempfile.TemporaryDirectory() as td:
   p=Path(td);c=W.init(p,'host','STORY.md','SYNTHETIC',[],research_contract=False);host=p/'host';host.mkdir()
   b=json.loads((p/'CHANNEL_BRIEF.json').read_text());b['topic']={k:NOTE for k in ['title','viewer_stakes','us_connection']};b['story']={'opening_hook':NOTE,'central_promise':NOTE,'ending_payoff':NOTE,'question_payoff_chain':[{'question':NOTE,'payoff':NOTE,'placement':NOTE}]};b['visuals']['treatment']={k:NOTE for k in b['visuals']['treatment']};(p/'CHANNEL_BRIEF.json').write_text(json.dumps(b))
   before={q.relative_to(p).as_posix():q.read_bytes() for q in p.rglob('*') if q.is_file()}
   with patch('subprocess.run',side_effect=AssertionError('No renderer/provider may run')):
    r=C.inspect(p,'before-audio');self.assertEqual(r['result'],'BLOCKED');self.assertTrue(any('Commercial treatment' in e for e in r['errors']),r)
    with self.assertRaisesRegex(ValueError,'Commercial treatment'):C.render_context(host,'before-preview')
   self.assertEqual(before,{q.relative_to(p).as_posix():q.read_bytes() for q in p.rglob('*') if q.is_file()})
 def test_canonical_template_and_current_brand_refinement(self):
  t=json.loads((ROOT/'SYSTEM/config/shared/skills/explanatory-motion/motion-plan.template.json').read_text());self.assertEqual(t['commercial_motion_policy'],CM.POLICY);self.assertIn('craft',next(iter(t['windows'].values()))['story_motion'])
  brand=json.loads((ROOT/'SYSTEM/config/shared/BRAND_DIRECTION.json').read_text());self.assertEqual(brand['current_visual_refinement']['policy'],CM.POLICY)
 def test_exact_adapter_execution(self):
  r=subprocess.run(['node',str(ROOT/'tests/commercial-primitives-v27.cjs')],capture_output=True,text=True);self.assertEqual(r.returncode,0,r.stdout+r.stderr)
if __name__=='__main__':unittest.main(verbosity=2)
