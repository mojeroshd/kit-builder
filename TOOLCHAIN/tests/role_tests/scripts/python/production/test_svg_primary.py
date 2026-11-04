"""v13.18 guidance/optional-kit scope tests; not publication gates."""
import hashlib,json,unittest
from pathlib import Path
R=Path(__file__).parent.parent;A=R/'AI2_Pipeline_Agent/SKILLS/explanatory-motion';B=R/'AI1_Research_Agent/SKILLS_REF/explanatory-motion'
class SvgPrimary(unittest.TestCase):
 def test_guides_mirrored(self):
  for n in ['svg-primary-contract.md','svg-layout-clearance.md','svg-flow-qa.md','native-api-adoption-v1318.md']:self.assertEqual((A/n).read_bytes(),(B/n).read_bytes())
 def test_kit_mirrored(self):
  a=A.parent/'svg-flow-kit';b=B.parent/'svg-flow-kit'
  for p in a.rglob('*'):
   if p.is_file():self.assertEqual(p.read_bytes(),(b/p.relative_to(a)).read_bytes())
 def test_primary_asset_authority(self):
  for actor in ['AI1_Research_Agent','AI2_Pipeline_Agent']:
   s=(R/actor/'CHANNEL_IDENTITY.md').read_text();self.assertIn('custom local SVG props first',s);self.assertNotIn('Icons: lucide-react only.',s)
 def test_local_fallback_not_other_packages(self):
  s=(R/'AI2_Pipeline_Agent/SKILLS/CHANNEL_CONSTRAINTS.md').read_text();self.assertIn('local `lucide-react` only',s);self.assertIn('No human characters',s);self.assertIn('No photorealism',s)
 def test_active_entry_routing(self):
  for actor in ['AI1_Research_Agent','AI2_Pipeline_Agent']:
   for n in ['START_PROMPT.md','MOTION_SYSTEM.md']:self.assertIn('svg-primary-contract.md',(R/actor/n).read_text())
 def test_selective_routing_uses_existing_catalog(self):
  for n in ['SKILL.md','module-routing.md','svg-assets.md','runtime.md','qa.md']:self.assertIn('svg-layout-clearance.md',(A/n).read_text())
  self.assertEqual(json.load(open(A/'modules.json'))['version'],'0.2.0')
 def test_separate_text_and_world(self):
  s=(A/'svg-primary-contract.md').read_text();self.assertIn('native-resolution screen-space overlay',s);self.assertIn('not safe moving reading-layer defaults',s)
 def test_real_metrics_and_swept_extents(self):
  s=(A/'svg-layout-clearance.md').read_text();self.assertIn('getScreenCTM',s);self.assertIn('swept bounds',s);self.assertIn('arrowheads',s);self.assertIn('No path API is a layout solver',s)
 def test_honest_package_compatibility(self):
  s=(A/'native-api-adoption-v1318.md').read_text();self.assertIn('4.0.535',s);self.assertIn('4.0.534',s);self.assertIn('NOT_RESOLVABLE',s);self.assertIn('not automatic arbitrary SVG filters',s)
 def test_no_clock_no_auto_import(self):
  s=(A/'svg-primary-contract.md').read_text();self.assertIn('No CSS timers',s);self.assertIn('NOT automatically imported',s);self.assertIn('EXISTING motion-plan',s)
 def test_budget_does_not_waive_gates(self):
  s=(A/'svg-primary-contract.md').read_text();self.assertIn('third round only',s);self.assertIn('never permission to waive mandatory gates',s)
 def test_no_false_source_or_media_acceptance(self):
  s=(A/'svg-flow-qa.md').read_text();self.assertIn('do not claim PNGs were encoder-consumed buffers',s);self.assertIn('Exact pixel equality',s);self.assertIn('not an episode',s)
 def test_protected_skeleton_old_tests_and_checkers(self):
  base=json.load(open(R/'CURRENT_ROLE_TEST_SNAPSHOT.json'))['files_excluding_this_manifest']
  for k,h in base.items():
   if '/EPISODE_SKELETON/' in k or (k.startswith('AI2_Pipeline_Agent/') and Path(k).suffix in ['.py','.cjs']) or k.endswith(('/modules.json','/preset.json','/verb-contracts.json','/scene-grammars.json')):self.assertEqual(hashlib.sha256((R/k).read_bytes()).hexdigest(),h,k)
 def test_seven_source_links(self):
  s=(A/'native-api-adoption-v1318.md').read_text();self.assertEqual(s.count('[^https://www.remotion.dev/docs/'),7)
if __name__=='__main__':unittest.main()
