#!/usr/bin/env python3
"""Pure synthetic tests of the bounded suite classifier; no external services."""
import ast
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from classify_suite_inventory import classify,setup_inventory,top_imports,NAMES

def evidence():
    return {x:{'present_paths':[], 'v31_reference_paths':[], 'ep2_reference_paths':[]} for x in NAMES}

class SuiteCriteria(unittest.TestCase):
    def test_missing_unconditional_import_without_active_reference(self):
        self.assertEqual(classify([],ast.parse('import production_guard\n'),evidence())['class'],'DEAD')
    def test_missing_unconditional_import_with_active_reference(self):
        e=evidence();e['production_guard']['v31_reference_paths']=['active.py']
        self.assertEqual(classify([],ast.parse('import production_guard\n'),e)['class'],'ALIVE-BROKEN')
    def test_method_only_import_is_not_suite_wide(self):
        t=ast.parse('class T:\n def test_a(self):\n  import production_guard\n def test_b(self): pass\n')
        self.assertEqual(classify([],t,evidence())['class'],'UNRESOLVED')
    def test_banner_uniform_setup_and_reference(self):
        t=ast.parse('class T:\n def setUpClass(cls): manager.render(root)\n def test_a(self): pass\n')
        e=evidence();e['Banner.jpg']['ep2_reference_paths']=['producer.py']
        self.assertEqual(classify([{'failure':'missing Banner.jpg'}],t,e)['class'],'ALIVE-BROKEN')
    def test_present_dependency_is_not_dead(self):
        e=evidence();e['production_guard']['present_paths']=['production_guard.py']
        self.assertEqual(classify([],ast.parse('import production_guard\n'),e)['class'],'UNRESOLVED')
    def test_setup_paths_record_expressions_not_guesses(self):
        t=ast.parse("class T:\n def setUp(self):\n  p = root / 'fixtures' / 'data.json'\n  p.read_text()\n def test_a(self): pass\n")
        self.assertTrue(any('fixtures' in s for s in setup_inventory(t)[0]['setup'][0]['path_expressions']))
    def test_no_setup_missing_is_not_dead(self):
        t=ast.parse('import locked_setup\nclass T:\n def setUp(self): checkpoint.create()\n def test_a(self): pass\n')
        self.assertEqual(classify([{'failure':'AssertionError: 2 != 0'}],t,evidence())['class'],'UNRESOLVED')
if __name__=='__main__':unittest.main()
