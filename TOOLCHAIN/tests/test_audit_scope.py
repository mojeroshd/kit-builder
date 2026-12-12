"""Regression coverage for declared suite profiles and explicit legacy isolation."""
import copy, hashlib, importlib.util, json, pathlib, subprocess, sys, tempfile, unittest
ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'SYSTEM/scripts/python'))
import front_test_runner as runner

class AuditScope(unittest.TestCase):
 def setUp(self):
  self.names=['A.test_one','A.test_two']; self.digest=hashlib.sha256('\n'.join(self.names).encode()).hexdigest()
  self.accepted={'tests/test_a.py':(2,self.digest)}
  self.registry={'tests':[{'id':'test_a.'+x,'path':'tests/test_a.py','status':'active','reason':'Retained active coverage','profile':'default_acceptance','profile_reason':'Owner-approved baseline'} for x in self.names]+[{'id':'test_b.B.test_old','path':'tests/test_b.py','status':'active','reason':'Retained active coverage','profile':'extended_active','profile_reason':'Compatibility investigation; not in the pinned default baseline'}, {'id':'test_c.C.test_quarantine','path':'tests/test_c.py','status':'legacy_quarantined','reason':'Historical only'}]}
 def test_default_and_extended_preserve_every_active_id(self):
  d=runner.select_groups(self.registry,self.accepted,False);e=runner.select_groups(self.registry,self.accepted,True)
  self.assertEqual(list(d),['tests/test_a.py']);self.assertEqual(set(e),{'tests/test_a.py','tests/test_b.py'});self.assertEqual(sum(map(len,e.values())),3)
 def test_missing_active_profile_is_refused(self):
  self.registry['tests'][0].pop('profile');self.assertRaises(ValueError,runner.select_groups,self.registry,self.accepted,False)
 def test_missing_profile_reason_is_refused(self):
  self.registry['tests'][0]['profile_reason']='';self.assertRaises(ValueError,runner.select_groups,self.registry,self.accepted,False)
 def test_unrecognized_status_is_refused(self):
  self.registry['tests'][0]['status']='unclassified';self.assertRaises(ValueError,runner.select_groups,self.registry,self.accepted,False)
 def test_profile_cannot_hide_default_pinned_ids(self):
  self.registry['tests'][0]['profile']='extended_active';self.assertRaises(ValueError,runner.select_groups,self.registry,self.accepted,False)
 def test_changed_default_identity_is_refused(self):
  self.registry['tests'][0]['id']='test_a.A.test_changed';self.assertRaises(ValueError,runner.select_groups,self.registry,self.accepted,False)
 def test_duplicate_test_id_is_refused(self):
  self.registry['tests'].append(copy.deepcopy(self.registry['tests'][0]));self.assertRaises(ValueError,runner.select_groups,self.registry,self.accepted,True)
 def test_source_methods_must_be_registered(self):
  with tempfile.TemporaryDirectory() as tmp:
   root=pathlib.Path(tmp);(root/'tests').mkdir();(root/'tests/test_a.py').write_text('class A:\n def test_one(self): pass\n def test_two(self): pass\n def test_new(self): pass\n');(root/'tests/test_b.py').write_text('class B:\n def test_old(self): pass\n')
   with self.assertRaisesRegex(ValueError,'Unregistered test method: test_a.A.test_new'): runner.validate_suite_source_registry(self.registry,root)
   self.registry['tests'].append({'id':'test_a.A.test_new','path':'tests/test_a.py','status':'legacy_quarantined','reason':'Deliberately historical'})
   runner.validate_suite_source_registry(self.registry,root)
   (root/'tests/test_extra.py').write_text('class Extra:\n def test_missing(self): pass\n')
   with self.assertRaisesRegex(ValueError,'Unregistered test method: test_extra.Extra.test_missing'): runner.validate_suite_source_registry(self.registry,root)
 def test_legacy_check_is_explicitly_isolated(self):
  for argv in (['check'],['legacy','check']):
   result=subprocess.run([sys.executable,'-B',str(ROOT/'run.py'),*argv],capture_output=True,text=True,cwd=ROOT)
   self.assertEqual(result.returncode,2);self.assertIn('docs/RUNBOOK.md',result.stdout+result.stderr);self.assertIn('archive/closed-packets-2026-12-11',result.stdout+result.stderr);self.assertNotIn('FileNotFoundError',result.stdout+result.stderr)
  for argv in ([],['bogus-command']):
   result=subprocess.run([sys.executable,'-B',str(ROOT/'run.py'),*argv],capture_output=True,text=True,cwd=ROOT)
   self.assertEqual(result.returncode,2);self.assertIn('refuses legacy default route',result.stdout+result.stderr)
  help_result=subprocess.run([sys.executable,'-B',str(ROOT/'run.py'),'--help'],capture_output=True,text=True,cwd=ROOT)
  self.assertEqual(help_result.returncode,0);self.assertNotIn('legacy check',help_result.stdout+help_result.stderr)
 def test_runbook_and_k08_explain_exact_boundaries(self):
  repo=ROOT.parent;runbook=(repo/'docs/RUNBOOK.md').read_text();rules=(repo/'docs/RULES.md').read_text();handoff=(repo/'HANDOFF_SPEC.md').read_text()
  self.assertNotIn('only if that route fails for any reason',runbook);self.assertNotIn('fresh owner approval',runbook);self.assertIn("fallback route is the agent's own decision",runbook);self.assertIn('on any official API failure',runbook)
  k08=next(x for x in rules.splitlines() if '[K08]' in x);self.assertIn('marker',k08);self.assertIn('exact narration sentence',k08)
  self.assertIn('stock_exchange',handoff);self.assertIn('prose sentence',handoff);self.assertIn('not accepted by this field',handoff)

if __name__=='__main__':unittest.main()
