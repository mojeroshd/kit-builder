"""Resource/routing integrity only, NOT semantic correctness or publication acceptance."""
import hashlib,json,unittest
from pathlib import Path
ROOT=Path(__file__).parent;RELEASE=ROOT.parent
A=ROOT/'SKILLS/explanatory-motion';B=RELEASE/'AI1_Research_Agent/SKILLS_REF/explanatory-motion';E=RELEASE/'TEST_SUPPORT/semantic-studies'
def read(p):return json.loads(p.read_text())
class SemanticPatternResources(unittest.TestCase):
 def test_01_version_and_manual_scope(self):
  c=read(A/'semantic-pattern-catalog.json');self.assertEqual(c['contract_version'],'0.1.0');self.assertEqual(c['status'],'MANUAL_DESIGN_AND_REVIEW_CONTRACT_NOT_EXECUTABLE_GATE');self.assertFalse(c['publish_ready'])
 def test_02_exact_bounded_selectors(self):
  c=read(A/'semantic-pattern-catalog.json');self.assertEqual({x['id'] for x in c['patterns']},{'classification-visible-feature','same-entity-state-change','distinct-entity-replacement'})
 def test_03_formal_vocabulary_is_existing(self):
  v=read(A/'verb-contracts.json')['verbs'];g=read(A/'scene-grammars.json')['patterns']
  for x in read(A/'semantic-pattern-catalog.json')['patterns']:
   for k in x['formal_options']['verbs']:self.assertIn(k,v)
   for k in x['formal_options']['grammars']:self.assertIn(k,g)
 def test_04_replacement_not_assumed_same_identity(self):
  c=next(x for x in read(A/'semantic-pattern-catalog.json')['patterns'] if x['id']=='distinct-entity-replacement');self.assertFalse(c['same_entity_through_motion']);self.assertTrue(c['distinct_authoritative_entity_refs_required']);self.assertTrue(c['coexistence_must_be_source_supported_or_explicitly_schematic']);self.assertEqual(c['identical_appearance_test'],'NOT_RUN')
 def test_05_required_entry_routes(self):
  for agent in ['AI1_Research_Agent','AI2_Pipeline_Agent']:
   s=(RELEASE/agent/'MOTION_SYSTEM.md').read_text();self.assertIn('semantic-pattern-contract.md',s);self.assertIn('toolchain v13.14',s)
 def test_06_catalog_routes_valid_and_unique(self):
  m=read(A/'modules.json');self.assertEqual(m['version'],'0.2.0');self.assertEqual(m['skill_version'],'0.4.0');self.assertEqual(m['semantic_pattern_contract_version'],'0.1.0');self.assertIn('semantic_pattern_selection_manual_0.1.0',m['core_always_active']);ids=[x['id'] for x in m['modules']];self.assertEqual(ids.count('semantic-pattern-selection'),1)
  for x in m['modules']:self.assertTrue((A/x['reference']).is_file())
 def test_07_skill_and_review_route(self):
  self.assertIn('semantic-pattern-contract.md',(A/'SKILL.md').read_text());self.assertIn('semantic-pattern-contract.md',(A/'module-routing.md').read_text());self.assertIn('semantic-pattern-contract.md',(RELEASE/'AI1_Research_Agent/VISUAL_REVIEW_PROTOCOL.md').read_text())
 def test_08_template_has_pointers_not_entity_registry(self):
  x=read(A/'semantic-pattern-choice.template.json');self.assertEqual(x['status'],'DRAFT');self.assertFalse(x['publish_ready']);self.assertFalse(x['full_rollout_approval']);self.assertEqual(x['AI1_actual_media_review'],'NOT_PERFORMED');self.assertEqual(x['AI2_technical_status'],'NOT_RUN');self.assertNotIn('entities',x);self.assertIn('entity_refs',x);self.assertIn('claim_source_span_refs',x)
 def test_09_full_resource_mirror(self):
  fa={str(p.relative_to(A)):p.read_bytes() for p in A.rglob('*') if p.is_file() and '__pycache__' not in p.parts};fb={str(p.relative_to(B)):p.read_bytes() for p in B.rglob('*') if p.is_file() and '__pycache__' not in p.parts};self.assertEqual(fa,fb)
 def test_10_study_media_hashes(self):
  records=read(E/'study-records.json');self.assertEqual(len(records['studies']),4)
  for x in records['studies']:
   p=E/x['media_file'];self.assertTrue(p.is_file());self.assertEqual(hashlib.sha256(p.read_bytes()).hexdigest(),x['media_sha256']);self.assertEqual(read(E/x['id']/'viewer-response.json'),x)
 def test_11_human_context_not_upgraded_to_acceptance(self):
  d=read(E/'study-records.json');self.assertEqual(d['unique_viewer_count'],1);self.assertTrue(d['no_approval_inheritance']);self.assertEqual(d['replacement_identical_appearance'],'NOT_RUN')
  for x in d['studies']:
   self.assertTrue(x['actual_viewer_response'].strip());self.assertFalse(x['blinded']);self.assertFalse(x['single_factor_controlled_AB']);self.assertEqual(x['independent_AI1_media_review'],'NOT_PERFORMED');self.assertEqual(x['audience_generalization'],'UNVERIFIED');self.assertFalse(x['full_rollout_approval']);self.assertFalse(x['publish_ready'])
 def test_12_index_resolves_all_studies(self):
  original_files={p.relative_to(E) for p in E.rglob('*') if p.is_file()}
  self.assertEqual(len(original_files),9)
  for skill in (A,B):
   with self.subTest(skill=str(skill)):
    role=skill.parent.parent.resolve();local=role/'EVIDENCE/semantic-studies'
    x=read(skill/'semantic-study-index.json');p=(skill/x['central_evidence_ref']).resolve()
    self.assertTrue(p.is_relative_to(role));self.assertEqual(p,local/'study-records.json')
    self.assertEqual(set(x['study_ids']),{i['id'] for i in read(p)['studies']});self.assertFalse(x['production_examples'])
    navigation=local/'README.md';self.assertTrue(navigation.resolve().is_relative_to(role))
    text=navigation.read_text();self.assertIn('newly authored',text);self.assertIn('not a recovered historical README',text)
    local_files={p.relative_to(local) for p in local.rglob('*') if p.is_file()}
    self.assertEqual(local_files,original_files|{Path('README.md')})
    for relative in original_files:
     payload=local/relative;self.assertTrue(payload.resolve().is_relative_to(role));self.assertEqual(payload.read_bytes(),(E/relative).read_bytes(),str(payload))
 def test_13_unchanged_formal_contracts(self):
  c=read(A/'semantic-pattern-catalog.json');self.assertEqual(c['formal_direction_version'],'0.2.0');self.assertEqual(c['formal_stagecraft_version'],'0.1.0');m=read(A/'motion-plan.template.json');self.assertEqual(m['direction_version'],'0.2.0');self.assertEqual(m['stagecraft_version'],'0.1.0');self.assertEqual(read(A/'motion-module-selection.template.json')['module_catalog_version'],'0.2.0')
 def test_14_unchanged_production_code_and_skeleton(self):
  baseline=read(RELEASE/'CURRENT_ROLE_TEST_SNAPSHOT.json')['files_excluding_this_manifest']
  keys=[k for k in baseline if k.startswith('AI2_Pipeline_Agent/EPISODE_SKELETON/')]+['AI2_Pipeline_Agent/check_motion_approval.py','AI2_Pipeline_Agent/check_motion_timeline.py','AI2_Pipeline_Agent/tools/check_presentation_imports.cjs','AI2_Pipeline_Agent/tools/check_motion_hold.py']
  for k in keys:self.assertEqual(hashlib.sha256((RELEASE/k).read_bytes()).hexdigest(),baseline[k],k)
if __name__=='__main__':unittest.main()
