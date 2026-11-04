"""Static manual resource integrity, NOT rendered integration/semantic acceptance."""
import hashlib,json,unittest
from pathlib import Path
R=Path(__file__).parent.parent;A=R/'AI2_Pipeline_Agent/SKILLS/explanatory-motion';B=R/'AI1_Research_Agent/SKILLS_REF/explanatory-motion'
def load(n):return json.loads((A/n).read_text())
class ToolAdoptionResources(unittest.TestCase):
 def test_01_candidate_statuses(self):
  c=load('tool-adoption-catalog.json');self.assertFalse(c['publish_ready']);self.assertEqual(c['production_installs'],[]);self.assertEqual(c['version'],'0.1.0');self.assertEqual(len(c['candidates']),14)
 def test_02_unique_ids_references(self):
  cs=load('tool-adoption-catalog.json')['candidates'];self.assertEqual(len({x['id'] for x in cs}),len(cs))
  for c in cs:self.assertTrue((A/c['reference']).is_file());self.assertFalse(c['runtime_integration_verified'])
 def test_03_routes(self):
  for p in [A/'SKILL.md',A/'module-routing.md',R/'AI1_Research_Agent/MOTION_SYSTEM.md',R/'AI2_Pipeline_Agent/MOTION_SYSTEM.md',R/'AI1_Research_Agent/VISUAL_REVIEW_PROTOCOL.md']:self.assertIn('tool-adoption-contract.md',p.read_text())
 def test_04_mirrors(self):
  for p in A.iterdir():
   if p.is_file():self.assertEqual(p.read_bytes(),(B/p.name).read_bytes(),p.name)
 def test_05_primary_catalogs_unchanged(self):
  for n in ['modules.json','motion-module-selection.template.json','semantic-pattern-catalog.json','verb-contracts.json','scene-grammars.json','asset-catalog.template.json']:
   manifest=json.loads((R/'CURRENT_ROLE_TEST_SNAPSHOT.json').read_text())['files_excluding_this_manifest'];p=A/n;self.assertEqual(hashlib.sha256(p.read_bytes()).hexdigest(),manifest[p.relative_to(R).as_posix()])
 def test_06_no_parallel_registry(self):
  x=load('tool-adoption-record.template.json');self.assertFalse(x['publish_ready']);self.assertEqual(x['AI1_actual_media_review'],'NOT_PERFORMED')
  for key in ['entities','claims','assets']:self.assertNotIn(key,x)
  self.assertIn('asset_catalog_refs',x)
 def test_07_research_boundaries(self):
  x=load('tool-research-provenance.json');self.assertFalse(x['publish_ready']);self.assertGreaterEqual(len(x['sources']),20)
  for s in x['sources']:self.assertEqual(len(s['fetched_text_sha256']),64)
 def test_08_no_candidate_production_imports(self):
  m=json.loads((R/'CURRENT_ROLE_TEST_SNAPSHOT.json').read_text())['files_excluding_this_manifest']
  for k,v in m.items():
   if '/EPISODE_SKELETON/' in k or k.endswith('/tools/check_motion_hold.py'):self.assertEqual(hashlib.sha256((R/k).read_bytes()).hexdigest(),v,k)
 def test_09_backend_not_sharp_installed_claim(self):
  x=load('tool-adoption-catalog.json');self.assertIn('FFmpeg',x['active_auxiliary_tool']['backend']);self.assertEqual(x['active_auxiliary_tool']['scope'],'DERIVATIVE_ONLY_NEVER_HOLD_GATE');self.assertEqual(x['active_auxiliary_tool']['target_pinned_environment'],'UNVERIFIED')
 def test_10_boundaries_documented(self):
  self.assertIn('not a replacement catalog',(A/'tool-adoption-contract.md').read_text());self.assertIn('NOT new design-selector or formal enums',(A/'diagram-pattern-adoption.md').read_text());self.assertIn('no resize/flatten/tolerance',(A/'image-evidence-workbench.md').read_text())
if __name__=='__main__':unittest.main()
