"""Offline checks for the new Phase 1-only recipe and shared data contract."""
import sys, unittest
from pathlib import Path
from unittest.mock import patch
ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT.parent/'test-deps'), str(ROOT), str(ROOT/'SYSTEM/scripts/python')]
import front_recipe, commercial_motion_contract as contract

class IsolationChecks(unittest.TestCase):
    def test_pinned_recipe_passes_without_studio(self):
        result = front_recipe.verify(ROOT)
        self.assertEqual(result['status'], 'PASS')
        self.assertEqual(result['research_files_checked'], 49)
        self.assertEqual(result['requirements_checked'], 17)

    def test_changed_dependency_fails_closed(self):
        with patch.object(front_recipe.metadata, 'version', return_value='0.0.0'):
            with self.assertRaisesRegex(ValueError, 'version mismatch'):
                front_recipe.verify(ROOT)

    def test_missing_research_asset_fails_closed(self):
        with patch('SYSTEM.front_build.research_files', return_value={}):
            with self.assertRaisesRegex(ValueError, 'inventory changed'):
                front_recipe.verify(ROOT)

    def test_commercial_brief_contract_without_studio(self):
        self.assertEqual(contract.POLICY, 'ledger.commercial-motion.v1')
        self.assertEqual(len(contract.blank()['art_direction']), 7)

if __name__ == '__main__':
    unittest.main()
