"""Structural resource checks only; not module execution or audience approval."""
import json,unittest
from pathlib import Path
ROOT=Path(__file__).parent
A=ROOT/'SKILLS/explanatory-motion'
B=ROOT.parent/'AI1_Research_Agent/SKILLS_REF/explanatory-motion'
def load(n):return json.loads((A/n).read_text())
class ModularResourceTests(unittest.TestCase):
 def test_catalog_version(self):self.assertEqual(load('modules.json')['skill_version'],'0.4.0')
 def test_unique_ids(self):
  ids=[x['id'] for x in load('modules.json')['modules']];self.assertEqual(len(ids),len(set(ids)))
 def test_references_exist(self):
  for x in load('modules.json')['modules']:
   p=A/x['reference'];self.assertTrue(p.is_file());self.assertTrue(p.resolve().is_relative_to(A.resolve()))
 def test_examples_resolve(self):
  for x in load('modules.json')['modules']:
   for p in x['examples']:self.assertTrue((A/p/'README.md').is_file())
 def test_core_not_optional(self):
  c=load('modules.json')['core_always_active'];self.assertIn('source_and_span_integrity',c);self.assertIn('finite_motion_and_exact_holds',c);self.assertIn('AI2_self_QA_AI1_independent_review',c)
 def test_templates_draft(self):
  for n in ['motion-module-selection.template.json','asset-catalog.template.json','change-plan.template.json']:
   x=load(n);self.assertEqual(x['status'],'DRAFT');self.assertFalse(x['publish_ready'])
 def test_example_evidence_not_approval(self):
  for x in load('examples-index.json')['examples']:
   self.assertEqual(x['independent_AI1_review'],'NOT_PERFORMED');self.assertEqual(x['integration_in_production'],'UNVERIFIED');self.assertEqual(x['audience_generalization'],'UNVERIFIED')
 def test_example_reports_scoped(self):
  for x in load('examples-index.json')['examples']:
   d=A/x['path'];s=json.loads((d/'qa/state-check.json').read_text());v=json.loads((d/'qa/video-check.json').read_text());self.assertEqual(s['result'],'PASS');self.assertEqual(v['result'],'PASS');self.assertTrue((d/'src/index.tsx').is_file());self.assertEqual(sum(z['range_half_open'][1]-z['range_half_open'][0] for z in v['holds']),x['exact_held_frames'])
 def test_full_mirror(self):
  fa={str(p.relative_to(A)):p.read_bytes() for p in A.rglob('*') if p.is_file() and '__pycache__' not in p.parts};fb={str(p.relative_to(B)):p.read_bytes() for p in B.rglob('*') if p.is_file() and '__pycache__' not in p.parts};self.assertEqual(fa,fb)
  ea=A.parent/'explanatory-motion-examples';eb=B.parent/'explanatory-motion-examples';self.assertEqual({str(p.relative_to(ea)):p.read_bytes() for p in ea.rglob('*') if p.is_file()},{str(p.relative_to(eb)):p.read_bytes() for p in eb.rglob('*') if p.is_file()})
 def test_svg_roles_explicit(self):
  s=(A/'icon-roles.md').read_text();
  for x in ['content-type','storage-destination','operation','status']:self.assertIn(x,s)
 def test_no_fake_single_factor_approval(self):
  x=load('change-plan.template.json');self.assertFalse(x['single_factor_AB']);self.assertEqual(x['independent_AI1_review'],'NOT_PERFORMED')
 def test_unchanged_contract_versions(self):
  x=load('motion-plan.template.json');self.assertEqual(x['direction_version'],'0.2.0');self.assertEqual(x['stagecraft_version'],'0.1.0')
if __name__=='__main__':unittest.main()
