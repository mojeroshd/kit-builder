"""Manual-resource/fixture-design integrity only; NOT actual rendering or comprehension."""
import hashlib,json,unittest,zipfile
from pathlib import Path
R=Path(__file__).parent.parent;A=R/'AI2_Pipeline_Agent/SKILLS/explanatory-motion';B=R/'AI1_Research_Agent/SKILLS_REF/explanatory-motion';E=R/'TEST_SUPPORT/reference-research'
def load(n):return json.loads((A/n).read_text())
class ResearchRefinementResources(unittest.TestCase):
 def test_01_capture_record_not_gate(self):
  x=load('capture-path-record.template.json');self.assertEqual(x['record_version'],'0.1.0');self.assertEqual(x['status'],'DRAFT_NOT_RUN');self.assertFalse(x['publish_ready']);self.assertEqual(x['AI1_actual_media_review'],'NOT_PERFORMED');self.assertNotIn('entities',x)
 def test_02_per_artifact_paths(self):
  x=load('capture-path-record.template.json');self.assertEqual([a['role'] for a in x['artifacts']],['source_or_diagnostic_frames','delivered_video'])
  for a in x['artifacts']:self.assertIsNone(a['capture']['effective_capture_path']);self.assertIsNone(a['capture']['shared_memory_capture_active']);self.assertEqual(a['status'],'NOT_RUN')
 def test_03_observations_not_defaults(self):
  for a in load('capture-path-record.template.json')['artifacts']:
   for k in ['browser_mode_observed','browser_build_observed','concurrency_observed','gl_backend_observed','parallel_encoding_active']:self.assertIsNone(a['capture'][k])
   self.assertEqual(a['capture']['confirming_log_refs'],[])
 def test_04_source_video_bridge_unverified(self):
  for a in load('capture-path-record.template.json')['artifacts']:self.assertEqual(a['same_render_input_relationship']['status'],'UNVERIFIED');self.assertEqual(a['same_render_input_relationship']['actual_consumed_source_frames_proof_refs'],[])
 def test_05_color_and_commands_separate(self):
  for a in load('capture-path-record.template.json')['artifacts']:
   for k in ['pix_fmt','color_range','color_space','color_primaries','color_transfer','bit_depth','conversion_command_ref','decode_command_version_ref','decoded_comparison_domain']:self.assertIn(k,a['color']);self.assertIsNone(a['color'][k])
 def test_06_capture_routes(self):
  for p in [A/'SKILL.md',A/'module-routing.md',A/'qa.md',A/'diagnostics.md',R/'AI1_Research_Agent/MOTION_SYSTEM.md',R/'AI2_Pipeline_Agent/MOTION_SYSTEM.md',R/'AI1_Research_Agent/VISUAL_REVIEW_PROTOCOL.md']:self.assertIn('capture-path-provenance.md',p.read_text())
 def test_07_fixture_is_design_not_run(self):
  x=load('renderer-fixture-spec.json');self.assertEqual(x['status'],'NOT_RUN');self.assertEqual(x['kind'],'DESIGN_ONLY_NO_RUNNER_OR_COMPOSITION_IMPLEMENTED');self.assertEqual(x['execution_results'],[]);self.assertFalse(x['publish_ready']);self.assertEqual(x['AI1_actual_media_review'],'NOT_PERFORMED')
 def test_08_planned_timing(self):
  x=load('renderer-fixture-spec.json');self.assertEqual(x['planned_geometry'],{'width':640,'height':360,'fps':30,'frames':90});self.assertEqual(x['planned_motion'],[0,60]);self.assertEqual(x['planned_hold'],[60,90])
 def test_09_all_held_frames_in_order_cells(self):
  x=load('renderer-fixture-spec.json');cells={c['id']:c for c in x['evaluation_cells']}
  for name in ['ascending','descending']:self.assertEqual(set(cells[name]['frame_ids']),set(range(90)));self.assertEqual(len(cells[name]['frame_ids']),90)
  self.assertEqual(cells['descending']['frame_ids'],list(reversed(cells['ascending']['frame_ids'])))
 def test_10_context_lifecycle_not_invented_execution(self):
  cs=load('renderer-fixture-spec.json')['evaluation_cells'];self.assertTrue(all(c['status']=='NOT_RUN' for c in cs));self.assertIn('persistent within cell',cs[0]['context_lifecycle']);self.assertTrue(any(c['context_lifecycle']=='fresh each frame' for c in cs));self.assertIn('separate renderStill',(A/'renderer-fixture-spec.md').read_text())
 def test_11_seeded_cell_has_no_fake_permutation(self):
  c=next(c for c in load('renderer-fixture-spec.json')['evaluation_cells'] if c['id']=='seeded-shuffle');self.assertIsNone(c['permutation']);self.assertIsNone(c['seed'])
 def test_12_compositor_control_not_guaranteed_failure(self):
  t=(A/'renderer-fixture-spec.md').read_text();self.assertIn('not a guaranteed failing negative control',t);self.assertIn('not an automatic claim of mutable scene state',t)
 def test_13_existing_catalogs_schemas_unchanged(self):
  m=json.loads((R/'CURRENT_ROLE_TEST_SNAPSHOT.json').read_text())['files_excluding_this_manifest']
  for name in ['modules.json','semantic-pattern-catalog.json','motion-module-selection.template.json','verb-contracts.json','scene-grammars.json','motion-plan.template.json','comprehension-pair.template.json','asset-catalog.template.json']:
   p=A/name;self.assertEqual(hashlib.sha256(p.read_bytes()).hexdigest(),m[p.relative_to(R).as_posix()],name)
 def test_14_production_code_unchanged(self):
  m=json.loads((R/'CURRENT_ROLE_TEST_SNAPSHOT.json').read_text())['files_excluding_this_manifest']
  for k,h in m.items():
   if '/EPISODE_SKELETON/' in k or (k.startswith('AI2_Pipeline_Agent/') and Path(k).suffix in ['.py','.cjs']):self.assertEqual(hashlib.sha256((R/k).read_bytes()).hexdigest(),h,k)
 def test_15_skill_and_motion_mirrors(self):
  for p in A.iterdir():
   if p.is_file():self.assertEqual(p.read_bytes(),(B/p.name).read_bytes(),p.name)
  self.assertEqual((R/'AI1_Research_Agent/MOTION_SYSTEM.md').read_bytes(),(R/'AI2_Pipeline_Agent/MOTION_SYSTEM.md').read_bytes())
 def test_16_archived_reports_hashes_and_inert_zip(self):
  d=E/'research-inputs';x=json.loads((d/'inventory.json').read_text());self.assertEqual(len(x['inputs']),7);self.assertFalse(x['independent_target_acceptance'])
  for i in x['inputs']:self.assertEqual(hashlib.sha256((d/i['file']).read_bytes()).hexdigest(),i['sha256']);self.assertFalse(i['locally_reexecuted'])
  with zipfile.ZipFile(d/'Sandbox probe scripts and results.zip') as z:self.assertIsNone(z.testzip())
 def test_17_no_manual_observations_promoted(self):
  t=(A/'misreading-tests.md').read_text();self.assertIn('not formal enums/automatic scores',t);self.assertIn('outcome-only reading with unspecified mechanism is not a viewer error',t);self.assertIn('Counterbalancing doesn\'t erase carryover',t)
 def test_18_semantic_and_technical_limits(self):
  t=(A/'research-adoption-v1316.md').read_text();self.assertIn('NOT a finite exact-stop/hold guarantee',t);self.assertIn('HOPs need not be nondeterministic',t);self.assertIn('Do not copy supplemental entities/relations',t);self.assertIn('no universal timing thresholds',(A/'patterns.md').read_text())
if __name__=='__main__':unittest.main()
