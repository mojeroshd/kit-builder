#!/usr/bin/env python3
"""Offline unit checks for the conservative inventory classification."""
import ast
import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from classify_test_inventory import classify_evidence, selected_nodes, resolve_alias


def record(*, live=False, frozen=False, called=True, origin='test_example', unresolved=(), path='TOOLCHAIN/SYSTEM/example.py'):
    return {'unresolved_calls':list(unresolved),
            'modules':[{'path':path,'v31_import_reachable':live,'ep2_import_reachable':frozen}],
            'targets':[{'origin_method':origin, 'v31_function_graph_reachable':live,
                        'observed_in_ep2_rebuild':frozen}] if called else []}

class InventorySafety(unittest.TestCase):
    def classify(self, rows, failure='FileNotFoundError: missing fixture', num=1, mask=False):
        return classify_evidence(num, rows, mask, failure)['class']

    def test_missing_dynamic_or_ambiguous_targets_never_become_dead(self):
        self.assertEqual(self.classify([record()]), 'UNRESOLVED')
        self.assertEqual(self.classify([record(unresolved=['unknown.call'])]), 'UNRESOLVED')
        self.assertEqual(self.classify([record(called=False)]), 'UNRESOLVED')
        self.assertEqual(self.classify([record(live=True)], mask=True), 'UNRESOLVED')

    def test_frozen_uses_observed_calls_not_import_alone(self):
        self.assertEqual(self.classify([record(frozen=True)]), 'FROZEN-EP2')
        self.assertEqual(self.classify([record(frozen=True),record()]), 'UNRESOLVED')
        self.assertEqual(self.classify([record(frozen=True,origin='setUp'),record()]), 'UNRESOLVED')

    def test_live_requires_fixture_failure_and_all_function_targets(self):
        self.assertEqual(self.classify([record(live=True)]), 'ALIVE-BROKEN')
        self.assertEqual(self.classify([record(live=True)], failure='ValueError: unrelated'), 'UNRESOLVED')
        self.assertEqual(self.classify([record(live=True), record()]), 'UNRESOLVED')

    def test_owner_legacy_disposition_does_not_delete_active_coverage(self):
        for number in (90,91):
            self.assertEqual(self.classify([record(live=True)],num=number), 'UNRESOLVED')

    def test_test_helper_is_not_assumed_inactive(self):
        self.assertEqual(self.classify([record(path='TOOLCHAIN/tests/helper.py')]), 'UNRESOLVED')

    def test_class_failure_expands_test_methods(self):
        tree=ast.parse('class Example:\n def setUpClass(cls): pass\n def test_a(self): pass\n def test_b(self): pass\n')
        units,mask=selected_nodes(tree,'setUpClass (suite.Example)')
        self.assertTrue(mask)
        self.assertEqual({name for name,_ in units},{'Example.test_a','Example.test_b'})
        self.assertTrue(all('setUpClass' in [node.name for node in nodes] for _,nodes in units))

    def test_missing_submodule_does_not_resolve_to_package(self):
        package=Path('/tmp/example/__init__.py')
        self.assertEqual(resolve_alias('child',{'child':'example.missing'}, {'example':{package}}),set())

if __name__ == '__main__': unittest.main()
