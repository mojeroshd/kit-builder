"""Small routing/integrity smoke tests, not word-quota visual certification."""
from pathlib import Path
import unittest
R=Path(__file__).resolve().parent.parent
A=R/'AI2_Pipeline_Agent'; B=R/'AI1_Research_Agent'
class FocusContractTests(unittest.TestCase):
 def test_mirrored_contract(self):
  self.assertEqual((A/'SKILLS/explanatory-motion/single-focus-contract.md').read_bytes(),(B/'SKILLS_REF/explanatory-motion/single-focus-contract.md').read_bytes())
 def test_mirrored_research(self):
  self.assertEqual((A/'SKILLS/explanatory-motion/research-adoption-v1319.md').read_bytes(),(B/'SKILLS_REF/explanatory-motion/research-adoption-v1319.md').read_bytes())
 def test_mirrored_helper(self):
  self.assertEqual((A/'SKILLS/svg-flow-kit/src/focusSchedule.ts').read_bytes(),(B/'SKILLS_REF/svg-flow-kit/src/focusSchedule.ts').read_bytes())
 def test_entry_routing_both(self):
  for agent in [A,B]:
   for name in ['START_PROMPT.md','MOTION_SYSTEM.md']:
    self.assertIn('single-focus-contract.md',(agent/name).read_text())
 def test_task_routing_both(self):
  for agent,skills in [(A,'SKILLS'),(B,'SKILLS_REF')]:
   for name in ['SKILL.md','attention.md','module-routing.md','svg-flow-qa.md']:
    self.assertIn('single-focus-contract.md',(agent/skills/'explanatory-motion'/name).read_text())
 def test_audio_route(self):
  self.assertIn('single-focus-contract.md',(A/'AUDIO_SYNC.md').read_text())
 def test_independent_review_route(self):
  self.assertIn('single-focus-contract.md',(B/'VISUAL_REVIEW_PROTOCOL.md').read_text())
 def test_optional_helper_not_skeleton_deployed(self):
  self.assertFalse(list((A/'EPISODE_SKELETON').rglob('focusSchedule.ts')))
