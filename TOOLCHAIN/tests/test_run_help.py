"""Top-level CLI exposes the Phase 1 entry point."""
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]

class RunHelp(unittest.TestCase):
    def test_top_level_help_lists_front(self):
        result = subprocess.run([sys.executable, "-B", str(ROOT / "run.py"), "--help"],
                                capture_output=True, text=True, check=True)
        self.assertIn("front", result.stdout)
        self.assertIn("Phase 1", result.stdout)

if __name__ == "__main__":
    unittest.main()
