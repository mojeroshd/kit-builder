"""Resource/scope tests only. No media/comprehension acceptance or new production gate."""
import hashlib,json,unittest
from pathlib import Path
R=Path(__file__).parent.parent;A=R/'AI2_Pipeline_Agent/SKILLS/explanatory-motion';B=R/'AI1_Research_Agent/SKILLS_REF/explanatory-motion'
class ReusableWorkflow(unittest.TestCase):
 def test_resources_mirrored(self):
  for n in ['reusable-explanation-workflow.md','scene-contract.template.md','event-cues.template.json','pre-render-review.prompt.md']:self.assertEqual((A/n).read_bytes(),(B/n).read_bytes())
 def test_kit_mirrored(self):
  a=A.parent/'explanatory-motion-kit';b=B.parent/'explanatory-motion-kit'
  for f in a.rglob('*'):
   if f.is_file():self.assertEqual(f.read_bytes(),(b/f.relative_to(a)).read_bytes())
 def test_existing_fields_authoritative(self):
  s=(A/'reusable-explanation-workflow.md').read_text();self.assertIn('EXISTING motion-plan fields',s);self.assertIn('not a second entity or facts registry',s)
 def test_clock_and_evidence_limits(self):
  s=(A/'reusable-explanation-workflow.md').read_text();self.assertIn('Do NOT replace locked timing',s);self.assertIn('reported evidence',s);self.assertIn('do not introduce',s.lower().replace('or introduce','do not introduce'))
 def test_phase_exit_start_rule(self):
  self.assertIn('AT or AFTER',(A/'reusable-explanation-workflow.md').read_text());self.assertIn('end-minus-fade',(A/'reusable-explanation-workflow.md').read_text())
 def test_optional_template_unknown_not_acceptance(self):
  d=json.loads((A/'event-cues.template.json').read_text());self.assertFalse(d['publish_ready']);self.assertIsNone(d['anchors']['explanation.completed']['frame']);self.assertIsNone(d['clock']['fps'])
 def test_entry_routing(self):
  for actor in ['AI1_Research_Agent','AI2_Pipeline_Agent']:
   for n in ['START_PROMPT.md','MOTION_SYSTEM.md']:self.assertIn('reusable-explanation-workflow.md',(R/actor/n).read_text())
  for n in ['SKILL.md','runtime.md','qa.md']:self.assertIn('v13.17',(A/n).read_text())
 def test_review_ownership(self):
  s=(A/'reusable-explanation-workflow.md').read_text();self.assertIn('AI2 owns construction',s);self.assertIn('AI1 owns independent',s);self.assertIn('not a mandatory provider',s)
 def test_no_new_schema_or_runtime_changes(self):
  m=json.loads((R/'CURRENT_ROLE_TEST_SNAPSHOT.json').read_text())['files_excluding_this_manifest']
  for k,h in m.items():
   if '/EPISODE_SKELETON/' in k or ('AI2_Pipeline_Agent/' in k and Path(k).suffix in ['.py','.cjs']) or k.endswith(('/modules.json','/motion-plan.template.json','/verb-contracts.json','/scene-grammars.json')):
    self.assertEqual(hashlib.sha256((R/k).read_bytes()).hexdigest(),h,k)
 def test_prompt_no_actual_video_claim(self):
  s=(A/'pre-render-review.prompt.md').read_text();self.assertIn('No claim of watched frames',s);self.assertIn('actual exit/entry intervals',s);self.assertIn('not blinded audience testing',s);self.assertIn('No findings quota',s)
if __name__=='__main__':unittest.main()
