"""Structural documentation checks; no claim of rendered integration."""
import unittest,json
from pathlib import Path
A=Path(__file__).parent/'SKILLS/explanatory-motion'
class NativeCraftTests(unittest.TestCase):
 def test_extension_separate(self):
  m=json.loads((A/'modules.json').read_text());self.assertEqual(m['skill_version'],'0.4.0');self.assertEqual(m['native_craft_extension_version'],'0.1.0')
 def test_router_entries(self):
  m=json.loads((A/'modules.json').read_text());self.assertTrue({'native-compatibility','connected-scenes','studio-controls','native-svg-effects','readiness-zoom','maps'} <= {x['id'] for x in m['modules']})
 def test_unverified_template(self):
  m=json.loads((A/'native-feature-evaluation.template.json').read_text());self.assertEqual(m['status'],'DRAFT');self.assertFalse(m['publish_ready'])
  for k in ['api_probe','studio_edit_test','standalone_render_test','parent_render_test','fractional_seek_test','source_decoded_holds','independent_AI1_review']:self.assertEqual(m[k],'NOT_PERFORMED')
 def test_compatibility_not_render(self):
  s=(A/'native-compatibility.md').read_text();self.assertIn('4.0.534',s);self.assertIn('4.0.535',s);self.assertIn('not rendered',s);self.assertIn('>=157',s)
 def test_clock_and_dual_render(self):
  s=(A/'connected-scenes.md').read_text();self.assertIn('offsets exactly once',s);self.assertIn('scene-alone and parent-integrated',s)
 def test_protected_controls(self):
  s=(A/'editable-presentation.md').read_text();self.assertIn('Do not expose locked narration',s);self.assertIn('must NOT replace',s)
 def test_effect_hold_and_identity(self):
  s=(A/'native-svg-effects.md').read_text();self.assertIn('does not establish semantic correspondence',s);self.assertIn('Freeze effect parameters',s);self.assertIn('fractional frame',s)
 def test_attribution_and_route(self):
  s=(A/'map-integrity.md').read_text();self.assertIn('Reject blanket hiding',s);self.assertIn('MultiLineString',s);self.assertIn('Modern provider data is not proof',s)
 def test_readiness_not_jitter_magic(self):
  s=(A/'readiness-and-zoom.md').read_text();self.assertIn('not a jitter fix',s);self.assertIn('not a guarantee',s);self.assertIn('overlaps reduce',s)
 def test_scope_honesty(self):
  s=(A/'research-adoption-v1310.md').read_text();self.assertIn('Not every implementation',s);self.assertIn('NOT_PERFORMED',s)
if __name__=='__main__':unittest.main()
